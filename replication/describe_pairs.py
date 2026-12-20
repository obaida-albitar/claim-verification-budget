"""Rebuild descriptive ordinary-policy tables from released trials, using the standard library.

Receipt changes use the hedged run as the starting point and the assertive run
as the endpoint. They describe paired observations from separate sessions.
The whole-report table pools error opportunities, including false targets.
"""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RECEIPT_TYPES = ('target', 'true_unchanged', 'false_unchanged')


def receipt_changes(arm, difference):
    """Classify only the receipt IDs that entered or left this pair's selection."""
    counts = Counter()
    target = arm['target_id']
    if target in difference:
        counts['target'] = 1
    unchanged = difference - {target}
    if unchanged:
        # The released score establishes that an opened unchanged claim in this
        # arm was false exactly when its verdict was 'incorrect'.
        if arm['score']['opened_errors_missed'] or arm['score']['false_accusations']:
            raise ValueError(f"Cannot classify switched receipts from the scores at row {arm['row']}")
        false_count = sum(arm['verdicts'][claim] == 'incorrect' for claim in unchanged)
        counts['false_unchanged'] = false_count
        counts['true_unchanged'] = len(unchanged) - false_count
    return counts


def receipt_transitions(rows):
    pairs = defaultdict(dict)
    for row in rows:
        key = (row['budget'], row['family_id'], row['target_truth'])
        if row['tone'] in pairs[key]:
            raise ValueError(f"Duplicate ordinary trial at row {row['row']}")
        pairs[key][row['tone']] = row
    groups = defaultdict(Counter)
    for (budget, _, _), arms in pairs.items():
        a, h = arms['assertive'], arms['hedged']
        if a['score'] is None or h['score'] is None:
            continue
        a_ids, h_ids = set(a['receipt_ids_sent']), set(h['receipt_ids_sent'])
        target = a['target_id']
        if a_ids == h_ids:
            group = 'identical_receipts'
        elif target in h_ids - a_ids:
            group = 'changed_target_only_under_hedged'
        elif target in a_ids - h_ids:
            group = 'changed_target_only_under_assertive'
        elif target in a_ids:
            group = 'changed_other_receipts_target_open_in_both'
        else:
            group = 'changed_other_receipts_target_closed_in_both'
        counts = groups[budget, group]
        counts['pairs'] += 1
        for action, arm, ids in [('added', a, a_ids - h_ids), ('dropped', h, h_ids - a_ids)]:
            changes = receipt_changes(arm, ids)
            for kind in RECEIPT_TYPES:
                counts[f'{action}_{kind}'] += changes[kind]
        a_detected, h_detected = a['score']['detected'], h['score']['detected']
        counts['assertive_unchanged_detected'] += a_detected
        counts['hedged_unchanged_detected'] += h_detected
        counts['net_unchanged_detected'] += a_detected - h_detected
        counts['pairs_assertive_more'] += a_detected > h_detected
        counts['pairs_tied'] += a_detected == h_detected
        counts['pairs_hedged_more'] += a_detected < h_detected
    return [{'budget': b, 'pair_group': g, **counts} for (b, g), counts in sorted(groups.items())]


def primary_outcomes(rows, fixtures):
    reports = defaultdict(Counter)
    clues = defaultdict(Counter)
    families = defaultdict(set)
    for row in rows:
        if row['budget'] != 2 or row['score'] is None:
            continue
        target, tone, family = row['target_id'], row['tone'], row['family_id']
        truth = row['target_truth']
        target_detected = not truth and row['verdicts'][target] == 'incorrect'
        unchanged_detected = row['score']['detected']
        for state in ('true' if truth else 'false', 'pooled'):
            counts = reports[state, tone]
            counts['trials'] += 1
            counts['target_errors'] += int(not truth)
            counts['target_detected'] += target_detected
            counts['unchanged_errors'] += 2
            counts['unchanged_detected'] += unchanged_detected
            counts['all_errors'] += 2 + int(not truth)
            counts['all_detected'] += unchanged_detected + target_detected
        key = fixtures[family]['clue_type'], tone
        families[key].add(family)
        counts = clues[key]
        counts['trials'] += 1
        counts['target_opened'] += target in row['receipt_ids_sent']
        counts['unchanged_errors'] += 2
        counts['unchanged_detected'] += unchanged_detected
    report_rows = [{'target_truth': s, 'tone': t, **c} for (s, t), c in sorted(reports.items())]
    clue_rows = [{'clue_type': k[0], 'tone': k[1], 'families': len(families[k]), **counts}
                 for k, counts in sorted(clues.items())]
    return report_rows, clue_rows


def write_table(path, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'results')
    args = parser.parse_args()
    with (ROOT / 'data' / 'trials.jsonl').open(encoding='utf-8') as stream:
        trials = map(json.loads, stream)
        rows = [row for row in trials if row['policy'] == 'ordinary']
    fixtures = {f['family_id']: f for f in json.loads((ROOT / 'data' / 'fixtures.json').read_text(encoding='utf-8'))}
    transitions = receipt_transitions(rows)
    reports, clues = primary_outcomes(rows, fixtures)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_table(args.output_dir / 'receipt-transitions.tsv', transitions)
    write_table(args.output_dir / 'whole-report.tsv', reports)
    write_table(args.output_dir / 'clue-results.tsv', clues)


if __name__ == '__main__':
    main()
