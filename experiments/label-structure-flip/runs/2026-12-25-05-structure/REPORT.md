# Inconclusive: no harm call for structured VB label error at the primary configuration, with near-threshold rank effects from coherent shifts of the held-out residuals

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
| **combined** (anchor) | **+0.076 [0.067, 0.084]** | −2.17 [−2.28, −2.06] | unsigned decision −0.006, truncated +0.006 | **rank unresolved** |
| reader_16 (doubled) | +0.040 [0.033, 0.047] | −0.23 [−0.35, −0.10] | — | small |
| hetero_25 (doubled) | +0.002 | −0.12 | **truncated unsigned decision +0.053 [0.050, 0.056]**; others ≤ +0.026 | **truncated decision unresolved** |
| deposit_−16 (doubled) | **+0.087 [0.079, 0.095]** | **−2.96 [−3.06, −2.86]** | — | **both unresolved** |

**Outcome: inconclusive, valid.** There are no harm hits and no milder calls. One anchor metric and three doubled-arm metrics are unresolved: their intervals sit between half the threshold and the threshold. The frozen mapping therefore applies:
- **No harm claim at literature magnitudes.**
- The structures with unresolved calls become **precision targets** of the S-A measurement study: the condition-linked deposit bias, the aligned reader-plus-deposit combination, and the wear-dependent SD near the criterion.

**What carries the near-threshold effects** (corrected after result review 05):
- **Rank is moved in both folds by a coherent shift of the held-out residuals,** that is, predictions above labels by about the offset. The reviewer's independent check reports per-fold rank contrasts:

  | Arm | Fold 0 | Fold 1 |
  |---|---|---|
  | deposit_−16 | +0.087 | +0.086 |
  | combined | +0.084 | +0.067 |
  | deposit_−8 | +0.040 | +0.036 |

  The shift has two sources:
  - in fold 0, a negative test-label offset, with no slope learned;
  - in fold 1, the slope learned from the low-speed deposit.

  The combined arm adds a −8 µm reader offset.
- **Positive reader offsets are nearly inert for rank and transfer** (+0.018 and −0.10 µm at +8 µm). These were the only reader signs in the design. A reviewer-only probe at −16 µm gave +0.072 [0.063, 0.080], which is a review sensitivity, not a registered result.
- **Transfer contrasts are negative because the shape controls distort transfer more than the structured arms do.**

  | Arm | Own transfer distortion vs clean truth | Shape control |
  |---|---|---|
  | deposit_−16 | +0.39 µm | +3.35 µm |
  | combined | +0.12 µm | +2.29 µm |
  | deposit_−8 | +0.13 µm | +0.86 µm |

  So iid reasoning overstates the transfer distortion in this world.
- **The fold-1 feature-MAE contrasts agree with the pre-stated learned-slope curvature terms:** +4.27, +3.43 and +1.40 µm, against about 4, 3 and 1 µm, for deposit_−16, combined and deposit_−8.
- **Replacement decisions:** the textbook gauge-bias effects excluded from the rubric are present and large. Signed contrasts against the shape control are −0.273 (reader_8), −0.504 (reader_16), +0.116 (deposit_−8), +0.234 (deposit_−16) and +0.412 (combined).
- **The hetero_25 truncated contrast is positive by construction of the oracle window,** as method_basis (e) states. With a 4.8 µm ramp start it falls to +0.042, reported only. It stays a precision target.

**Against the Gaussian reference,** every rubric contrast is within 0.4 µm (transfer) or 0.032 (rates) of its value against the shape control. The extra effect comes from the pattern, not from the marginal shape of the error.

**Secondary configurations (reported only, not part of the outcome):**
- **Feature SD 0.01 mm:** rank reversal rises above 0.10 for deposit_−16 (+0.141) and combined (+0.121 [0.112, 0.131], wholly above 0.10, which would have been a harm hit at that configuration), and is +0.060 for deposit_−8. Why it rises was not tested.
- **Proxy constants g and c removed:** transfer reaches −3.4 µm (deposit_−16) and −2.7 µm (combined). Signs are unchanged.
- **Clean model gap:** at the primary configuration, the mean |exposure − feature| gap is 8.1 µm, and 41% of seed-folds lie below 5 µm.

Full tables: [summary](summary.json) and [contrasts](contrasts.csv).

## Decision and next action

- **Inconclusive: there is no harm call at the primary configuration (σx = 0.03 mm).** At the anchored magnitudes, no rubric metric of an anchor arm crossed its threshold against the shape-matched control.
- **This is not evidence that structure has no effect.**
  - The textbook gauge-bias replacement effects are present but were excluded from the rubric.
  - At σx = 0.01 mm the combined anchor's rank contrast clears 0.10.
- **The near-threshold rank effects come from a coherent shift of the held-out residuals.** That is a negative test-label offset (test labels reading lower than training labels, from deposits or readers), or a slope learned from condition-linked training-label bias.
- **The pre-stated learned-slope term appears in fold-1 MAE.** In this world, iid reasoning overstates transfer distortion.
- **This narrows S-A3's propagation claim.** The open questions are empirical: how large and of what sign the real train-to-test and deposit-induced VB_B offsets are in turning, and whether they depend on cutting speed.

**Limits:**
- **One constructed world:** one feature, linear ridge models, 8 visits and no reader slope. The 0.10 truth speed gain was not swept.
- **Reader offset sign:** only non-negative reader offsets were registered, and the rank effects depend on the sign.
- **Clean model gap:** rank magnitudes are tied to the constructed clean model gap. Its mean is 8.1 µm, and 41% of seed-folds lie below 5 µm.
- **Outcome category:** it is sensitive to σx.
- **Transfer contrasts against the shape control** measure how far iid reasoning mispredicts transfer, not the distortion against the truth.
- **Magnitudes are assumptions,** not measurements.
- **Decision metrics are model-free,** and truncation is an oracle window.
- **Intervals cover simulation error only.**
- **Design review 05's five non-blocking recommendations** were not applied after approval.

**Next action.** Plan the S-A3 measurement study with three precision targets and no harm claim:
1. The deposit-induced VB_B bias, measured on the same corner with terminal cleaning and an etch-only control.
2. The aligned reader-plus-deposit case, including the sign of the train-to-test reader offset.
3. The wear-dependent SD near the criterion.

**Sample sizes** come from the campaign precision planning (`knowledge/reviews/campaign-2026-12-25/RESEARCH-LOG.md`, section "S-A3 Phase 1 precision"), not from this screen:
- About 40–50 deposit-bearing corners plus about 26 etch-only corners give a 3–4 µm half-width.
- That calculation assumes an SD of 10 µm for the paired shift.

Any later propagation run should use measured magnitudes, include negative reader offsets, and sweep the truth speed gain and σx.
