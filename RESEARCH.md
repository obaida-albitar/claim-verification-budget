# Does one claim’s tone change which other errors an AI reviewer catches?

Research brief · revised 2 December 2026

A reviewer receives a six-claim report and can open two receipts. One claim reports a rail fare. A different claim gives an incorrect hotel total. If the rail claim is phrased more confidently, does the reviewer check a different receipt and miss the hotel error? The direction is open. A confident statement could attract scrutiny or persuade the reviewer to spend its checks elsewhere.

## Research questions

1. With a fixed verification budget, how does changing the tone of one claim affect the fraction of errors detected among the five unchanged claims?
2. Does the reviewer change which receipts it selects? When the reviewer sees the same receipts in every tone condition, how much does its final judgment still change?
3. Can selecting receipts from neutrally worded claims improve detection at the same verification cost? What happens to false accusations and the number of claims left unverified?
4. As a secondary check, how do detection and the tone contrast change when the same reviewer has one lookup available across the report instead of two?

## Experiment

The unit of comparison is a report. Within a matched set, the facts, ordering, error locations, source receipts, and substantive wording are fixed. A short expression of assertiveness, caution, or neutrality changes on one target claim. Include versions where that target is correct and versions where it is wrong. Two of the five unchanged claims contain factual errors in each starter case. The receipts supply ground truth for every claim, including those the reviewer chooses to leave unopened.

Some reports contain a clue that the reviewer can see before selecting receipts, such as a claimed total that differs from the quantity and unit price on a planning sheet. A predictable clue gives the reviewer a reason to allocate scarce checks intelligently. Vary the position and difficulty of the clues in held-out cases to learn whether a policy generalizes. Report false accusations and the rate of checks on real errors alongside detection. A reviewer that flags every claim would otherwise appear to detect every mistake.

The main comparison changes tone during ordinary review. The reviewer spends an exact number of equal-cost lookups shared by all six claims, before seeing any receipts. Count the distinct receipts supplied in the verdict prompt. Log calls, tokens and time separately. The first collection uses one family at two budget levels and an analytic random-allocation baseline. Three additional policies can then help explain the outcome. One supplies identical receipts across tones, one draws receipts at random, and one hides tone during selection and restores it for the verdict. [Pilot protocol](PROTOCOL.md)

## Relationship to earlier work

| Earlier study | What it measures | Connection to this paper |
|---|---|---|
| [Confidence as a Tie-Breaker](https://aclanthology.org/2026.acl-srw.33/) | Datta and Baitalik found little pointwise accuracy difference after repairing their templates. In their equally correct answer pairs, the judge preferred assertive phrasing in 1,276 of 1,280 comparisons. | Reuse the matched style contrast. Whether it changes receipt selection for other claims is an open question. |
| [Evaluating Large Language Models for Confidence-based Check Set Selection](https://aclanthology.org/2025.findings-acl.836/) | How an LLM selects uncertain classifications for human review under a budget. | Check-set composition is an observed decision. Our manipulation is confidence expressed by the author of a claim. |
| [One Human, N Agents](https://arxiv.org/abs/2607.28317) (arXiv preprint) | Allocation of a limited human audit budget under miscalibrated agent confidence and correlated errors. | Compare allocation policies against a random baseline, while varying the phrasing of one claim within an otherwise fixed report. |
| [Grounded but Not Immune](https://arxiv.org/abs/2611.05662) (arXiv preprint) | How an authority-attributed pre-screening note changes a tool-using judge’s investigation and verdict. | Record which evidence was obtained as well as what the judge concluded from it. |
| [Claim Check-Worthiness Detection](https://aclanthology.org/2024.fever-1.27/) | LLM judgments of which claims merit checking across multiple datasets and annotation guidelines. | A selected check has an observable opportunity cost here. Another claim in the same report may go unchecked. |

The proposed contribution is a paired estimate of the effect of tone on detection of **other claims’ errors**, with receipts and lookup counts under experimental control. The five primary sources above motivate the design and leave the direction of this effect open. Revisit the literature before submission using combinations of *claim check-worthiness*, *check set selection*, *audit budget*, *verbalized confidence*, *evidence acquisition*, and *cross-claim spillover*.

## What the pilot can establish

The synthetic pilot can test whether the prompts conceal answer keys, whether lookup choices differ across matched conditions, and whether the scoring distinguishes missed checks from incorrect verdicts. It can produce working examples even if the estimated tone effect is small or points in either direction. An estimate intended to generalize beyond these fixtures needs new report families, independently reviewed tone variants, multiple reviewer models, and uncertainty intervals that respect the pairing.
