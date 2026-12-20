# Reproduce the held-out study

This release contains one row for each of the 288 planned trials and a record of every submitted prompt. The offline analysis rebuilds Table 1, the 30-family figure, the secondary and diagnostic comparisons, and the collection totals. The [manuscript](../PAPER.md) and its [printable version](../output/pdf/claim-verification-budget.pdf) describe the study.

## Run from the release root

Start in the directory containing `PAPER.md` and `replication/`. The tested plotting environment used CPython 3.12.13 and Matplotlib 3.11.0 on Linux. For a fresh environment, install the recorded versions once. An existing environment with these packages can go directly to the second block.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r replication/requirements.txt
```

With a local wheel directory, the install also works offline using `python -m pip install --no-index --find-links /path/to/wheels -r replication/requirements.txt`. The commands below read only local files and use zero model responses.

```sh
python -B replication/show_prompt.py --verify-all
python -B replication/reproduce.py --output-dir reproduced
python -B replication/describe_pairs.py --output-dir reproduced
```

The first command verifies 543 submitted prompts across 288 assignments. The second reports 287 scored trials and writes the nine outputs from the original analysis to `reproduced/`. The third builds three descriptive tables added during manuscript review. To check the manuscript table and every rebuilt artifact against the shipped copies, run the following in the same directory.

```sh
python -c "from pathlib import Path; assert Path('reproduced/headline.md').read_bytes() in Path('PAPER.md').read_bytes()"
diff -rq replication/results reproduced
```

An empty diff means all the outputs match byte for byte. Across plotting environments the rendered figure bytes can vary. The table and family values give a direct numerical comparison. The package checksum list covers the manuscript, release inputs, code and shipped results. On Linux, run `sha256sum -c replication/SHA256SUMS` from the release root.

## Read the results

| Output in `results/` | What it contains |
|---|---|
| [headline.md](results/headline.md) | The six rows of manuscript Table 1, including the paired counts, denominators and missing-outcome bounds in percentage points. |
| [condition-results.tsv](results/condition-results.tsv) | Family-weighted tone contrasts, target-truth strata and planned-family bounds. The balanced ordinary two-receipt row also gives the primary 95% percentile interval. |
| [family-results.tsv](results/family-results.tsv) | Every family within each assigned policy and budget, both truth-state differences, family differences, bounds and completion counts. |
| [Family figure, PDF](results/primary-family-contrasts.pdf) · [PNG](results/primary-family-contrasts.png) | Figure 1, rebuilt from the ordinary two-receipt family values in frozen order. |
| [matched-comparisons.tsv](results/matched-comparisons.tsv) | Two receipts minus one and ordinary minus each diagnostic on their shared families. |
| [mechanism.tsv](results/mechanism.tsv) · [receipt-pairs.tsv](results/receipt-pairs.tsv) | Counts of target checks, error checks, verdicts and abstentions by tone, plus receipt-set and verdict agreement within pairs. Use the ordinary diagnostic subset rows alongside the three diagnostic policies for Table 3 of the expanded manuscript. |
| [receipt-transitions.tsv](results/receipt-transitions.tsv) | Contribution of each kind of paired receipt change to detections. Added and dropped receipts compare assertive with hedged wording. Only pairs with two scored arms enter. This supplies Table 2 of the expanded manuscript and the ACL paper. |
| [whole-report.tsv](results/whole-report.tsv) | Detected errors across all six claims, including the target, by tone and target state. Pooled rows count each error opportunity equally. |
| [clue-results.tsv](results/clue-results.tsv) | Two-receipt trial counts, target checks and unchanged-error detections by introduction type and tone. Each clue category uses a distinct set of target IDs. |
| [cost-completion.tsv](results/cost-completion.tsv) | Planned and scored trials, submissions, known token usage and elapsed call seconds. The interrupted selection has missing token counts. |

A trial score counts how many of two false, unchanged claims the reviewer labeled incorrect. Rates in the TSV contrasts use a 0–1 scale. A positive tone difference favors assertive wording. Table 1 compares the same families at both tones within each row. At one receipt, the 29 complete families contribute 116 error opportunities per tone. By contrast, the single-tone descriptive counts in `mechanism.tsv` include all available verdicts. The family bootstrap covers the primary comparison. The missing-outcome bounds vary each absent trial through its full possible range under the frozen rule.

## Trace a result to the evidence

The [data dictionary](data/README.md) defines the four input files and all score fields. For example, selection and verdict on rows 59 and 60 show the two versions of the true-target Sluice Oral History report described in the paper. These commands print the hedged and assertive verdict inputs, respectively.

```sh
python -B replication/show_prompt.py 59 verdict
python -B replication/show_prompt.py 60 verdict
```

The archive preserves normalized verdicts, score counts, released receipt texts, and hashes of the prompts. The complete answer key, verbatim replies and original session journals stay with the research collection. The public replay begins with the audited trial scores. Readers can inspect exactly which evidence each verdict received and recompute all reported aggregate comparisons.

## Verification history

On 7 December 2026 the expanded manuscript and anonymous supplements were checked against the released records. The descriptive analyses were added after collection. The prompt verifier now also reconciles stage-level receipt IDs with the corresponding trial. The released input data are the original export.

### Original replay on 6 December 2026

A fresh local Git clone of the release snapshot contained the public files listed in `SHA256SUMS` plus the checksum list. Its analysis read the release inputs and wrote to an empty output directory. All nine outputs matched the shipped results. Table 1 matched the manuscript text exactly. The condition table and both formats of Figure 1 also matched the original Phase 6 files byte for byte. The primary row gave 43/120 versus 41/120, a difference of +1.7 percentage points with a 95% family bootstrap interval of −2.5 to +6.7. The regeneration used zero reviewer calls.
