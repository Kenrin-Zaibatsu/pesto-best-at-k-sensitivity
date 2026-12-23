# Where does the mean advantage come from?

The two worst ranks account for **89.4%** of PESTO’s mean loss advantage on nanoGPT. The worst rank alone accounts for **50.5%** of its mean accuracy advantage on GRPO. These shares describe differences between the observed score distributions. They cannot tell us which proposals either adviser would generate in a new run.

These are results for **k = 1**, when every proposal receives equal weight. At **k = 8**, the best observed scores give much smaller advantages of 0.0159 loss and 0.800 percentage point, respectively. See the [complete curves](reconstruction.md).

## The effect of GRPO proposal B7

Base’s linear token-efficiency penalty (B7) scored 0.1160, or 58 correct answers out of 500. The other seven Base scores range from 36.2% to 47.6%. PESTO’s eight scores have a mean of 45.800% throughout.

| Base pool | Base proposals | Base mean (%) | PESTO advantage (pp) |
|---|---:|---:|---:|
| Original | 8 | 38.225 | 7.575 |
| Delete B7 | 7 | 42.028571 | 3.771429 |
| Hypothetically replace B7 with Base’s next-lowest score, 36.2% | 8 | 41.300 | 4.500 |

Deleting B7 changes the sampling weights. At k = 2, for example, Base’s expected best accuracy rises from 44.164% to 44.876% as the number of possible pairs falls from 28 to 21. A budget of eight becomes unavailable.

The hypothetical replacement raises the Base mean by 3.075 percentage points while leaving every budget k ≥ 2 unchanged. Any subset containing B7 and at least one other entry already had a best score of at least 36.2%. The [ledger](../data/ledger.csv) retains the observed 11.6%.

## Contributions by rank

Sort each adviser’s eight scores from worst to best. At each rank take the difference favoring PESTO and divide by eight. The contributions sum to the mean advantage. Equal ranks indicate positions in two distributions and carry no assumption that the proposals used similar mechanisms. The tables number ranks from 1 to 8, worst first. The JSON uses indices 0 to 7 for the same order. Ranks are distinct from proposal IDs.

### nanoGPT

Subtract PESTO loss from Base loss. The worst two contributions sum to 0.155475 of the 0.1739125 total. At rank 5, Base does better, reducing the mean gap.

| Rank | Base loss | PESTO loss | Contribution (loss) | Share (%) |
|---:|---:|---:|---:|---:|
| 1 | 4.0317 | 3.3374 | 0.0867875 | 49.90 |
| 2 | 3.8230 | 3.2735 | 0.0686875 | 39.50 |
| 3 | 3.3712 | 3.2692 | 0.0127500 | 7.33 |
| 4 | 3.2991 | 3.2683 | 0.0038500 | 2.21 |
| 5 | 3.2582 | 3.2631 | −0.0006125 | −0.35 |
| 6 | 3.2543 | 3.2541 | 0.0000250 | 0.01 |
| 7 | 3.2537 | 3.2502 | 0.0004375 | 0.25 |
| 8 | 3.2532 | 3.2373 | 0.0019875 | 1.14 |

### GRPO

Subtract Base accuracy from PESTO accuracy. The worst rank contributes (42.2 − 11.6) / 8 = 3.825 percentage points out of 7.575. This comparison uses each pool’s lowest score. The replacement above instead uses the two lowest scores within Base.

| Rank | Base accuracy (%) | PESTO accuracy (%) | Contribution (pp) | Share (%) |
|---:|---:|---:|---:|---:|
| 1 | 11.6 | 42.2 | 3.825 | 50.50 |
| 2 | 36.2 | 42.4 | 0.775 | 10.23 |
| 3 | 36.4 | 44.0 | 0.950 | 12.54 |
| 4 | 40.6 | 46.6 | 0.750 | 9.90 |
| 5 | 41.6 | 47.4 | 0.725 | 9.57 |
| 6 | 44.6 | 47.6 | 0.375 | 4.95 |
| 7 | 47.2 | 47.8 | 0.075 | 0.99 |
| 8 | 47.6 | 48.4 | 0.100 | 1.32 |

Shares use unrounded contributions and can sum to slightly more or less than 100% after rounding.

## Median and tails

Base and PESTO have median losses of 3.27865 and 3.26570 on nanoGPT, and median accuracies of 41.1% and 47.0% on GRPO. To isolate the tails, subtract each adviser’s own median from each score. Compare these deviations in the same favorable direction as above. Sum the four worse-rank differences and the four better-rank differences separately and divide each sum by eight.

| Task and unit | Median gap | Worse four | Better four | Sum (mean gap) |
|---|---:|---:|---:|---:|
| nanoGPT loss | 0.01295 | 0.1656 | −0.0046375 | 0.1739125 |
| GRPO accuracy (pp) | 5.900 | 3.350 | −1.675 | 7.575 |

The [calculation](../src/decomposition.py) exports [exact fractions](decomposition.json) in source units. Display values use `_loss` for nanoGPT and `_pp` for GRPO differences.
