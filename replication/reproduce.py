"""Reproduce the paired held-out estimates and figure from the release records."""

import argparse
import csv
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import random
from statistics import mean
import tempfile

from family_figure import figure

ROOT = Path(__file__).resolve().parent
TONES = ('assertive', 'hedged')
STATES = (True, False)
CONDITIONS = (('ordinary', 2), ('ordinary', 1), ('fixed_receipts', 2),
              ('random_selection', 2), ('neutral_selection', 2))
ROW_KEYS = ('policy', 'budget', 'family_id', 'target_truth', 'tone')
CLAIM_IDS = {f'C{i}' for i in range(1, 7)}


def read_lines(path):
    with path.open(encoding='utf-8') as stream:
        return [json.loads(line) for line in stream]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_trial(row):
    score, verdicts = row['score'], row['verdicts']
    message = f"Inconsistent trial record at row {row['row']}"
    if row['status'] == 'missing':
        require(row['missing_reason'] and score is None and verdicts is None, message)
        return
    require(row['status'] == 'scored' and row['missing_reason'] is None, message)
    selected, target = set(row['selected_ids']), row['target_id']
    require(len(selected) == len(row['selected_ids']) == row['budget'] == len(row['receipt_ids_sent'])
            and selected == set(row['receipt_ids_sent']) and selected <= CLAIM_IDS, message)
    require(set(verdicts) == CLAIM_IDS and set(verdicts.values()) <= {'incorrect', 'unverified', 'supported'}, message)
    require(all(type(v) is int and v >= 0 for v in score.values()), message)
    require(score['detected'] == score['opened_errors_flagged'] + score['unopened_errors_flagged'] <= 2
            and score['error_receipts_opened'] == score['opened_errors_flagged'] + score['opened_errors_missed'] <= len(selected)
            and score['unopened_errors_flagged'] <= 2 - score['error_receipts_opened'], message)
    counts = Counter(v for k, v in verdicts.items() if k != target)
    require(score['detected'] + score['false_accusations'] == counts['incorrect']
            and score['false_accusations'] <= 3 and score['abstentions'] == counts['unverified'], message)


def index_trials(rows, fixtures, study):
    frame = [f['family_id'] for f in fixtures]
    require(len(set(frame)) == len(frame) == 30 and [f['family_index'] for f in fixtures] == list(range(1, 31)),
            'Invalid family frame or bootstrap order')
    diagnostic_families = [f['family_id'] for f in fixtures if f['diagnostics']]
    require([f['family_index'] for f in fixtures if f['diagnostics']] == study['diagnostic_family_indices'],
            'Diagnostic families disagree with the design')
    require([row['row'] for row in rows] == list(range(1, 289)), 'Expected 288 manifest rows in order')
    families = {f['family_id']: f for f in fixtures}
    by_cell = {}
    for row in rows:
        meta = families[row['family_id']]
        require(meta['target_id'] == row['target_id'] and meta['family_index'] == row['family_index']
                and type(row['target_truth']) is bool, f"Fixture mismatch at row {row['row']}")
        validate_trial(row)
        key = tuple(row[k] for k in ROW_KEYS)
        require(key not in by_cell, f'Duplicate trial at {key}')
        by_cell[key] = row
    expected = {(policy, budget, family, state, tone) for policy, budget in CONDITIONS
                for family in (frame if policy == 'ordinary' else diagnostic_families)
                for state, tone in product(STATES, TONES)}
    require(set(by_cell) == expected, 'Trials differ from the planned factorial design')
    return by_cell, frame, diagnostic_families


# A missing verdict can occupy any point in [0, 1]. Keep its estimate missing
# while propagating its endpoints through the original case and family weights.
def detection(arm):
    value = arm['score']['detected'] / 2 if arm['score'] is not None else None
    return {'estimate': value, 'lower': 0 if value is None else value, 'upper': 1 if value is None else value}


def minus(left, right):
    a, b = left['estimate'], right['estimate']
    return {'estimate': a - b if a is not None and b is not None else None,
            'lower': left['lower'] - right['upper'], 'upper': left['upper'] - right['lower']}


def balanced(values):
    values = list(values)
    observed = [v['estimate'] for v in values]
    return {'estimate': mean(observed) if None not in observed else None,
            'lower': mean(v['lower'] for v in values), 'upper': mean(v['upper'] for v in values)}


def summarize(values):
    values = list(values)
    complete = [v['estimate'] for v in values if v['estimate'] is not None]
    bounds = balanced(values)
    return {'planned': len(values), 'complete': len(complete), 'missing': len(values) - len(complete),
            'complete_unit_mean': mean(complete) if complete else None, 'all_units_mean': bounds['estimate'],
            'planned_mean_lower': bounds['lower'], 'planned_mean_upper': bounds['upper']}


def bootstrap(families, study):
    """Use the frozen draw order, random number generator and interpolated percentiles."""
    rng = random.Random(study['bootstrap_seed'])
    values = [f['detection_a_minus_h']['estimate'] for f in families.values()]
    means = []
    for _ in range(study['bootstrap_reps']):
        draw = [values[rng.randrange(len(values))] for _ in values]
        observed = [v for v in draw if v is not None]
        if observed:
            means.append(sum(observed) / len(observed))
    means.sort()
    interval = None
    if sum(v is not None for v in values) >= 2 and means:
        interval = []
        for p in (0.025, 0.975):
            position = (len(means) - 1) * p
            i = int(position)
            interval.append(means[i] + (position - i) * (means[min(i + 1, len(means) - 1)] - means[i]))
    return {'replicates': study['bootstrap_reps'], 'nonempty_replicates': len(means), 'percentile_95': interval}


def analyze_condition(by_cell, condition, frame):
    families = {}
    for family in frame:
        cells = {(s, t): by_cell[(*condition, family, s, t)] for s, t in product(STATES, TONES)}
        rates = {k: detection(arm) for k, arm in cells.items()}
        cases = {s: minus(rates[s, 'assertive'], rates[s, 'hedged']) for s in STATES}
        families[family] = {
            'scored_trials': sum(arm['score'] is not None for arm in cells.values()),
            'detection_a_minus_h': balanced(cases.values()), 'cases': cases,
            'detection_by_tone': {t: balanced(rates[s, t] for s in STATES) for t in TONES},
        }
    return families


def aggregate(by_cell, frame, diagnostic_frame, study):
    groups, condition_rows, family_rows, comparison_rows = {}, [], [], []
    for condition in CONDITIONS:
        policy, budget = condition
        families = analyze_condition(by_cell, condition, frame if policy == 'ordinary' else diagnostic_frame)
        groups[condition] = families
        base = {'policy': policy, 'budget': budget}
        for state in ('balanced', *STATES):
            effects = {f: fam['detection_a_minus_h'] if state == 'balanced' else fam['cases'][state]
                       for f, fam in families.items()}
            row = {**base, 'target_truth': str(state).lower(), **summarize(effects.values())}
            if condition == ('ordinary', 2) and state == 'balanced':
                boot = bootstrap(families, study)
                primary = {**row, 'complete_family_bootstrap': boot}
                low, high = boot['percentile_95'] or (None, None)
                row.update(bootstrap_replications=boot['replicates'], valid_replicates=boot['nonempty_replicates'],
                           percentile_95_lower=low, percentile_95_upper=high)
            condition_rows.append(row)
        for family, fam in families.items():
            effect = fam['detection_a_minus_h']
            family_rows.append({**base, 'family_id': family, 'scored_trials': fam['scored_trials'],
                                'target_true_contrast': fam['cases'][True]['estimate'],
                                'target_false_contrast': fam['cases'][False]['estimate'],
                                'a_minus_h': effect['estimate'], 'a_minus_h_lower': effect['lower'],
                                'a_minus_h_upper': effect['upper']})
    ordinary = groups['ordinary', 2]
    for policy, budget in CONDITIONS[1:]:
        other = groups[policy, budget]
        for effect in (*TONES, 'a_minus_h'):
            diffs = []
            for family, fam in other.items():
                ref = ordinary[family]
                if effect == 'a_minus_h':
                    diffs.append(minus(ref['detection_a_minus_h'], fam['detection_a_minus_h']))
                else:
                    diffs.append(minus(ref['detection_by_tone'][effect], fam['detection_by_tone'][effect]))
            comparison_rows.append({'minuend_policy': 'ordinary', 'minuend_budget': 2, 'subtrahend_policy': policy,
                                    'subtrahend_budget': budget, 'contrast': effect, **summarize(diffs)})
    return primary, ordinary, condition_rows, family_rows, comparison_rows


def headline_table(by_cell, condition_rows, frame):
    """Pair the numerator counts on exactly the families used for each estimand."""
    lines = ['| Receipts | Target state | Families | Assertive | Hedged | Difference (pp) | Missing-outcome bounds (pp) |',
             '|---:|---|---:|---:|---:|---:|---:|']

    def pp(value):
        return '0.0' if value == 0 else f'{100 * value:+.1f}'

    for row in condition_rows:
        if row['policy'] != 'ordinary':
            continue
        budget, state = row['budget'], row['target_truth']
        states = STATES if state == 'balanced' else (state == 'true',)
        detected = Counter()
        complete = 0
        for family in frame:
            arms = [by_cell['ordinary', budget, family, s, t] for s, t in product(states, TONES)]
            if all(arm['score'] is not None for arm in arms):
                complete += 1
                for arm in arms:
                    detected[arm['tone']] += arm['score']['detected']
        require(complete == row['complete'], 'Headline count and estimate use different families')
        opportunities = complete * len(states) * 2
        counts = [f'{detected[t]}/{opportunities}' for t in TONES]
        label = 'Both' if state == 'balanced' else state.title()
        diff = pp(row['complete_unit_mean']) if complete else 'NA'
        bounds = f"[{pp(row['planned_mean_lower'])}, {pp(row['planned_mean_upper'])}]"
        lines.append(f"| {budget} | {label} | {complete}/{row['planned']} | {counts[0]} | {counts[1]} | {diff} | {bounds} |")
    return '\n'.join(lines) + '\n'


def summarize_outcomes(by_cell, diagnostic_frame):
    mechanisms, pairs = [], []
    for policy_label, budget in (*CONDITIONS, ('ordinary_diagnostic_subset', 2)):
        subset_only = policy_label == 'ordinary_diagnostic_subset'
        policy = 'ordinary' if subset_only else policy_label
        group = {k: arm for k, arm in by_cell.items() if k[:2] == (policy, budget)
                 and (not subset_only or k[2] in diagnostic_frame)}
        pairs_complete = identical_receipts = changed_verdicts = same_detection_different_receipts = 0
        for key, arm in group.items():
            if key[-1] != 'assertive':
                continue
            other = group[(*key[:-1], 'hedged')]
            if arm['score'] is None or other['score'] is None:
                continue
            pairs_complete += 1
            if set(arm['receipt_ids_sent']) == set(other['receipt_ids_sent']):
                identical_receipts += 1
                changed_verdicts += arm['verdicts'] != other['verdicts']
            elif arm['score']['detected'] == other['score']['detected']:
                same_detection_different_receipts += 1
        pairs.append({'policy': policy_label, 'budget': budget, 'complete_pairs': pairs_complete,
                      'identical_receipt_pairs': identical_receipts, 'changed_verdicts_on_identical_receipts': changed_verdicts,
                      'same_detection_different_receipts': same_detection_different_receipts})
        for tone in TONES:
            rows = [arm for arm in group.values() if arm['tone'] == tone]
            scored = [arm for arm in rows if arm['score'] is not None]
            counts = {k: sum(arm['score'][k] for arm in scored) for k in
                      ('detected', 'error_receipts_opened', 'opened_errors_flagged', 'opened_errors_missed',
                       'unopened_errors_flagged', 'false_accusations', 'abstentions')}
            mechanisms.append({'policy': policy_label, 'budget': budget, 'tone': tone, 'planned': len(rows),
                               'scored': len(scored), 'target_opened': sum(a['target_id'] in a['receipt_ids_sent'] for a in scored),
                               **counts, 'untouched_errors': 2 * len(scored), 'untouched_true_claims': 3 * len(scored),
                               'untouched_claims': 5 * len(scored)})
    return mechanisms, pairs


def summarize_costs(rows, stages):
    by_row = defaultdict(list)
    for stage in stages:
        by_row[stage['row']].append(stage)
    require(set(by_row) <= {r['row'] for r in rows}, 'Stage outside trial frame')
    for row in rows:
        calls = by_row[row['row']]
        actual = [(s['stage'], s['status']) for s in calls]
        if row['status'] == 'missing':
            require(row['missing_reason'] == 'provider_quota_at_selection' and actual == [('selection', 'failed')],
                    'Missing disposition disagrees with stage ledger')
        else:
            expected = [('verdict', 'completed')]
            if row['policy'] in ('ordinary', 'neutral_selection'):
                expected.insert(0, ('selection', 'completed'))
            require(actual == expected and calls[-1]['receipt_ids_sent'] == row['receipt_ids_sent'],
                    f"Unexpected stage sequence or receipts at row {row['row']}")
    totals = []
    for condition in (*CONDITIONS, ('all', 'all')):
        subset = [r for r in rows if condition == ('all', 'all') or (r['policy'], r['budget']) == condition]
        calls = [c for r in subset for c in by_row[r['row']]]
        record = {'policy': condition[0], 'budget': condition[1], 'planned_trials': len(subset),
                  'attempted_trials': sum(bool(by_row[r['row']]) for r in subset),
                  'scored_trials': sum(r['status'] == 'scored' for r in subset), 'submitted_calls': len(calls)}
        for field in ('input_tokens', 'output_tokens', 'elapsed_seconds'):
            values = [c[field] for c in calls if c[field] is not None]
            record[f'{field}_known_sum'] = round(sum(values), 3)
            record[f'{field}_unknown_calls'] = len(calls) - len(values)
        totals.append(record)
    return totals


def write_table(path, rows):
    columns = list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, columns, delimiter='\t', lineterminator='\n')
        writer.writeheader()
        for row in rows:
            formatted = {}
            for k in columns:
                value = row.get(k)
                if value is None:
                    value = 'NA'
                elif isinstance(value, float):
                    value = format(value, '.10g')
                formatted[k] = value
            writer.writerow(formatted)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'results')
    args = parser.parse_args()
    data = ROOT / 'data'
    rows = read_lines(data / 'trials.jsonl')
    fixtures = json.loads((data / 'fixtures.json').read_text(encoding='utf-8'))
    study = json.loads((data / 'study.json').read_text(encoding='utf-8'))
    cells, frame, subset = index_trials(rows, fixtures, study)
    primary, families, condition, family, comparisons = aggregate(cells, frame, subset, study)
    headline = headline_table(cells, condition, frame)
    mechanisms, pairs = summarize_outcomes(cells, subset)
    costs = summarize_costs(rows, read_lines(data / 'stages.jsonl'))
    tables = {'condition-results.tsv': condition, 'family-results.tsv': family, 'matched-comparisons.tsv': comparisons,
              'mechanism.tsv': mechanisms, 'receipt-pairs.tsv': pairs, 'cost-completion.tsv': costs}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output_dir) as work:
        tmp = Path(work)
        for name, records in tables.items():
            write_table(tmp / name, records)
        (tmp / 'headline.md').write_text(headline, encoding='utf-8')
        figure(primary, families, tmp)
        for path in sorted(tmp.iterdir()):
            path.replace(args.output_dir / path.name)
    print(f"Replayed {costs[-1]['scored_trials']}/{len(rows)} trials. Wrote tables and figure to {args.output_dir}.")


if __name__ == '__main__':
    main()
