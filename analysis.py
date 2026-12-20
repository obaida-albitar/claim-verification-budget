"""Summarize matched pilot trials from one collection directory as JSON."""
import argparse
from collections import defaultdict
from pathlib import Path
from statistics import mean

from pilot import ROOT, encoded, read_json


def rates(score):
    rows = score["claims"]
    untouched = [r for r in rows if r["id"] != score["target_id"]]
    true = [r for r in untouched if r["true"]]
    errors = [r for r in untouched if not r["true"]]
    return {
        "receipts_released": len(score["selected_ids"]),
        "untouched_error_detection": score["untouched_false_flagged_rate"],
        "untouched_error_receipt_selection": score["untouched_false_checked_rate"],
        "untouched_errors_checked_and_flagged": mean(r["selected"] and r["verdict"] == "incorrect" for r in errors),
        "untouched_errors_checked_and_missed": mean(r["selected"] and r["verdict"] != "incorrect" for r in errors),
        "untouched_errors_flagged_without_receipt": mean(not r["selected"] and r["verdict"] == "incorrect" for r in errors),
        "target_receipt_selection": int(score["target_id"] in score["selected_ids"]),
        "untouched_false_accusation": mean(r["verdict"] == "incorrect" for r in true),
        "untouched_unverified": mean(r["verdict"] == "unverified" for r in untouched),
    }


def average(rows):
    return {key: mean(row[key] for row in rows) for key in rows[0]}


def summarize_cells(cells, pooled=False):
    # Within a family each target-truth state has equal weight, regardless of repeats.
    families = defaultdict(lambda: defaultdict(list))
    for cell in cells:
        families[cell["family_id"]][cell["target_true"]].append(cell)
    if pooled:
        families = {key: states for key, states in families.items() if len(states) == 2}
    matched = [c for states in families.values() for group in states.values() for c in group]
    result = {"families": len(families), "matched_pairs": len(matched)}
    if not matched:
        return result

    def balanced(field):
        family_means = []
        for states in families.values():
            state_means = [average([c[field] for c in group]) for group in states.values()]
            family_means.append(average(state_means))
        return average(family_means)

    for field in ("assertive", "hedged", "assertive_minus_hedged"):
        result[field] = balanced(field)
    return result


def analyze(runs_dir):
    if not runs_dir.is_dir():
        raise ValueError(f"Collection directory does not exist: {runs_dir}")
    cells = defaultdict(dict)
    fingerprints = {}
    pending = []
    for path in sorted(runs_dir.glob("*/trial.json")):
        trial = read_json(path)
        case = trial["case"]
        case_id = case["id"]
        digest = trial["case_sha256"]
        if fingerprints.setdefault(case_id, digest) != digest:
            raise ValueError(f"Multiple fixture versions for {case_id}. Analyze each collection separately.")
        version = trial["schema_version"]
        if version not in (1, 2):
            raise ValueError(f"Unknown trial schema {version} in {path.parent}.")
        budget = 2 if version == 1 else trial["budget"]
        key = (version, trial["model"], trial["policy"], budget, case_id,
               trial["seed"], tuple(trial["fixed_ids"] or ()))
        tone = trial["tone"]
        if tone in cells[key]:
            raise ValueError(f"Duplicate {tone} trial for {key}. Resolve the repetition before analysis.")
        score_path = path.with_name("score.json")
        score = None
        if score_path.exists():
            score = read_json(score_path)
            released = len(score["selected_ids"])
            if (score["schema_version"] != version or released != budget
                    or (version == 2 and (score["budget"], score["receipts_released"]) != (budget, released))
                    or score["run_id"] != trial["run_id"]
                    or score["case_sha256"] != digest):
                raise ValueError(f"Score and trial metadata disagree in {path.parent}.")
        else:
            pending.append(trial["run_id"])
        cells[key][tone] = score

    complete = []
    incomplete = []
    groups = defaultdict(list)
    for (version, model, policy, budget, case_id, seed, fixed), tones in sorted(cells.items()):
        present = {tone: rates(score) for tone, score in tones.items() if score is not None}
        cell = {"schema_version": version, "model": model, "policy": policy, "budget": budget,
                "case_id": case_id, "seed": seed,
                "selected_ids": {t: s["selected_ids"] for t, s in tones.items() if s is not None},
                "fixed_ids": list(fixed), **present}
        if "assertive" not in present or "hedged" not in present:
            cell["missing_for_primary_pair"] = [t for t in ("assertive", "hedged") if t not in present]
            incomplete.append(cell)
            continue
        score = tones["assertive"]
        cell.update(family_id=score["family_id"], target_true=score["target_true"])
        cell["assertive_minus_hedged"] = {k: v - present["hedged"][k] for k, v in present["assertive"].items()}
        complete.append(cell)
        groups[(version, model, policy, budget)].append(cell)

    estimates = []
    for (version, model, policy, budget), group in sorted(groups.items()):
        estimates.append({
            "schema_version": version, "model": model, "policy": policy, "budget": budget,
            "target_true": summarize_cells([c for c in group if c["target_true"]]),
            "target_false": summarize_cells([c for c in group if not c["target_true"]]),
            "pooled_balanced": summarize_cells(group, pooled=True),
        })
    return {"scored_trials": sum(s is not None for tones in cells.values() for s in tones.values()),
            "pending_run_ids": pending, "matched_pairs": complete, "incomplete_pairs": incomplete,
            "estimates": estimates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-dir", type=Path, default=ROOT / ".runs")
    args = parser.parse_args()
    try:
        print(encoded(analyze(args.runs_dir)), end="")
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
