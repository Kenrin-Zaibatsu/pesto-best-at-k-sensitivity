# PREREGISTRATION — PESTO Best@k sensitivity

> Public rendering, 23 December 2026. Internal paths, workflow references and
> session identifiers have been removed or replaced with descriptions.
> The original dates, inputs, predictions, decision rules and both amendments
> are retained. The final amendment corrects the attribution of the omission
> check. See the [source record](paper/PROVENANCE.md#preregistration-record).

Frozen before analysis code. Amended only by dated appended entries. Date: 2026-12-21.

## 1. Source and scope

- Paper: Qu, Acuna, Kautz, Kumar, Salakhutdinov, *Training LLMs to Guide Research by Studying AI Research Papers* (PESTO), arXiv:2612.15445v1, 9 Dec 2026. PDF SHA-256 `fa3bc2b9c5f9f08b003515c5d303372e7c12daadcd6cde2256cc01832e2a7dfb`.
- Target only Result 3, §4.1 and Figure 8 (p.12). Checks: Figure 9 (p.13), Base/PESTO rows of Table 5 (p.15), Appendix E (p.36).
- Inputs: Appendix E Table 11 (p.39, nanoGPT) and Table 12 (p.40, GRPO), 8 proposals per adviser per task = 32 scores. No external dataset, API, training run or GPU.
- Out of scope: question corpus, RL-only comparison, novelty, broader research ability, repeated-run variance.

## 2. Metrics and direction

- nanoGPT: validation cross-entropy, **lower is better** (loss).
- GRPO: strict accuracy on 500 held-out MATH items at last completed checkpoint, **higher is better** (accuracy). Table 12 column labelled "Reward" — use the held-out metric per Result 3 / Appendix E.
- Check every accuracy × 500 is an integer.
- Parse whole rows; two square-root expressions wrap in Table 12.

## 3. Frozen inputs (32 scores)

nanoGPT Base ↓ / PESTO ↓; GRPO Base ↑ / PESTO ↑.

| ID | nanoGPT Base | nanoGPT PESTO | GRPO Base | GRPO PESTO |
|---:|---:|---:|---:|---:|
| 0 | 3.2537 | 3.2735 | 0.4460 | 0.4240 |
| 1 | 4.0317 | 3.3374 | 0.3620 | 0.4740 |
| 2 | 3.2543 | 3.2692 | 0.4160 | 0.4220 |
| 3 | 3.2582 | 3.2502 | 0.4760 | 0.4660 |
| 4 | 3.2532 | 3.2683 | 0.4720 | 0.4840 |
| 5 | 3.3712 | 3.2541 | 0.4060 | 0.4780 |
| 6 | 3.8230 | 3.2631 | 0.3640 | 0.4760 |
| 7 | 3.2991 | 3.2373 | 0.1160 | 0.4400 |

IDs 0–7 required in every pool. Base = Qwen3.6-27B. Each adviser generated 8 proposals from the initial code context without earlier outcomes; a fixed Codex implementer applied accepted proposals to fresh environments. IDs are local labels. Confirm bold winners visually.

Fingerprint (frozen): lines `nanoGPT,B0,3.2537`, no header, task order nanoGPT then GRPO, B then P, IDs ascending, four decimals, UTF-8 LF incl. last line. Expected SHA-256 `8e61ef6fe91583b1bdcf4c39125c98a0840573a211517e87ae69f4b17332c943`. Record discrepancies before substituting any source. Cross-check authors' web records preserving their labels separately.

## 4. Formula

For each pool, sort its n scores best first as s₁…sₙ. Break equal scores by ID so each subset counted once. Tied scores give the same objective.

`C(a,b)` = binomial coefficient, 0 if b > a.

Rank r is the best selected iff included and the other k−1 entries chosen from the n−r worse ranks:

`E(k) = Σ[r=1…n−k+1] sᵣ · C(n−r, k−1) / C(n,k)`

Uniform sampling without replacement within a fixed pool. k=1: every score counts equally (mean). k=n: best wins with certainty. The unique worst score cannot win once k≥2, but deleting its row still changes which subsets are possible.

Implementation check: two independent implementations — one enumerates all subsets taking best raw score; one uses the rank formula. Compare exact sums and denominators before formatting. Each intact pool: 255 nonempty subsets, 1020 across four pools. Subset counts by k: 8, 28, 56, 70, 56, 28, 8, 1 for k=1…8. Check endpoints, monotonic improvement within each curve, invariance to ID order, winner weights summing to 1.

## 5. PESTO advantage

- nanoGPT: Base loss − PESTO loss (positive favors PESTO).
- GRPO: PESTO accuracy − Base accuracy in percentage points (positive favors PESTO).
- Keep the two units separate. Do not subtract already-rounded labels for the gap (last digit can shift).

Precision: review targets from printed scores. Round each display independently decimal half-up. Paper's 3.4431 and 38.23% compatible with 3.44305 and 38.225%. Report strict win/tie/loss by exact arithmetic. Separately allow ±0.00005 per printed score; best operator and mean preserve max abs error, so gap moves at most 0.00010 loss or 0.010 percentage point. Flag conclusions that could change inside those bounds.

## 6. Figure 8 check

Extract embedded 2760×1005 chart on p.12. Calibrate each vertical axis to its own grid lines and horizontal axis to integer budgets. Locate Base circles and PESTO squares; use marker bounds where labels overlap (especially GRPO k=2). Save coordinates, residuals, unreadable points. Review estimates placed 32 markers within ~1.1 native pixels of calculations. Independent audit: stated two-pixel visual tolerance plus input rounding at native resolution; report residuals. This checks graphical consistency only; table calculation supplies exact values.

## 7. Predictions (pre-registered, before reproduction code)

- PESTO's curve dominates Base's at every k on both tasks (strict at all 16 task-budget comparisons; 224/224 after a single omission).
- k=8 gap small relative to mean gain (GRPO 48.40 vs 47.60 = +0.80; mean gain 45.80 vs 38.23).
- Base's curve is bimodal: one outlier at 0.116, rest 0.36–0.48; the 0.116 proposal ("linear token-efficiency penalty") drives much of the mean gap.
- Three reversals exist under simultaneous single omission, all at nanoGPT k=3: remove P7 (rotary embeddings) and B1/B5/B6. At k=3 each side has 35 triples; winning-loss totals 1,139,345 (Base) vs 1,139,467 (PESTO); means 3.25527143 vs 3.25562000; advantage −122/350000 = −0.00034857. Even ±0.00010 cannot flip the sign.
- Why exactly three: with 7 entries and 3 draws, only the best 5 ranks can win; removing any of Base's bottom 3 leaves the same top 5. No other reversals or ties.
- Removing P7 alone leaves every budget positive (stress test changes the pool, not the original claim).

## 8. Equal-budget omission battery

Single omission: for each pool omit each ID in turn; recompute complete curve k=1…7; compare with intact opponent at same k. Preserve all 32 omission records and 224 comparisons (incl. inactive IDs and ties). Summarize 8 effects per adviser/budget with individual dots, median, min, max. Check: average of 8 reduced curves at each k≤7 equals original curve (every k-subset survives exactly 8−k deletions) — use as check, not evidence of low sensitivity.

Simultaneous omission: remove one Base and one PESTO in every combination — 64 per task × 7 budgets = 896 comparisons. Separate matrix per task and budget. Never pair IDs by index. Minimum advantage at fixed k occurs when omitting best PESTO and a worst Base entry (possibly tied) — prove by comparing sorted remaining scores, then verify every cell.

GRPO three questions: original bests P4 (48.4%) and B3 (47.6%). After dropping P4, P5 wins at 47.8%. Table: 8-vs-8 k=8: 48.400/47.600/+0.800; remove P4 best-available 7-vs-8: 47.800/47.600/+0.200; remove P4 both 7: 47.800/47.550/+0.250; remove P4 and B7 both 7: 47.800/47.600/+0.200. One score step on 500 = 0.2 pp; 7-vs-8 bests differ by one net correct answer. For an adviser's 8 leave-one-out maxima/minima, original winner survives 7 times and runner-up wins once (unique best); compare to k=7 curve.

Winning more often ≠ better average: in each reversal PESTO wins 635/1225 pairs (51.84%); Base 590; no ties. Base's wins large enough in aggregate to outweigh fewer victories. Show count next to expected losses.

## 9. Mean-gain decomposition (descriptive, keep denominators visible)

GRPO: B7 (linear token penalty) scores 11.6%. Holding pool size or score order fixed:
- Original pools: mean advantage 7.575 (8 each).
- Delete Base B7: 3.771429 (Base mean 42.028571% over 7).
- Replace B7 by Base's next-lowest 36.2%: 4.500 (8 each); improves Base mean by 3.075, leaves k≥2 unchanged. Deletion changes sampling weights (can shift higher budgets). Preserve observed data; label replacements hypothetical.

By rank: sort worst→best; at each rank take signed difference / 8; sum = mean advantage. GRPO bottom rank (42.2−11.6)/8 = 3.825 (≈50.5% of total). nanoGPT two worst ranks contribute 0.155475 of 0.1739125 loss (≈89.4%). Show negative contributions too. Equal ranks describe distributions without implying corresponding mechanisms.

By center and tails: difference of medians (favorable direction) + for each rank subtract adviser's median, difference deviations same direction, sum over worse 4 and better 4 /8. Two tail terms + median difference recover mean difference. Expect median advantages 5.9 points and 0.01295 loss. Descriptive decompositions; neither identifies what the adviser would have generated instead.

## 10. Win/tie/loss counts (§7)

Cross every Base subset with every PESTO subset of equal size. Count strict PESTO wins, ties, losses separately. Denominator C(8,k)². Pools sampled uniformly; two draws independent by construction. Pair counts describe hypothetical choices from fixed proposals; highly overlapping → do not treat as independent trials for CIs.

- k=1: nanoGPT 41 wins, 0 ties, 23 losses. k=2: 499 wins in 784 draws (smaller win fraction despite better expected loss for both).
- GRPO k=1: 51 wins, 1 tie, 12 losses (retain tie at 47.6%). k=7: both tasks 64/64 (each PESTO runner-up beats corresponding Base winner).
- "All budgets" = statement about 16 expectations for two printed pools. Score sheets cannot establish probability of a fresh proposal winning, repeated training stability, search cost in GPU-hours, grader noise or diversity. Best@k assumes best realized outcome recognized after running all k. A policy picking an idea before executing asks a different question.

## 11. Failure tests

Duplicate ID, missing score, swapped directions, tied winners, constant pool, k=0, k>smaller pool. Check all 1136 equal-budget comparisons by both algorithms. A change to the unique worst score that keeps it last must change only the intact mean on its curve. Removing that row must update subset counts, available controls and report. Preserve failures; stop a failing route after three attempts.

## 12. Decision / release

Report agreement with printed figure, single-deletion robustness, simultaneous-deletion exceptions, descriptive contribution of weak scores separately. Revisit checklist, run mechanical checks. Fresh reader evaluates built result and limits on generalization. Complete mechanical checks and a fresh reader review before release. Publication requires project approval.

## 13. Exclusions / honesty ceiling

No motive language. Findings stated as incompatibilities and unsupported claims. Raw PDF and authors' data private; publish aggregates, transcriptions of printed tables, code, hashes only. UTF-8 LF for all text/CSV/JSON. Run tests before completion. Step 0 informs; it never gates — attempt the reconstruction whatever the derivation suggests.

---

## Amendment — 2026-12-21 (prior-inspection disclosure)

As documented in the 15 December 2026 plan, the three reversals and the GRPO three-question table were known from prior inspection before the reproduction code was written. They are recorded here as prior-inspection findings, not as blind predictions. An independent implementation can check them without claiming blindness, and the reconstruction was attempted regardless (Step 0 informs; it never gates). The reversals are: nanoGPT k=3, remove P7 (rotary embeddings) together with B1, B5 or B6 (gap −61/175000 = −0.00034857). The GRPO three-question values: +0.800 / +0.200 / +0.250 / +0.200 pp. All were subsequently verified by independent enumeration (see the corrected verification history below).

## Amendment — 2026-12-23 (verification history and interpretation)

The 15 December planning review also contained the full-pool curves, deletion counts, pair-count examples and decomposition targets. These were known targets when this record was frozen. The intact curves were checked by two algorithms during the original reconstruction. The next step computed the omission results, but the original single-omission export reused an incorrect value for 112 PESTO deletions. Separate subset enumeration in the later 21 December review detected that error. After correction, the exported values agreed with enumeration on all 1,136 equal-budget comparisons. The win totals and the three reversals were unchanged. The preceding amendment’s attribution to the original reconstruction and omission calculations alone was too broad.

The term “bimodal” in §7 overstates what eight observed scores establish. GRPO Base has one score at 11.6% and seven between 36.2% and 47.6%. This describes the observed pool without inferring the shape of a population distribution. In §7, the unrounded GRPO means differ by 7.575 percentage points (45.800% − 38.225%). The changes above clarify the record and leave the frozen scores, decision rules and tolerance unchanged.
