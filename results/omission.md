# Which omissions change the winning adviser?

PESTO keeps the better expected score in **224 of 224** comparisons after a single omission and **893 of 896** after one omission from each side. All three reversals favor Base on nanoGPT at a budget of three. There are no ties in expected scores.

The [original curves](reconstruction.md) use eight proposals per adviser and task. After any deletion, both advisers can spend the same budget only for k = 1 through 7. IDs identify proposals within one pool. The comparisons use every possible combination of omissions, including unequal IDs.

## The three reversals

Remove PESTO’s best nanoGPT proposal, P7 (rotary position embeddings), along with any one of Base’s three worst proposals, B1, B5 or B6. For each of these three cases the 35 possible triples on each side give the same result.

| Adviser | Sum of winning losses in ten-thousandths | Expected loss | Wins in 1,225 pairs of triples |
|---|---:|---:|---:|
| Base | 1,139,345 | 3.25527143 | 590 |
| PESTO | 1,139,467 | 3.25562000 | 635 |

**Base has the lower expected loss**, with a signed PESTO gap of −122/350,000, about −0.000349. **PESTO wins more often**, taking 635 of 1,225 pairs (51.84%) with no ties. Base’s fewer wins are large enough in aggregate to outweigh its losses. The practical importance of the small expected difference is unknown.

Only the five best remaining scores can win a triple from seven entries. The bottom two each have fewer than two worse alternatives to draw alongside them. Dropping B1, B5 or B6 leaves the same top five Base scores, with the same winning weights. Dropping P7 alone leaves a positive gap at all seven comparable budgets. Enumeration rules out any other reversal.

## Omit one proposal

There are four pools, eight omissions per pool and seven budgets. At each budget the intact opponent still draws *k* of eight. Each table cell gives the **minimum / median / maximum** PESTO advantage across the eight possible deletions from the named adviser. Positive values favor PESTO.

| k | nanoGPT, omit Base (loss) | nanoGPT, omit PESTO (loss) | GRPO, omit Base (pp) | GRPO, omit PESTO (pp) |
|---:|---:|---:|---:|---:|
| 1 | 0.089820 / 0.197398 / 0.201034 | 0.169364 / 0.173421 / 0.183664 | 3.771 / 7.986 / 8.914 | 7.204 / 7.404 / 8.089 |
| 2 | 0.010590 / 0.041893 / 0.045843 | 0.028824 / 0.035524 / 0.036186 | 2.388 / 2.869 / 4.245 | 2.721 / 3.036 / 3.417 |
| 3 | 0.006521 / 0.010334 / 0.013141 | 0.003012 / 0.011421 / 0.011669 | 1.557 / 1.720 / 3.191 | 1.724 / 2.106 / 2.215 |
| 4 | 0.008309 / 0.008893 / 0.010380 | 0.001136 / 0.010724 / 0.010799 | 1.060 / 1.074 / 2.403 | 1.049 / 1.483 / 1.494 |
| 5 | 0.010655 / 0.010655 / 0.011341 | 0.001779 / 0.012350 / 0.012350 | 0.788 / 0.788 / 1.836 | 0.615 / 1.101 / 1.101 |
| 6 | 0.012607 / 0.012607 / 0.013121 | 0.002589 / 0.014204 / 0.014204 | 0.700 / 0.700 / 1.414 | 0.364 / 0.907 / 0.907 |
| 7 | 0.014288 / 0.014288 / 0.014788 | 0.003063 / 0.015963 / 0.015963 | 0.725 / 0.725 / 1.125 | 0.250 / 0.850 / 0.850 |

Each original subset of *k* proposals survives exactly 8 − *k* deletions. The average of the eight reduced curves therefore equals the original curve at each comparable budget. This identity holds regardless of how far apart the individual curves are.

At k = 7 a unique winner survives seven deletions and the runner-up takes its place once. Averaging the eight outcomes recovers the original Best@7.

| Pool | Winner in seven cases | Runner-up in one case | Original Best@7 |
|---|---:|---:|---:|
| nanoGPT Base | B4 · 3.2532 | B0 · 3.2537 | 3.2532625 |
| nanoGPT PESTO | P7 · 3.2373 | P3 · 3.2502 | 3.2389125 |
| GRPO Base | B3 · 47.6% | B4 · 47.2% | 47.550% |
| GRPO PESTO | P4 · 48.4% | P5 · 47.8% | 48.325% |

## Omit one proposal from each side

Each task and budget has 8 × 8 = 64 possible pairs of deletions. The table shows the smallest PESTO advantage among those 64 pairs. The last column counts pairs attaining the minimum **per task**.

| k | Minimum nanoGPT gap (loss) | Minimum GRPO gap (pp) | Pairs at minimum |
|---:|---:|---:|---:|
| 1 | 0.085271 | 3.400 | 1 |
| 2 | 0.005143 | 2.010 | 2 |
| 3 | −0.000349 | 1.206 | 3 |
| 4 | 0.000306 | 0.691 | 4 |
| 5 | 0.001629 | 0.371 | 5 |
| 6 | 0.002514 | 0.229 | 6 |
| 7 | 0.003000 | 0.200 | 7 |

Removing the best PESTO proposal makes every remaining rank at least as weak as under any other deletion. Removing the worst Base proposal makes every remaining Base rank at least as strong. Each rank’s winning weight is nonnegative, so these two omissions together minimize the PESTO gap. At budget *k*, dropping any of the bottom *k* Base proposals leaves all ranks with positive winning weights unchanged. Enumeration finds 56 minimizing cells across 14 matrices.

**Rounding check.** Allowing ±0.00005 per printed score moves a subset’s best value and any average of those best values by at most that amount. A gap can move by at most 0.00010 loss or 0.010 percentage point. Across all 1,136 equal-budget comparisons, including the 16 original ones, the smallest absolute margins are 107/350,000 loss (about 0.000306) and 0.200 pp. No expected-score winner changes within these bounds.

## GRPO after dropping P4

The original winner P4 scores 48.4%. Without it, P5 scores 47.8% and becomes the best available PESTO proposal. The comparison depends on how many Base proposals can be tried.

| Comparison | PESTO (%) | Base (%) | Gap (pp) |
|---|---:|---:|---:|
| Original pools, eight attempts each | 48.400 | 47.600 | +0.800 |
| Omit P4, best available, seven attempts against eight | 47.800 | 47.600 | +0.200 |
| Omit P4, seven attempts each | 47.800 | 47.550 | +0.250 |
| Omit P4 and B7, seven attempts each | 47.800 | 47.600 | +0.200 |

One correct answer on 500 items is 0.2 percentage point. The unequal-budget comparison differs by one net correct answer and is excluded from the equal-budget counts. With seven attempts against the intact Base pool, the average spans eight possible selections and can give a fractional count. The printed accuracies cannot identify which items changed.

## How often does PESTO win in the original pools?

Draw a subset independently from each adviser’s intact pool, with both draws uniform and of size *k*. Cross all possible pairs of subsets and compare their best scores. Each denominator is C(8, k)². These hypothetical comparisons reuse the same proposals and cannot be treated as independent experimental trials.

| k | Pairs per task | nanoGPT wins / ties / losses | GRPO wins / ties / losses |
|---:|---:|---:|---:|
| 1 | 64 | 41 / 0 / 23 | 51 / 1 / 12 |
| 2 | 784 | 499 / 0 / 285 | 628 / 35 / 121 |
| 3 | 3,136 | 2,256 / 0 / 880 | 2,646 / 210 / 280 |
| 4 | 4,900 | 4,005 / 0 / 895 | 4,355 / 350 / 195 |
| 5 | 3,136 | 2,830 / 0 / 306 | 2,926 / 175 / 35 |
| 6 | 784 | 757 / 0 / 27 | 763 / 21 / 0 |
| 7 | 64 | 64 / 0 / 0 | 64 / 0 / 0 |
| 8 | 1 | 1 / 0 / 0 | 1 / 0 / 0 |

GRPO B3 and P6 tie at 47.6%, or 238 correct answers each. At k = 7 the PESTO runner-up beats the Base winner on each task, so all 64 pairs favor PESTO.

[Exact records and matrices](omission.json) use Base ID first and PESTO ID second. GRPO gap fractions are in units of one unless the field specifies pp. See the [calculation](../src/omission.py) and the [B7 analysis](decomposition.md).
