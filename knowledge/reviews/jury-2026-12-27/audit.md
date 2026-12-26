# Reproducibility audit for the 31-page proposal

27 December 2026 · [Jury recommendations](README.md) · [Audited revision](https://github.com/Katakuri004/btp-auto-research/tree/ea3f25f154ca770dcc01d76ecb0ffd43190013e9)

## Scope and result

**35 computations returned results. The one invalid attempt reproduced its original failure.** None of the replays changed an experiment decision. The physical effect on turning inserts remains unknown. No experimental plan, result, LaTeX source, figure, bibliography or PDF was edited. These replays are reproducibility checks on existing work. They add no independent specimens.

| Check | Finding |
|---|---|
| PDF build | Extracted the published ZIP under a new temporary path. Its standalone build reproduced all 31 A4 pages with identical `pdftotext -layout` output. This tests text and layout, without requiring identical PDF bytes. |
| Destinations | All 36 report links matched the original evidence paths at `3513b99`. The 67 unique bibliography URLs match the cited entries, including 65 DOIs and two institutional records. |
| Bibliography | The new registry run repeated [70 automatic matches in the 74-entry library](../ref-check.md). One print/online year difference, one uncited 404 and two rejected title-match suggestions for theses remain documented. |
| Literature | At the audited revision, all 67 keys have verified claim rows. For 23 keys, the ledger support is abstract-only. The other 44 have at least one full-text or reproduced row. This is a source coverage count. It does not verify every sentence in 67 original works. Selected high-risk comparisons were reopened. |
| Executions | 57 archived CSV or JSON files across 31 runs. 27 runs agreed within numerical tolerance. Four have differences described below. Four more runs have selected console values to compare. R02 has a failure record. |
| Separate implementations | All 14 existing check programs returned zero. The R15 checker writes results for comparison. [readouts.py](readouts.py) also compares them directly. These checks reuse inputs and assumptions. They are independent calculations, not external peer review. |

## Discrepancies and clarifications for the next edit

**R01, p. 20.** Nominal 30 mm is a diameter. The two lands occupy 44–58 and 62–76 mm, each 14 mm long. The layer index uses the diameter before that pass. Layer 1 to layer 4 spans three diameter changes. Subtract the first frequency from the fourth for a positive rise. The CSV column `layer_shift_hz` stores the reverse subtraction. The primary supports are rigid and 10⁶ N·m/rad. The other three stiffnesses are sensitivities.

| Model readout | Recorded | Independent rerun range |
|---|---:|---:|
| Smallest rise at 0.5 mm, primary supports (Hz) | 183.160 | 183.163–183.172 |
| Smallest rise at 0.5 mm, all five supports (Hz) | 89.410 | 89.388–89.423 |
| Largest rise at 0.5 mm (Hz) | 238.857 | 238.856–238.859 |
| Uniform beam finite element check (Hz) | 3391.77695 | 3391.77163–3391.77921 |

Largest absolute deviation among 120 modes was below 0.075 Hz across the tested reruns. The analytical check gives 3391.77467 Hz. Give relative agreement or one decimal place. The second decimal can change with the computing environment. Switching to NumPy 2.4.6 under Python 3.12.10 retained the small numerical differences. The initial 3.12.1 host was not recreated. For the softest support, the ratio of shift magnitude to initial profile separation is about 5.9. The separate transfer-matrix check also preserves the band count. These are solver checks on an idealized beam.

**R10 and R11.** Five fields in time-bounded TAR range requests changed. The scan still ended at the same limits with zero MATLAB observations. R11 differed only in local validation time. A complete inventory in R12 is the stronger finding.

**R15, pp. 1, 18–19.** Python, NumPy and runtime fields changed. All estimates in the compared tables agreed. With common seeds, the independent SVD-based implementation matched the main implementation on 3,672 shared mean and interval fields across two control types, within 2.4 × 10⁻¹⁴ absolute difference. This is a numerical consistency check under the same synthetic assumptions.

- The exposure model uses normalized visit time, its cube and speed. The second model adds the proxy. The 5,000 independent campaign seeds each contribute **two dependent speed folds**. Report intervals across campaigns.
- The combined configuration adds −8 µm to held-out labels for reader assignment and −8 µm for the low-speed group, plus wear-dependent noise. Where both offsets apply the shift is −16 µm before noise. The reader-only row in Table VIII uses the other sign.
- The 8 µm anchor is a range of means, not a signed inter-laboratory estimate. The 12.5 µm anchor comes from sensor repositioning on a clamped tool. The signed deposit shift is assumed. See [Daicu and Oancea, §4.3](https://www.mdpi.com/2073-8994/14/3/469) and [Xiang et al., §4.2](https://link.springer.com/article/10.1007/s11740-026-01468-w). The latter's detailed series includes 1.7 µm although its abstract starts at 2.2 µm.
- The −2.17 µm transfer contrast is +0.12 µm versus clean truth in the structured arm minus +2.29 µm in its matched control. It is not the observed error of an insert. The 5.3 point replacement change uses the doubled remount noise and the simulated true crossing. It is an oracle sensitivity.
- The rate harm criterion requires the entire Monte Carlo interval above 10 points. A negative study requires small results across the specified arms. The primary combined interval meets neither interpretation. The 0.01 mm proxy sensitivity cannot substitute for the preselected 0.03 mm comparison.

In the primary simulations the reader-only arm adds +8 µm. In the combined arm the −8 µm reader offset applies to both test folds. Only the low-speed fold receives the additional −8 µm deposit offset on its test rows. For the opposite fold that deposit offset enters the training labels. Preserve this distinction when describing transfer.

## Printed numbers

| Location | Recalculation and action |
|---|---|
| Table VIII, p. 19 | Changes of +1.8, +3.8, +7.6, +4.0 and +8.7 percentage points and all ten confidence limits round correctly. Label the control “randomized signs and permuted noise scales”. Include the opposite reader sign in a separate sensitivity row. |
| Table IX, p. 19 | At 230 m/min, nominal 9 parents / 147 rows give 42.14 and 24.92 µm. Matched setup SE005 / batch C2839 has 3 parents / 49 rows and gives 34.82 and 26.15 µm. Macro averages can conceal per-tool losses. |
| Table IX, held speeds | Separate SE004 / C2839 panel. Two test parents per speed, 57 rows at 130 and 13 at 300. End-time, parent-equal errors in median / time / travel order are 71.1461 / 147.4910 / 93.6305 and 56.8449 / 58.8952 / 64.1728 µm. Report both denominators. These cohorts do not share a common test set. |
| Table X, p. 22 | Recovered comparator minus paired errors of +4.490 / +2.347, +0.879 / −0.116 and +0.226 / +0.054 µm for 120 / 270 m/min. Shifted partners average the two circular shifts. The 26.8% and 27.1% refer to coefficient errors. They are not gains in wear accuracy. |
| p. 21, pair precision | For equal variances and correlation, the precision difference has the sign of (b − a)(a + b − 2ρa). At b/a = 2/3, ρ = 5/6 is equality. This is local linear algebra with common covariance, not an observed tie in MAE. |
| pp. 22–24, workload and uncertainty | Three remounts × three states = nine captures per corner. 90 for ten and 891 for 99 exclude controls, extra fields and retakes. The example design effect is 1.6, effective count 61.875 and 95% normal half-width 3.74 µm. A hypothetical SD of 30 µm instead of 15 doubles it to 7.48 µm at the same sample size. No physical SD, power or allowance is established. |
| Appendix A | 214 − 201 = 13, 201 − 199 = 2, giving D = 11 µm. Weight vector (1, −2, 1) gives variance cᵀΣc and independent, equal-variance remount term 6σ²/k. The sign of the middle coefficient requires the upper limit on W₁ in the lower bound for D. |

The checksum-verified workbook contains 687 observations and 66 distinct nonempty tool and edge combinations. The 67 listed edge archives are a release catalogue count. Report both denominators. The [source card](../../cards/schibsdat2026extradrey.md) explains what was counted. All 36 printed outcome labels matched their respective result files, including 17 positive, 11 negative, seven inconclusive and one invalid attempt.

## All 36 records

“Tables” checks recorded CSV and JSON contents, with exact labels, dimensions and row order, numerical relative tolerance 10⁻⁹ and absolute tolerance 10⁻¹⁰. “Display” checks reported values from a fresh execution where complete machine-readable tables were not archived. SVG appearance was outside this test. The check column refers to the 14 separate verification programs. The 33 recorded design/result reviews, three historical records, 36 attempts and 26 distinct hypotheses refer to different units.

| Report | Replay | Check | Interpretation at the published precision |
|---|---|---|---|
| [R01](../../../experiments/coupon-layer-compliance/runs/2026-12-25-01-layers/REPORT.md) | Numerical drift | [Yes](../../../experiments/coupon-layer-compliance/runs/2026-12-25-01-layers/independent_check.py) | Static ratios 0.0038–0.1055 over eight primary combinations. The wider span reaches 0.297. 118/120 frequencies below 5 kHz. Qualify the frequency range on p. 20. |
| [R02](../../../experiments/damping-speed-contrast/runs/2026-12-22-01-modal/REPORT.md) | Failure reproduced | — | Same assertion at modal.py line 137 before any CSV. Retain as invalid. No slope estimate. |
| [R03](../../../experiments/damping-speed-contrast/runs/2026-12-22-02-modal/REPORT.md) | Tables | [Yes](../../../experiments/damping-speed-contrast/runs/2026-12-22-02-modal/independent_check.py) | 20/20 signs correct for unequal-speed point estimates. Slope MAE 4.898–5.033 N·s/(m·mm). Feasible reversals rise from 0 to 3 to 20 as power tolerance changes from 1% to 2% to 5%. |
| [R04](../../../experiments/diameter-order-budget/runs/2026-12-12-01-feasibility/REPORT.md) | Tables | — | 3 rev/min over the illustrative diameter span needs ±19.041% allowance. The 2% limit was illustrative. |
| [R05](../../../experiments/energy-inversion/runs/2026-12-13-01-verification/REPORT.md) | Tables | — | Inverse absolute error 0.02109 mm vs 0.01050 mm for the median at one setting. |
| [R06](../../../experiments/equal-output-growth/runs/2026-12-13-01-matched-stock/REPORT.md) | Tables | — | One of four additional-wear comparisons reverses. All four compare reused histories. |
| [R07](../../../experiments/extradrey-cross-speed-coverage/runs/2026-12-11-01-coverage/REPORT.md) | Display | — | No eligible two- or three-speed group after the stated parent restrictions. 687 rows with 627 numerical labels. |
| [R08](../../../experiments/extradrey-exposure-baseline/runs/2026-12-11-01-time-only/REPORT.md) | Display | — | 230 m/min. The 9-parent and 3-parent macro means match. The time model loses to the median on 2/9 and 1/3 parents, respectively. |
| [R09](../../../experiments/extradrey-exposure-baseline/runs/2026-12-11-02-archive-alignment/REPORT.md) | Tables | — | Three candidate archives, 38 selected common-band timestamps. A ZIP reading failure does not describe file contents. |
| [R10](../../../experiments/extradrey-exposure-baseline/runs/2026-12-11-03-tar-members/REPORT.md) | Bounded reads differ | — | Time-limited ranges and bounded prefixes reveal no regular MATLAB member. Numbers of bytes and members inspected vary. |
| [R11](../../../experiments/extradrey-exposure-baseline/runs/2026-12-12-01-ct017-raw/REPORT.md) | Timer differs | — | CT017 has zero of the 11 expected paths. Elapsed validation time varies. |
| [R12](../../../experiments/extradrey-exposure-baseline/runs/2026-12-12-02-matched-inventory/REPORT.md) | Tables | — | No matched MATLAB member among 38 requested keys in the three inspected archives. No inference about other releases. |
| [R13](../../../experiments/flank-load-identifiability/runs/2026-12-21-01-load/REPORT.md) | Tables | [Yes](../../../experiments/flank-load-identifiability/runs/2026-12-21-01-load/independent_check.py) | The 1 km example requires flat 100 N total load, 0.05 mm starting width and ±0.10 drift. Terminal widths 0.125831 and 0.150000 mm imply a 12.08 µm radius. |
| [R14](../../../experiments/insert-interval-coverage/runs/2026-12-22-01-bands/REPORT.md) | Tables | [Yes](../../../experiments/insert-interval-coverage/runs/2026-12-22-01-bands/independent_check.py) | 89.60% visit vs 70.64% full-history coverage with six pooled inserts. The 19.82–19.98 point losses concern separate ±5% shifts using 9, 19 or 39 inserts. |
| [R15](../../../experiments/label-structure-flip/runs/2026-12-25-05-structure/REPORT.md) | Runtime and versions differ | [Yes](../../../experiments/label-structure-flip/runs/2026-12-25-05-structure/independent_check.py) | Combined contrast +7.55 points with signs aligned. Reversal result inconclusive under the prespecified rule. See sign sensitivity below. |
| [R16](../../../experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/REPORT.md) | Tables | [Yes](../../../experiments/label-thinning-gain/runs/2026-12-19-01-label-mask/independent_check.py) | 4/360 guarded changes for the 3,5,7 mask and 0/360 for the 2,4,6 mask. All four involve one low-speed setting. |
| [R17](../../../experiments/morphology-and-wear-label/runs/2026-12-12-01-optical-coverage/REPORT.md) | Tables | — | 11/11 CT017 end keys had both flank views and heightmap names. No matching masks. |
| [R18](../../../experiments/morphology-and-wear-label/runs/2026-12-12-02-flank-alignment/REPORT.md) | Tables | — | 11/11 passed initial checks and 0/11 passed the complete silhouette test. |
| [R19](../../../experiments/morphology-and-wear-label/runs/2026-12-12-03-datum-transfer/REPORT.md) | Tables | — | 0/11 endpoints supported both registration paths. No paired distance estimable. |
| [R20](../../../experiments/morphology-and-wear-label/runs/2026-12-12-04-pairing/REPORT.md) | Tables | — | 7/7 and 16/16 correct filename-time matches when the correct frame was present. |
| [R21](../../../experiments/morphology-and-wear-label/runs/2026-12-12-05-missing-mate/REPORT.md) | Tables | — | 0/12 and 4/30 incorrect acceptances when the true frame was removed. The four errors concern three targets. |
| [R22](../../../experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/REPORT.md) | Tables | [Yes](../../../experiments/order-mode-crossing/runs/2026-12-14-01-diameter-sweep/independent_check.py) | No common order and stiffness produced the specified extra hit in both diameter spans at the 2% screen. |
| [R23](../../../experiments/paired-label-sensitivity/runs/2026-12-12-01-gain-bounds/REPORT.md) | Tables | — | 512 midpoint passes, 242 robust to shared widths, 180 allowing 3 µm change. |
| [R24](../../../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/REPORT.md) | Tables | [Yes](../../../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/independent_check.py) | 192 primary campaigns. Interaction errors fell 26.8% and 27.1%. No 5 µm win on both comparators at both speeds. |
| [R25](../../../experiments/pause-wear-separation/runs/2026-12-22-01-cooling/REPORT.md) | Tables | [Yes](../../../experiments/pause-wear-separation/runs/2026-12-22-01-cooling/independent_check.py) | 48/48 cooling campaigns and 40/48 settling campaigns had the signature on both schedules. Timing alone is ambiguous. |
| [R26](../../../experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/REPORT.md) | Tables | — | Only CT019 clears the four-second spacing rule. Its time-only and time-plus-RPM errors are 0.03114 and 0.16104 mm. |
| [R27](../../../experiments/reference-speed-rpm/runs/2026-12-12-02-diameter/REPORT.md) | Tables | — | 687 listed RPM values match the arithmetic convention to 0.000001 rev/min. No independent tachometer test. |
| [R28](../../../experiments/second-cut-history/runs/2026-12-12-01-order-bias/REPORT.md) | Tables | — | 18/108 artificial penalty settings clear 5 µm with only 2.5 µm standalone gain. |
| [R29](../../../experiments/sensor-common-visits/runs/2026-12-21-01-availability/REPORT.md) | Tables | [Yes](../../../experiments/sensor-common-visits/runs/2026-12-21-01-availability/independent_check.py) | Losing two late visits gives 6–9 µm apparent gains to duplicate forecasts across the tested curves. |
| [R30](../../../experiments/spectral-window-length/runs/2026-12-11-01-fixed-hz/REPORT.md) | Display | — | 144 grid cells. Unequal windows give a 10.725 point maximum. Equal-duration control gives zero. |
| [R31](../../../experiments/speed-block-order/runs/2026-12-21-01-flow/REPORT.md) | Tables | [Yes](../../../experiments/speed-block-order/runs/2026-12-21-01-flow/independent_check.py) | Public comparison improves at 130 and worsens at 300 m/min. All supported signed ranges contain zero. |
| [R32](../../../experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/REPORT.md) | Tables | [Yes](../../../experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/independent_check.py) | 0.114876 minimum normalized gap for the winning short waits. 0.009173 maximum at four time constants for the primary pause geometry. |
| [R33](../../../experiments/time-or-distance/runs/2026-12-12-01-held-speed/REPORT.md) | Tables | — | Median beats both lines on each of four held-out parents. Time and travel reverse order across speeds. |
| [R34](../../../experiments/tool-group-split-audit/runs/2026-12-10-01-vicomtech/REPORT.md) | Display | — | 2,054 rows, 13 IDs and ten repetitions. Five-neighbour MAE 59.72 → 104.73 in native units. Unseen-ID median 79.36, ridge 85.59. |
| [R35](../../../experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/REPORT.md) | Tables | [Yes](../../../experiments/wear-alert-blind-interval/runs/2026-12-14-01-paired-delay/independent_check.py) | 12/15,500 ordered pairs pass all nine cases. The selected example gains 5.333 µm with a warning one interval later. |
| [R36](../../../experiments/wear-grid-offset/runs/2026-12-14-01-sampling/REPORT.md) | Tables | [Yes](../../../experiments/wear-grid-offset/runs/2026-12-14-01-sampling/independent_check.py) | Staggered sampling reduces worst missed peak by 20.0–38.4 µm in four constructed cells. A peak statistic differs from a mean. |

## Reproduce the audit

Use a trusted full clone retaining the audited commit. Run from the repository root. The [setup guide](../../../SETUP.md#reproduce-the-proposal-calculations) describes the public workbook and three checked TAR files. The cache stays local. The source ZIP builds the document. It does not contain the data and experimental scripts. A computation replay also needs the full repository, public cache and network access for R09, R10, R17 and R34.

```powershell
$review = 'knowledge/reviews/jury-2026-12-27'
$work = Join-Path ([System.IO.Path]::GetTempPath()) ('turning-review-' + [guid]::NewGuid())
$images = 'data/public/extradrey-v1/.venv/Scripts/python.exe'
py -3.12 "$review/replay.py" $work --run --checks --online --images $images
py -3.12 "$review/readouts.py" $work
```

The comparison intentionally exits nonzero for differences requiring inspection. Each flagged run has a local `differences.csv` if output fields changed. A different runtime is enough to trigger this. Run the readout checks after inspecting differences. The optional NumPy sensitivity folders are read when present. To repeat just the main comparison on existing outputs, omit `--run --checks --online --images $images`. For a smaller offline replay add `--only R01 R15 R24` to the first command and use a new work directory. The full readouts require the full replay.

**Environment.** The main reruns used CPython 3.12.10 / NumPy 2.5.2, one BLAS thread per process. Image checks used the project's isolated Python with NumPy 2.5.5, OpenCV 5.1.0 and h5py 3.16.0. R01 also ran with NumPy 2.4.6 in a temporary virtual environment under single-thread and default settings. The existing checkers read the archived evidence. The original simulation settings and durations on p. 17 agree with their run records. Wall time is host dependent.

**Release identifiers (SHA-256)**

- PDF `efb4cc437459a2f1323f36ea76133a3bf7cea723782aaf1d3a9d5b6cfd973167`
- ZIP `b7e9e85dc500175d1727364069816378625bc0710646c9e299808ba101da6db2`
- Extracted layout text `451853b39cf42dba6555e8a8ce0e3c8d98364393a0c67c3671af6875751d214a`
