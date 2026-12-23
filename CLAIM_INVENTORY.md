# Claim inventory for PESTO Best@k

Yuxiao Qu, David Acuna, Jan Kautz, Aviral Kumar and Ruslan Salakhutdinov, *Training LLMs to Guide Research by Studying AI Research Papers*, arXiv:2612.15445v1, 9 December 2026.

The paper’s numerical claim under review is Result 3 (§4.1, Figure 8, p. 12). It concerns the two task-specific sets of eight scores per adviser. The deletion tests, pair counts and decompositions are additional analyses of these scores. The [preregistration](PREREGISTRATION.md) records which outcomes were known in advance.

## Tests and findings

T1 denotes interpretive judgment, T2 data analysis and T3 deterministic recomputation. Claim numbers follow the original inventory. The stage numbers refer to the audit sequence.

| ID | Claim or check | Method and stage | Decision and evidence |
|---|---|---|---|
| C1 | Figure 8, four curves for budgets 1–8 | T2/T3 · stage 4 | Subset enumeration and rank weights agree on all 32 points. Each curve improves monotonically from its mean to its minimum loss or maximum accuracy. The weights sum to one and shuffling IDs preserves the results. |
| C2 | Result 3, PESTO leads at every evaluated budget on both tasks | T3 · stage 4 | Exact comparison gives 16 strict wins out of 16 for expected score. |
| C3 | The best observed score gap is smaller than the mean gap | T3 · stages 4, 6 | Best-to-mean gap ratios are 9.1% for nanoGPT (0.0159 / 0.1739125 loss) and 10.6% for GRPO (0.800 / 7.575 pp). |
| C4 | Omit one proposal from either side | T2 · stage 5 | All 4 × 8 × 7 = 224 equal-budget comparisons still favor PESTO. The eight reduced curves for each pool average to the original curve at each feasible budget. |
| C5 | Omit one proposal from each side | T2 · stage 5 | Of 2 × 64 × 7 = 896 comparisons, 893 favor PESTO and three favor Base. No ties. All reversals require nanoGPT, k = 3 and omission of P7 with B1, B5 or B6. The 14 matrices have 56 minimizing cells. |
| C6 | Distinguish the GRPO budget comparisons | T3 · stage 5 | Original bests differ by +0.800 pp. Without P4 the best available gap is +0.200 pp (seven attempts versus eight), and the equal-budget gap is +0.250 pp (seven each). Without P4 and B7 it is +0.200 pp (seven each). |
| C7 | Frequency of wins among pairs of subsets | T3 · stage 7 | Cross C(8, k)² pairs per task and budget. At k = 1, PESTO wins / ties / losses are 41 / 0 / 23 on nanoGPT and 51 / 1 / 12 on GRPO. Retain the tie at 47.6%. At k = 7 both tasks give 64 wins in 64 pairs. |
| C8 | Contributions to the mean gap | T2 · stage 6 | The two worst nanoGPT ranks contribute 89.4% of the mean gap. The worst GRPO rank contributes 50.5%. The rank sum, including negative terms, and the median plus tails each recover the exact mean gap. |
| C9 | Graphical agreement with Figure 8 | T2 · stage 4 | All 32 absolute vertical residuals are below 2 native pixels before the allowance for score rounding. Maximum 0.771143 px at nanoGPT Base k = 4. |
| C10 | Frozen score transcription | T3 · stage 3 | The 32 keyed scores reproduce SHA-256 `8e61ef6fe91583b1bdcf4c39125c98a0840573a211517e87ae69f4b17332c943` using the stated canonical order. |
| C11 | GRPO precision | T3 · stage 3 | All 16 accuracies multiplied by 500 give integer counts. |
| C12 | Limits on inference | T1 · stage 8 | The report describes sensitivity within the four fixed pools. No significance tests, new training runs or population estimates enter the comparison. |
| C13 | Attribution and custody | T1 · stage 8 | The evidence consists of table transcriptions, derived results, code and hashes. The PDF and authors’ source data remain private inputs. |

## Where to inspect the evidence

- The [source manifest](paper/PROVENANCE.md), [score ledger](data/ledger.csv) and [fingerprint](data/scores_fingerprint.txt) cover C10–C11. Printed pages 39 and 40 supply the four-decimal scores.
- The [reconstruction](results/reconstruction.md) covers C1–C3 and the [marker measurements](results/figure8_residuals.json) cover C9. Figure 9 (p. 13), Table 5 (p. 15, Base and PESTO only) and Appendix E (pp. 36–40) provide cross-checks.
- The [omission analysis](results/omission.md) and [exact matrices](results/omission.json) cover C4–C7. The [rank and median analysis](results/decomposition.md) covers C8.
- The [audit overview](README.md) states the scope and evidence boundaries for C12–C13.

## Investigation checklist

The inventory and pre-release review applied the shared investigation checklist to the following risks.

- **Inflation and selection.** The claim of a lead at every evaluated budget refers to 16 expectations. The distributions after omission and the pair counts show where individual outcomes differ from that pattern.
- **Configuration and aggregation.** The nanoGPT metric is held-out validation cross-entropy. The GRPO numbers come from Table 12’s “Reward” column, interpreted as strict held-out accuracy under Result 3 and Appendix E. The mean (k = 1) and the best observed score (k = 8) are reported separately.
- **Arithmetic and figures.** Exact fractions determine winners. Each display rounds separately, half up. The marker comparison tests graphical consistency and uses a separate error tolerance from score rounding.
- **Source integrity.** The reported outcomes are held-out task scores with a fixed evaluator. No model-generated labels or method-specific score normalization enter this reconstruction. All 32 scores have table and page locators. The audit uses published scores only and does not examine individual test responses or training logs.
- **Scope.** The eight proposals per pool do not establish repeated-run stability, a probability of success on fresh proposals, or broader generalization. The paper’s qualitative discussion of exploration and novelty lies outside the comparison.

The computation is an **independent reimplementation of a common design**. The implementations use direct enumeration and a combinatorial identity on the same ledger. No analysis code was taken from another paper audit. The numerical agreement tests arithmetic and the transcription checks test the inputs. Neither repeats the underlying experiments.
