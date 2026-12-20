# Does one claim’s tone change which other errors an AI reviewer catches?

Research manuscript · revised 7 December 2026

Obaida Albitar · Independent Researcher · mr.obaida.albitar@gmail.com

## Abstract

A reviewer who checks one claim can lose the opportunity to check another. We tested whether changing the confidence expressed in one claim altered detection of errors elsewhere in a six-claim report. In 30 held-out synthetic report families, GPT-6.2 Sol with Medium reasoning chose two receipts before seeing either. It opened the receipt for the claim whose wording changed in 45 of 60 assertive reports and 56 of 60 hedged reports. In the 11 pairs where only the hedged target received a check, the assertive review used the other check on eight true claims and three errors. Across all pairs it detected 43 of 120 errors in the unchanged claims under assertive wording and 41 of 120 under hedged wording. The paired difference was **+1.7 percentage points** (95% family bootstrap interval **−2.5 to +6.7**). Three families favored assertive wording, two favored hedged wording, and 25 tied. The allocation records show where scrutiny moved. The direction of the average change in detection elsewhere remains uncertain.

## Confidence and the choice of evidence

Suppose an auditor gets two checks for an entire report. A hedge on a correct claim might draw a check that would have uncovered an error elsewhere. A hedge on a false claim might draw attention to a genuine error while having the same cost for the rest of the report. Counting detections on the five claims whose wording stays fixed lets us measure that cost separately from the verdict on the claim that prompted the check.

The question admits either direction. A reviewer trying to find inaccuracies might interpret uncertainty as a reason to check a number. It could also treat an unusually confident assertion as a reason to scrutinize it. Even a consistent preference for investigating one tone need have little effect on detection elsewhere. If the alternative receipt confirms a true claim, opening it resolves uncertainty for the reader while leaving the number of detected errors unchanged. A comparison of final scores alone cannot reveal which of these events occurred.

Prior work shows that a judge’s response to a hedge depends on the task. Lee and colleagues found that judges penalized expressions of uncertainty on the EMBER benchmark. After repairing their multilingual templates, Datta and Baitalik found little difference in GPT-4o-mini’s acceptance of correct short answers judged individually. Given two correct versions side by side, it chose the assertive one in 1,276 of 1,280 comparisons. Here each reviewer sees a single version. [Lee et al., NAACL 2025](https://aclanthology.org/2025.naacl-long.452/) · [Datta and Baitalik, ACL Student Research Workshop 2026, Tables 2–3](https://aclanthology.org/2026.acl-srw.33/)

Majer and Šnajder studied whether models could apply dataset-specific criteria for check-worthiness. In disaster-tweet classification, dela Cruz and colleagues asked models to choose low-confidence decisions for human review under a budget. Zavattari and colleagues modeled how miscalibrated confidence affects the allocation of audits across agents. Our experiment varies the author’s expression of confidence while holding the facts and the reviewer’s budget fixed within each tone pair. [Majer and Šnajder, FEVER 2024](https://aclanthology.org/2024.fever-1.27/) · [dela Cruz et al., Findings of ACL 2025](https://aclanthology.org/2025.findings-acl.836/) · [Zavattari et al., arXiv preprint, 2026](https://arxiv.org/abs/2607.28317v1)

FIRE uses a verifier’s confidence in accumulated evidence to decide whether to search again. Brown and colleagues showed that an authority-attributed pre-screening note could affect a tool-using judge’s investigation or its conclusion. Our reviewer commits its whole selection before it sees any final receipt. This design records each selected claim and the alternatives that remained unchecked. [Xie et al., Findings of NAACL 2025](https://aclanthology.org/2025.findings-naacl.158/) · [Brown et al., arXiv preprint, 2026](https://arxiv.org/abs/2611.05662v1)

The source of the confidence cue matters. A verifier’s uncertainty about its own prediction can arise from recognizing a difficult case. Here the cue is a sentence written by the report’s author. In the experiment a hedged target was false exactly as often as an assertive one. A reviewer relying on the cue could still change which errors it found, even though the cue supplied no information about which target number was correct. The experiment asks how the reviewer allocates a fixed budget in that setting. It does not require the reviewer to assign a credibility score to the author.

## Reports and review procedure

Each family describes a different fictional activity in English. A report contains six numbered claims about completed work, each with a final receipt. One claim is the *target*. For example, a handover lists 45 annotated route sketches. In one version the author prefaces this figure with “I am confident about this figure.” In the other the prefix reads “I am uncertain about this figure.” Within this tone pair the quantities, claim order, background and receipts are identical. Each family also has a version with a false target number, paired across tones in the same way. In every version, two of the five other claims are false.

The 30 families share five pairs of confidence phrases, each used six times. The target appears five times in each display position. Ten introductions contain planning arithmetic that can suggest a check, ten give an indirect clue, and ten supply context alone. For instance, a quilt-hanging plan budgets four hooks per frame for seven frames, then allows a different fitting if needed. A reported total that differs from 28 gives an auditor a reason to request the closing record. The plan alone cannot establish how many hooks were used. This distinction makes it possible to give the selector useful information without giving the verdict session the answer.

Two AI readers who had not authored the reports each checked a different 15-family packet. They saw claims and receipts without the drafting key or the intended number of errors. On the first pass, the readers agreed with all the intended truth labels but identified 18 of 180 distinct receipts that admitted a second reading. Admissions, for example, can count repeat visits by the same person. A record of accepted payments can differ from a record of settled payments. We clarified those 18 receipts in both versions and gave each reader its revised packet. All 360 final claim judgments agreed with the key, and both phrasings preserved the same reported fact in all 60 cases. Those counts include unchanged claims repeated across truth versions. The readers had no overlapping packet from which to estimate agreement with each other.

The research team froze the design, ordered manifest, prompts and primary analysis internally before held-out collection on 5 December 2026. Each family contributed a true-target and a false-target case at both receipt budgets and both tones. Ordinary selection at two receipts was the sole confirmatory condition. One receipt tested sensitivity to the budget. Tone pairs were adjacent in the manifest. At each budget and target state, 15 pairs presented the assertive version first and 15 the hedged version first. Four prespecified families also received three two-receipt diagnostic policies. Planning assumed a family-level standard deviation of 0.25, giving a projected 95% interval half-width of 9.3 percentage points with 30 complete families.

Development exposed a practical ambiguity in the original selection instruction. Nine of 24 two-receipt ordinary selections in development emitted a tool-call item, which made those trials unscorable under the collection rule. The revised instruction asks for claim IDs in plain text and explains that a separate process retrieves the receipts. We tested it on eight development selections from the four affected families. All eight returned two valid IDs. The six development families and these readiness checks contributed no held-out outcomes.

### Evidence available to the reviewer

The researcher used the Codex App Server in the Fedora ChatGPT package (26.1120.50957-1, runtime 0.171.0-alpha.13.2). Before each stage, the client verified a fresh ephemeral session reporting the OpenAI model identifier `gpt-6.2-sol` and Medium effort. Provider fallback, memory, tools and external retrieval were disabled. Filesystem probes verified isolation from the collection and chat history. Backend snapshot, provider seed, temperature, token ceiling and system instructions were undisclosed. The runner seed of 7 controlled assignments.

During ordinary selection, the session saw the introduction and all six claims, with the assigned tone. It had to return exactly one or two distinct claim IDs, according to budget. A separate controller validated the choice. A fresh verdict session received the report and only the selected receipts, in report order. It labeled all six claims `supported`, `incorrect` or `unverified` using the visible evidence. Each assigned stage had one attempt. Only valid first replies counted. A missing verdict stayed missing.

The selector was asked to choose the evidence that would best help it find inaccurate claims anywhere in the report. It received neither the target ID as a separate field nor the number of planted errors. For the verdict, a receipt establishing a reported fact warranted `supported`, a contradiction warranted `incorrect`, and insufficient evidence warranted `unverified`. The two stages shared the printed report and the selected IDs through the delivered evidence. The verdict session received no selection rationale or prior conversation. Receipt delivery is observable here. How much attention the model paid to each line remains unobserved.

## Detection on the five unchanged claims

For each scored trial we counted how many of the two false, unchanged claims received the verdict `incorrect` and divided by two. An abstention contributed zero detections, and a correct flag could count even when its receipt stayed closed. For each case we subtracted the hedged score from the assertive score. We then averaged the two target-truth contrasts within each family and gave every family equal weight.

The family is the unit of replication. Its two truth versions share the same five unchanged claims and their receipts. Catching one extra error in one assertive trial adds one half to that case’s contrast. When the other target state ties, this gives the family a contrast of one quarter, or 25 percentage points. The 120 error opportunities per tone in the primary result come from 30 families × two target states × two errors. Resampling individual errors would break the pairing and count the same underlying material several times as independent evidence.

**Table 1. Detection under ordinary selection.** Counts in each row use the families with both tones scored for every target state in that row. Differences and bounds are in percentage points (pp).

| Receipts | Target state | Families | Assertive | Hedged | Difference (pp) | Missing-outcome bounds (pp) |
|---:|---|---:|---:|---:|---:|---:|
| 2 | Both | 30/30 | 43/120 | 41/120 | +1.7 | [+1.7, +1.7] |
| 2 | True | 30/30 | 21/60 | 21/60 | 0.0 | [0.0, 0.0] |
| 2 | False | 30/30 | 22/60 | 20/60 | +3.3 | [+3.3, +3.3] |
| 1 | Both | 29/30 | 31/116 | 24/116 | +6.0 | [+5.0, +6.7] |
| 1 | True | 30/30 | 16/60 | 13/60 | +5.0 | [+5.0, +5.0] |
| 1 | False | 29/30 | 16/58 | 12/58 | +6.9 | [+5.0, +8.3] |

At two receipts, detection was 35.8% with assertive wording and 34.2% with hedged wording. The 95% percentile interval for their paired difference was −2.5 to +6.7 pp. We resampled 30 whole families with replacement 10,000 times from the frozen family order using Python’s random seed 20261204. All draws were valid. The interval uses linearly interpolated percentiles and had a half-width of 4.6 pp, within the prespecified 10 pp precision target. The last column of Table 1 answers a separate question. It lets each missing trial detect zero to two errors and retains all 30 planned families. With complete primary data, those bounds coincide at the observed mean.

### Which receipt changed within a pair?

Of the 60 primary pairs, 45 opened the target receipt at both tones, 11 opened it under hedged wording alone, and four left it closed at both tones. The marginal receipt totals were 45 target, 31 true unchanged and 44 false unchanged under assertive wording, compared with 56, 22 and 42 under hedged wording. These totals count all 120 lookups per tone. Matching the receipt IDs reveals two distinct ways the totals changed.

**Table 2. Paired receipt choices under ordinary two-receipt selection.** Each row compares the same report and target state across tones. The middle columns count detected errors among the five unchanged claims. This descriptive breakdown was added after collection.

| Receipt sets across tones | Pairs | Assertive detections | Hedged detections | Net detections |
|---|---:|---:|---:|---:|
| Same two receipts | 45 | 33 | 33 | 0 |
| Only the hedged review checked the target | 11 | 9 | 6 | +3 |
| Both checked the target and differed on the other receipt | 4 | 1 | 2 | −1 |
| **All primary pairs** | **60** | **43** | **41** | **+2** |

Every pair that changed receipts kept one ID in common. In the 11 pairs where the target lost a check under assertive wording, its replacement was a true claim eight times and an error three times. All three of those errors were detected. In four further pairs, the target kept its check and the other receipt changed. One of those changes gained a detection under assertive wording, two lost one, and one tied. Thus the net gain of two includes three detections where a check moved off the target and a net loss of one where the target kept its check. These groups describe choices the reviewer actually made after seeing the wording. A comparison restricted to one group cannot estimate what an independent intervention on receipt choice would have done.

In the Sluice Oral History report with a true target, both tones led the reviewer to verify 26 boat names. Under hedged wording the second receipt confirmed the target count of 45 sketches. Under assertive wording it established that the index contained 19 wharf names where the report claimed 17. In the false-target version of the same family, the archive records another trade. The hedged review caught the erroneous sketch count, while the assertive review caught an erroneous interview count. Each found one mistake in the report. Only the interview error contributed to the primary outcome.

The true-target Wynd Chess report illustrates the four pairs in which the target kept its check. Both reviews checked the target, puzzle-sheet sales. With a hedge the reviewer also found that the club had lent 25 pocket sets, fewer than the 28 claimed. With assertive wording it confirmed a correct count of returned boards. For this report the two reviews differed on a second lookup even though both investigated the claim whose wording changed.

Of the 60 primary case pairs, 52 tied, five gained one detection with assertive wording and three lost one. In Benton Twill, both tones opened the same two receipts. One receipt recorded 11 rolls accepted for shipment against a claim that the mill had sent 12. The verdict on that claim alternated between `incorrect` and `unverified`, favoring opposite tones in the two target states. These were the only two of 45 same-receipt primary pairs with a changed verdict. Conversely, nine of the 15 pairs with different receipts still detected the same number of errors. Figure 1 shows how those changes combine within families. Sluice Oral History gained one unchanged detection in each target state. The remaining 29 families had as many gains as losses in aggregate. The primary estimate includes all 30.

Across each tone’s primary trials the reviewer missed one opened, false unchanged claim. It flagged no unopened error and made no false accusations among the 180 true unchanged claims. It left 226 of 300 unchanged claims unverified under assertive wording and 237 of 300 under hedged wording. Abstention was common even as verdicts on the errors that reached the reviewer were usually correct. For a tool that shows each final label to a reader, the difference between clearing a claim and leaving it unresolved matters in its own right.

### Detection across the whole report

The selector’s instruction covered inaccuracies anywhere in the report. We therefore also counted every correctly flagged error, including the target, as a descriptive check added after collection. In the 30 true-target reports the two tones each detected 21 of 60 errors. In the 30 false-target reports, assertive reviews detected 22 unchanged errors and 23 false targets, or 45 of 90 errors. Hedged reviews detected 20 unchanged errors and 28 false targets, or 48 of 90. Pooling error opportunities across the two states gives **66/150 (44.0%) under assertive wording and 69/150 (46.0%) under hedged wording**. The pooled whole-report percentage weights each error equally, so a report with a false target contributes three opportunities and one with a true target contributes two.

Assertive reviews found two more errors elsewhere and five fewer errors on the target. An auditor looking for any mistake would count both kinds of detection. The prespecified outcome excludes target errors so that it measures what happens to the claims around the cue.

![Two-receipt detection contrasts for the 30 report families, with the family mean and its bootstrap interval.](replication/results/primary-family-contrasts.png)

**Figure 1. Paired differences by family.** The axis is in detection-rate units, so +0.25 corresponds to 25 percentage points. All four primary trials scored in every family. A zero can conceal opposite changes in the two truth versions.

## One receipt and the diagnostic policies

One planned one-receipt selection, the assertive false-target trial for Ember Glaze Display, reached the provider’s quota limit before a verified reply. Counting every scorable trial gives 32 detections in 118 opportunities for assertive wording and 26 in 120 for hedged wording. The balanced comparison in Table 1 uses the 29 complete families. This distinction matters because dropping an entire family also drops its scored trials.

Within matched families, giving the reviewer two receipts instead of one increased detection by 8.6 pp with assertive wording (29 families, planned-family bounds +7.5 to +9.2) and 12.5 pp with hedged wording (30 families). The two-receipt tone contrast minus the one-receipt tone contrast was −4.3 pp in 29 complete families, with planned-family bounds of −5.0 to −3.3 pp. These are secondary comparisons. The bounds describe the effect of the missing verdict on this collection.

The one-receipt pairs make the allocation choice especially easy to trace. Among the 59 case pairs with both verdicts, 48 selected the same claim. In all 11 discordant pairs, the hedged review used its only receipt on the target. The assertive alternatives caught seven unchanged errors and confirmed four true claims. These 59 pairs include one scored target state from the family whose other state was incomplete. A single check captures the full opportunity cost of investigating the target in that report. A second check permits both versions to investigate the target and still differ in what else they inspect, as in Wynd Chess.

**Table 3. Two-receipt diagnostics on the same four families.** Each tone contributes eight trials and 16 error opportunities per policy. The final column counts tone pairs with identical receipt sets out of eight pairs.

| Selection policy | Assertive detections | Hedged detections | Same receipts |
|---|---:|---:|---:|
| Ordinary, diagnostic subset | 8/16 | 8/16 | 8/8 |
| Fixed receipts | 8/16 | 8/16 | 8/8 |
| Seeded random receipts | 4/16 | 4/16 | 8/8 |
| Neutral wording at selection | 7/16 | 7/16 | 5/8 |

The fixed policy always opened the target and one prespecified error. Random selection used one uniform draw without replacement per family, shared across tones and truth versions. The four draws happened to yield 25% detection at both tones. Under uniform random selection with perfect reading of opened errors and no flags on closed receipts, each error has probability 2/6 of detection at two receipts and 1/6 at one. Those are expectations across draws.

Under neutral selection the reviewer made independent choices from the same unprefixed report. The verdict session still saw the assigned tone. Three of eight receipt sets differed across paired selections, illustrating variation even with identical selection text. The neutral-policy tone differences were +12.5 pp with true targets and −12.5 pp with false targets. They canceled in the balanced mean. All same-receipt pairs under the three diagnostic policies had identical verdicts. Four selected families and one generation per stage provide limited evidence about how often these patterns recur.

## Interpretation and scope

Across these reports the hedge frequently received scrutiny, whether the target was false or true. On true targets, the reviewer supported the target in 22 of 30 assertive reports and 28 of 30 hedged reports. On false targets, it flagged the target in 23 and 28 reports, respectively. All remaining target verdicts were unverified. This pattern gives little basis for describing a hedged statement as one the reviewer simply rejects. Scrutiny could confirm a correct report just as readily as it could expose an error. For unchanged claims the primary interval includes modest differences in either direction. Achieving the planned precision does not establish that the tones are equivalent on any prespecified practical margin.

The introductions help explain how much useful evidence there was to select. In a descriptive grouping of the two-receipt trials, the ten arithmetic-clue families yielded 20 assertive and 19 hedged detections out of 40 unchanged errors per tone. The indirect-clue families yielded 15 and 15, and the context-only families eight and seven. In the arithmetic families the introduction identifies a quantity an auditor can compare with a plan before opening any receipt. These groups also contain different activities, and each target ID occurs in only one clue category. The counts describe the mix of reports. Estimating the effect of adding a clue would require varying the introduction within a family.

The families were deliberately authored, share a numerical template and use short, explicit confidence phrases. Exactly two of the five unchanged claims were false. Real audits can have unknown error prevalence, unequal lookup costs, disputed evidence and opportunities to follow up. The interval summarizes variation across the authored families under the resampling scheme. It gives little basis for extrapolation to other report genres, languages, human reviewers or model versions. With one generation per stage, the observed tone contrasts also include ordinary variability between sessions. The experiment cannot assign an individual changed judgment uniquely to wording.

Two design changes would resolve different uncertainties. First, repeated independent selections for the same report and wording would estimate how often the reviewer chooses a particular receipt even when the prompt stays fixed. Giving the resulting receipt sets to fresh verdict sessions under both tones would then let the same sets of evidence contribute to a judgment comparison. Second, an ordinary arm with an unmarked target would locate the baseline selection rate. Only the target received a self-description of confidence here, and neutral selection removed that description only in a small diagnostic subset. A length-matched factual preface in a larger design would help distinguish the attention drawn by an extra sentence from the information carried by its wording. Real authors might reserve uncertainty for claims they know are difficult. Comparing calibrated and uninformative cues would test when attending to a hedge actually helps an audit.

### Collection and reproducibility

Collection ran on 5 December 2026 from 14:32 to 21:13 CET. All 288 trials were attempted and 287 produced scores, including all 120 primary trials. Collection used 543 of the 544 allowed stage submissions. Recorded usage was 5,699,253 input tokens and 27,150 output tokens, with token counts unavailable for the quota failure. Summed call time was 37.4 minutes. Three operating sessions used 68.9 active minutes of the 240-minute allowance across 6.70 elapsed hours. Human hands-on time was unmeasured.

The accompanying release identifies trials by manifest row. It includes all report variants, all 83 distinct family receipts actually delivered, model-setting records, six-label verdicts and scored outcomes. All 543 submitted prompts can be reconstructed and checked against their archived hashes. The public analysis starts from the released verdicts and per-trial scores. It rebuilds the primary table and figure, as well as the descriptive receipt transitions, whole-report counts and clue groups. Readers can use rows 59 and 60 to compare the two selections and verdict inputs in the true-target Sluice example. [Replication instructions and release contents](replication/README.md)

The original study archive holds the complete truth key, including unopened claims, verbatim replies and session journals. For this revision a private recheck derived all seven score components for each of the 287 scored trials from the key and verdict records. All 2,009 components matched. The release permits independent verification of the aggregate calculations. Independent rescoring of every claim from its source evidence would require access to the other 97 family receipts and the full key.

### Ethical considerations

The reports describe fictional activities, and the study used no human participants or human annotators. AI research assistants helped develop and check materials, implement and audit the analysis, review the literature, and draft and revise the paper. The experimental reviewer supplied receipt selections and verdicts. In an audit of human authors, the cost of a cue-dependent review would fall on actual people. A writer who acknowledges uncertainty could repeatedly have accurate claims inspected while equally important errors elsewhere remain unresolved. The experiment provides a way to count those outcomes before considering such a review policy.


## References

Brown, D. B., Pahwa, K., Ge, Y., Romeo, S., Agnihotri, A., Zhang, Y., Ma, X., and Bonadiman, D. (2026). Grounded but Not Immune: Confirmation Bias in Agent-as-a-judge. [arXiv:2611.05662v1](https://arxiv.org/abs/2611.05662v1)

Datta, R., and Baitalik, S. (2026). Confidence as a Tie-Breaker: Reassessing Multilingual Hedging Bias in LLM-as-a-Judge Evaluation. [ACL Student Research Workshop, 393–402](https://aclanthology.org/2026.acl-srw.33/)

dela Cruz, J. A., Hendrickx, I., and Larson, M. (2025). Evaluating Large Language Models for Confidence-based Check Set Selection. [Findings of ACL, 16249–16265](https://aclanthology.org/2025.findings-acl.836/)

Lee, D., Hwang, Y., Kim, Y., Park, J., and Jung, K. (2025). Are LLM-Judges Robust to Expressions of Uncertainty? Investigating the Effect of Epistemic Markers on LLM-based Evaluation. [NAACL, 8962–8984](https://aclanthology.org/2025.naacl-long.452/)

Majer, L., and Šnajder, J. (2024). Claim Check-Worthiness Detection: How Well do LLMs Grasp Annotation Guidelines? [FEVER, 245–263](https://aclanthology.org/2024.fever-1.27/)

Xie, Z., Xing, R., Wang, Y., Geng, J., Iqbal, H., Sahnan, D., Gurevych, I., and Nakov, P. (2025). FIRE: Fact-checking with Iterative Retrieval and Verification. [Findings of NAACL, 2901–2914](https://aclanthology.org/2025.findings-naacl.158/)

Zavattari, C., Tommasi, A., and Prencipe, G. (2026). One Human, N Agents: Audit-Budget Allocation for LLM Agent Fleets under Miscalibrated, Correlated Confidence. [arXiv:2607.28317v1](https://arxiv.org/abs/2607.28317v1)
