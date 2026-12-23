# Reconstructing PESTO’s Best@k curves

**PESTO has the better expected score at all eight budgets on both tasks.** The gap at eight proposals is 9.1% of the mean gap on nanoGPT and 10.6% on GRPO. These comparisons use the same eight printed outcomes per adviser and task throughout.

## What a budget means

Qu et al. (arXiv:2612.15445v1, Result 3 and Figure 8, p. 12) compare two advisers, Qwen3.6-27B (Base) and PESTO. Each supplied eight proposals per task. The authors report using the same initial code context, no feedback from earlier proposals, and a fixed Codex implementer. This audit uses the reported outcomes without rerunning training.

For a budget of *k*, choose *k* different proposals uniformly from one pool, keep the best observed result, then average over every possible selection. At **k = 1** this gives the mean proposal score. At **k = 8** it gives the best observed score.

- **nanoGPT** minimizes held-out FineWeb validation cross-entropy. A positive gap means lower loss for PESTO (Base minus PESTO).
- **GRPO** maximizes strict accuracy on 500 held-out MATH items at the last completed checkpoint. A positive gap means higher accuracy for PESTO (PESTO minus Base, in percentage points or pp).

## Reconstructed values

| k | Subsets per pool | Base loss | PESTO loss | Loss gap | Base accuracy (%) | PESTO accuracy (%) | Gap (pp) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 3.443050 | 3.269138 | 0.173913 | 38.225 | 45.800 | 7.575 |
| 2 | 28 | 3.287914 | 3.253643 | 0.034271 | 44.164 | 47.264 | 3.100 |
| 3 | 56 | 3.258632 | 3.248750 | 0.009882 | 45.739 | 47.814 | 2.075 |
| 4 | 70 | 3.254441 | 3.245303 | 0.009139 | 46.614 | 48.031 | 1.417 |
| 5 | 56 | 3.253521 | 3.242716 | 0.010805 | 47.118 | 48.150 | 1.032 |
| 6 | 28 | 3.253346 | 3.240664 | 0.012682 | 47.407 | 48.243 | 0.836 |
| 7 | 8 | 3.253263 | 3.238913 | 0.014350 | 47.550 | 48.325 | 0.775 |
| 8 | 1 | 3.253200 | 3.237300 | 0.015900 | 47.600 | 48.400 | 0.800 |

Each column is rounded separately, half up, after exact calculation. The extra digits make the reconstruction checkable. Training variability is unknown. All four expected scores improve with budget, but the gap is smallest at k = 4 on nanoGPT and k = 7 on GRPO.

## Source checks

The [ledger](../data/ledger.csv) records the four-decimal scores from Tables 11–12 (pp. 39–40). Figure 9 (p. 13) agrees on all 32 scores after converting GRPO percentages to fractions. The best entries highlighted there match the bold table scores, B4 and P7 for nanoGPT, B3 and P4 for GRPO. Table 12 labels its column “Reward”. We read these values as held-out accuracies following Result 3 and Appendix E.1 (p. 36), where the grader stays fixed even if the training reward changes. Each GRPO score corresponds to an integer count out of 500.

The reconstructed means and best values match the rounded numbers in Result 3 and the Base and PESTO rows of Table 5 (p. 15, GRPO). For example, Base’s mean loss of 3.44305 rounds to 3.4431 and its mean accuracy of 38.225% rounds to 38.23%.

## Two ways to compute the curves

Direct enumeration takes the best raw score in each of 255 nonempty subsets per pool, or 1,020 subsets across four pools. The second method sorts the *n* scores best first as s₁ through sₙ, breaking ties by ID. Rank *r* wins a subset exactly when it is included and the other *k* − 1 entries come from the *n* − *r* lower-ranked entries. With C denoting a binomial coefficient, the expected score is

```text
E(k) = Σ[r=1…n−k+1] sᵣ × C(n−r, k−1) / C(n, k).
```

[Both implementations](../src/reconstruct.py) give the same exact winning-score sums and subset counts for all 32 points. Winner weights sum to one. The endpoints match the means and the task-specific best scores. Five seeded shuffles per pool leave the results unchanged. The [exact values](reconstruction.json) retain GRPO accuracies as fractions of one.

## Graphical check

On the original 2,760 × 1,005 pixel image of Figure 8, all 32 markers are within two vertical pixels of the reconstructed points, even before allowing for score rounding. The largest absolute vertical difference is **0.771143 pixels** (nanoGPT Base, k = 4). The partly obscured GRPO PESTO marker at k = 2 differs by 0.110408 pixels. The [marker measurements](figure8_residuals.json) and [source notes](../paper/PROVENANCE.md) document this check. Exact values come from the tables.

The [omission analysis](omission.md) changes the available proposals. The [mean decomposition](decomposition.md) examines which ranks contribute most to the gap at k = 1.
