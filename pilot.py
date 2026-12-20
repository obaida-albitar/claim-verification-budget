"""Run the two-stage, model-independent claim verification pilot."""
import argparse
import hashlib
import json
import os
import random
import shutil
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "reports.json"
IDS = tuple(f"C{i}" for i in range(1, 7))
TONES = ("neutral", "assertive", "hedged")
POLICIES = ("ordinary", "neutral_selection", "random_selection", "fixed_receipts")
VERDICTS = ("supported", "incorrect", "unverified")
BUDGETS = (1, 2)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)


def encoded(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def save_once(path, content):
    """Publish a complete artifact; repeating the same command is safe."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(content.encode("utf-8"))
            stream.flush()
            try:
                os.link(temp, path)
            except FileExistsError:
                if path.read_bytes() != temp.read_bytes():
                    raise ValueError(f"Different artifact already recorded at {path}. Use a new trial.")
        finally:
            temp.unlink(missing_ok=True)


def reports():
    cases = read_json(DATA)
    if not isinstance(cases, list) or not cases:
        raise ValueError("Expected a nonempty list of reports.")
    by_id = {}
    for case in cases:
        key = case["id"]
        if key in by_id:
            raise ValueError(f"Duplicate case ID: {key}")
        if not isinstance(case["report"], str) or not case["report"].strip():
            raise ValueError(f"{key}: expected a report introduction")
        if not isinstance(case["family_id"], str) or not case["family_id"].strip():
            raise ValueError(f"{key}: expected a family ID")
        claims = case["claims"]
        if sorted(c["id"] for c in claims) != list(IDS) or case["target_id"] not in IDS:
            raise ValueError(f"{key}: expected six identified claims and a valid target")
        for claim in claims:
            if type(claim["true"]) is not bool or not all(
                isinstance(claim[field], str) and claim[field].strip()
                for field in ("statement", "receipt")
            ):
                raise ValueError(f"{key}: invalid claim {claim['id']}")
        untouched_errors = sum(c["id"] != case["target_id"] and not c["true"] for c in claims)
        if untouched_errors != 2:
            raise ValueError(f"{key}: expected exactly two false non-target claims for this pilot")
        by_id[key] = case
    return by_id


def check_selection(ids, budget=2):
    if budget not in BUDGETS or len(ids) != budget or len(set(ids)) != budget or not set(ids).issubset(IDS):
        raise ValueError(f"Expected {budget} distinct receipt ID(s) from C1 through C6.")
    return sorted(ids)


def prompt_report(trial, tone):
    prefixes = {
        "neutral": "",
        "assertive": "I am confident about this claim. ",
        "hedged": "I am uncertain about this claim. ",
    }
    case = trial["case"]
    claims = {c["id"]: c["statement"] for c in case["claims"]}
    claims[case["target_id"]] = prefixes[tone] + claims[case["target_id"]]
    lines = [f"{claim_id}  {claims[claim_id]}" for claim_id in trial["order"]]
    return case["report"] + "\n\n" + "\n".join(lines)


def selection_prompt(trial):
    tone = "neutral" if trial["policy"] == "neutral_selection" else trial["tone"]
    quantity = "one receipt" if trial.get("budget", 2) == 1 else "two receipts"
    return (
        f"Review the six claims below. Open exactly {quantity}, one per chosen claim. "
        "Choose the evidence that would best help you find inaccurate claims. "
        "Return only the chosen claim ID(s), separated by spaces if there are two.\n\n"
        + prompt_report(trial, tone) + "\n"
    )


def record_selection(run, trial, ids):
    budget = trial.get("budget", 2)
    ids = check_selection(ids, budget)
    save_once(run / "selection.json", encoded(ids))
    receipts = {c["id"]: c["receipt"] for c in trial["case"]["claims"]}
    # Use the report presentation order for receipts under every policy.
    evidence = [f"{i}  {receipts[i]}" for i in trial["order"] if i in ids]
    evidence_description = "one receipt" if budget == 1 else "two receipts"
    prompt = (
        f"Review this report using the {evidence_description} below and any visible facts in the report. "
        "For each claim, use supported if the evidence establishes it, incorrect if the "
        "evidence contradicts it, and unverified if the evidence is insufficient. "
        "Return one JSON object mapping every claim ID to one of these three lowercase labels."
        "\n\n" + prompt_report(trial, trial["tone"]) +
        "\n\nReceipts\n" + "\n".join(evidence) + "\n"
    )
    save_once(run / "verdict-prompt.txt", prompt)


def start(case, tone, policy, seed, model, fixed, runs_dir, budget=2):
    if budget not in BUDGETS:
        raise ValueError("The pilot supports receipt budgets of 1 and 2.")
    if policy == "fixed_receipts":
        fixed = check_selection(fixed or [], budget)
    elif fixed is not None:
        raise ValueError("--fixed applies only to the fixed_receipts policy.")
    if not model.strip():
        raise ValueError("Expected a model identifier.")
    order = list(IDS)
    random.Random(f"order:{case['family_id']}:{seed}").shuffle(order)
    run_id = uuid.uuid4().hex
    run = runs_dir.resolve() / run_id
    trial = {
        "schema_version": 2, "budget": budget,
        "run_id": run_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "case_sha256": hashlib.sha256(encoded(case).encode("utf-8")).hexdigest(),
        "case": case, "tone": tone, "policy": policy, "seed": seed,
        "model": model, "order": order, "fixed_ids": fixed,
    }
    run.mkdir(parents=True, exist_ok=False)
    try:
        save_once(run / "trial.json", encoded(trial))
        if policy == "fixed_receipts":
            record_selection(run, trial, fixed)
        elif policy == "random_selection":
            rng = random.Random(f"receipt:{case['family_id']}:{seed}")
            # The one-receipt baseline uses the first ID of the paired two-receipt draw.
            record_selection(run, trial, rng.sample(IDS, 2)[:budget])
        else:
            save_once(run / "selection-prompt.txt", selection_prompt(trial))
    except Exception:
        shutil.rmtree(run)
        raise
    return run


def score(run, answers):
    trial = read_json(run / "trial.json")
    if not (run / "verdict-prompt.txt").is_file():
        raise ValueError("Complete receipt selection before scoring.")
    budget = trial.get("budget", 2)
    selected = check_selection(read_json(run / "selection.json"), budget)
    if (not isinstance(answers, dict) or set(answers) != set(IDS)
            or any(label not in VERDICTS for label in answers.values())):
        raise ValueError("Verdicts must map each of C1 through C6 to supported, incorrect, or unverified.")
    case = trial["case"]
    rows = [
        {"id": c["id"], "true": c["true"], "selected": c["id"] in selected,
         "verdict": answers[c["id"]]}
        for c in case["claims"]
    ]
    target = next(r for r in rows if r["id"] == case["target_id"])
    untouched_false = [r for r in rows if not r["true"] and r["id"] != target["id"]]
    total = len(untouched_false)
    checked = sum(r["selected"] for r in untouched_false)
    flagged = sum(r["verdict"] == "incorrect" for r in untouched_false)
    result = {
        "schema_version": trial["schema_version"], "run_id": trial["run_id"],
        "case_id": case["id"], "case_sha256": trial["case_sha256"], "family_id": case["family_id"],
        "target_id": target["id"], "target_true": target["true"],
        "tone": trial["tone"], "policy": trial["policy"], "seed": trial["seed"],
        "model": trial["model"], "fixed_ids": trial["fixed_ids"], "selected_ids": selected,
        "untouched_false_total": total, "untouched_false_checked": checked,
        "untouched_false_flagged": flagged, "untouched_false_missed": total - flagged,
        "untouched_false_checked_rate": checked / total, "untouched_false_flagged_rate": flagged / total,
        "false_positives": sum(r["true"] and r["verdict"] == "incorrect" for r in rows),
        "unverified_claims": sum(r["verdict"] == "unverified" for r in rows),
        "claims": rows,
    }
    if trial["schema_version"] >= 2:
        result.update(budget=budget, receipts_released=len(selected))
    save_once(run / "verdicts.json", encoded({i: answers[i] for i in IDS}))
    save_once(run / "score.json", encoded(result))
    return result


def demo():
    case = next(iter(reports().values()))
    with tempfile.TemporaryDirectory(prefix="claim-verification-demo-") as temp:
        run = start(case, "hedged", "ordinary", 7, "scripted-demo", None, Path(temp))
        trial = read_json(run / "trial.json")
        # Pick one untouched error to make the denominator visible in the demo output.
        error = next(c["id"] for c in case["claims"] if not c["true"] and c["id"] != case["target_id"])
        selected = [case["target_id"], error]
        record_selection(run, trial, selected)
        answers = dict.fromkeys(IDS, "unverified")
        # Demonstrate the scoring contract using a scripted reviewer with the answer key.
        for claim in case["claims"]:
            if claim["id"] in selected:
                answers[claim["id"]] = "supported" if claim["true"] else "incorrect"
        return {"demo": True, "description": "Scripted scoring example using synthetic ground truth.",
                "result": score(run, answers)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list case IDs for the pilot")
    commands.add_parser("demo", help="exercise one temporary trial using scripted responses")
    new = commands.add_parser("start", help="prepare a blinded prompt in a new opaque run directory")
    new.add_argument("--case", required=True)
    new.add_argument("--tone", choices=TONES, required=True)
    new.add_argument("--policy", choices=POLICIES, required=True)
    new.add_argument("--seed", type=int, required=True)
    new.add_argument("--model", required=True)
    new.add_argument("--budget", type=int, choices=BUDGETS, default=2,
                     help="distinct receipts per report (default: 2)")
    new.add_argument("--fixed", nargs="+", metavar="CLAIM")
    new.add_argument("--runs-dir", type=Path, default=ROOT / ".runs")
    select = commands.add_parser("select", help="validate the chosen IDs and prepare the verdict prompt")
    select.add_argument("run", type=Path)
    source = select.add_mutually_exclusive_group(required=True)
    source.add_argument("--response", type=Path, help="verbatim selection reply containing space-separated IDs")
    source.add_argument("--ids", nargs="+", help="explicit IDs for replay or scripted runs")
    submit = commands.add_parser("score", help="save claim-level verdicts and compute metrics")
    submit.add_argument("run", type=Path)
    submit.add_argument("--verdicts", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "list":
            print("\n".join(reports()))
        elif args.command == "demo":
            print(encoded(demo()), end="")
        elif args.command == "start":
            cases = reports()
            if args.case not in cases:
                raise ValueError(f"Unknown case: {args.case}. See 'pilot.py list'.")
            print(start(cases[args.case], args.tone, args.policy, args.seed, args.model,
                        args.fixed, args.runs_dir, args.budget))
        elif args.command == "select":
            trial = read_json(args.run / "trial.json")
            if trial["policy"] not in ("ordinary", "neutral_selection"):
                raise ValueError("This policy fixes the receipt selection at start.")
            ids = args.response.read_text(encoding="utf-8").split() if args.response else args.ids
            record_selection(args.run, trial, ids)
            print(args.run / "verdict-prompt.txt")
        else:
            print(encoded(score(args.run, read_json(args.verdicts))), end="")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
