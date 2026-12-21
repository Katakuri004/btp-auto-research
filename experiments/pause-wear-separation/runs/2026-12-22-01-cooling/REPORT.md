# Can cooling and settling produce the same wait response?

## Scope and provenance

**The wait test misidentified settling in 40 of the 48 campaigns where it detected cooling.** Both responses weakened from the early to the late window. A separate lagged proxy registered the expected cooling in both cases. In one case only settling affected the vibration. All observations were simulated.

This [q-0012](../../hypothesis.json) screen tests the [proposed timing correction](../../../../knowledge/reviews/paired-mechanics.md) for a single same-speed turning trace. C125–126 concern a constructed thermal state given known cutting histories. C145 concerns temperature under speed modulation and C147 the calibration of a different thermal model. They motivate a check on attribution. All parameters and thresholds below are illustrative. No inserts were machined and no temperatures measured.

The [plan](plan.json) and [independent approval](design-review.json) passed preflight at `792c98e6725fc1de01d185118aba58cbdb080a97`. The [script](cooling.py) was pinned at `90acc2e2f427dddce27ce5af9cb0dd8cbbe096c6`. From the project root run

```text
py -3.12 experiments/pause-wear-separation/runs/2026-12-22-01-cooling/cooling.py experiments/pause-wear-separation/runs/2026-12-22-01-cooling
```

Use a fresh output directory as the final argument for a separate rerun. CPython 3.12.10 and NumPy 2.5.2 on CPU took 0.551 s including CSV writes. The two files totalled 735,129 bytes. No GPU, new dependencies, private data or deviations.

## Method and quality checks

Each campaign has 16 inserts with six increasing stages of mean flank wear VB (mm). At each stage two simulated observations share the same pre-pair optical label, with one short and one long wait in random order. Exactly three stages per insert start with each wait. All probes start from the same ideal hot state before waiting. VB stays constant through each pair except in the wear-only case, which adds 0.001 mm progressively. The pre and post optical readings have independent errors within ±0.001 mm. All brackets met the 0.003 mm tolerance.

Time is in units of one probe duration T. Fit on eight inserts with waits (0.25, 1). Score four untouched inserts at (0.125, 0.75) and four others at (0.5, 2). Each ordinary least-squares fit uses both log RMS features of a single trace, one from 0.10–0.30 T and one from 0.70–0.90 T after entry. The timed fit adds only 1 − exp(−w/0.5) for the recorded wait w. Both use 96 training traces and the same 48 test traces per pattern. Neither reads a paired trace, a proxy or a held label at prediction time. All fits had full rank. No rows were excluded.

For true wait w and elapsed time x, the modelled heat deficit h is (1 − exp(−w/τ)) exp(−x/τ). The primary τ is 0.5. Settling instead contributes w/(w + 0.35) exp(−x/0.6). Each log RMS ratio to a fixed reference is twice VB in mm plus 0.30 times the window mean of the assigned response, a constant insert offset and independent bounded noise. In both cases the instrument follows the same heat deficit through idle and cut with lag 0.2 T and independent readout noise. Its value at 0.4 T can confirm a response to the wait even when heat has zero effect on vibration.

Let E and L be the long-minus-short effects in the early and late windows. The screen requires D = E − L ≥ 0.029, |L| + 0.002 ≤ 0.6(E − 0.002) and proxy contrast ≥ 0.10. These include allowances for the specified wear drift. The prediction gain G equals blind MAE minus timed MAE. At fixed fits the allowed test label error can shift G by up to 0.002 mm, so a useful gain requires G − 0.002 ≥ 0.005 mm. This bound excludes any change from retraining.

The [3,456 insert scores](insert.csv) give equal weight to each stage. The [864 campaign summaries](campaign.csv) average the four test inserts in each pattern. Each of the 48 PCG64 seeds 22001–22048 supplies a new campaign, with the same draws across cases. Match those IDs across both wait patterns before counting attribution failures. The two held groups use different inserts, so their difference cannot isolate a causal effect of changing waits.

## Results

![Mean wait effects and full ranges for cooling and settling under both held patterns](contrast.svg)

Under cooling, timing reduced average VB error by **4.66 µm** with shorter waits and **4.08 µm** with longer waits. Settling gave similar gains of 4.93 and 4.07 µm. The proxy contrasts averaged 0.3704 and 0.2541 in each mechanism. Settling passed the signature test in 40 campaigns at the longer waits and all 48 at the shorter waits.

The table shows mean effects and errors. Brackets span all 48 campaign values within a pattern. These are simulation ranges. S counts campaigns meeting the signature and U counts useful gains. D uses log RMS ratios. MAE and G are in mm.

| Response | Waits | D [min, max] | S | Blind MAE | Timed MAE | G [min, max] | U |
|---|---|---:|---:|---:|---:|---:|---:|
| Cooling | shorter | 0.0803 [0.0626, 0.1049] | 48 | 0.01129 | 0.00663 | 0.00466 [0.00177, 0.00728] | 1 |
| Cooling | longer | 0.0508 [0.0335, 0.0677] | 48 | 0.01080 | 0.00672 | 0.00408 [0.00164, 0.00605] | 0 |
| Settling | shorter | 0.0588 [0.0411, 0.0835] | 48 | 0.01173 | 0.00680 | 0.00493 [0.00265, 0.00721] | 1 |
| Settling | longer | 0.0372 [0.0199, 0.0541] | 40 | 0.01087 | 0.00680 | 0.00407 [0.00168, 0.00583] | 0 |
| No decay | shorter | 0.0017 [-0.0161, 0.0263] | 0 | 0.03210 | 0.00663 | 0.02547 [0.02311, 0.02829] | 48 |
| No decay | longer | 0.0013 [-0.0159, 0.0182] | 0 | 0.02690 | 0.00672 | 0.02018 [0.01704, 0.02274] | 48 |
| Wear only | shorter | 0.0017 [-0.0161, 0.0263] | 0 | 0.00661 | 0.00663 | -0.00002 [-0.00058, 0.00037] | 0 |
| Wear only | longer | 0.0013 [-0.0159, 0.0182] | 0 | 0.00666 | 0.00673 | -0.00007 [-0.00074, 0.00041] | 0 |
| Idle | shorter | 0.0017 [-0.0161, 0.0263] | 0 | 0.05267 | 0.05268 | -0.00001 [-0.00013, 0.00006] | 0 |
| Idle | longer | 0.0013 [-0.0159, 0.0182] | 0 | 0.05255 | 0.05257 | -0.00002 [-0.00022, 0.00009] | 0 |
| Clock shift | shorter | 0.0803 [0.0626, 0.1049] | 48 | 0.01129 | 0.00663 | 0.00466 [0.00177, 0.00728] | 1 |
| Clock shift | longer | 0.0508 [0.0335, 0.0677] | 48 | 0.01080 | 0.00672 | 0.00408 [0.00164, 0.00605] | 0 |
| Shuffled | shorter | 0.0008 [-0.0240, 0.0254] | 0 | 0.01129 | 0.01138 | -0.00009 [-0.00085, 0.00018] | 0 |
| Shuffled | longer | -0.0009 [-0.0143, 0.0181] | 0 | 0.01080 | 0.01088 | -0.00008 [-0.00090, 0.00093] | 0 |
| Fast | shorter | 0.0017 [-0.0160, 0.0264] | 0 | 0.00661 | 0.00663 | -0.00002 [-0.00059, 0.00039] | 0 |
| Fast | longer | 0.0013 [-0.0159, 0.0182] | 0 | 0.00665 | 0.00672 | -0.00007 [-0.00074, 0.00041] | 0 |
| Slow | shorter | 0.0054 [-0.0123, 0.0301] | 1 | 0.00969 | 0.00702 | 0.00266 [-0.00072, 0.00471] | 0 |
| Slow | longer | 0.0090 [-0.0083, 0.0259] | 0 | 0.01749 | 0.01125 | 0.00624 [0.00445, 0.00774] | 5 |

Without decay the entry response persists throughout both windows. Timing then improves prediction in all campaigns while the decay test always fails. Wear alone, the idle vibration control and shuffled wait labels never pass the test. Idle retains the same proxy and includes only mount and noise in vibration. The fast (τ = 0.03) and slow (τ = 5) boundaries never pass both patterns together.

Adding 0.25 T to every recorded wait preserves the two ranks and transforms the timing column by a constant scale and offset. The fitted intercept absorbs that offset. All scores agreed with the cooling case within 10⁻¹⁰. Such a clock check cannot detect this common bias. Swapping the wait labels of half the pairs per insert reduced the mean absolute magnitude of the two pattern-level D estimates below 0.001.

## Decision and next action

**Drop the thermal interpretation and its proposed correction on this evidence.** The [frozen rejection rule](plan.json) required at least 24 matched campaigns to pass both patterns under cooling and a single negative control. Settling reproduced the signature in 40. The alternative rejection rule based on consistently poor cooling gains was unmet. Neither wait pattern had any campaigns with G + 0.002 ≤ 0.001 mm. Zero campaigns passed the guarded gain test under cooling on both patterns, against 44 needed to advance.

This ambiguity applies to the chosen screen and constructed parameters. The two laws differ, and these results do not establish equivalence of their full time histories. Log and standardize pauses, and report prediction sensitivity separately. If approved, the [same-speed test](../../../same-speed-thermal-carryover/hypothesis.json) would need an independently calibrated, synchronized channel and a way to vary thermal state at matched waits while controlling settling. Physical effect sizes, feasible windows and useful margins remain UNKNOWN.
