# When does a changing bar diameter alter a vibration warning?

## Scope and provenance

**The strongest candidate changed the decision in one of the two narrow ranges.** The proposed rule required it to change both with a buffer. We therefore drop that stronger claim. The useful pilot question is whether a measured order is even close enough to warrant another structural check.

This is an analytical test, with zero physical replicates and no wear readings. [Li et al.](https://www.mdpi.com/2076-3417/13/23/12611) provide the shaft scale, starting RPM and model support cases. They used fixed RPM. We imposed constant surface speed on a uniform shaft with no axial preload. CT017, CT018 and CT019 below denote **fractional diameter spans only** from [previously checked public endpoints](../../../reference-speed-rpm/runs/2026-12-12-01-rotation/rotation.json). No mode was measured on those tools. [Inputs and derivation](basis.md) · [Plan](plan.json) · [Design review](design-review.json)

## Method and quality checks

For a spindle order, the frequency is the rotation rate in revolutions per second times an integer. Measure its closest approach to a structural peak as a fraction of the peak frequency. Flag an approach within 2%. Compare a fixed peak with a moving first bending mode that starts at exactly the same frequency. A buffered extra flag requires the fixed case to stay at least 2.5% away while the moving case gets within 1.5%. These are illustrative tolerances.

We searched 48 integer orders at each of four support stiffnesses. For each pair, the margin is the lesser of fixed separation minus 2% and 2% minus moving separation. Take the worse margin across the two narrow ranges, then the best of those 192 scores. This tests existence. The two spans are nested. No independent statistical replication follows.

All 960 trajectories were retained. Six RPM endpoints reconstructed within 10⁻⁸ rev/min. Root residual, free-tip scaling, equal-diameter identity, sampling limit, 65-point monotonicity and envelope checks passed. Continuous closest approaches use the endpoint proof in [basis.md](basis.md). Intermediate diameters may be skipped in practice.

Preflight returned `642c77fd709df8eefbced3b2df38f301bc8f232c`. The pinned [solver](../../../../scripts/order_mode.py) ran under CPython 3.12.10 in 0.232 s including startup, on CPU with no seed or extra packages. Reproduce from the repository root with a fresh output directory.

```sh
python scripts/order_mode.py --out modal-replay
```

## Results

![Closest approach of the 19th order to the moving and fixed peaks in two narrow cases](comparison.svg)

The best pair was the **19th order at 100 kN/m**. Its model peak starts at 358.708 Hz. At the CT018 ratio the fixed separation is 2.50924% and the moving separation 0.87273%. At the CT017 ratio the fixed case already reaches 1.97776% and the moving case reaches zero. The best shared margin is **−0.000222357** in ratio units (−0.02224 percentage point). The positive threshold is +0.005, the negative boundary zero. The planned numerical sensitivity of ±0.000001 requires independent confirmation. Physical uncertainty remains unknown.

**At the 2% band** each row represents 192 linked calculations. Added and removed flags compare the moving mode with the fixed one. The final column counts flags from the conservative bound beyond the moving-mode flags.

| Diameter span | Fixed | Moving | Added | Removed | Excess from bound |
|---|---:|---:|---:|---:|---:|
| Equal diameter | 5 | 5 | 0 | 0 | 0 |
| CT017 ratio | 9 | 8 | 0 | 1 | 1 |
| CT018 ratio | 6 | 7 | 1 | 0 | 2 |
| CT019 ratio | 33 | 35 | 6 | 4 | 19 |
| 12/22 stress case | 48 | 49 | 6 | 5 | 21 |

- **Support matters.** For the CT019 ratio, 0 and 100 kN/m added four and two flags. At 600 and 1400 kN/m the model removed one and three. At the CT017 ratio the removed 30th order at 1400 kN/m has fixed separation 1.99938%, only 0.00062 percentage point from the boundary. No classification falls within 10⁻⁶ of a tested cutoff in ratio units.
- **Low orders.** The closest moving-mode approach among orders 1–5 over all five ranges was 9.99046%. None reached even the 5% band. Actual excitation at the higher orders is UNKNOWN.
- **Sensitivity.** The best shared margins were +0.001273 at 1% and +0.002009 at 5%. Both lie in the inconclusive gap under the same buffer. The sign depends on band choice. None of the three bands produced a shared buffered pair. [All cases](clearance.csv) · [Band summaries](summary.json)

## Decision and next action

**Negative · drop the shared two-range claim.** The one-range example demonstrates a possible miss. It cannot justify mandatory modal testing of every bar. Neither band entry nor clearance measures amplitude, instability or VB.

For a uniform shaft under the assumptions in [the derivation](basis.md), take the initial order-to-mode frequency ratio q₀ and smallest-to-largest diameter ratio r. The trajectory stays in **[q₀, q₀/r²]**. A disjoint interval rules out coincidence with the chosen band within this model. Overlap calls for evidence about the particular order. The excess flags above show the cost of treating every overlap as an actual crossing.

In a supervisor-approved pilot, record the span, shoulders, support and actual RPM. Identify a repeatable order and a structural band before using the screen. If they may overlap, compare the relevant stationary responses across the geometries and verify the in-cut signal separately. A stepped shaft, changed boundary condition, preload or nonconstant surface speed can invalidate the shortcut. Freeze the interpretation before using wear labels.
