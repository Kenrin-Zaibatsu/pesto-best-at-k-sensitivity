# Sources and measurement notes

Yuxiao Qu, David Acuna, Jan Kautz, Aviral Kumar and Ruslan Salakhutdinov, [*Training LLMs to Guide Research by Studying AI Research Papers*](https://arxiv.org/abs/2612.15445v1), arXiv:2612.15445v1, 9 December 2026.

The [44-page v1 PDF](https://arxiv.org/pdf/2612.15445v1) is the source of record. Its SHA-256 is `fa3bc2b9c5f9f08b003515c5d303372e7c12daadcd6cde2256cc01832e2a7dfb`. Page numbers below start at 1 on the title page. The PDF, extracted chart and authors’ proposal records are excluded from the distribution.

## What was checked

| PDF page | Evidence | Check |
|---:|---|---|
| 12 | Result 3 and Figure 8 | Four curves, one per task and adviser. Each point averages the best result over all subsets of size *k*. Best@1 is the mean and Best@8 is the best observed result. |
| 13 | Figure 9 | All 16 nanoGPT losses and all 16 GRPO accuracies agree with Tables 11 and 12 by proposal ID after converting percentages to fractions. |
| 15 | Table 5 | The GRPO means round to 38.23% for Base and 45.80% for PESTO. The respective best scores are 47.60% and 48.40%. |
| 36 | Appendix E.1 | The task definitions fix the held-out evaluations. Each adviser generated eight proposals per task from the same initial context without earlier results. |
| 39 | Table 11 | The 16 nanoGPT scores are validation cross-entropies. Lower is better. |
| 40 | Table 12 | Result 3, Figure 9 and Appendix E identify the 16 “Reward” scores as strict accuracy on 500 held-out MATH items at the last completed checkpoint. Higher is better. |

## From printed rows to the ledger

Each row of the [ledger](../data/ledger.csv) preserves a printed score to four decimals and its integer value in ten-thousandths. The key is task, adviser and zero-based proposal ID. Base denotes Qwen3.6-27B. An ID in one pool has no experimental pairing with the same ID in another. The mechanism names follow the table headings for each proposal, with spacing and dashes normalized. The wrapped square-root expressions were read within their rows. Each GRPO score times 500 is an integer.

The [score fingerprint](../data/scores_fingerprint.txt) uses one line per score, from `nanoGPT,B0,3.2537` to `GRPO,P7,0.4400`. It orders tasks nanoGPT then GRPO, advisers Base then PESTO and IDs 0 through 7. The file uses UTF-8 and LF with a final newline and no header. Its SHA-256 is `8e61ef6fe91583b1bdcf4c39125c98a0840573a211517e87ae69f4b17332c943`. The fingerprint covers keys and scores only.

The 15 December 2026 planning review also compared the [authors’ proposal explorer](https://github.com/CohenQU/pesto.github.io/blob/27e3c03c08a51bba35b20f9a07a1e780eeca8db4b2b613cf6f6e4691ccaa510c/static/interactive/proposal-explorer.html) with the printed scores. A new check on 23 December matched all 32 `score` values exactly by `task`, `model` and `proposal_id` in the embedded `PROPOSALS` array. The explorer cites Tables 10–11 for the mechanisms. The v1 PDF numbers these tables 11–12. The explorer presents the same observations a second time. No web values enter the calculation.

The explorer link fixes the revision checked on 23 December. The raw HTML file contained 51,491 bytes with SHA-256 `bb0aa08a65597a214afb972e813f8b1018f621c8340b3587602b928b66158ecf`.

## Reading Figure 8

All **32 markers** lie within two native pixels vertically of the reconstructed curves, even before the input-rounding allowance. The largest absolute vertical difference was **0.77 px** for nanoGPT Base at *k* = 4. The label over the GRPO PESTO square at *k* = 2 left all four edges measurable. Its absolute vertical difference was 0.11 px. The chart supports graphical agreement. The [exact values](../results/reconstruction.json) come from the tables.

The [measurement script](../src/verify_figure8.py) adapts the 21 December 2026 Codex figure check. A 23 December remeasurement from the frozen PDF matched that check’s 32 coordinates and signed vertical differences to eight decimal places. The [measurement record](../results/figure8_residuals.json) retains the axis inputs, marker bounds and signed residuals. The extra digits allow a calculation check and do not imply subpixel measurement accuracy.

1. Extract the 2,760 × 1,005 image on page 12 in memory. Pixel (0, 0) is the upper-left pixel center. Coordinates increase rightward and downward.
2. Fit each panel’s horizontal axis to the centers of the eight budget labels and its vertical axis to the centers of the horizontal grid lines by least squares. The clipped 50% line lacks the three-pixel core used for the other lines and is excluded.
3. Before reading the scores, locate connected solid fills for Base circles and PESTO squares. Use the midpoint of each fill’s bounding box and check its horizontal position against the budget. All 32 were readable.
4. Subtract the fitted position for each exact Best@k from the measured center. Positive `dy_px` means the marker is lower on the image. Compare the absolute vertical difference with two pixels plus the pixel equivalent of ±0.00005 per score. This gives limits of 2.11 px for loss and about 2.214 px for accuracy.

### Repeat the measurement

The ordinary tests recompute the residuals from the recorded coordinates and the frozen ledger. To check the underlying image as well, use Python with PyMuPDF and NumPy from the project root and supply a local copy of the v1 PDF.

```shell
python src/verify_figure8.py paper.pdf
```

The command verifies the PDF hash, measures the figure and compares the output byte for byte with the saved record. Add `--write` to regenerate that record after the measurement passes. The source PDF stays unchanged.

## Preregistration record

The public [preregistration](../PREREGISTRATION.md) preserves the prior-inspection disclosure and the December 23 correction. The dates describe the local record. These checksums identify the files and do not establish an independent timestamp.

| Record | SHA-256 |
|---|---|
| Local record with both dated amendments | `fde879b3f88bfb5ce528829edbd038e5d45fd9194abf15c4422e3299794c7913` |
| Public rendering | `9f400afdd29db9367248fcf5e9033474526f6decbd24a4928fcbaf3a00738911` |
