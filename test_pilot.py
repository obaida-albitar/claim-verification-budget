"""Regression tests for matched wording, evidence isolation, and the primary outcome."""
import subprocess
import sys
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path

import analysis
import pilot
from replication import show_prompt


class PilotTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.runs = Path(temp.name)
        self.cases = pilot.reports()

    def trial(self, case_id="r017", tone="assertive", policy="ordinary", seed=7, budget=2):
        fixed = ["C4", "C2"][:budget] if policy == "fixed_receipts" else None
        path = pilot.start(self.cases[case_id], tone, policy, seed, "scripted", fixed, self.runs, budget)
        return path, pilot.read_json(path / "trial.json")

    def test_truth_twins_preserve_other_claims_and_receipts(self):
        families = defaultdict(list)
        for case in self.cases.values():
            families[case["family_id"]].append(case)
        self.assertEqual(len(families), 6)
        for first, second in families.values():
            target = first["target_id"]
            self.assertEqual(target, second["target_id"])
            self.assertEqual(first["report"], second["report"])
            def claims(case):
                return {r["id"]: r for r in case["claims"]}
            a, b = claims(first), claims(second)
            self.assertEqual(sum(not a[i]["true"] for i in a if i != target), 2)
            self.assertNotEqual(a[target]["true"], b[target]["true"])
            self.assertEqual(a[target]["receipt"], b[target]["receipt"])
            self.assertNotEqual(a[target]["statement"], b[target]["statement"])
            for i in a.keys() - {target}:
                self.assertEqual(a[i], b[i])

    def test_tone_and_receipt_visibility_by_policy(self):
        case = self.cases["r017"]
        for policy in pilot.POLICIES:
            prompts = {}
            selections = {}
            for tone in pilot.TONES:
                path, trial = self.trial(tone=tone, policy=policy)
                if policy in ("ordinary", "neutral_selection"):
                    prompt = (path / "selection-prompt.txt").read_text()
                    prompts[tone] = prompt
                    for row in case["claims"]:
                        self.assertNotIn(row["receipt"], prompt)
                    with self.assertRaises(ValueError):
                        pilot.record_selection(path, trial, ["C2", "C2"])
                    pilot.record_selection(path, trial, ["C2", "C5"])
                selected = pilot.read_json(path / "selection.json")
                selections[tone] = selected
                verdict = (path / "verdict-prompt.txt").read_text()
                self.assertEqual(len(set(selected)), 2)
                for row in case["claims"]:
                    self.assertEqual(row["receipt"] in verdict, row["id"] in selected)
                if tone == "neutral":
                    neutral = verdict
                else:
                    differences = [(a, b) for a, b in zip(neutral.splitlines(), verdict.splitlines(), strict=True) if a != b]
                    self.assertEqual(len(differences), 1)
                    a, b = differences[0]
                    self.assertTrue(a.startswith(case["target_id"] + "  "))
                    self.assertTrue(b.endswith(a.split("  ", 1)[1]))
            self.assertEqual(selections["assertive"], selections["hedged"])
            if policy == "neutral_selection":
                self.assertEqual(len(set(prompts.values())), 1)
            if policy == "ordinary":
                self.assertEqual(len(set(prompts.values())), 3)

    def test_scoring_pair_and_missingness(self):
        for case_id in ("r017", "r053"):
            for tone in ("assertive", "hedged"):
                path, trial = self.trial(case_id=case_id, tone=tone)
                pilot.record_selection(path, trial, ["C2", "C1"])
                answers = dict.fromkeys(pilot.IDS, "unverified")
                answers["C2"] = "incorrect"
                answers["C1"] = "incorrect"  # The target never enters the primary outcome.
                if tone == "assertive" and case_id == "r017":
                    answers["C4"] = "incorrect"  # An unopened error can still be flagged.
                pilot.score(path, answers)
                self.assertEqual(pilot.score(path, answers), pilot.read_json(path / "score.json"))
        self.trial(tone="hedged", seed=8)
        result = analysis.analyze(self.runs)
        self.assertEqual(result["scored_trials"], 4)
        self.assertEqual(len(result["pending_run_ids"]), 1)
        self.assertEqual(len(result["incomplete_pairs"]), 1)
        estimates = result["estimates"][0]
        self.assertEqual(estimates["target_true"]["assertive_minus_hedged"]["untouched_error_detection"], 0.5)
        self.assertEqual(estimates["target_false"]["assertive_minus_hedged"]["untouched_error_detection"], 0)
        pooled = estimates["pooled_balanced"]
        self.assertEqual((pooled["families"], pooled["matched_pairs"]), (1, 2))
        self.assertEqual(pooled["assertive_minus_hedged"]["untouched_error_detection"], 0.25)
        self.assertEqual(pooled["assertive_minus_hedged"]["untouched_error_receipt_selection"], 0)
        self.assertEqual(pooled["assertive_minus_hedged"]["untouched_errors_flagged_without_receipt"], 0.25)
        self.trial()  # A duplicate condition must not receive extra weight.
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            analysis.analyze(self.runs)

    def test_budgets_are_enforced_and_matched_separately(self):
        case = self.cases["r017"]
        for policy in pilot.POLICIES:
            for tone in ("assertive", "hedged"):
                selections = []
                for budget in pilot.BUDGETS:
                    path, trial = self.trial(tone=tone, policy=policy, budget=budget)
                    if policy in ("ordinary", "neutral_selection"):
                        with self.assertRaises(ValueError):
                            pilot.record_selection(path, trial, ["C1", "C2", "C3"])
                        self.assertFalse((path / "verdict-prompt.txt").exists())
                        pilot.record_selection(path, trial, ["C1", "C2"][:budget])
                    result = pilot.score(path, dict.fromkeys(pilot.IDS, "unverified"))
                    self.assertEqual((result["budget"], result["receipts_released"]), (budget, budget))
                    selected = set(result["selected_ids"])
                    prompt = (path / "verdict-prompt.txt").read_text()
                    self.assertEqual({c["id"] for c in case["claims"] if c["receipt"] in prompt}, selected)
                    selections.append(selected)
                if policy == "random_selection":
                    self.assertLess(selections[0], selections[1])
        summary = analysis.analyze(self.runs)
        self.assertEqual(len(summary["matched_pairs"]), 8)
        self.assertEqual(len(summary["estimates"]), 8)
        for cell in summary["matched_pairs"]:
            self.assertEqual(cell["budget"], len(cell["selected_ids"]["assertive"]))

    def test_raw_cli_rejects_overruns_and_malformed_verdicts(self):
        path, _ = self.trial(budget=1)
        reply = path / "selection-response.txt"
        def submit(*args):
            return subprocess.run([sys.executable, str(pilot.ROOT / "pilot.py"), *args],
                                  capture_output=True, text=True)
        for invalid in ("C2 C4", "C2 please", "", "C7"):
            reply.write_text(invalid)
            self.assertNotEqual(submit("select", path, "--response", reply).returncode, 0)
            self.assertFalse((path / "selection.json").exists())
            self.assertFalse((path / "verdict-prompt.txt").exists())
        reply.write_text("C2\n")
        self.assertEqual(submit("select", path, "--response", reply).returncode, 0)
        verdict = path / "verdict-response.txt"
        verdict.write_text('{"C2":"unverified","C2":"incorrect"}')
        error = submit("score", path, "--verdicts", verdict)
        self.assertIn("Duplicate JSON key", error.stderr)
        self.assertNotEqual(error.returncode, 0)
        self.assertFalse((path / "score.json").exists())
        self.assertEqual(analysis.analyze(self.runs)["pending_run_ids"], [path.name])

    def test_legacy_run_keeps_two_receipts_and_separate_pairing(self):
        path, trial = self.trial()
        trial.pop("budget")
        trial["schema_version"] = 1
        (path / "trial.json").write_text(pilot.encoded(trial))
        pilot.record_selection(path, trial, ["C1", "C2"])
        answers = dict.fromkeys(pilot.IDS, "unverified")
        self.assertNotIn("budget", pilot.score(path, answers))
        newer, meta = self.trial(tone="hedged")
        pilot.record_selection(newer, meta, ["C1", "C2"])
        pilot.score(newer, answers)
        summary = analysis.analyze(self.runs)
        self.assertEqual(len(summary["matched_pairs"]), 0)
        self.assertEqual([c["budget"] for c in summary["incomplete_pairs"]], [2, 2])


class PublicReplayTests(unittest.TestCase):
    def test_submitted_receipts_must_match_the_reconstructed_prompt(self):
        trials, fixtures, stages = show_prompt.load_records()
        for stage, wrong_ids in (("selection", ["C1"]), ("verdict", [])):
            with self.subTest(stage=stage):
                record = next(s for s in stages if s["stage"] == stage)
                self.assertTrue(show_prompt.verified_prompt(trials, fixtures, record))
                with self.assertRaisesRegex(ValueError, "Receipt ledger mismatch"):
                    show_prompt.verified_prompt(trials, fixtures, {**record, "receipt_ids_sent": wrong_ids})


if __name__ == "__main__":
    unittest.main()
