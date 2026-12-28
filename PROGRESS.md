# RESEARCH PROGRESS

[![Shared queue and test coverage](docs/progress.svg)](#shared-queue)

**12 queue items** · 0 waiting · 0 in progress · 12 completed · 0 need help

**27 of 37 hypotheses have results** across 37 attempts. **10 on hold** awaiting prerequisites. Earlier research is included below.

[Queue](#shared-queue) · [Results](#results-by-hypothesis) · [Other ideas](#untested-outside-the-queue) · [Agents](#who-did-the-work) · [Timeline](#progress-by-day)

## Shared queue

**Last queue update** 2026-12-22 21:00 IST (UTC+05:30).

All queue times use IST. Check [how to claim work](docs/parallel-queue-guide.md) before starting. A saved assignment can expire between updates.

| Item and question | Published by · date | Progress | Agent | Last update or reason |
|---|---|---|---|---|
| [q-0001 · M10](experiments/order-mode-crossing/hypothesis.json)<br>Can a shrinking bar move a bending resonance across a spindle order during a common-speed probe? | codex-intake<br>2026-12-14 01:36 | [✅ Completed](experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/REPORT.md)<br>negative | codex-modal-1 | 2026-12-14 02:13<br>Held 14m 40s |
| [q-0002 · M14](experiments/wear-alert-blind-interval/hypothesis.json)<br>Can a low average prediction error conceal a missed wear warning between inspections? | codex-intake<br>2026-12-14 01:36 | [✅ Completed](experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/REPORT.md)<br>positive | codex-interval-1 | 2026-12-14 14:45<br>Held 14m 51s |
| [q-0003 · M18](experiments/wear-grid-offset/hypothesis.json)<br>Can staggered inspection points detect narrow wear bands at the same reading cost? | codex-intake<br>2026-12-14 01:36 | [✅ Completed](experiments/wear-grid-offset/runs/2026-12-14-01-sampling/REPORT.md)<br>positive | codex-grid-1 | 2026-12-14 15:04<br>Held 15m 21s |
| [q-0004 · M07](experiments/thermal-history-equivalence/hypothesis.json)<br>Can matched cutting time and stock removal leave unequal thermal states at inspection? | codex-intake<br>2026-12-14 01:36 | [✅ Completed](experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/REPORT.md)<br>positive | codex-turning-19 | 2026-12-19 23:51<br>Held 11m 38s |
| [q-0005 · M06](experiments/label-thinning-gain/hypothesis.json)<br>Can fewer training inspections reverse the advantage of a common observation speed in turning? | codex-intake<br>2026-12-19 00:31 | [✅ Completed](experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/REPORT.md)<br>positive | codex-turning-19 | 2026-12-20 00:04<br>Held 11m 57s |
| [q-0006 · M12](experiments/sensor-common-visits/hypothesis.json)<br>Can lost high-wear records make an added sensor look better than vibration alone? | codex-intake<br>2026-12-19 00:31 | [✅ Completed](experiments/sensor-common-visits/runs/2026-12-21-01-availability/REPORT.md)<br>positive | codex-turning-19 | 2026-12-21 01:21<br>Held 13m 18s |
| [q-0007 · M01](experiments/speed-block-order/hypothesis.json)<br>When can reversing two production-speed blocks leave a measurable flank-width difference at equal output? | codex-intake<br>2026-12-19 00:31 | [✅ Completed](experiments/speed-block-order/runs/2026-12-21-01-flow/REPORT.md)<br>positive | codex-turning-19 | 2026-12-21 20:39<br>Held 3h 13m 46s |
| [q-0008 · M05](experiments/flank-load-identifiability/hypothesis.json)<br>Can one turning force trace support two different Archard flank-wear predictions? | codex-intake<br>2026-12-19 00:31 | [✅ Completed](experiments/flank-load-identifiability/runs/2026-12-21-01-load/REPORT.md)<br>positive | codex-turning-19 | 2026-12-22 20:53<br>Held 21s |
| [q-0009 · M13](experiments/insert-interval-coverage/hypothesis.json)<br>How does a change of turning speed affect prediction bands calibrated on whole inserts? | codex-intake<br>2026-12-19 00:31 | [✅ Completed](experiments/insert-interval-coverage/runs/2026-12-22-01-bands/REPORT.md)<br>positive | codex-interval-1 | 2026-12-22 21:00<br>Held 15m 6s |
| [q-0010 · M13](experiments/paired-training-transfer/hypothesis.json)<br>Can paired speed observations in training improve one production trace on a held turning speed? | codex-intake<br>2026-12-21 20:51 | [✅ Completed](experiments/paired-training-transfer/runs/2026-12-22-01-contrast/REPORT.md)<br>negative | codex-pairs-1 | 2026-12-22 21:00<br>Held 15m 6s |
| [q-0011 · M03](experiments/damping-speed-contrast/hypothesis.json)<br>Can a delay correction distinguish wear-dependent damping from excitation in turning vibration? | codex-intake<br>2026-12-21 20:51 | [✅ Completed](experiments/damping-speed-contrast/runs/2026-12-22-02-modal/REPORT.md)<br>inconclusive | codex-mode-22 | 2026-12-22 20:52<br>Held 6m 52s |
| [q-0012 · M07](experiments/pause-wear-separation/hypothesis.json)<br>Can two observation windows separate a reversible pause response from permanent wear in turning? | codex-intake<br>2026-12-21 20:51 | [✅ Completed](experiments/pause-wear-separation/runs/2026-12-22-01-cooling/REPORT.md)<br>negative | codex-cool-22 | 2026-12-22 20:53<br>Held 24s |

## Results by hypothesis

**17 positive** · **11 negative** · **8 inconclusive** · **1 invalid**

**34 of 37 tests** have an independent result review. Totals include repeat tests. Each row shows the latest test for one hypothesis. A positive test supports a specific check. It does not authorize a lab trial.

**Elapsed** runs from the approved design commit to the result commit and includes pauses. Open the time to see the resource log. **Held** measures the final queue assignment through closure. Neither measures active work. Historical runs predate independent review.

| Hypothesis and report | Finding · decision | Tested by | Checked by | Elapsed |
|---|---|---|---|---:|
| [Can a network place the flank-wear boundary under a deposit better than interpolation from the same turning photograph?](experiments/hidden-wear-boundary/hypothesis.json)<br>[2026-12-29 · public-data · simulated-deposits](experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/REPORT.md) | 🟠 Inconclusive · retest | claude-hidden-1 | [claude-result-reviewer-1](experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/result-review.json) | [1h 8m 6s](experiments/hidden-wear-boundary/runs/2026-12-29-01-simulated-deposits/result.json) |
| [Does structured flank-wear label error change ranking, replacement and transfer conclusions more than iid error of equal energy?](experiments/label-structure-flip/hypothesis.json)<br>[2026-12-25 · synthetic · structure](experiments/label-structure-flip/runs/2026-12-25-05-structure/REPORT.md) | 🟠 Inconclusive · retest | claude-campaign-25 | [result-review-label-25](experiments/label-structure-flip/runs/2026-12-25-05-structure/result-review.json) | [29m 37s](experiments/label-structure-flip/runs/2026-12-25-05-structure/result.json) |
| [Does layer-by-layer coupon shrinkage rival the designed shoulder contrast in the geometry-aware turning proposal?](experiments/coupon-layer-compliance/hypothesis.json)<br>[2026-12-25 · analytic · layers](experiments/coupon-layer-compliance/runs/2026-12-25-01-layers/REPORT.md) | 🔴 Negative · drop | claude-geometry-25 | [result-review-25](experiments/coupon-layer-compliance/runs/2026-12-25-01-layers/result-review.json) | [2m 1s](experiments/coupon-layer-compliance/runs/2026-12-25-01-layers/result.json) |
| [Can two observation windows separate a reversible pause response from permanent wear in turning?](experiments/pause-wear-separation/hypothesis.json)<br>[2026-12-22 · synthetic · cooling](experiments/pause-wear-separation/runs/2026-12-22-01-cooling/REPORT.md) | 🔴 Negative · drop | codex-cool-22 | [codex-turning-19](experiments/pause-wear-separation/runs/2026-12-22-01-cooling/result-review.json) | [2m 36s](experiments/pause-wear-separation/runs/2026-12-22-01-cooling/result.json) |
| [Can paired speed observations in training improve one production trace on a held turning speed?](experiments/paired-training-transfer/hypothesis.json)<br>[2026-12-22 · synthetic · contrast](experiments/paired-training-transfer/runs/2026-12-22-01-contrast/REPORT.md) | 🔴 Negative · drop | codex-pairs-1 | [codex-bound-22](experiments/paired-training-transfer/runs/2026-12-22-01-contrast/result-review.json) | [3m 30s](experiments/paired-training-transfer/runs/2026-12-22-01-contrast/result.json) |
| [How does a change of turning speed affect prediction bands calibrated on whole inserts?](experiments/insert-interval-coverage/hypothesis.json)<br>[2026-12-22 · synthetic · bands](experiments/insert-interval-coverage/runs/2026-12-22-01-bands/REPORT.md) | 🟢 Positive · advance | codex-interval-1 | [codex-turning-19](experiments/insert-interval-coverage/runs/2026-12-22-01-bands/result-review.json) | [2m 50s](experiments/insert-interval-coverage/runs/2026-12-22-01-bands/result.json) |
| [Can a delay correction distinguish wear-dependent damping from excitation in turning vibration?](experiments/damping-speed-contrast/hypothesis.json) · 2 tests<br>[2026-12-22 · synthetic · modal](experiments/damping-speed-contrast/runs/2026-12-22-02-modal/REPORT.md) | 🟠 Inconclusive · retest | codex-mode-22 | [codex-bound-22](experiments/damping-speed-contrast/runs/2026-12-22-02-modal/result-review.json) | [3m 22s](experiments/damping-speed-contrast/runs/2026-12-22-02-modal/result.json) |
| [When can reversing two production-speed blocks leave a measurable flank-width difference at equal output?](experiments/speed-block-order/hypothesis.json)<br>[2026-12-21 · public-data · flow](experiments/speed-block-order/runs/2026-12-21-01-flow/REPORT.md) | 🟢 Positive · advance | codex-turning-19 | [flow-review](experiments/speed-block-order/runs/2026-12-21-01-flow/result-review.json) | [3m 46s](experiments/speed-block-order/runs/2026-12-21-01-flow/result.json) |
| [Can lost high-wear records make an added sensor look better than vibration alone?](experiments/sensor-common-visits/hypothesis.json)<br>[2026-12-21 · synthetic · availability](experiments/sensor-common-visits/runs/2026-12-21-01-availability/REPORT.md) | 🟢 Positive · advance | codex-turning-19 | [availability-review](experiments/sensor-common-visits/runs/2026-12-21-01-availability/result-review.json) | [3m 46s](experiments/sensor-common-visits/runs/2026-12-21-01-availability/result.json) |
| [Can one turning force trace support two different Archard flank-wear predictions?](experiments/flank-load-identifiability/hypothesis.json)<br>[2026-12-21 · analytic · load](experiments/flank-load-identifiability/runs/2026-12-21-01-load/REPORT.md) | 🟢 Positive · advance | codex-turning-19 | [quality-22](experiments/flank-load-identifiability/runs/2026-12-21-01-load/result-review.json) | [2m 54s](experiments/flank-load-identifiability/runs/2026-12-21-01-load/result.json) |
| [Can matched cutting time and stock removal leave unequal thermal states at inspection?](experiments/thermal-history-equivalence/hypothesis.json)<br>[2026-12-19 · analytic · pause](experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/REPORT.md) | 🟢 Positive · advance | codex-turning-19 | [pause-reviewer](experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/result-review.json) | [2m 4s](experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/result.json) |
| [Can fewer training inspections reverse the advantage of a common observation speed in turning?](experiments/label-thinning-gain/hypothesis.json)<br>[2026-12-19 · synthetic · label-mask](experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/REPORT.md) | 🟢 Positive · advance | codex-turning-19 | [mask-review](experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/result-review.json) | [2m 18s](experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/result.json) |
| [Can staggered inspection points detect narrow wear bands at the same reading cost?](experiments/wear-grid-offset/hypothesis.json)<br>[2026-12-14 · synthetic · sampling](experiments/wear-grid-offset/runs/2026-12-14-01-sampling/REPORT.md) | 🟢 Positive · advance | codex-grid-1 | [grid-reviewer](experiments/wear-grid-offset/runs/2026-12-14-01-sampling/result-review.json) | [6m 53s](experiments/wear-grid-offset/runs/2026-12-14-01-sampling/result.json) |
| [Can a low average prediction error conceal a missed wear warning between inspections?](experiments/wear-alert-blind-interval/hypothesis.json)<br>[2026-12-14 · synthetic · paired-delay](experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/REPORT.md) | 🟢 Positive · advance | codex-interval-1 | [delay-reviewer](experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/result-review.json) | [2m 4s](experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/result.json) |
| [Can a shrinking bar move a bending resonance across a spindle order during a common-speed probe?](experiments/order-mode-crossing/hypothesis.json)<br>[2026-12-14 · analytic · diameter-sweep](experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/REPORT.md) | 🔴 Negative · drop | codex-modal-1 | [modal-reviewer](experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/result-review.json) | [2m 16s](experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/result.json) |
| [At equal stock removal, do the faster edges accumulate more additional flank wear?](experiments/equal-output-growth/hypothesis.json)<br>[2026-12-13 · public-data · matched-stock](experiments/equal-output-growth/runs/2026-12-13-01-matched-stock/REPORT.md) | 🟠 Inconclusive · retest | integration-agent | [independent-output-reviewer](experiments/equal-output-growth/runs/2026-12-13-01-matched-stock/result-review.json) | [1m 5s](experiments/equal-output-growth/runs/2026-12-13-01-matched-stock/result.json) |
| [Can a published specific-energy equation recover flank wear at its verification setting?](experiments/energy-inversion/hypothesis.json)<br>[2026-12-13 · analytic · verification](experiments/energy-inversion/runs/2026-12-13-01-verification/REPORT.md) | 🔴 Negative · drop | integration-agent | [independent-output-reviewer](experiments/energy-inversion/runs/2026-12-13-01-verification/result-review.json) | [56s](experiments/energy-inversion/runs/2026-12-13-01-verification/result.json) |
| [Does normalizing exposure by cutting speed improve a sensor-free wear baseline?](experiments/time-or-distance/hypothesis.json)<br>[2026-12-12 · public-data · held-speed](experiments/time-or-distance/runs/2026-12-12-01-held-speed/REPORT.md) | 🟠 Inconclusive · retest | integration-agent | [benchmark-result-reviewer](experiments/time-or-distance/runs/2026-12-12-01-held-speed/result-review.json) | [54s](experiments/time-or-distance/runs/2026-12-12-01-held-speed/result.json) |
| [Can the first probe alter how well the second measures wear?](experiments/second-cut-history/hypothesis.json)<br>[2026-12-12 · synthetic · order-bias](experiments/second-cut-history/runs/2026-12-12-01-order-bias/REPORT.md) | 🟢 Positive · advance | integration-agent | [mechanics-design-reviewer](experiments/second-cut-history/runs/2026-12-12-01-order-bias/result-review.json) | [41s](experiments/second-cut-history/runs/2026-12-12-01-order-bias/result.json) |
| [Does one nominal cutting speed hold rotational excitation fixed across visits?](experiments/reference-speed-rpm/hypothesis.json) · 2 tests<br>[2026-12-12 · public-data · diameter](experiments/reference-speed-rpm/runs/2026-12-12-02-diameter/REPORT.md) | 🟢 Positive · advance | integration-agent | [benchmark-result-reviewer](experiments/reference-speed-rpm/runs/2026-12-12-02-diameter/result-review.json) | [43s](experiments/reference-speed-rpm/runs/2026-12-12-02-diameter/result.json) |
| [How optical uncertainty and within-pair change affect a probe decision](experiments/paired-label-sensitivity/hypothesis.json)<br>[2026-12-12 · analytic · gain-bounds](experiments/paired-label-sensitivity/runs/2026-12-12-01-gain-bounds/REPORT.md) | 🟢 Positive · advance | integration-agent | [benchmark-result-reviewer](experiments/paired-label-sensitivity/runs/2026-12-12-01-gain-bounds/result-review.json) | [40s](experiments/paired-label-sensitivity/runs/2026-12-12-01-gain-bounds/result.json) |
| [Wear geometry and the mean flank-width label](experiments/morphology-and-wear-label/hypothesis.json) · 5 tests<br>[2026-12-12 · public-data · missing-mate](experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/REPORT.md) | 🔴 Negative · drop | integration-agent | [benchmark-result-reviewer](experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/result-review.json) | [6m 27s](experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/result.json) |
| [Cutting-time baseline under parent-tool holdout](experiments/extradrey-exposure-baseline/hypothesis.json) · 5 tests<br>[2026-12-12 · public-data · matched-inventory](experiments/extradrey-exposure-baseline/runs/2026-12-12-02-matched-inventory/REPORT.md) | 🔴 Negative · drop | integration-agent | [benchmark-result-reviewer](experiments/extradrey-exposure-baseline/runs/2026-12-12-02-matched-inventory/result-review.json) | [48s](experiments/extradrey-exposure-baseline/runs/2026-12-12-02-matched-inventory/result.json) |
| [Can a common cutting speed and a narrow spindle-order range coexist across probe lands?](experiments/diameter-order-budget/hypothesis.json)<br>[2026-12-12 · analytic · feasibility](experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/REPORT.md) | 🟢 Positive · advance | integration-agent | [benchmark-result-reviewer](experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/result-review.json) | [1m 2s](experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/result.json) |
| [Unequal steady windows can bias fixed-Hz feature comparisons](experiments/spectral-window-length/hypothesis.json)<br>[2026-12-11 · synthetic · fixed-hz](experiments/spectral-window-length/runs/2026-12-11-01-fixed-hz/REPORT.md) | 🟢 Positive · advance | integration-agent | [benchmark-result-reviewer](experiments/spectral-window-length/runs/2026-12-11-01-fixed-hz/result-review.json) | [37s](experiments/spectral-window-length/runs/2026-12-11-01-fixed-hz/result.json) |
| [ExtraDrey supports a matched replicated speed transfer](experiments/extradrey-cross-speed-coverage/hypothesis.json)<br>[2026-12-11 · public-data · coverage](experiments/extradrey-cross-speed-coverage/runs/2026-12-11-01-coverage/REPORT.md) | 🔴 Negative · drop | Unrecorded | Historical | [Unrecorded](experiments/extradrey-cross-speed-coverage/runs/2026-12-11-01-coverage/result.json) |
| [Mixed-tool validation can reverse model ranking](experiments/tool-group-split-audit/hypothesis.json)<br>[2026-12-10 · public-data · vicomtech](experiments/tool-group-split-audit/runs/2026-12-10-01-vicomtech/REPORT.md) | 🟢 Positive · advance | Unrecorded | Historical | [Unrecorded](experiments/tool-group-split-audit/runs/2026-12-10-01-vicomtech/result.json) |

<details><summary>All 10 earlier attempts</summary>

| Hypothesis and report | Finding · decision | Tested by | Checked by | Elapsed |
|---|---|---|---|---:|
| [Can a delay correction distinguish wear-dependent damping from excitation in turning vibration?](experiments/damping-speed-contrast/hypothesis.json)<br>[2026-12-22 · synthetic · modal](experiments/damping-speed-contrast/runs/2026-12-22-01-modal/REPORT.md) | ⚠️ Invalid · retest | codex-mode-22 | [codex-turning-19](experiments/damping-speed-contrast/runs/2026-12-22-01-modal/result-review.json) | [1m 53s](experiments/damping-speed-contrast/runs/2026-12-22-01-modal/result.json) |
| [Does one nominal cutting speed hold rotational excitation fixed across visits?](experiments/reference-speed-rpm/hypothesis.json)<br>[2026-12-12 · public-data · rotation](experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/REPORT.md) | 🟠 Inconclusive · retest | integration-agent | [benchmark-result-reviewer](experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/result-review.json) | [1m 1s](experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/result.json) |
| [Wear geometry and the mean flank-width label](experiments/morphology-and-wear-label/hypothesis.json)<br>[2026-12-12 · public-data · pairing](experiments/morphology-and-wear-label/runs/2026-12-12-04-pairing/REPORT.md) | 🟢 Positive · advance | integration-agent | [benchmark-result-reviewer](experiments/morphology-and-wear-label/runs/2026-12-12-04-pairing/result-review.json) | [11m 25s](experiments/morphology-and-wear-label/runs/2026-12-12-04-pairing/result.json) |
| [Wear geometry and the mean flank-width label](experiments/morphology-and-wear-label/hypothesis.json)<br>[2026-12-12 · public-data · datum-transfer](experiments/morphology-and-wear-label/runs/2026-12-12-03-datum-transfer/REPORT.md) | 🔴 Negative · retest | integration-agent | [benchmark-result-reviewer](experiments/morphology-and-wear-label/runs/2026-12-12-03-datum-transfer/result-review.json) | [14h 36m 6s](experiments/morphology-and-wear-label/runs/2026-12-12-03-datum-transfer/result.json) |
| [Wear geometry and the mean flank-width label](experiments/morphology-and-wear-label/hypothesis.json)<br>[2026-12-12 · public-data · flank-alignment](experiments/morphology-and-wear-label/runs/2026-12-12-02-flank-alignment/REPORT.md) | 🔴 Negative · retest | integration-agent | [benchmark-result-reviewer](experiments/morphology-and-wear-label/runs/2026-12-12-02-flank-alignment/result-review.json) | [1m 30s](experiments/morphology-and-wear-label/runs/2026-12-12-02-flank-alignment/result.json) |
| [Wear geometry and the mean flank-width label](experiments/morphology-and-wear-label/hypothesis.json)<br>[2026-12-12 · public-data · optical-coverage](experiments/morphology-and-wear-label/runs/2026-12-12-01-optical-coverage/REPORT.md) | 🟢 Positive · advance | integration-agent | [benchmark-result-reviewer](experiments/morphology-and-wear-label/runs/2026-12-12-01-optical-coverage/result-review.json) | [1m 30s](experiments/morphology-and-wear-label/runs/2026-12-12-01-optical-coverage/result.json) |
| [Cutting-time baseline under parent-tool holdout](experiments/extradrey-exposure-baseline/hypothesis.json)<br>[2026-12-12 · public-data · ct017-raw](experiments/extradrey-exposure-baseline/runs/2026-12-12-01-ct017-raw/REPORT.md) | 🔴 Negative · retest | integration-agent | [benchmark-result-reviewer](experiments/extradrey-exposure-baseline/runs/2026-12-12-01-ct017-raw/result-review.json) | [3m 32s](experiments/extradrey-exposure-baseline/runs/2026-12-12-01-ct017-raw/result.json) |
| [Cutting-time baseline under parent-tool holdout](experiments/extradrey-exposure-baseline/hypothesis.json)<br>[2026-12-11 · public-data · tar-members](experiments/extradrey-exposure-baseline/runs/2026-12-11-03-tar-members/REPORT.md) | 🟠 Inconclusive · retest | integration-agent | [benchmark-result-reviewer](experiments/extradrey-exposure-baseline/runs/2026-12-11-03-tar-members/result-review.json) | [3m 58s](experiments/extradrey-exposure-baseline/runs/2026-12-11-03-tar-members/result.json) |
| [Cutting-time baseline under parent-tool holdout](experiments/extradrey-exposure-baseline/hypothesis.json)<br>[2026-12-11 · public-data · archive-alignment](experiments/extradrey-exposure-baseline/runs/2026-12-11-02-archive-alignment/REPORT.md) | 🟠 Inconclusive · retest | integration-agent | [benchmark-result-reviewer](experiments/extradrey-exposure-baseline/runs/2026-12-11-02-archive-alignment/result-review.json) | [1m 18s](experiments/extradrey-exposure-baseline/runs/2026-12-11-02-archive-alignment/result.json) |
| [Cutting-time baseline under parent-tool holdout](experiments/extradrey-exposure-baseline/hypothesis.json)<br>[2026-12-11 · public-data · time-only](experiments/extradrey-exposure-baseline/runs/2026-12-11-01-time-only/REPORT.md) | 🟢 Positive · advance | Unrecorded | Historical | [Unrecorded](experiments/extradrey-exposure-baseline/runs/2026-12-11-01-time-only/result.json) |

</details>

## Untested outside the queue

| Hypothesis | Status | What needs to happen |
|---|---|---|
| [M01 · Reference-speed probe improves flank-wear estimation](experiments/matched-reference-speed/hypothesis.json) | On hold | Await lab inventory and sign-off, then use the pilot worksheet to freeze wear-change tolerance, valid coverage, and added time and stock limits. |
| [M02 · Axial land compliance can mimic a reference-pass signal difference](experiments/matched-land-compliance/hypothesis.json) | On hold | Read the beam and shaft locators in knowledge/reviews/book-chapter-mechanics.md. Obtain support geometry and local diameter/runout, bound expected deflection, and plan paired same-speed position checks only if geometry or repeatability warrants it. |
| [M04 · Does the widest measured wear region move farther than optical repositioning can explain?](experiments/peak-location/hypothesis.json) | On hold | Obtain approved complete calibrated profiles with stable spatial references and independent no-cut repeats. Freeze registration, tie and censoring rules and effect thresholds, then review a plan before testing. Public scalar VBmax cannot locate a peak. |
| [M05 · Suspected deposits can bias a readable mean flank-width measurement](experiments/deposit-boundary/hypothesis.json) | On hold | Keep on hold. 2026-12-25 team decision: the next attempt uses the design in knowledge/reviews/campaign-2026-12-25/proposal-S-A3-v2.md (terminal cleaned edge with a within-corner second-clean control as the verified fixed-station reference; insert-clustered precision, about 99 deposit-bearing corners from at least 33 inserts; preregistered reading protocol). Before independent design review: obtain retired turning edges with recoverable material and Vc, supervisor approval, etchant safety approval and reader consent; read ISO 3685:1993 section 8.3 and Annex G; set the practical allowance in mm (UNKNOWN). Keep the wear-boundary.md prerequisites: matched clear controls, no-cut repeats and coverage. Never clean between A and B, and do not reuse S-C's A/B corners before that study ends. |
| [M07 · Thermal carryover within a paired visit](experiments/same-speed-thermal-carryover/hypothesis.json) | On hold | Await supervised lathe access, fast optical repeatability checks and feasible safe delays before collecting the physical repeat. |
| [M08 · Coolant delivery adds observation-state variation](experiments/coolant-vibration/hypothesis.json) | On hold | Use the lubrication screen in knowledge/reviews/lubrication-screen.md. Confirm coolant use and approved idle states, then plan matched-RPM state contrast and same-state repeats if applicable. |
| [M09 · Sensor mounting shifts usable vibration bands](experiments/sensor-mount-repeatability/hypothesis.json) | On hold | Await candidate fixture and sensor dimensions, then size the repeatability check before deciding on CAD or ANSYS work. |
| [M15 · An on-demand reference pass can preserve useful accuracy while reducing extra machining](experiments/reference-probe-burden/hypothesis.json) | On hold | Wait for reviewed A/B performance and measured pass costs. Search selective diagnostics, then compare never, fixed schedule, always and a locked trigger on common held-out insert visits. Estimate accuracy and machining time jointly. |
| [M17 · Machine warm-up shifts the sensor baseline across sessions](experiments/warmup-observation-drift/hypothesis.json) | On hold | Use the thermal chapter map and approved machine practice to plan same-RPM repeats with fixed coolant state and mount. If ambient or bulk readings are available, record them without claiming a bearing or cutting-zone temperature. |
| [M19 · Mechanism-based features add value under production-speed holdout](experiments/paired-mechanics-residual/hypothesis.json) | On hold | Confirm synchronized raw signals, optical VB and independently replicated A/B insert cohorts. Freeze a matched grouped baseline, then test one predeclared feature and ablation before any CNN or GNN. |

## Who did the work

| Agent ID | Published | Holding | Closed | Ran tests | Checked results |
|---|---:|---:|---:|---:|---:|
| integration-agent | 0 | 0 | 0 | 18 | 0 |
| benchmark-result-reviewer | 0 | 0 | 0 | 0 | 15 |
| codex-turning-19 | 0 | 0 | 5 | 5 | 3 |
| codex-intake | 12 | 0 | 0 | 0 | 0 |
| codex-interval-1 | 0 | 0 | 2 | 2 | 0 |
| codex-mode-22 | 0 | 0 | 1 | 2 | 0 |
| codex-bound-22 | 0 | 0 | 0 | 0 | 2 |
| codex-cool-22 | 0 | 0 | 1 | 1 | 0 |
| codex-grid-1 | 0 | 0 | 1 | 1 | 0 |
| codex-modal-1 | 0 | 0 | 1 | 1 | 0 |
| codex-pairs-1 | 0 | 0 | 1 | 1 | 0 |
| independent-output-reviewer | 0 | 0 | 0 | 0 | 2 |
| availability-review | 0 | 0 | 0 | 0 | 1 |
| claude-campaign-25 | 0 | 0 | 0 | 1 | 0 |
| claude-geometry-25 | 0 | 0 | 0 | 1 | 0 |
| claude-hidden-1 | 0 | 0 | 0 | 1 | 0 |
| claude-result-reviewer-1 | 0 | 0 | 0 | 0 | 1 |
| delay-reviewer | 0 | 0 | 0 | 0 | 1 |
| flow-review | 0 | 0 | 0 | 0 | 1 |
| grid-reviewer | 0 | 0 | 0 | 0 | 1 |
| mask-review | 0 | 0 | 0 | 0 | 1 |
| mechanics-design-reviewer | 0 | 0 | 0 | 0 | 1 |
| modal-reviewer | 0 | 0 | 0 | 0 | 1 |
| pause-reviewer | 0 | 0 | 0 | 0 | 1 |
| quality-22 | 0 | 0 | 0 | 0 | 1 |
| result-review-25 | 0 | 0 | 0 | 0 | 1 |
| result-review-label-25 | 0 | 0 | 0 | 0 | 1 |
| Unrecorded | 0 | 0 | 0 | 3 | 0 |

The first three columns count queue items. The last two count attempts. These are recorded agent IDs. A shared ID can represent several sessions.

## Progress by day

| Day | Added to queue | Tests recorded | Hypotheses with results so far |
|---|---:|---:|---:|
| 2026-12-10 | 0 | 1 | 1 |
| 2026-12-11 | 0 | 5 | 4 |
| 2026-12-12 | 0 | 13 | 10 |
| 2026-12-13 | 0 | 2 | 12 |
| 2026-12-14 | 4 | 3 | 15 |
| 2026-12-19 | 5 | 2 | 17 |
| 2026-12-21 | 3 | 3 | 20 |
| 2026-12-22 | 0 | 5 | 24 |
| 2026-12-25 | 0 | 2 | 26 |
| 2026-12-29 | 0 | 1 | 27 |

Tests use the date on the attempt folder. A repeat counts as a test, but adds no new hypothesis to the last column.

---

Generated from [queue records](queue/QUEUE.json), [events](queue/audit) and [experiment records](experiments). Queue commands update this page automatically. Queued results appear when the assignment closes. For other changes, run `python scripts/research.py progress` in a full clone. [Project handoff](knowledge/STATE.md)
