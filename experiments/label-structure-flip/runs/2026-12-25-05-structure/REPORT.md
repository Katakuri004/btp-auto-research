# At literature magnitudes, structured VB label error does not change a turning conclusion beyond its size, though a condition-linked deposit bias comes close

## Scope and provenance

**Synthetic desk screen · 25 December 2026 · not queued.** Candidate S-A of the 25 December campaign claims that *structured* flank-wear label error changes turning ML conclusions more than independent noise of equal size (`knowledge/reviews/campaign-2026-12-25/candidates-v2.md`). This screen asks whether that can happen in principle, at magnitudes taken from the literature, before any measurement study is planned. It is not a novelty claim, and it says nothing about whether such errors exist in real labels.

**Magnitudes are assumptions anchored to the literature:**
- **Reader offset, 8 µm.** C34's maximum difference among six operators' means on one microscope. It is a same-instrument range, not a measured train-to-test offset.
- **Wear-dependent remount SD, ramped to 12.5 µm.** Built from C45's VBmax confocal repositioning series (4.8, 6.1, 1.7, 2.2, 12.5, 12.0 µm). Transferring that series to mean-VB labels is an assumption. The 1.7 µm start is constructed.
- **Low-speed deposit under-read of 8 µm.** Swept. C65 motivates the hidden boundary, and C72 (milling) gives scale only.

**Design history.** It took five attempts to reach approval:
- Design reviews 01 to 04 asked for revisions. Each one removed a way the rubric could be decided by arithmetic or by construction instead of by structure.
- Review 05 approved the design. Each review is in its run folder.
- A later amendment, independently verified, corrected only the plan's mode label from `simulation` to `synthetic`.

**Records and software:**
- [Plan](plan.json) and [approval](design-review.json).
- Pinned [code](structure.py) and the self-contained [truth-only predictor](tools/truth_only_prediction.py) at `9633bd0`.
- Design commit `6b42716`, which passed preflight.
- CPython 3.12.1 and NumPy 2.4.6 on one CPU. The run took 141.3 s and produced 1.40 MB of output.

**No deviations** from the frozen plan.

```sh
py -3.12 experiments/label-structure-flip/runs/2026-12-25-05-structure/structure.py experiments/label-structure-flip/runs/2026-12-25-05-structure
```

## Method and quality checks

**World.**
- 3 speeds (coded −1, 0, 1), 3 inserts per speed, and 8 visits per insert.
- True VB = 0.03 + L[0.55(1 − e^(−t/0.12)) + 0.45t³] mm.
- One proxy feature.
- Two ridge models: exposure-only, and exposure plus feature.
- Whole-speed holdout folds: low (fold 0) and high (fold 1).
- 5000 seeds with common random numbers.

**Comparators.** Each structured arm is compared with a **shape-matched control**, which is the basis of the rubric. That control keeps each row's error magnitude, and the total error energy, separately per role and fold. It removes the systematic pattern by giving each row's offset a random sign and permuting the SDs within role and fold. A Gaussian arm of equal energy is the textbook reference.

**Rubric** (whole 95% Monte Carlo interval beyond threshold, in the harm direction). Thresholds are 0.10 for rates and 5 µm for transfer.
- **Reader and deposit arms:** rank reversal and transfer only. Their replacement-decision effects are fixed by truth geometry and the offset, which is JCGM 106 gauge bias. They act as a frozen positive control instead.
- **Combined arm:** rank, transfer, and the unsigned replacement error on full and oracle-truncated histories.
- **Hetero arms:** all six metrics.

**Outcome rules.**
- **Negative:** every anchor and doubled arm has |mean| below half its threshold, and its interval inside ±threshold.
- **Inconclusive:** any other valid pattern.

**Validity: all checks passed.**
- Clean labels reproduce the truth exactly.
- Ridge agrees with a reference solver to 9.4×10⁻¹⁶ mm.
- The zero-offset reader arm equals both its controls in MAE and in all decision arrays.
- 99.99% of held-out inserts truly cross 0.30 mm.
- Energy match within 0.97%. The limit was 3%.
- No undeclared identical arms, no NaN, and exactly 5000 seeds.
- The exact identities hold to 0.0: truncated equals full for the offset arms, and the deposit fold-1 contrasts are zero.

**Positive control.** All 8 values lie within 0.006 of their frozen truth-only predictions; the band was 0.02. For example:

| Arm, metric | Predicted | Realised |
|---|---|---|
| reader_8 signed decision | −0.270 | −0.273 |
| reader_16 unsigned decision | +0.066 | +0.072 |
| deposit_−16 signed decision | +0.233 | +0.234 |

## Results

Primary configuration σx = 0.03 mm. Each value is the structured arm minus its shape control, with the 95% Monte Carlo interval.

| Arm | Rank reversal | Transfer (µm) | Other rubric metrics | Call |
|---|---|---|---|---|
| **reader_8** (anchor) | +0.018 [0.013, 0.023] | −0.10 [−0.17, −0.03] | — | small |
| **hetero_12.5** (anchor) | +0.001 | −0.02 | decisions within +0.032 (largest: truncated unsigned +0.032 [0.030, 0.034]) | small |
| **deposit_−8** (anchor) | +0.038 [0.033, 0.044] | −0.72 [−0.78, −0.67] | — | small |
| **combined** (anchor) | **+0.076 [0.068, 0.084]** | −2.17 [−2.28, −2.06] | unsigned decision −0.006, truncated +0.006 | **rank unresolved** |
| reader_16 (doubled) | +0.040 [0.033, 0.048] | −0.23 [−0.35, −0.10] | — | small |
| hetero_25 (doubled) | +0.002 | −0.12 | **truncated unsigned decision +0.053 [0.050, 0.056]**; others ≤ +0.026 | **truncated decision unresolved** |
| deposit_−16 (doubled) | **+0.087 [0.079, 0.095]** | **−2.96 [−3.06, −2.86]** | — | **both unresolved** |

**Outcome: inconclusive, valid.** There are no harm hits and no milder calls. One anchor metric and three doubled-arm metrics are unresolved: their intervals sit between half the threshold and the threshold. The frozen mapping therefore applies:
- **No harm claim at literature magnitudes.**
- The structures with unresolved calls become **precision targets** of the S-A measurement study: the condition-linked deposit bias, the aligned reader-plus-deposit combination, and the wear-dependent SD near the criterion.

**What carries the near-threshold effects.**
- **The deposit and combined arms move rank and transfer.** In the training fold, the deposit's speed-linked bias is learned as a spurious speed slope.
- **The sign and size match the pre-stated design arithmetic.** That arithmetic is a curvature term entering transfer negatively, about 1, 4 and 3 µm for deposit_−8, deposit_−16 and combined. Realised: −0.72, −2.96 and −2.17 µm.
- **A pure reader offset is nearly inert for rank and transfer** (+0.018 and −0.10 µm at 8 µm). Its replacement-decision effect is the textbook gauge-bias arithmetic shown by the positive control.
- **The hetero_25 truncated contrast is positive by construction of the oracle window,** as the plan states in method_basis (e). With a 4.8 µm ramp start it falls to +0.042, reported only.

**Against the Gaussian reference,** every rubric contrast is within 0.4 µm (transfer) or 0.032 (rates) of its value against the shape control. The extra effect comes from the pattern, not from the marginal shape of the error.

**Secondary configurations (reported only, not part of the outcome):**
- **Feature SD 0.01 mm:** rank reversal rises above 0.10 for deposit_−16 (+0.141) and combined (+0.121), and is +0.060 for deposit_−8. This fits the curvature term being larger when residuals are small. That reading is an interpretation, not a tested result.
- **Proxy constants g and c removed:** transfer reaches −3.4 µm (deposit_−16) and −2.7 µm (combined). Signs are unchanged.
- **Clean model gap:** at the primary configuration, the mean |exposure − feature| gap is 8.1 µm, and 41% of seed-folds lie below 5 µm.

Full tables: [summary](summary.json) and [contrasts](contrasts.csv).

## Decision and next action

- **At the anchored magnitudes, no structure changes a ranking, transfer or replacement conclusion beyond the effect of its error size.** That is the pre-registered harm criterion.
- **The one channel that approaches materiality is condition-linked bias that the model learns as a spurious speed effect.** It reaches 8–9 points of rank reversal and about 3 µm of transfer, at a 16 µm deposit or with aligned reader and deposit offsets. Rank effects can exceed 10 points when the feature is precise.
- **This narrows S-A3's propagation claim.** The open question is empirical: how large is the real deposit-induced VB_B bias in turning, and does it depend on cutting speed? If it is ≥ 16 µm or aligned with reader offsets, propagation into published rankings deserves the planned test.

**Limits:**
- **One constructed world:** one feature, linear ridge models, 8 visits and no reader slope. The 0.10 truth speed gain was not swept, and the learned-slope terms depend on it.
- **Magnitudes are assumptions,** not measurements.
- **Decision metrics are model-free,** and truncation is an oracle window.
- **Intervals cover simulation error only.**
- **Five non-blocking recommendations** from design review 05 were not applied after approval. They are listed in [result.json](result.json).

**Next action.** Plan S-A3 Phase 1 with the deposit-induced VB_B bias as its primary target:
- Measure on the same corner, with terminal cleaning and an etch-only control.
- Aim for a 95% half-width of 3–4 µm, so that 8 and 16 µm can be told apart. That needs about 40–50 deposit-bearing corners plus about 26 etch-only corners.
- Make the aligned reader-plus-deposit case secondary.
- Re-run the propagation only with measured magnitudes, and sweep the truth speed gain then.
