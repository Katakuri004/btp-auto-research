# What would justify switching the observation speed?

**Decision sheet for supervisor review · 22 December 2026.** A is a matched extra cut at production speed. B is an extra cut at a common speed. Both estimate the same **pre-pair mean flank width** in a fixed zone. The study can support a conclusion about those paired observations even if a standalone policy remains unresolved. [Proposal, pp. 1–10](research-proposal.pdf) · [Pilot worksheet](pilot-protocol.md) · [Campaign budget](turning-campaign.md#time-stock-and-cost-worksheet)

## Anchor the measurement before looking at prediction errors

1. **Fix the reference.** Record an unworn view at the same orientation as the inspection view. Locate two stable, separated reference features outside the changing region and retain a third, noncollinear feature to test repositioning independently. Use a calibrated length scale in the flank plane and verify focus, tilt and working distance. A holder feature at another depth needs an independently checked projection. If the datum cannot be recovered, keep the image for inspection and leave VB unscored.
2. **Separate sources of variation.** Repeat the reading on the same image under blinded IDs. Repeat imaging after the allowed no-cut repositioning. Include early and late wear. Preserve signed differences, the width trace at fixed lateral stations, a photo of every ambiguous case and the held-back feature residual. A physical reference of known size checks scale bias. Repeatability alone cannot detect a shared bias.
3. **Record the visit independently.** Use one insert, edge, visit and phase ID linking both sensor windows and each image. Record a common clock event and before/after status at acquisition. Hide time, speed, order and model predictions from readers. The [assignment sheet](pilot-protocol.md#prepare-the-assignment-and-image-index) reserves blind image IDs before cutting. Quarantine any ambiguous join. The [missing-image test](../experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/REPORT.md) returned four wrong matches on three target times, even though all 23 original complete sets were matched correctly.
4. **Bracket selected pilot pairs.** Record a pre-pair image, a post-pair image and the delay. A reseat introduces another uncertainty term. Compare with no-cut repeats under the same repositioning. A small before–after difference may conceal a transient between cuts. Use a separate interrupted pilot block if needed and feasible. If the inter-pass change cannot be bounded credibly, report a sensitivity curve and leave the equal-state interpretation open.
5. **Check every station.** A [transfer layer can remain at the boundary](../knowledge/cards/hoier2019transfer.md) after preparation. Freeze a numbered, equally spaced grid. Preserve partial readings, but score mean VB only for a complete pre-pair profile with an accepted reference. Keep post-pair checks separate. [Blind reader sheet](pilot-protocol.md#read-a-fixed-zone-under-blind-ids) · [Evidence review](../knowledge/reviews/wear-boundary.md)

The public [outline](../experiments/morphology-and-wear-label/runs/2026-12-12-02-flank-alignment/REPORT.md) and [reference-transfer](../experiments/morphology-and-wear-label/runs/2026-12-12-03-datum-transfer/REPORT.md) checks both failed on CT017. A matched scale bar or plausible registration cannot certify the local boundary. The [turning metrology study](../knowledge/cards/xiang2026optical.md) measured repositioning for maximum local width. Our mean-width measurement requires its own checks.

**If maximum width matters**, test [point spacing and both zone ends](pilot-protocol.md#can-the-grid-see-a-local-maximum) on retired edges. Keep the fixed primary mean and separate repeat readings. At equal reading count a wider spread can miss less wear while giving a higher apparent peak on a flat control. Check both against registered reference profiles.

## Are the histories comparable?

Log interruptions as well as total cutting time. Before scoring, compare the [last uninterrupted contact and final wait](pilot-protocol.md#match-the-recent-cutting-history) between orders and speed cohorts. If timing is confounded with speed, report which comparisons remain supported. The [model check](../experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/REPORT.md) provides no calibrated temperature or safe delay.

## Does a later warning matter?

Keep paired mean error primary. If a study level is meaningful, agree on a common decision clock, the minimum usable crossing count and a tolerable delay before main scoring. In a [constructed example](../experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/REPORT.md), the estimate with smaller average error warned a visit later. The [timing audit](study-gates.md#optional-timing-audit-for-a-missed-warning) separates early, late, absent and unresolved warnings. This exercise sets no operational limit.

## Separate the paired comparison from a single-probe decision

**Primary estimand.** At every eligible visit the two models predict the same pre-pair width. Give both models the same pre-pair exposure variables, window eligibility and tuning budget. Use identical held-out visits for A, B and the time-and-settings baseline. Record attrition before and after pairing. Keep contact length, imaging delay, machine settling and land assignment visible by order.

**Randomized order.** On each insert, block successive scheduled visits in pairs. Use a fair draw to assign AB then BA or BA then AB within each block. Prepare the schedule before observing outcomes. When either land can safely be cut first, counterbalance it separately from speed. Otherwise record the fixed position constraint. Preserve assigned and actual sequences, interrupted visits and all exclusions. Do not fill missing visits by choosing another outcome after seeing errors.

**First-position diagnostic.** On the same held-out inserts, retain predictions from the frozen pipelines for A when A is first and B when B is first. Within a complete block subtract the B-first absolute error from the A-first absolute error. Average complete blocks within insert, inserts within speed and the two speed estimates equally. Report incomplete blocks and eligible insert counts. Also report an all-available first-position comparison as a sensitivity when attrition differs by order. Differential attrition can invalidate the randomization argument. Avoid a standalone conclusion when the comparison is too sparse, changes sign, or depends on the order.

| Question | Evidence required | Claim limit |
|---|---|---|
| Which observation is better when both are taken? | Paired gain over A and exposure, with order, wear margin, stability and coverage checked at each speed | Conditional on paired histories, tested hardware and fitted models |
| Which works better first? | Preassigned first-position contrast, credible complete coverage and consistent exposure histories | First observation of a visit after prior paired history |
| Can paired training improve an A estimate? | [H3](../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/REPORT.md) missed its single-trace gain requirement under simulation. Keep it conditional on stable pilot sensitivity and a plausible margin. | The physical comparison of A versus B is still open. A second observation at prediction time needs [repeat controls](../knowledge/reviews/paired-mechanics.md#when-do-two-speeds-beat-a-repeat) and its own cost limit. |
| Should a shop adopt one policy for an insert's life? | Independently allocated trajectories using only that policy and its full burden | A separate follow-up requiring resources and approval |
| Does adding B beat passive monitoring? | Matched production signal with equivalent stable coverage and a decision-time label, including interruption and return costs | A speed switch between two extra passes cannot price the full addition |

The [order calculation](../experiments/second-cut-history/runs/2026-12-12-01-order-bias/REPORT.md) demonstrates a mechanism for a decision reversal. Randomization removes the immediate second position from the diagnostic. It cannot undo prior wear or guarantee balance in a small realized sample.

## Propagate what the optics can resolve

Use one unit throughout. With fixed predictions a and b and plausible wear interval [L,U], compute the minimum and maximum of |a−x|−|b−y| over x,y in [L,U] and |x−y| ≤ d. The [tested function](../scripts/paired_gain.py) takes (a,b,L,U,d). Its [validation grid](../experiments/paired-label-sensitivity/runs/2026-12-12-01-gain-bounds/REPORT.md) uses integer micrometres. Preserve the instrument's reporting resolution when choosing units.

- With d = 0, x and y represent one uncertain pre-pair label. Use the shared label for comparison to the exposure baseline as well.
- With d > 0, ask how an alternative interpretation allowing a different state at each probe affects the result. Specify an interval wide enough to include both states. A measured repeatability standard deviation alone is not an upper bound. Freeze an engineering allowance with a stated basis or show results across a justified range.
- Compute endpoint averages with the same weights and eligible pairs as the primary gain. Correlated errors can make the envelope conservative. It covers the selected label scenarios conditional on fixed predictions. Report between-insert sensitivity separately. Never treat this envelope as a confidence interval for model performance.

## Record before the main experiment

| Quantity | Evidence or units | Agreed value |
|---|---|---|
| Zone limits, station map and allowed independent datum residual | Calibrated profile and no-cut repeats, mm | UNKNOWN |
| Visibility and reader disagreement rules, minimum complete profiles per speed and order | [Fixed-zone audit](../knowledge/reviews/wear-boundary.md), no-cut repeats and pilot yield | UNKNOWN |
| Optical envelope at each approved wear stage | Blinded rereads, scale check and reimaging, mm | UNKNOWN |
| Within-pair change allowance and eligibility exclusions | Pilot brackets, uncertainty and time history, mm | UNKNOWN |
| Minimum useful gains over A and over exposure | Value to a defined wear decision, mm | UNKNOWN |
| Minimum eligible inserts and complete blocks at each speed | Pilot yield and available machining budget | UNKNOWN |
| Time, stock and wear caps for speed switch and for added sensing | Seconds, mm³ and mm respectively | UNKNOWN |
| Optional sparse training arm | Maximum acceptable increase in MAE in mm at either speed and minimum worthwhile reading time saved | UNKNOWN |
| Optional sensor arm | [Minimum paired coverage](turning-campaign.md#how-to-judge-an-extra-sensor) by insert, speed and wear stage, useful gain with vibration fallback (mm), time to detect a missing signal, setup time and cost (INR) | UNKNOWN |
| Paired training (secondary) | Minimum A-only prediction gain (mm), repeat spread (N·s/m or log RMS), bounds for excitation, modal isolation and actual RPM, acceptable wait sensitivity and training burden | UNKNOWN |

The proposed adoption rule requires the agreed gains over A and the exposure model, an improvement over the training median and compliance with resource limits at both speeds. Report the [time and distance checks](pilot-protocol.md#freeze-sensor-free-controls-before-scoring) separately. Report inconclusive evidence when a plausible label envelope crosses a useful margin. Keep the controlled study even if standalone deployment remains an open question. The team owns the final gates and physical authorization.

## Before stock is ordered

Record the proposed reference circle on a sketch. Agree the acceptable cutting-speed deviation, useful frequency or order range, available steady time and local diameter range **across** visits. Compare them with the [geometric check](pilot-protocol.md#check-the-geometry-across-visits-before-allocating-stock) before preparing the paired lands. Recheck actual RPM once the apparatus is available.

**Which peak could bias the comparison?** Record a repeatable rotation harmonic and the nearest structural peak, if present. Use the [diameter and mode check](pilot-protocol.md#check-whether-an-observed-order-can-reach-a-structural-peak) only when the assumptions hold. Agree whether to compare the same held-out visits with and without the affected band. Record extra measurement time. The [calculation](../experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/REPORT.md) gives no basis for a compulsory modal test on every bar.

The proposed nine main inserts and six to ten visits per insert imply **54–90 paired visits and 108–180 diagnostic engagements** at complete coverage. Include a pre-pair image for every visit. Count pilot repeats, repositioning checks, additional images, passive windows and interruptions separately. These are planned observations on nine independent insert histories. A practical target requires a stock and time estimate from the pilot.

The [campaign worksheet](turning-campaign.md) separates occupied lathe hours from offline reading time. Approve a full optical reference set first. Test reduced schedules retrospectively on training inserts only. Optional channel failures must leave the primary vibration comparison intact. No reversal of production speeds on a main insert is proposed.
