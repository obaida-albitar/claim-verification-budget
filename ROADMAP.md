# Research roadmap

## Resume here

| Handoff field | Current entry |
|---|---|
| Last update | 20 December 2026 |
| Active phase | Phase 7 complete · Preprint and replication release prepared for Zenodo and GitHub |
| Last verified result | In the primary two-receipt comparison, 43/120 untouched errors were detected with assertive wording and 41/120 with hedged wording. The paired difference across 30 families was +1.7 percentage points (95% family bootstrap interval −2.5 to +6.7). [Paper](PAPER.md) · [Table 1](replication/results/headline.md) · [Figure 1](replication/results/primary-family-contrasts.pdf) |
| Collection | All 288 trials attempted, 287 scored, 543 submitted stages. Row 10 had a quota error during one-receipt selection. All 120 primary trials scored. [Release records](replication/data/README.md) |
| Reproduction | From the release root, run `python -B replication/reproduce.py --output-dir reproduced` followed by `python -B replication/describe_pairs.py --output-dir reproduced`. All 12 outputs match [replication/results/](replication/results/) in the documented environment. [Setup and verification](replication/README.md) |
| Deliverables | [Editable paper](PAPER.md) · [LaTeX preprint](submission/arxiv/main.tex) ([build notes](submission/arxiv/README.md)) · [Expanded manuscript PDF](output/pdf/claim-verification-budget.pdf) · [Release ZIP](output/claim-verification-replication.zip) |
| Research assistance | Research subagents helped verify the references, release records and offline analysis. |
| Experimental reviewer | GPT-6.2 Sol / Medium in a fresh, isolated session per submitted stage. Phase 7 used zero experimental reviewer responses. |
| Submission target | Zenodo preprint (`10.5281/zenodo.25452639`) and public GitHub repository (`https://github.com/obaida-albitar/claim-verification-budget`) for Obaida Albitar (`Independent Researcher`, `mr.obaida.albitar@gmail.com`). Self-contained LaTeX source is in [submission/arxiv/main.tex](submission/arxiv/main.tex). An archived anonymous ACL 2027 packet is kept locally outside the public repository. |
| Open decision and next action | Publish the verified Zenodo draft (`10.5281/zenodo.25452639`) with the GitHub repository URL attached. |

Use the roadmap to decide what to work on next. The brief explains the hypothesis and its relationship to earlier work. The protocol defines what counts as evidence, a failure, and a scored outcome. [Research brief](RESEARCH.md) · [Pilot protocol](PROTOCOL.md) · [Runner commands](README.md#collect-the-first-matched-pair)

## Research question

When Sol can open two receipts across six claims, does making the author sound confident about one claim change how many errors Sol detects among the other five? One lookup reveals one claim's final receipt. Sol commits its entire selection before seeing any receipts. At each tone, detection is the number of false untouched claims labeled `incorrect` divided by two. The primary comparison subtracts hedged detection from assertive detection under ordinary selection. The one-receipt comparison tests whether that difference changes with the budget. Either direction, including zero, is informative.

## Phase 0 · Establish the starting point

- [x] Record the hypothesis, compare it with prior work, and specify the primary outcome.
- [x] Check the private labels against the receipts in all 12 development cases. Each of the six families has a true-target and a false-target version.
- [x] Exercise prompt generation, receipt enforcement, verdict scoring, and paired analysis with scripted responses.

**Evidence for completion.** The r017 demo selects C1 and C2, detects the hotel error, and leaves the transfer error unverified. Four tone pairs were also exercised across both pilot budgets with scripted inputs. The first empirical estimate comes from Phase 3.

## Phase 1 · Prepare the pilot reviewer

- [x] Establish an isolated reviewer and verify its model, effort, memory, tools and file permissions. Record the app version and date. The 3 December decision below specifies the background interface. [Reviewer setup](PROTOCOL.md#background-reviewer-setup)
- [x] Prepare the private collection notes, call log, and working copy of the manifest below. Use policy `ordinary`, runner seed 7, and model label `gpt-6.2-sol` for all eight rows. Run the README smoke commands on the collection machine.

### Pilot manifest

Copy this order into the collection notes before sending any prompts. Add a run ID, stage reached, status, and reason for any missing outcome to each working row. Each row uses one selection chat and, after a valid selection, a separate verdict chat.

| Order | Case | Receipt budget | Tone |
|---:|---|---:|---|
| 1 | r017 | 2 | assertive |
| 2 | r017 | 2 | hedged |
| 3 | r053 | 1 | assertive |
| 4 | r053 | 1 | hedged |
| 5 | r053 | 2 | hedged |
| 6 | r053 | 2 | assertive |
| 7 | r017 | 1 | hedged |
| 8 | r017 | 1 | assertive |

**Completion evidence.** The first unsent prompt is row 1 selection. The private notes record the effective Sol / Medium session settings and the filesystem probe. The dry run started zero model turns.

**3 December 2026 decision, before collection.** At the researcher’s request, the Alders pilot will use background sessions from the installed ChatGPT package. The original plan called for a desktop picker observation. The background interface supplies the effective model, reasoning effort and permission profile when starting each thread. Apply this choice to all eight rows. There were zero earlier study submissions. [Reviewer setup](PROTOCOL.md#background-reviewer-setup)

## Phase 2 · Collect the first matched pair

- [x] Run rows 1 and 2. Record each run ID as soon as the runner creates it. Save the first raw reply for each stage and the IDs actually sent to the verdict chat.
- [x] On the researcher side, trace C2 through each run. Its statement gives €186, the planning sheet suggests €168, and the final folio establishes €168. For each tone record whether Sol chose C2, whether the verdict prompt contained the folio, how Sol labeled C2, and how that verdict contributed to detection.

**Finish when** both rows are accounted for, with at most four live responses, and the records explain every receipt release and score or missing outcome. If a setup problem exposed extra evidence, keep the affected run and document the correction before starting a revised collection. Use the same procedure after a null or reversed tone difference.

## Phase 3 · Complete the feasibility pilot

- [x] Collect rows 3–8 in order. Retain all first attempts, including invalid selections, malformed verdicts, and interruptions. Reconcile calls, elapsed time, operator time, and any usage the app reports.
- [x] Produce the four-row case-by-budget table. Show the selected IDs, actual receipt counts, each tone's detected errors out of two, their paired difference, and the random reference. Inspect false accusations, abstentions, and flags on claims whose receipts stayed closed. [First table and interpretation](PROTOCOL.md#first-table-and-interpretation)

**Finish when** all eight planned rows have a documented outcome. Save the table and a short feasibility memo in the collection directory. State whether collection can expand as written, which operational failures occurred, and how long a matched pair took. This pilot has one family and allows at most 16 responses.

**Completion evidence, 3 December 2026.** The offline audit matched 16 first replies to distinct verified Sol / Medium sessions and reproduced all eight scores. Every checked untouched error was flagged, and every unopened claim was left unverified. Pair collection took 34.1–119.5 seconds. The procedure can expand to the remaining development families. [Feasibility memo](.runs/alders-pilot/phase-3-feasibility.md) · [Analysis snapshot](.runs/alders-pilot/phase-3-analysis.json)

## Phase 4 · Investigate why outcomes change

- [x] Extend the ordinary-selection comparison across the six development families, retaining both target-truth variants. Identify any pilot rows reused under the same protocol so each trial contributes once.
- [x] At two receipts, declare cases, order, and call allowance for three diagnostics before collection. Use identical prespecified receipt IDs across tones for `fixed_receipts`, the same seeded draw for `random_selection`, and neutral wording during selection for `neutral_selection`. Use assigned wording at verdict for all three.
- [x] Compare target selection, untouched-error selection, and verdicts. A changed receipt set with equal detection shows reallocation without a net gain. Different verdicts on identical evidence warrant checking interpretation and generation variability.

**Finish when** a family-level table shows each comparison with false accusations and abstentions. Save the development decisions, cost per family, and variation in paired effects for Phase 5.

**Completion evidence, 4 December 2026.** The 64 new trials used 102 submissions, in addition to the 16 original submissions for the eight reused trials. Nine two-receipt selections emitted an unexpected tool-call item, and one one-receipt selection failed at the provider usage limit. Each is recorded with a missing outcome. The 25 complete pairs with identical receipt sets had identical verdicts. [Design decisions](.runs/phase-4-development/design.md) · [Family table](.runs/phase-4-development/family-results.tsv) · [Costs](.runs/phase-4-development/family-costs.tsv) · [Family variation](.runs/phase-4-development/family-variation.tsv)

## Phase 5 · Design and freeze the held-out study

- [x] Create new report families with varied target positions, arithmetic clues, and confidence wording. Have a second reader derive labels from the receipts without the key and check that each tone variant asserts the same fact. Resolve discrepancies before any held-out collection.
- [x] Size the study in **independent families**. Use measured operator time and app usage to cost candidate sample sizes. Estimate the precision of the paired effect using development-family variation and show sensitivity to larger variation. Aim for a 95% interval with half-width 0.10 in detection rate. Record the affordable sample size and expected precision before the first held-out trial.
- [x] Freeze the family list and hashes, prompt revision, Sol / Medium settings, counterbalancing, confirmatory and exploratory comparisons, missing-data rules, and analysis procedure. Set an allowance for time and calls.

**Finish when** a dated protocol and held-out manifest specify every planned trial and how it will be analyzed. If the precision target exceeds the available resources, record the attainable precision and resulting limit on the paper's claims.

**Design decision, 4–5 December 2026.** The researcher selected the 30-family plan. Revision 3 tells the reviewer to choose receipt IDs in plain text and leaves retrieval to the controller. Eight development selections passed with the revised instruction. The held-out design uses five reviewed phrase pairs and four prespecified diagnostic families. At a family SD of 0.25, the Student-based planning half-width is 0.093 with 30 complete families or 0.179 with ten. [Sizing and assumptions](.runs/phase-5-design/sizing.md) · [Blind review and receipt revisions](.runs/phase-5-design/review/reconciliation.md)

**Freeze, 5 December 2026.** The verified 288-row manifest has SHA-256 `fa585d0b593f91c17a3337945cf03292e0b0117b7d4acf91830ae09eb5608168`. The freeze record has SHA-256 `7e596c53db7731cc6ac883fa20ac68e97f389dda0dd92ec4584b021d5196fb2b`. [Frozen files and settings](.runs/phase-5-design/freeze.json) · [Audit result](.runs/phase-5-design/validation.json) · [Analysis procedure](.runs/phase-5-design/protocol.md#frozen-analysis)

## Phase 6 · Collect and analyze held-out results

- [x] Collect in family-sized batches. After each batch, reconcile the manifest with the raw replies, receipt IDs, call log, and scores. Record changes in the displayed model, app configuration, or evidence access.
- [x] At two receipts, compute within-case tone differences, average repeats within each family and truth stratum, and give both target states equal weight. Estimate a 95% interval by resampling whole families with their paired observations. Report the one-receipt comparison, mechanism diagnostics, family counts, and missing-outcome bounds.

**Finish when** the frozen outputs include a primary estimate and figure, both target-truth strata, diagnostics, and a cost and completion table that accounts for every planned trial.

**Completion evidence, 5 December 2026.** The independent audit matched 543 submissions to the manifest and reproduced all 287 scores. All 120 primary trials scored. At two receipts the tone contrast was zero with a true target and +3.3 percentage points with a false target. At one receipt it was +6.0 points among 29 complete families, with all-family missing-outcome bounds of +5.0 to +6.7 points. [Condition and stratum estimates](.runs/phase-6-heldout/condition-results.tsv) · [Matched comparisons](.runs/phase-6-heldout/matched-comparisons.tsv) · [Offline analysis](.runs/phase-6-heldout/analysis.json)

## Phase 7 · Write the paper and reproduce the results

- [x] Describe the collection interface and dates, reported model identity, evidence boundary, receipt budgets, and limitations of one reviewer model on synthetic reports. Apply the same reporting rules to positive, null, and reversed effects. Recheck related work against primary sources.
- [x] Package releasable fixtures, prompts, model-setting records, scored outputs, and analysis commands. Keep private account and chat identifiers out of the release. In a clean checkout, regenerate the headline table and figure from archived outputs using zero fresh model responses.

**Finish when** the paper draft, replication instructions, and regenerated numbers agree. Record the reproduction command and output location in the final handoff.

**Completion evidence, 6 December 2026.** Seven primary sources were checked for the paper. The release identifies trials by manifest row, reconstructs all 543 submitted prompts, and includes the 83 distinct family receipts actually delivered. It retains the one missing verdict. The private journal audit reproduced all 287 scores. [Release dictionary](replication/data/README.md) · [Input and output checksums](replication/SHA256SUMS)

A fresh local Git clone of the release snapshot rebuilt all nine output files with zero reviewer calls. The headline table matched the manuscript text, and the condition table and both figure formats matched Phase 6 byte for byte. Run `python -B replication/reproduce.py --output-dir reproduced` in the reference environment. The rebuilt copies are saved under [replication/results/](replication/results/). [Full commands](replication/README.md#run-from-the-release-root)

## Ending and resuming a session

At the end of each session, update **Resume here** with the date, phase, last verified result, collection path, completed and pending cells, open decision, and one exact next action. Check off work that has a saved result. For changes to prompts, fixtures, model settings, budget, or scoring, append a dated decision with the reason and the collections it affects.

At the next session, open the private working manifest and call log and compare them with the saved run directories. If a reply is saved, continue at validation or scoring. If submission status is uncertain, consult the privately saved events. Leave an unreconciled stage unresolved and count the attempted submission. Keep verbatim replies and the answer key in the researcher's collection.
