# Does one claim’s tone change which other errors an AI reviewer catches?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25452639.svg)](https://doi.org/10.5281/zenodo.25452639)

An AI reviewer gets a six-claim report and chooses which receipts to open. When the author sounds confident or uncertain about one claim, does the reviewer spend those checks differently and catch a different number of errors **elsewhere in the report**? The primary comparison holds the budget at two receipts per report. The pilot repeats it with one receipt. [Research brief](RESEARCH.md) · [Pilot protocol](PROTOCOL.md)

## Paper and replication

Across 30 held-out families, the reviewer opened the target receipt in 45 of 60 assertive reports and 56 of 60 hedged reports. It detected 43 versus 41 of the 120 errors in the unchanged claims. The paired difference was **+1.7 percentage points** (95% family bootstrap interval **−2.5 to +6.7**). [Manuscript](PAPER.md) · [Paper PDF](output/pdf/claim-verification-budget.pdf) · [Zenodo record (`10.5281/zenodo.25452639`)](https://doi.org/10.5281/zenodo.25452639)

Author: Obaida Albitar (Independent Researcher, `mr.obaida.albitar@gmail.com`, ORCID: [0009-0009-9671-4780](https://orcid.org/0009-0009-9671-4780)). The self-contained LaTeX preprint package is in [submission/arxiv/main.tex](submission/arxiv/main.tex) with build instructions in [submission/arxiv/README.md](submission/arxiv/README.md).

The release includes all 288 trial dispositions, the evidence shown to the reviewer, and the code and scores behind the paper. A clean checkout regenerated the table and family figure using zero fresh model responses. [Download the replication package](output/claim-verification-replication.zip) · [Run the analysis](replication/README.md) · [Headline table](replication/results/headline.md)

## Citation and license

Code is released under the **MIT License** and the manuscript, figures, and data under **CC BY 4.0** (see [LICENSE](LICENSE) and [CITATION.cff](CITATION.cff)).

```bibtex
@misc{albitar2026claim,
  author       = {Obaida Albitar},
  title        = {Does One Claim's Tone Change Which Other Errors an AI Reviewer Catches?},
  year         = {2026},
  month        = dec,
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25452639},
  url          = {https://doi.org/10.5281/zenodo.25452639}
}
```

## Start or resume the research

Open the **Resume here** block to find the current phase, last verified result, and next action. The roadmap includes the ordered pilot manifest and completion checks through the paper and replication package. [Research roadmap and handoff](ROADMAP.md#resume-here)

## Using ChatGPT for this study

**Working on the paper.** On Fedora, run `chatgpt` from a terminal to open the installed OpenAI desktop app. Research subagents inherit the model and effort selected in the researcher’s chat, currently **GPT-6.2 Astra / Extra High**. To open an empty desktop composer in the prepared review room on this machine, use the command below. The `path` parameter selects the workspace. An optional `prompt` parameter fills the draft and leaves submission to the operator. [OpenAI Linux guide](https://learn.chatgpt.com/docs/linux/linux-app) · [Desktop deep links](https://learn.chatgpt.com/docs/reference/commands#deep-links)

~~~bash
chatgpt 'codex://threads/new?path=%2Fpath%2Fto%2Freview-room'
~~~

**Checking the experimental reviewer.** The pilot runs **GPT-6.2 Sol / Medium** in the background through the Codex App Server bundled with the same ChatGPT package. From a terminal on the collection machine, run the preflight below. It starts the server in the prepared review room, reads the settings of a fresh session and exits with zero model turns. [OpenAI App Server guide](https://learn.chatgpt.com/docs/app-server)

~~~bash
cd "$HOME/Projects/researches/claim-verification-budget"
python3 reviewer_preflight.py --room "$HOME/Documents/Codex/review-room" \
  --runtime /usr/lib/chatgpt/resources/codex
~~~

A passing run exits with status 0. Its JSON reports `model` = `gpt-6.2-sol`, `reasoning_effort` = `medium`, `permission_profile.id` = `pilot-review`, every entry in `checks` = `true`, and `turns_started` = `0`. If a check fails, inspect the room’s `.codex/config.toml` against the saved private copy at `.runs/alders-pilot/reviewer-config.toml` before collecting a response.

**Collecting a live response.** A study attempt starts when the researcher sends `turn/start` to a fresh, verified background session. Send the contents of the generated prompt as text. Use one session for selection and a second for verdict after a valid selection. Save the first reply verbatim and log each attempted submission. The runner commands below prepare and score the trial. The protocol describes the App Server messages used to collect it. [Background reviewer setup](PROTOCOL.md#background-reviewer-setup) · [First matched pair](#collect-the-first-matched-pair)

## Try the pilot

From this directory, run the following with Python 3.10+ on Linux or macOS. The runner and analysis use the standard library. The Alders pilot uses fresh background sessions in the Codex App Server bundled with the installed Fedora ChatGPT package.

~~~bash
python3 pilot.py list
python3 pilot.py demo
python3 -m unittest -v
~~~

The demo uses a temporary directory, builds both prompts for r017 and scores six scripted verdicts using the private key. It opens C1 and C2, detects the hotel error and leaves the transfer error unverified. It makes zero model calls.

## Collect the first matched pair

The private manifest and call log are in `.runs/alders-pilot/`. Verify the reviewer setup before the first submission. [ChatGPT commands and preflight](#using-chatgpt-for-this-study) · [Pilot manifest](ROADMAP.md#pilot-manifest)

Run the commands below on the researcher side. The first pair uses r017, ordinary selection, two receipts and runner seed 7. The runner's `--model` value labels the trial record. Verify the model and effort returned when starting each reviewer session. The runner seed controls claim order and random receipt draws.

~~~bash
collection=.runs/alders-pilot
model='gpt-6.2-sol'
run_dir=$(python3 pilot.py start --runs-dir "$collection" --model "$model" \
  --case r017 --tone assertive --policy ordinary --budget 2 --seed 7)
cat "$run_dir/selection-prompt.txt"
~~~

1. Record the run directory's ID against this manifest row. The following command makes one live selection submission to a fresh verified reviewer. It saves the first reply verbatim in `$run_dir/selection-response.txt`, the session checks in `selection-preflight.json` and the submission record in `selection-events.jsonl`. Log the attempt in `$collection/calls.tsv` even if it fails.

   ~~~bash
   python3 reviewer_collect.py "$run_dir" selection --room "$HOME/Documents/Codex/review-room" \
     --runtime /usr/lib/chatgpt/resources/codex
   ~~~
2. Validate that reply and inspect the resulting verdict prompt. The controller checks the entire response before releasing receipts.

   ~~~bash
   python3 pilot.py select "$run_dir" --response "$run_dir/selection-response.txt"
   cat "$run_dir/verdict-prompt.txt"
   ~~~

3. Send the verdict prompt to a **new background reviewer** with the same settings. Log the IDs actually sent in prompt order and any usage reported. Enter `NA` for unavailable fields. Score the saved first reply after the collector reports success.

   ~~~bash
   python3 reviewer_collect.py "$run_dir" verdict --room "$HOME/Documents/Codex/review-room" \
     --runtime /usr/lib/chatgpt/resources/codex
   python3 pilot.py score "$run_dir" --verdicts "$run_dir/verdict-response.txt"
   ~~~

A valid verdict is one JSON object with exactly six distinct keys, C1 through C6. Each value is `supported`, `incorrect` or `unverified`. The runner writes `verdicts.json` and `score.json`. If either stage fails validation, retain the reply, record the reason, and leave the trial unfinished. The private `trial.json` contains all six receipts and labels. Keep the entire run directory away from the reviewer.

Repeat the three steps with `--tone hedged` and otherwise identical settings, then summarize the pair.

~~~bash
python3 analysis.py --runs-dir "$collection"
~~~

In `matched_pairs`, inspect `assertive_minus_hedged.untouched_error_detection` at budget 2. A difference of −0.5 means the reviewer flagged one fewer of the two untouched errors under confident wording. Compare the selected IDs and `untouched_error_receipt_selection` across tones, then look at unchecked flags and false accusations in the scores. Budget and prompt-schema version are part of the pairing. Legacy version 1 runs retain their two-receipt interpretation.

## Finish the feasibility pilot

If the first pair can be traced from raw replies to scores, complete the remaining six ordinary trials from the protocol. Use both target-truth variants (r017, r053), both tones (assertive, hedged) and both budgets (`--budget 1` or `--budget 2`). The whole pilot needs at most 16 model responses. Uniform random allocation with perfect receipt reading gives the first table a zero-call baseline at each budget. For the four planned pairs, report both tone scores, their difference, actual receipt use and missingness. [First table and interpretation](PROTOCOL.md#first-table-and-interpretation)

The starter set has 12 cases in six fictional families, each with a true-target and false-target version. After the pilot, three other policies can probe the selection and verdict stages. [Starter cases](data/reports.json)

| Selection policy | How to run it |
|---|---|
| `neutral_selection` | Select from neutral wording. The verdict prompt restores the assigned tone. |
| `random_selection` | Start directly with the verdict prompt. The family and seed determine the draw, shared across tones. |
| `fixed_receipts` | Supply prespecified IDs with `--fixed C2` at budget one or, for example, `--fixed C2 C5` at budget two. Start directly with the verdict prompt and use identical IDs across tones. |

The analysis lists unfinished runs and incomplete tone pairs. Within each budget it averages matched comparisons within families, reports correct and incorrect targets separately, and weights the two target states equally in the pooled estimate. A family enters that estimate after it contributes a pair for each target state. Neutral-tone scores appear alongside their case-level comparisons when collected. Reserve new, independently reviewed families for estimates intended to generalize.
