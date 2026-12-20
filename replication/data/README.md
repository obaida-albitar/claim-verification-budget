# Held-out records

The public trial ID is the original 1-based manifest row. Join `trials.jsonl` to `stages.jsonl` by `row` and to `fixtures.json` by `family_id`. Each JSON Lines file has one object per line. All text is UTF-8.

| File | Contents |
|---|---|
| [fixtures.json](fixtures.json) | The 30 family introductions, five unchanged statements per family, true and false versions of each target statement, both confidence prefixes, display order, and design factors. The receipt dictionary contains the 83 distinct family receipts actually sent across the study. A specific verdict received only the IDs in its stage record. |
| [trials.jsonl](trials.jsonl) | All 288 assignments in frozen order. Each records the family, target ID and truth stratum, policy, budget, wording, disposition, validated selection in canonical ID order, IDs sent in prompt order, normalized claim verdicts, and integer score components. The diagnostic policies used two receipts. |
| [stages.jsonl](stages.jsonl) | All 543 submitted stages in order, including the failed selection. Each records its frozen prompt SHA-256, runtime-reported model and reasoning effort, receipt IDs sent, disposition, reported token totals for that fresh thread, and elapsed seconds. A selection received an empty list of receipts. |
| [study.json](study.json) | Freeze and private-manifest digests, design revision, assignment and bootstrap seeds, allowances, common effective reviewer settings and preflight checks, isolation probe, and three operating intervals. Unreported settings and unmeasured hands-on time are JSON `null`. Seed 7 controls study assignments. The provider generation seed was undisclosed. |

## Scores and missing values

All `score` fields count **untouched** claims in one scored trial. Each report has exactly two false and three true untouched claims.

| Field | Count |
|---|---|
| `detected` | False untouched claims labeled `incorrect`. Divide by two for the trial detection rate. |
| `error_receipts_opened` | False untouched claims with a receipt in the verdict input. |
| `opened_errors_flagged`, `opened_errors_missed` | Opened false untouched claims labeled `incorrect` or given either other verdict, respectively. Their sum equals `error_receipts_opened`. |
| `unopened_errors_flagged` | False untouched claims labeled `incorrect` while their receipts remained closed. Add to `opened_errors_flagged` to recover `detected`. |
| `false_accusations` | True untouched claims labeled `incorrect`. Divide by three for the trial false-accusation rate. |
| `abstentions` | Untouched claims labeled `unverified`. Divide by five for the trial abstention rate. |

Use the target ID to read its own verdict or determine whether its receipt was sent. For row 10, the provider reported a quota failure during selection. Its trial-level selection, evidence, verdicts and score are `null`. Its selection stage was submitted, consumed 4.573 seconds, and has two unknown token counts. When aggregating cost, report observed totals with this gap. When estimating detection, retain the planned assignment for missing-outcome bounds.

## Prompt and score provenance

The following commands run from the project root using only the Python standard library. The second prints the exact input, including its trailing newline. Substitute a manifest row and a stage that was submitted.

```sh
python3 replication/show_prompt.py --verify-all
python3 replication/show_prompt.py 1 verdict
```

On 6 December 2026 the private offline audit reconciled all 288 assignments, 543 submissions, 542 first final replies, and 287 scores to the frozen manifest. During export, all 543 reconstructed public inputs matched the archived text byte for byte and matched their prespecified hashes. The per-trial score counts were derived from the audited claim labels, selections and verdicts. All 2,009 count fields (seven per scored trial) agreed with the Phase 6 case-pair table. The research archive retains the full answer key and original reply and event files. The public records support reanalysis of archived scores and inspection of the evidence provided to the reviewer.
