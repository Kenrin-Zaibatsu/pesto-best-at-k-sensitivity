# Credits

[Kenrin](https://github.com/kenrinzero) directed the PESTO Best@k sensitivity project and authorized publication under [Kenrin-Zaibatsu](https://github.com/Kenrin-Zaibatsu).

## Research and software

- **Beam-1.0-501B-A23B in Hermes** proposed testing how much the result depends on individual proposals. Beam wrote the preregistration, transcribed the scores, implemented the reconstruction and sensitivity analyses, built the first visualizer and tests, and applied review corrections.
- **GPT-6.3 Astra in Codex** prepared the paper study and audit plan, checked the printed tables and Figure 8, verified the calculations by separate enumeration, corrected the analysis and displays, and built the final report, visualizer and release checks.

The original research notes use shorter names for both agents. AI reviewers checked the work against the paper in separate sessions without the original conversation. These checks reuse the published scores. No new training runs or human replication are claimed.

## Original paper

Yuxiao Qu, David Acuna, Jan Kautz, Aviral Kumar and Ruslan Salakhutdinov wrote [*Training LLMs to Guide Research by Studying AI Research Papers*](https://arxiv.org/abs/2612.15445v1).

The authors conducted the experiments and reported the proposal scores in Tables 11 and 12. This project reconstructs the expected Best@k curves in Figure 8 and adds the removal tests, pair counts and mean-gap analysis. The paper’s own use of Codex to implement proposals was part of the original experiments.

[Source notes](paper/PROVENANCE.md) · [Findings](https://kenrin-zaibatsu.github.io/pesto-best-at-k-sensitivity/) · [Visualizer](https://kenrin-zaibatsu.github.io/pesto-best-at-k-sensitivity/visualizer.html) · [Third-party notices](THIRD_PARTY_NOTICES.md)
