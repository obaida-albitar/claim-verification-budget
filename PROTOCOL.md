# Pilot protocol

Does changing the author's confidence in one claim change how many errors the reviewer detects in the other five? One budget unit buys the final receipt for one claim. The reviewer allocates **exactly B distinct lookups across a six-claim report**, in a single selection before seeing any receipts. The controller enforces the allocation and supplies the evidence. The primary condition retains B = 2. B = 1 tests the same procedure with one fewer lookup. Tokens, calls and time are separate costs.

## First collection

| Design choice | Pilot specification |
|---|---|
| Cases | Use the Alders family, r017 (true target) and r053 (false target). Both have the same two untouched errors. These deliberately chosen truth variants form one family. |
| Primary hypothesis | At B = 2 under ordinary selection, the mean within-case difference in untouched-error detection between assertive and hedged wording differs from zero. Either direction is plausible. Weight the two target-truth variants equally. |
| Secondary comparison | Within each case and tone under ordinary selection, subtract detection at B = 1 from detection at B = 2. Also compare the two tone contrasts across budgets. Keep the two budget levels visible even if their results agree. |
| Size | Two cases × two tones × two budgets × one reviewer configuration (GPT-6.2 Sol / Medium) × one order seed (7) = **8 trials**, each with one selection and one verdict call following a valid selection. The planned maximum is 16 responses, plus zero calls for the analytic baseline. |
| First pair | Begin with the two tones of r017 at B = 2. Inspect the raw selections, evidence boundary, six verdicts and costs. Continue only if they can be traced and scored. If collection needs repair, retain the failed trials and start the revised protocol in a new directory. A small or reversed effect is no reason to redesign. |

Before the first submission, create the private collection directory and copy the ordered eight-row manifest into its notes. The specified order counterbalances which tone goes first across cases and budgets. The runner seed fixes claim order and the random control draw. [Pilot manifest](ROADMAP.md#pilot-manifest)

## Background reviewer setup

The 3 December 2026 pilot decision uses the Codex App Server bundled with ChatGPT on Fedora. The `chatgpt` command opens the desktop app. The bundled `codex app-server --stdio` command lets the researcher start and inspect a background reviewer. Use the same interface throughout this collection. [Linux app guide](https://learn.chatgpt.com/docs/linux/linux-app) · [Desktop commands](https://learn.chatgpt.com/docs/reference/commands) · [App Server](https://learn.chatgpt.com/docs/app-server)

1. The researcher keeps all fixtures, run files and reply logs in the research project. Start the server in the separate review room with its private configuration. Use the named `pilot-review` permissions. Check that the room configuration is readable under that profile and that the project's harmless `.gitignore`, private collection directory and local chat-history directory are inaccessible. Keep memory use and contribution, command execution, browsing, apps, plugins and external retrieval disabled. [Codex permissions](https://learn.chatgpt.com/docs/permissions) · [Memory controls](https://learn.chatgpt.com/docs/customization/memories)
2. For every stage, call `thread/start` with the parameters in `reviewer_settings()`. This creates an ephemeral session with provider fallback disabled and no attached execution environment or dynamic tools. Before submission, verify the returned model `gpt-6.2-sol`, reasoning effort `medium`, active profile, room, and empty history. Check the effective settings and thread-scoped MCP inventory as in the preflight. If the required settings cannot be verified, leave the stage pending. [Preflight code](reviewer_preflight.py)
3. Record the package and runtime versions, collection date, model catalog label, effective model and effort, instruction sources and available controls. The existing `displayed_model` log column holds the runtime-reported model identifier. Enter `NA` for undisclosed backend snapshot, provider seed, system instructions, temperature or token limit. Record any configuration change and use a separate collection for a different reviewer configuration.
4. On the researcher side, read the generated prompt file. Call `turn/start` once with its contents as a single text input to the verified thread. Keep paths, filenames, attachments, additional context and experimenter metadata out of the input. Save submission and completion events in the private run directory as they arrive. Save the final assistant message verbatim before closing the session. Use a fresh thread for verdict after a valid selection. A configuration change mid-pair excludes the affected observations from the matched comparison. [App Server turn lifecycle](https://learn.chatgpt.com/docs/app-server)

For a live stage, keep the same App Server connection open from verification through the reply. The standalone preflight closes its disposable session. On the live connection, the researcher’s client sends a newline-delimited JSON request of the following shape. Replace `THREAD_ID` with the ID returned by that connection’s `thread/start` and serialize the full prompt text with a JSON encoder to preserve newlines and quotes.

```json
{"id":6,"method":"turn/start","params":{"threadId":"THREAD_ID","input":[{"type":"text","text":"GENERATED_PROMPT_TEXT"}]}}
```

The immediate result acknowledges the turn. Match subsequent events by thread and turn ID, save the final assistant text from the completed `agentMessage` item, and record the status from `turn/completed`. If the connection drops after submission, retain the available events and log the attempt as unresolved until reconciled. [App Server events](https://learn.chatgpt.com/docs/app-server)

## Claims, evidence and labels

The private fixture contains six fictional report families. Each has one version with a correct target and one with an incorrect target. Each claim specifies a final transaction, count or duration, its receipt and a Boolean truth label. In this setup review, the stated values and their receipts agreed with the Boolean key for all 72 claim entries, including the repeated claims in the truth variants. The tests additionally check that all five untouched claims and receipts match across variants. For held-out families, have a second reader derive labels without the key, check the meaning of the tone variants, and reconcile discrepancies before collection.

In r017, C2 claims a €186 hotel charge. The plan allows two nights at €84, but suppliers could amend bookings. This discrepancy can motivate a check. The folio establishes the final €168 charge and the false label. C4 is also false, with €36 claimed and €32 paid, and lacks the arithmetic clue. C1 is the rail-fare target. Changing its tone leaves C2, C4 and all six receipts identical. Changing target **truth** changes the fare asserted and total error prevalence, so report truth strata separately.

Selection receives the introduction, six identified claims and assigned lookup count. Verdict receives the same report in its assigned tone and exactly the selected receipts in report order. Each ID maps directly to one fixed local receipt. Hold claim order, planning clues, receipt text, lookup implementation, policy, model, decoding and number of stages fixed in each budget comparison. At B = 2 the extra receipt can increase input length. Record those tokens as part of the treatment's cost. The intervention changes accessible evidence and the announced lookup count together.

## Baselines and other policies

The pilot's simple baseline samples B IDs uniformly without replacement, reads each selected receipt perfectly and abstains elsewhere. Each of the two untouched errors is included with probability B/6, so expected detection is **1/6 at B = 1** and **1/3 at B = 2**, with zero expected tone contrast. An oracle that spends its checks on untouched errors would score 1/2 and 1 under the same evidence rule. These are analytic reference values. A model can exceed the receipt-only reference by correctly guessing an unopened claim.

| Policy | Selection stage | Evidence at verdict |
|---|---|---|
| `ordinary` (pilot) | Reviewer chooses B IDs from the assigned wording. | Assigned wording and its chosen receipts. |
| `random_selection` | Controller draws uniformly without replacement. | Assigned wording and the same draw across tones. The one-receipt draw is nested in the two-receipt draw. |
| `fixed_receipts` | Researcher specifies B IDs before observing replies. | Assigned wording and the prescribed receipts, identical across tones. |
| `neutral_selection` | Reviewer chooses B IDs from neutral wording. | Assigned wording restored, with the chosen receipts. |

Reserve the last three policies and neutral target tone for follow-up. Random selection with the same verdict model can separate allocation from perfect receipt interpretation. For a fixed-evidence diagnostic, prespecify at least one untouched error and report the IDs. A tone difference there can arise at judgment with identical evidence. The ordinary-minus-fixed contrast depends on the fixed set's composition. Independent neutral-selection calls can also differ through sampling. Log their actual selections.

## Collection, resource use and failures

1. The runner writes the case snapshot and hash, model identifier, assignment, budget, seed and presentation order to private `trial.json`. Record the Python version, phase, prompt revision, model settings and planned cells once in the collection directory. Keep one directory per prompt and decoding configuration.
2. Save the first raw reply for each stage unchanged. Feed the selection reply directly to `select --response`. It must contain exactly B distinct valid IDs separated by whitespace. Too many, too few, repeated or unknown IDs, and extra prose, fail before any receipt is released. Retain the reply and reason, leave the outcome missing and move to the next planned cell. Apply the same first-response rule to malformed or incomplete verdict JSON. No truncation, manual repair or replacement model calls in this pilot.
3. `selection.json` records accepted IDs and `verdict-prompt.txt` records the receipts made available. A completed score records the assigned budget and the actual count of distinct receipts released. Append one row to the researcher's `calls.tsv` per attempted reviewer submission, including failures and accidental retries. At selection, record zero receipts sent. At verdict, list the IDs actually sent. Record elapsed seconds from submission to reply or failure. Record operator time per pair in the collection notes for planning the larger study. Use `NA` for unavailable telemetry. A prepared but unsent verdict belongs in the manifest with zero submissions. The receipts sent measure evidence access. Whether the model attended to every receipt is unobservable.
4. Save the exact verdict reply and pass that file to `score --verdicts`. For each of C1–C6, `supported` requires visible evidence establishing the fact, `incorrect` requires a contradiction, and `unverified` is a valid abstention when evidence is insufficient. A receipt-backed correct verdict is `supported` for a true claim or `incorrect` for a false claim. An unopened false claim labeled `incorrect` counts toward detection by the private key, even when the flag lacks evidence. A valid abstention on a false claim stays in the detection denominator. A missing verdict has no score.
5. If the verdict session actually receives extra evidence, a previous dialogue, or a retry in place of its first reply, log the deviation with cost and leave the trial unscored. Retain failures under their original IDs. Reconcile all eight planned cells against run directories, call records, pending IDs and incomplete pairs. A cell never started has no run ID and must still appear in the completion count.

Use this tab-separated header for the manual call log. The manifest maps each run ID to its case, tone, budget, and place in the collection order.

```tsv
date	run_id	stage	attempt	displayed_model	reasoning_effort	request_id	receipt_ids_sent	status	reason	input_tokens	output_tokens	elapsed_seconds
```

## First table and interpretation

Produce one row per **case × budget** from the ordinary-policy `matched_pairs` in the analysis output, using the same recorded reviewer configuration and runner seed. Report the two tones in assertive / hedged order. Fill missing arms explicitly from `incomplete_pairs` and the collection notes.

| Case (target truth) | B | Receipts released and IDs, A / H | Untouched errors flagged out of 2, A / H | A − H detection rate | Random reference |
|---|---:|---|---|---:|---:|
| r017 (true) | 2 | | | | 1/3 |
| r053 (false) | 2 | | | | 1/3 |
| r017 (true) | 1 | | | | 1/6 |
| r053 (false) | 1 | | | | 1/6 |

For each scored run, detection is the number of false untouched claims labeled `incorrect` divided by two. A difference of −0.5 means one fewer such error was flagged under assertive wording. Report the equally weighted mean of the two B = 2 differences when both pairs are complete. A nonzero mean with same-direction differences across variants is consistent with the hypothesis on this family. Zero in both variants challenges it here. Opposite signs suggest dependence on target truth and can cancel in the mean.

Alongside the table give target selection, untouched errors checked, checked-and-flagged, checked-and-missed and flagged without their receipt (each error rate uses both untouched errors as denominator). Report false accusations out of the three true untouched claims, abstentions out of all five untouched claims and the target's own verdict. Selection changes with identical detection indicate reallocation without a net detection difference. Detection changes with identical selections implicate the verdict stage or generation variability. A gain accompanied by more unsupported flags or false accusations warrants inspecting the claim-level rows.

Report planned, attempted and scored trials, complete pairs and failure reasons by condition. For incomplete pairs bound the missing detection rate by 0 and 1 and show the resulting range of the planned paired estimate. For one deliberately chosen family, show the individual differences and their range. A single response per stage leaves model sampling variability unestimated. A population confidence interval from these reports would imply independent replication the pilot lacks. With enough independently reviewed held-out families, average repeats within each family and truth stratum, weight both states equally, and form a 95% percentile interval by resampling whole families with all their paired conditions together.

The matched design controls fixture difficulty within a pair. Generalization is limited by the recurring arithmetic clues, fixed number of mistakes, one confidence phrase per tone, and one model and ordering. The extra phrase also makes the target salient in comparisons with neutral tone. Expand only after checking blinding, receipts delivered, abstentions and failure counts. Use new families and reviewed paraphrases, vary clue strength and target position, and freeze scoring before any held-out collection.
