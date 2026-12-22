# How much can a turning spectrum tell us about damping?

## Scope and provenance

**Correction recovered the sign in every perturbed unequal-speed case, but the errors missed the target.** Unrestricted force spectra reproduced the same acceleration power with opposite wear slopes. Physical interpretation remains unproven.

This [simulation](plan.json) tests the [paired mechanics proposal](../../../../knowledge/reviews/paired-mechanics.md). There are no measured inserts, force calibrations, cutting trials or private records. C139–141 and C153–156 in the [claims ledger](../../../../knowledge/CLAIMS.md) motivate controls. All numerical parameters are constructed. The endpoint is the slope of B minus A damping against imposed mean VB, in N·s/(m·mm). Neither a dimensionless damping ratio nor VB prediction error is estimated.

The [first run](../2026-12-22-01-modal/result-review.json) stopped when a wider three-point delay grid omitted the true delay. The [revision](design-review.json) preserves the model, estimators and thresholds. It checks true damping in every continuous outer bound for the single-mode cases and in sampled bounds at the primary delay tolerance.

## Method and quality checks

The same 15 constructed histories recur in nine cases. Each A speed has five inserts. Each insert has five paired visits from 0.05 to 0.25 mm VB with B at 180 m/min. No exclusions. For motion proportional to exp(iωt), the dynamic stiffness and acceleration power density are

$$
Z=k-mω^2+iωd+g(1-e^{-iωτ}), \qquad Y=ω^4 S/|Z|^2 .
$$

Here $S$ is force power density in N²/Hz and $g=Kb$ in N/m. The structural mode has mass 1 kg and frequency 500 Hz. With $V$ in m/s, $b=0.001$ m and $W$ in mm, impose $d=c+(b/V)(12000+120000W)$ in N·s/m. The insert offset $c$ is fixed within each pair. Let $a=\mathrm{Re}(Z)/ω$ and $q=g\sin(ωτ)/ω$. The apparent loss is $p=\sqrt{ω^2S/Y-a^2}$. The corrected loss is $p-q$. Both estimators use the real stiffness with the read RPM to isolate the imaginary correction. Take each median across 33 exact bins at 496–504 Hz spaced by 0.25 Hz. Fit one line with an intercept per insert on direct B minus A differences.

**Stability.** For $30\le d\le100$ N·s/m, the stable quadratic $Q(s)=ms^2+ds+k+g$ has minimum magnitude on the imaginary axis of $d\sqrt{(k+g)/m-(d/(2m))^2}$. This exceeds $g=60000$ N/m even with 30 outside the radical and 100 inside. Its reciprocal is analytic in the right half-plane and vanishes at infinity, so its maximum magnitude is attained on the imaginary axis. Since the delayed term has magnitude at most $g$ in that half-plane, $Q(s)-g\exp(-sτ)$ has no unstable or marginal roots for any positive delay. The extra mode is a separate stable oscillator. Also $d>g/ω$ throughout the band, so the positive square root is unique. Quarter-cycle signs, RPM reconstruction, exact-input recovery, fixed-diameter slopes, nesting and critical brackets passed. No radicand clipped.

**Bounds.** Assume flat unit force power for point estimates. Plus and minus cases reverse both a local force tilt and RPM error. Primary bounds allow ±1% force power per bin and ±0.01% relative delay. Intersect admissible damping values across bins for each trace. Three sampled delays give attainable extrema by choosing one delay per trace. A continuous outer bound follows from $|\Delta Z|/ω\le g|\Delta τ|$. Combine trace extrema with signed regression weights. An outer bound alone crossing zero leaves the sign unresolved. These bounds carry no sampling probabilities.

[Code](modal.py) at `bd9cc27f94a06ce572e7721089fd257f23e72442`. Preflight returned `2dcf9b4f9beb93205dc14c322e315ccdf55cb620`. From the repository root run the command below with a fresh final directory for reproduction.

```sh
py -3.12 experiments/damping-speed-contrast/runs/2026-12-22-02-modal/modal.py experiments/damping-speed-contrast/runs/2026-12-22-02-modal
```

CPython 3.12.10 and NumPy 2.5.2 on CPU took 0.719 s including startup. Four tables total 170,725 bytes before Git line-ending conversion. No seed. A Windows console encoding error interrupted display of a post-run summary. The same tables were read again with an ASCII label. No simulation or criterion changed.

## Results

Each row averages five insert-level absolute slope errors. The imposed slopes are −20 at 120 m/min and +13.333 at 270 m/min. [All 135 slopes](slopes.csv) · [All 675 paired visits](visits.csv)

| A speed (m/min) | Perturbation | Apparent error | Corrected error | Correct signs | Outer bounds fixing sign |
|---:|---|---:|---:|---:|---:|
| 120 | Plus | 14.379 | 4.898 | 5/5 | 5/5 |
| 120 | Minus | 20.553 | 4.972 | 5/5 | 5/5 |
| 270 | Plus | 107.655 | 5.033 | 5/5 | 5/5 |
| 270 | Minus | 105.883 | 5.011 | 5/5 | 4/5 |

Across these 100 paired visits the mean absolute contrast error fell from 8.974 to 0.356 N·s/m. On exact flat input with changing diameter, apparent slope errors averaged 16.584 and 106.846 at the two unequal speeds. Correction removed those errors. At fixed diameter both recovered the slopes. Rotation changed systematically with VB by construction, so the benefit depends on that schedule.

**What the bounds resolve.** At ±1% force power all 20 sampled endpoint pairs retained the expected sign. For insert 5 at 270 m/min in the minus case the attainable extrema were +4.105 and +14.376. The outer interval was [−0.719, +17.658]. At ±2% power that same insert admitted a slope of −2.803. This is a feasible reversal. [All 540 bounds](bounds.csv)

![One high-speed insert admits negative slopes as the permitted force variation grows](bounds.svg)

| Power tolerance | Delay tolerance | Unequal perturbations with an opposite feasible endpoint | Outer intervals spanning zero |
|---:|---:|---:|---:|
| ±1% | ±0.01% | 0/20 | 1/20 |
| ±2% | ±0.01% | 3/20 | 9/20 |
| ±5% | ±0.01% | 20/20 | 20/20 |
| ±1% | ±0.1% | No sampled set on any of 20 | 20/20 |

All three ±2% reversals occurred at 270 m/min in the minus case, inserts 2, 4 and 5. At ±0.1% delay the endpoints and midpoint miss the imposed ±0.01% offset. The continuous range includes the true delay. Empty sampled sets cannot reject that wider model.

**Exact ambiguity.** With flat unit input and exact RPM, the first force tolerance admitting zero slope ranged from 3.202 to 3.454% at 120 m/min and 2.118 to 2.349% at 270 m/min. This calculation allows separate damping for each trace. A stronger structural example replaces the original bracket with $48000-120000W$ at fixed mount, speed and geometry. Set $S'=S|Z'|^2/|Z|^2$. All ten unequal-speed histories then have opposite slopes with identical acceleration power to within $8.89\times10^{-16}$ relative. Alternative forcing ranges from 0.593 to 1.727 N²/Hz, outside the primary band. [Fifteen equivalence checks](equivalent.csv)

**Rivals.** None of 55 prespecified null or equal-speed slopes crossed the 6.667 threshold. In separate null stresses, a second 506 Hz mode produced 7/15 false detections. The primary single-mode outer bound rejected all 15 of those histories. A B-only mounting shift of −2 to +2 N·s/m across visits produced a slope of +20 on all 15. The spectral bounds could accommodate it. An equal-speed repeat can expose this particular drift even when the spectrum fits a single mode.

## Decision and next action

**Inconclusive · retest.** Each corrected mean error was less than half its apparent comparator but above 3 and below 6.667. One primary outer interval spanned zero. No primary feasible reversal, wrong point sign or null failure met the negative rule. The ±2% and ±5% stresses diagnose sensitivity separately. No physical precision, damping mechanism or wear prediction follows.

Keep a prespecified empirical vibration feature such as log RMS and the exposure comparator in H3. Before assigning a damping meaning, obtain independent response and excitation constraints, verify actual RPM, fix the axis and mode on pilot data and challenge mount drift with equal-speed repeats. A tighter delay calculation could resolve the one loose interval. The error target would still require separate evidence.
