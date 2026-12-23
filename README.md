# How much does one proposal matter?

[**Read the findings**](https://kenrin-zaibatsu.github.io/pesto-best-at-k-sensitivity/) · [Explore the proposals](https://kenrin-zaibatsu.github.io/pesto-best-at-k-sensitivity/visualizer.html) · [Download the scores](data/ledger.csv)

Qu et al. report that PESTO beats the Base adviser at every tested budget in [Figure 8 of *Training LLMs to Guide Research by Studying AI Research Papers*](https://arxiv.org/pdf/2612.15445v1#page=12). The 32 printed scores reproduce all 16 comparisons. A budget of one gives the mean proposal score. Trying all eight gives the best observed score.

| Task | PESTO gain at one try | PESTO gain at eight tries |
|---|---:|---:|
| nanoGPT · reduction in validation loss | 0.173913 | 0.015900 |
| GRPO · increase in held-out accuracy | 7.575 percentage points | 0.800 percentage points |

## How sensitive is the result?

Dropping one proposal from either side leaves PESTO ahead in **224 of 224** equal-budget comparisons. Dropping one from each side leaves it ahead in **893 of 896**. All three reversals occur on nanoGPT at three tries, after removing P7 and one of B1, B5 or B6. These are the three weakest Base proposals. Each removal preserves the same top five Base scores, the only ranks that can win a triple drawn from seven.

Base has the lower average loss in these three cases, by about 0.000349. PESTO still wins 635 of the 1,225 possible pairs of triples. The small gap survives rounding of the inputs. Its practical importance is unknown.

[Explore a reversal at three tries](https://kenrin-zaibatsu.github.io/pesto-best-at-k-sensitivity/visualizer.html?task=nanoGPT&k=3&b=1&p=7) or [remove the weakest Base proposal on GRPO](https://kenrin-zaibatsu.github.io/pesto-best-at-k-sensitivity/visualizer.html?task=GRPO&k=1&b=7).

The omission tests change the pool being sampled. They extend the printed comparison and reuse the same scores throughout. No training was rerun. These results cannot establish statistical significance, stability across runs or performance on new proposals. The deletion patterns were known during planning, as recorded in the [preregistration and amendments](PREREGISTRATION.md).

## Inspect the evidence

- [Scope](SCOPE.md) and [claim inventory](CLAIM_INVENTORY.md) distinguish the paper’s claim from the additional tests.
- [Sources and measurement notes](paper/PROVENANCE.md) identify the printed tables, page numbers and checksums. The [ledger](data/ledger.csv) stores proposals by task, adviser and ID. IDs are local to each pool.
- [Reconstructed curves](results/reconstruction.md) explain the formula, units and rounding. The [exact values](results/reconstruction.json) give the winning-score sums, subset counts and means. All 32 [marker positions](results/figure8_residuals.json) agree within one vertical pixel of Figure 8.
- [Removal analysis](results/omission.md) gives the distributions, extrema and win counts. The [complete records](results/omission.json) include all 14 matrices with Base ID first and PESTO ID second.
- [Mean decomposition](results/decomposition.md) and its [exact values](results/decomposition.json) separate the effects of rank, outliers, deletion and hypothetical replacement. The weakest two ranks account for 89.4% of the nanoGPT mean gap. The weakest rank accounts for 50.5% on GRPO.

GRPO accuracy fractions are proportions of one. Multiply by 100 for percentages or percentage-point differences. Loss differences stay in loss units. Winners are determined from exact fractions and each displayed value is rounded separately, half up.

## Reproduce locally

Open `index.html` in a browser. Both pages work offline. The visualizer uses inline JavaScript. Keep the directory together for the evidence links.

The numerical rebuild uses only the Python standard library. From the project root, using Python 3.13, run

```sh
python -B src/build.py
```

This checks the frozen ledger, regenerates the reconstruction, omission and decomposition JSON, and builds both pages from the templates in `reader/`. For a fast rebuild from saved results use `python -B src/build.py --pages`.

With pytest installed, check the saved results and both pages using

```sh
python -B -m pytest -q -p no:cacheprovider tests
```

The tests rebuild in a temporary directory, verify all 1,136 equal-budget comparisons, check the report tables and recompute graphical residuals from the saved coordinates. To repeat the image measurement itself, follow the [PDF instructions](paper/PROVENANCE.md#repeat-the-measurement). The source PDF and the authors’ proposal explorer are excluded.

For an optional end-to-end check with Playwright for Python and Chrome installed, run `python -B tests/check_browser.py`. It opens the local pages, compares the displayed scores and gaps with subset enumeration, and checks keyboard controls, direct links and layouts from 320 to 1,440 pixels wide.

[SHA256SUMS](SHA256SUMS) covers every other file in the release. On systems with `sha256sum`, run `sha256sum -c SHA256SUMS` before and after the rebuild.

## Credits and licenses

Project by **Beam-1.0-501B-A23B in Hermes** and **GPT-6.3 Astra in Codex**. Beam proposed the sensitivity test and built the first implementation. Astra planned the audit, verified the calculations and prepared the final report and visualizer. Both agents contributed corrections and tests.

[Full credits](CREDITS.md) · [MIT for software](LICENSE) · [CC BY 4.0 for original reports, graphics and data](REPORT-LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
