# How tightly must the probe diameters match?

## Scope and provenance

**A shared nominal cutting speed can leave the rotational reference far apart.** With an illustrative ±2% cutting-speed allowance, the 99.0–146.3 mm example cannot hold the fifth order within a single 4 s Fourier spacing. The two narrow edge ranges can. This is a geometry calculation for planning, with no cutting trials.

The [public endpoints](../../../reference-speed-rpm/runs/2026-12-12-01-rotation/rotation.json) cover 49 visits from three ExtraDrey edges at one nominal Vc of 230 m/min. The [workbook convention](../../../reference-speed-rpm/runs/2026-12-12-02-diameter/REPORT.md) uses material diameter minus twice the radial depth of 1.6 mm. The observed ranges suggested this question. The pooled case reuses the three edges. The 140 mm control is synthetic. Neither the feature order nor the tolerance represents a measured pilot limit.

## Method and quality checks

Preflight returned `197a27be8dd27e168ab31e183bb30a5b605d1c37`. Ran `python scripts/rotational_margin.py --panel experiments/reference-speed-rpm/runs/2026-12-12-01-rotation/rotation.json` with CPython 3.12.10 in 0.22 s. Only the pinned code and endpoint file were needed.

**From a frequency span to an RPM span.** Rotation order k lies at k n/60 Hz. In a T-second record a full RPM span W covers kWT/60 spacings. For at most one spacing, W = 60/(kT) is the largest allowed span. k = 5 and T = 4 s give 3 rev/min. This describes a coordinate on a frequency grid. Detectability and line separation require a signal and a window model.

**Necessary and sufficient bound.** For each cutting diameter D, write r = 1000 Vc/(π D). If a symmetric fraction e about Vc is allowed, r can vary from r(1 − e) to r(1 + e). Call the largest and smallest exact r values H and L. A common RPM band [b,b + W] must intersect each permitted interval. This requires b ≤ L(1 + e) and b + W ≥ H(1 − e). These conditions suffice for every intermediate diameter because both endpoints increase with r for 0 ≤ e < 1. Solving gives

$$e_{\min}=\max\left(0,\frac{H-L-W}{H+L}\right).$$

One steady RPM may be selected separately for each land in this ideal model. W = 0 forces one common RPM. The derivation omits quantization, tracking error, heating and stability constraints. It gives a lower bound on the allowance needed, without establishing real feasibility.

## Results

Minimum symmetric cutting-speed allowance, **percent of nominal**. Compare with ±2% only as an example. [Full-precision results](margins.json)

| Range | D (mm) | Fixed RPM | 1×, 1 s | 1×, 4 s | 5×, 1 s | 5×, 4 s |
|---|---:|---:|---:|---:|---:|---:|
| CT017 | 142.3–146.3 | 1.386 | 0.000 | 0.000 | 0.204 | 1.090 |
| CT018 | 142.0–145.2 | 1.114 | 0.000 | 0.000 | 0.000 | 0.820 |
| CT019 | 99.0–142.0 | 17.842 | 13.062 | 16.647 | 16.886 | 17.603 |
| pooled | 99.0–146.3 | 19.283 | 14.444 | 18.073 | 18.315 | 19.041 |
| Equal diameter | 140.0–140.0 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |

Reconstructed endpoints agree with all six prior RPM boundaries within 2 × 10⁻¹³ rev/min. An interval-intersection bisection using 70 iterations for each case agreed within 10⁻¹⁰ in fractional units. Every tighter span weakly increased the required allowance. All five control minima were zero. The closest of the 25 fractions was more than 0.006 from the 0.02 gate.

## Decision and next action

**Positive · advance the geometry check.** The pooled example needs at least ±19.041% at the displayed precision. CT019 alone drives the conflict among the three edge panels. It persists for the 1×, 1 s example. Matching a single diameter removes this particular constraint in the ideal model.

Before preparing stock, compare nominal reference diameters across the planned wear history, then measure actual RPM and local geometry at acquisition. Where possible keep a narrow diameter range without changing support or material history. Otherwise predeclare a rotation-referenced analysis or narrow the interpretation. Do not widen the physical speed envelope to achieve a numerical target. Bounds on tracking and the existence of a useful wear-sensitive feature remain separate pilot questions.
