# How much can a measured force tell us about flank wear?

**Keep force as a predictor. Require a separate calibration before using it as the load that drives wear.** Even knowing the starting split exactly leaves two indistinguishable 100 N histories whose model widths differ by 24.17 µm after 1 km. No new inserts were measured.

![A single force reading can conceal two load paths](partition.svg)

## Scope and provenance

[q-0008](../../hypothesis.json) asks a narrower question than predicting wear from a trained multivariate model. Can a single net component and a known initial load split determine terminal width in an idealized sliding wear model? [Ståhl et al.](../../../../knowledge/cards/stahl2014archard.md) motivate checking load direction and geometry. [Koren et al.](../../../../knowledge/cards/koren1991flank.md), [Zhou et al.](../../../../knowledge/cards/zhou2003monitoring.md) and [Pashmforoush et al.](../../../../knowledge/cards/pashmforoush2024turning.md) motivate rival approaches using force and additional information. See C17, C57, C117–118 and C142. All numerical inputs here are constructed.

The [plan](plan.json) and [independent design approval](design-review.json) retain their original fingerprint. Initial base `7673ac0`, [pinned code](loads.py) `7fd1fb7`. The first assignment expired during a pause before execution. After re-claiming at `452d91b`, we verified the inputs had not changed, merged the assignment history and passed preflight at `b373723856ce9f9b54a5b945303ef697fb5f39d7`. The run folder keeps its design date. Execution was 22 December 2026 IST.

## Method and quality checks

Take a single projected reaction A in N. Assume that the flank normal load N and the chip component are collinear and nonnegative, so A = N + Fchip with N = rA. The projection of the normal load is unity. This deliberately simple model excludes friction in that direction. A uniform triangular worn section has edge length 2 mm and slope 0.10. Its lost volume is V = C W² with C = 0.10 mm and uniform width W in mm. Take dimensionless K = 10⁻⁶ and hardness H = 15,000 N/mm². With sliding length s in mm, integrate dV = K N ds / H.

$$
W_{end}=\sqrt{W_0^2+\frac{K}{HC}\sum_{j=0}^3 r_j A_j \Delta s_j}.
$$

Divide travel into equal quarters. Compare A = (100, 100, 100, 100) and (80, 100, 120, 100) N as separate profiles. Within a profile, the endpoints have **identical A at every step** and r starts at 0.25. The primary family is rⱼ = 0.25 + a j/3 for −0.10 ≤ a ≤ 0.10. The endpoints minimize and maximize width because all distances and load magnitudes are nonnegative. For any estimate from these common observations, triangle inequality makes its worst possible absolute error at least half the width span. The midpoint attains that radius. This is a worst-case bound on this model family, not an expected error or population interval.

A second exercise tests what could reduce the uncertainty **if r were constant** over the 1 km flat profile. Assume a separate, instantaneous, nondamaging response B at the same wear. Here A and B are force observations in a hypothetical calibration. No mapping from commanded probe speeds to these responses has been established. Let the chip contribution change by a fraction g and the flank contribution by h. A is exact. B/A is measured at 1 + 0.75 g₀ with error bounded by e in ratio units. Allow g to differ from g₀ by at most dg and h from zero by at most dh. The interval of compatible r values in [0.10, 0.40] satisfies

$$
|g_0(r-0.25)|\le e + (1-r)\,dg + r\,dh.
$$

This follows by intersecting the possible response range with the measurement range. The calculation uses two linear inequalities, including when g₀ is zero. A second force equation with equal sensitivities supplies no independent separation. Even an exact estimate at one time would not recover the earlier varying split.

Run from the repository root, replacing the last argument with a separate existing output folder to preserve the recorded tables.

```powershell
py -3.12 experiments/flank-load-identifiability/runs/2026-12-21-01-load/loads.py experiments/flank-load-identifiability/runs/2026-12-21-01-load
```

CPython 3.12.10, standard library only. CPU run including Python startup took 0.278 s. The CSVs totalled 143,627 bytes before Git conversion. Memory unmeasured. No GPU, sensors, licences, private files or new dependencies. The script checks nonnegative force balance, volume, bounds and exact chip subtraction. All 140 histories and 1,080 calibration cases are retained. No repeated scenario is treated as an independent experiment. The figure is an illustration drawn from the tables. No design deviations.

## Results

### A known starting split

Minimum possible worst-case absolute error in µm. Each [history](histories.csv) gives the same observed total forces for both endpoints. The headings give profile and starting width in mm.

| Travel (m) | Flat 0.05 | Flat 0.15 | Step 0.05 | Step 0.15 |
|---:|---:|---:|---:|---:|
| 250 | 5.11 | 2.55 | 5.46 | 2.72 |
| 500 | 8.03 | 4.75 | 8.57 | 5.06 |
| 1,000 | 12.08 | 8.43 | 12.90 | 8.99 |
| 2,000 | 17.69 | 14.13 | 18.88 | 15.08 |

At 1 km and 0.05 mm starting width, the flat force history permits average normal loads of 20 and 30 N. The two loss volumes are 0.001333 and 0.002000 mm³. Terminal widths are 0.125831 and 0.150000 mm. Varying the allowed final drift from 0.025 to 0.05, 0.10 and 0.15 changes the radius from 3.01 to 6.03, 12.08 and 18.22 µm. Identifying a credible drift bound matters.

All 16 primary cases exceeded 2 µm, 13 exceeded 5 µm and six exceeded 10 µm with the frozen guard. All four columns cleared 5 µm at both 1 and 2 km, satisfying the adjacent-distance rule. Every known-load and exact subtraction control had zero radius. All zero-travel widths equalled their starting values.

### Can a second response help?

[Calibration table](response.csv). Each cell below is the error radius in µm for starts 0.05 / 0.15 mm. The chip response change g₀ describes sensitivity. It is **not** a spindle speed change.

| g₀ | e = 0.005, exact sensitivities | e = 0.005, dg = dh = 0.01 |
|---:|---:|---:|
| 0 | 37.52 / 25.48 | 37.52 / 25.48 |
| 0.10 | 12.08 / 8.43 | 37.52 / 25.48 |
| 0.20 | 6.03 / 4.21 | 18.22 / 12.66 |

At e = 0.005, **none** of the four positive tested sensitivities met the 5 µm target at both starts, in any of the 12 combinations of dg = 0, 0.005, 0.01, 0.02 and dh = 0, 0.01, 0.05. Even at g₀ = 0.20 with exact sensitivities, r could range from 0.225 to 0.275. With dg = dh = 0.01 that range widened to 0.175–0.325. Negative g₀ gave the same bounds. All exact noiseless nonzero contrasts identified r = 0.25. For an additional illustration from the grid, e = 0.002 and exact sensitivities at g₀ = 0.10 gave 4.82 / 3.37 µm. This comparison does not set an instrument specification.

## Decision and next action

**Advance the ambiguity check only.** The idealized counterexample survives an exact first split. It leaves open an independently calibrated chip model, measured contact geometry, multi-axis signals or a useful empirical ML forecast. Additional observations can help when their responses are sufficiently different and calibrated. Validate force on the same held inserts as vibration. Record load projection, independent chip subtraction error, coverage and changes during probing before interpreting a fitted wear coefficient. The example does not identify a dominant wear mechanism, predict our inserts or authorize another cutting operation.
