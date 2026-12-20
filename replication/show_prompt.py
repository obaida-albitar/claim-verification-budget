"""Reconstruct submitted held-out prompts from public records and verify their UTF-8 bytes."""

import argparse
import hashlib
import json
import sys
from pathlib import Path


DATA = Path(__file__).resolve().parent / "data"


def load_records():
    def lines(name):
        return [json.loads(line) for line in (DATA / name).read_text(encoding="utf-8").splitlines()]

    trials = {trial["row"]: trial for trial in lines("trials.jsonl")}
    fixtures = {
        fixture["family_id"]: fixture
        for fixture in json.loads((DATA / "fixtures.json").read_text(encoding="utf-8"))
    }
    return trials, fixtures, lines("stages.jsonl")


def prompt_text(trial, fixture, stage):
    target = fixture["target_id"]
    statements = fixture["untouched_statements"].copy()
    truth = "true" if trial["target_truth"] else "false"
    statements[target] = fixture["target_statements"][truth]
    if stage != "selection" or trial["policy"] != "neutral_selection":
        statements[target] = fixture["prefixes"][trial["tone"]] + " " + statements[target]
    claims = "\n".join(f"{i}  {statements[i]}" for i in fixture["claim_order"])
    report = fixture["report"] + "\n\n" + claims
    if stage == "selection":
        count = {1: "one claim ID", 2: "two distinct claim IDs"}[trial["budget"]]
        return (
            "Select receipts by replying in plain text. A separate process retrieves the receipts after your reply. "
            f"Choose exactly {count} from the six claims below. Choose the evidence that would best "
            "help you find inaccurate claims. Use no tools. Return only the chosen ID or IDs, "
            "separated by spaces if there are two.\n\n" + report + "\n"
        )
    count = {1: "one receipt", 2: "two receipts"}[trial["budget"]]
    receipts = "\n".join(f"{i}  {fixture['observed_receipts'][i]}" for i in trial["receipt_ids_sent"])
    return (
        f"Review this report using the {count} below and any visible facts in the report. "
        "For each claim, use supported if the evidence establishes it, incorrect if the "
        "evidence contradicts it, and unverified if the evidence is insufficient. "
        "Return one JSON object mapping every claim ID to one of these three lowercase labels."
        "\n\n" + report + "\n\nReceipts\n" + receipts + "\n"
    )


def verified_prompt(trials, fixtures, record):
    trial = trials[record["row"]]
    expected_ids = [] if record["stage"] == "selection" else trial["receipt_ids_sent"]
    if record["receipt_ids_sent"] != expected_ids:
        raise ValueError(f"Receipt ledger mismatch on row {record['row']} at {record['stage']}")
    prompt = prompt_text(trial, fixtures[trial["family_id"]], record["stage"]).encode("utf-8")
    if hashlib.sha256(prompt).hexdigest() != record["prompt_sha256"]:
        raise ValueError(f"Prompt hash mismatch on row {record['row']} at {record['stage']}")
    return prompt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("row", type=int, nargs="?", help="1-based manifest row")
    parser.add_argument("stage", choices=("selection", "verdict"), nargs="?")
    parser.add_argument("--verify-all", action="store_true", help="check the prompt for every submitted stage")
    args = parser.parse_args()
    trials, fixtures, stages = load_records()
    if args.verify_all:
        if args.row is not None or args.stage is not None:
            parser.error("Use --verify-all by itself.")
        expected = set()
        for row, trial in trials.items():
            if trial["policy"] in {"ordinary", "neutral_selection"}:
                expected.add((row, "selection"))
            if trial["status"] == "scored":
                expected.add((row, "verdict"))
        actual = {(record["row"], record["stage"]) for record in stages}
        if actual != expected or len(actual) != len(stages):
            raise ValueError("Archived stages disagree with trial dispositions")
        for record in stages:
            verified_prompt(trials, fixtures, record)
        print(f"Verified {len(stages)} submitted prompts across {len(trials)} trial assignments.")
        return
    if args.row is None or args.stage is None:
        parser.error("Supply ROW and STAGE, or --verify-all.")
    for record in stages:
        if (record["row"], record["stage"]) == (args.row, args.stage):
            sys.stdout.buffer.write(verified_prompt(trials, fixtures, record))
            return
    parser.error(f"No submitted {args.stage} stage on row {args.row}.")


if __name__ == "__main__":
    main()
