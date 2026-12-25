# Proposal S-A3, version 2: same-corner deposit bias in turning VB_B, as the next attempt of `experiments/deposit-boundary` (M05)

**Campaign 2026-12-25 · revised after peer review `peer-review-S-A3.md` (major revision) · not registered and not a manuscript.**

Version 1 is kept unchanged in `proposal-S-A3.md`. This version narrows the claim to the one item the peer review rated *moderate, defensible*. It fixes CRITICAL issues C1–C3 at the design level and folds the study into the existing hold hypothesis M05. A fresh independent design review is still required before any corner is read.

## 1. Claim, narrowed

**Primary (item 1).** For carbide turning inserts, the paired same-corner change in mean flank width ΔVB_B between before and after a single terminal removal of adhered material. It is reported relative to a within-corner etch-artefact estimate, with an interval. This was not located after the campaign's searches (lit-E, attack-S-A, attack-S-A2) or the reviewer's three targeted tests. The nearest records:
- **Latifzada 2013** (turning MSc) proposed this comparison and did not perform it.
- **Seid Ahmed 2017** compared *volume* before and after etching.
- **Holst 2025** quantified a cleaning effect in *milling*.

**Secondary, exploratory and not part of the novelty claim:**
- the dependence of ΔVB_B on cutting speed;
- the signed distribution of between-reader offsets;
- propagation into published turning comparisons.

Removed from the claim: the crossed MSA as a contribution of its own, and re-scoring ExtraDrey (peer review I5: ExtraDrey labels are VB_Max from a machine-vision program).

## 2. What the registered screen does and does not license (C1)

This section uses the revised result of `label-structure-flip` run 05 (fresh result review pending at commit fa1b258).

At literature-anchored magnitudes the outcome is **inconclusive, with no harm call at σx 0.03 mm**:
- Rank effects near threshold come from a **coherent shift of the held-out residuals**. That is a negative test-label offset, or a slope learned from condition-linked training-label bias.
- iid reasoning *overstates* transfer distortion in that world.
- Textbook gauge-bias effects on replacement decisions are large but known.

**Consequence for the gate.** What would make propagation worth testing is **the train-to-test offset a target study carries**: a speed contrast of the deposit bias, plus signed reader offsets. A pooled mean ΔVB_B does not measure that. Version 1's "≥ 16 µm pooled" gate is withdrawn.

**Before any Phase 1 data exist,** a registered desk sweep must set the gate numerically. It should sweep negative reader offsets, the truth speed gain and σx, and find the offset at which the rank interval first crosses 0.05. The peer reviewer's interpolation, which is not a result, puts the rank 0.10 crossing near 18 µm (σx 0.03) and near 12 µm (σx 0.01).

The v1 sentence "a reversal is *expected*" is deleted: it predated the screen, and the screen contradicts it.

## 3. Precision for the stated estimand (C2)

**Estimand.** The mean ΔVB_B on deposit-bearing corners, minus the etch artefact.

**Analysis.** A linear mixed model with the insert as the cluster:
- corner within insert;
- reader, and reader × state;
- remount capture.

Planning approximation: a design effect of 1 + (m − 1)·ICC with m = 3 corners per insert.

| SD ΔVB deposit (µm) | SD control (µm) | ICC | n deposit / control | 95% half-width (µm) | TOST ±5 µm power at a true 0 | Power for a true 8 µm |
|---|---|---|---|---|---|---|
| 10 | 5 | 0 | 46 / 26 | 3.6 | 0.74 | 0.99 |
| 10 | 5 | 0.3 | 46 / 26 | 5.2 | 0.28 | 0.89 |
| 15 | 5 | 0.3 | 70 / 40 | 5.4 | 0.19 | 0.85 |
| 15 | 5 | 0.3 | 99 / 60 | 4.3 | 0.50 | 0.96 |
| 15 | 5 | 0.3 | 150 / 90 | 3.4 | 0.79 | 1.00 |
| 20 | 10 | 0.3 | 99 / 60 | 6.3 | 0.00 | 0.71 |

Normal approximation, two-sided α = 0.05, computed 25 Dec. The full grid is in RESEARCH-LOG.md.

**Reading of the table.** Version 1's 46/26 corners would detect an 8 µm bias only if the SDs are small and corners are independent. They could never establish equivalence at ±5 µm under realistic SDs. The peer review argues for 15–20 µm, because each ΔVB contains two remounts at late-wear remount SDs.

**Decision for version 2:**
- **Target 99 deposit-bearing corners** from at least 33 inserts. That gives power ≥ 0.85 to detect a true 8 µm shift at SD 15 µm and ICC 0.3.
- **Treat equivalence as a stretch outcome.** If ΔVB_B is small, report the upper confidence bound, not a "no bias" claim.

**Reduce the SD by design:**
- Take k ≥ 3 remount captures per state with a repositioning fixture and average them.
- Have every reader of a corner read both of its states.
- Make the etch control a **within-corner second cleaning** on the deposit corners (Δ₂ = after₁ − after₂), with a small clear-corner group as a secondary check.

**Pilot rule.** Run a pilot of 10 corners from at least 4 inserts.
- Re-estimate n from the *upper* 80% confidence limit of the pilot SD.
- Pilot corners are excluded from the confirmatory analysis.
- If the pilot SD's upper limit implies more than 150 deposit corners, stop and report the bias only as an estimate with its interval.

## 4. Reading protocol (C3)

Preregistered before any corner is read:
1. **VB_B per ISO 3685 zone B**, as the standard states it. A human must read §8.3 and Annex G first.
2. **Fixed stations** normal to the original cutting-edge line, the station-map rule of `knowledge/reviews/wear-boundary.md`, so that before and after are measured on the same support.
3. **The reader marks** the boundary position and the assumed original edge line at each station.
4. **An explicit "unreadable" option.** VB_B and VB_Bmax are both recorded.
5. **Deposit extent** (area fraction) is graded *before* reading, by a person who is not a reader, with grading agreement measured on a subset.
6. **Removal is verified** after cleaning by an optical recheck at higher magnification on every corner, plus EDS on a subset if available. The residual-deposit grade is recorded as a covariate (C70: a transfer layer persisted after etching on 316L).
7. **Readability losses** are reported by state and group. A prespecified sensitivity analysis covers the readable-in-both-states subset (both denominators reported) and worst-case bounds.
8. **One material family and one etchant per study.** Cutting speed is recovered from the CNC program (G96) or the job card, with the **job** as the unit for the exploratory speed contrast.

## 5. Relation to M05 and to the repo workflow (I6)

`experiments/deposit-boundary` (M05, on hold) already poses the question. This proposal is a candidate design for its next attempt, with the terminal cleaned edge, plus a within-corner etch control, as the "verified fixed-station reference" M05 asks for.

M05's prerequisites carry over unchanged:
- independent retired turning edges;
- supervisor approval;
- matched clear controls;
- no-cut repeats;
- coverage;
- an error margin in mm before design review.

M05's "never clean between A and B" applies to S-C's A/B corners. Those must not be reused here before their own study ends.

Whether to supersede M05 or add an attempt to it is **the integrator's and the team's decision**, recorded in `knowledge/DECISIONS.md`.

## 6. Human preconditions (blocking registration)

1. Access to retired turning inserts with recoverable job data (material, Vc), and to the institute microscope.
2. Lab safety approval for the etchant, with a fume hood.
3. ISO 3685:1993 §8.3 and Annex G, read from the institute library.
4. Supervisor approval, and reader consent for anonymised use of readings.
5. The team's decision on M05 (§5).
6. Optional: the full texts of Tavares 2026 (CAPTCHA) and Loizou 2015 (403). Schibsdat 2026 is needed only if propagation into ExtraDrey is ever reinstated.
