# Third-party notices

## Paper and proposal scores

Yuxiao Qu, David Acuna, Jan Kautz, Aviral Kumar and Ruslan Salakhutdinov,
[*Training LLMs to Guide Research by Studying AI Research Papers*](https://arxiv.org/abs/2612.15445v1),
arXiv:2612.15445v1 (2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The author order follows the title page of the [v1 PDF](https://arxiv.org/pdf/2612.15445v1).

The [ledger](data/ledger.csv) transcribes the scores and short proposal titles from
Tables 11–12 on pages 39–40. We normalized spacing and dashes, assigned the
task and adviser labels, and recorded each score as a decimal and an integer.
The charts redraw Figure 8 from the printed scores. The marker coordinates
are measurements of the original chart. The sensitivity tests, pair counts
and decompositions were computed for this project.

The [authors’ interactive proposal explorer](https://github.com/CohenQU/pesto.github.io/blob/27e3c03c08a51bba35b20f9a07a1e780eeca8db4b2b613cf6f6e4691ccaa510c/static/interactive/proposal-explorer.html)
was used to check the transcription. The paper PDF, embedded figure image
and explorer source are excluded. See the [source record](paper/PROVENANCE.md).

## Software

The offline rebuild uses the Python standard library. The test and optional
measurement tools use pytest, Playwright, Chrome, NumPy and PyMuPDF installed
separately under their respective terms.

For this project’s contributions, see [credits](CREDITS.md),
[software license](LICENSE) and [report license](REPORT-LICENSE).
