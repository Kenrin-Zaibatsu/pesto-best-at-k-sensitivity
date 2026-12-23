# What the audit covers

The target is the **expected Best@k comparison** in Qu et al., Result 3, §4.1, Figure 8 (p. 12) of [arXiv:2612.15445v1](https://arxiv.org/abs/2612.15445v1). The evidence consists of four fixed pools of eight proposal scores in Tables 11 and 12. Figure 9, Table 5 and Appendix E supply cross-checks. The authors’ online explorer presents the same observations.

## Completion criteria

- Preserve the 32 printed scores and their provenance. Check all 32 points by enumeration and by winning rank, then compare them with the native chart.
- Evaluate the same budget on both sides for 16 original, 224 single-removal and 896 two-removal comparisons. Report the full distributions, exceptional cases and effects of rounding.
- Separate how often one side wins from its expected score. Explain the mean gap by rank, by median and tails, and by removing or hypothetically changing GRPO B7.
- Provide a reproducible offline calculation, a readable report and an interactive visualizer. Keep the source PDF and authors’ web materials outside the distribution.

## Limits

The omission tests change the pool of available proposals. The original paper's comparison uses all eight on each side. The three exceptional cases and the GRPO budget comparisons were visible during planning. This is a reconstruction of published scores and an additional sensitivity analysis.

No training runs, new proposals or item-level answers are available to this audit. It cannot establish run-to-run uncertainty, statistical significance, practical importance, proposal diversity, selection before execution, cost efficiency, or the paper’s broader claims. The question corpus and the RL-only model are outside the comparison.
