# Coupon layers barely change static compliance, but they do move the bar mode

## Scope and provenance

**Analytic design screen · 25 December 2026 · not queued.** This tests one claim in the 25 December critique of the 22 December supervisor-review proposal *Geometry-aware flank wear estimation in CNC turning* (team-supplied PDF, not in the repository). The claim was that layer-by-layer shrinkage of the diagnostic coupons ties compliance to visit order, and therefore to wear exposure.

- **Dimensions** come from the proposal: p. 3 (P/Q coupons, four matched radial layers), p. 6 (worked example), p. 8 (camera targets) and p. 11 (coupon price, nine histories).
- **Assumed land positions:** the proposal does not dimension the near and far lands. This test assumes near 44–58 mm and far 62–76 mm, with contacts at 51 and 69 mm. These positions were not swept.
- **Constructed inputs:** the rotational root stiffness sweep is illustrative, not a measured chuck. Literature C02, C21 and C98 motivate support dependence but supply none of these numbers.
- **Records and software:** registration and [pinned code](layers.py) at `5c4af39`. [Plan](plan.json) and [independent design approval](design-review.json) at design commit `0a3d0dd`, which passed preflight. Python 3.12.1 and NumPy 2.4.6 on one CPU, 35.6 s wall time including startup, 39,481 CSV bytes.
- **No deviations** from the frozen plan.

```sh
py -3.12 experiments/coupon-layer-compliance/runs/2026-12-25-01-layers/layers.py experiments/coupon-layer-compliance/runs/2026-12-25-01-layers
```

## Method and quality checks

**Compliance model.** Static compliance at contact x for a unit transverse load is the sum, over segments clipped to [0, x], of ((x−a)³ − (x−b)³)/(3EI), with I = πD⁴/64. A rotational root spring adds x²/kθ.
- Land diameter at layer n is 30 − 2·ap·(n−1) mm.
- The shoulder spans 0–40 mm at 36 mm (P) or 32 mm (Q). The clear bands stay at 30 mm.
- A secondary "span" variant shrinks the whole 40–80 mm region and puts the contact at 80 mm, as in the proposal's worked example.

**Mode model.** The first bending mode comes from 320 Hermite Euler–Bernoulli elements with consistent mass and E = 210,000 N/mm², ρ = 7.85×10⁻⁹ t/mm³.

**Schedules.** Every order of layers 1–4 over four visits per profile was enumerated. An order is feasible when each coupon holds consecutive layers and they are visited in increasing order.

**Validity checks.** All passed:
- The worked example reproduced 0.01118 and 0.01637 µm/N.
- Closed-form compliance matched numerical integration within 1.55×10⁻¹⁰ relative.
- The uniform-cantilever FE mode (3,391.78 Hz) matched the analytic 3,391.77 Hz within 6.7×10⁻⁷.
- Halving the mesh changed the check mode by 6.3×10⁻⁶.
- The two-coupon order 3-1-4-2 gives r = 0.

**Primary metric.** R = (ln C at layer 4 − ln C at layer 1)/(ln C_Q − ln C_P at layer 1), at ap = 0.5 mm, for both contacts, both profiles and rigid or 10⁶ N·m/rad support. That gives 8 cells. Full tables: [compliance](compliance.csv), [ratios](ratios.csv), [camera errors](camera.csv), [modes](modes.csv), [mode ratios](mode_ratios.csv), [schedules](schedules.csv), [summary](summary.json).

## Results

**Primary: negative.** R ranged from 0.0038 to 0.1055 across the 8 primary cells. All are below the frozen 0.25 threshold.

| Contact | Profile | R, rigid | R, 10⁶ N·m/rad |
|---|---|---:|---:|
| Near (51 mm) | P | 0.0060 | 0.0054 |
| Near (51 mm) | Q | 0.0038 | 0.0042 |
| Far (69 mm) | P | 0.1055 | 0.0983 |
| Far (69 mm) | Q | 0.0701 | 0.0756 |

The contact sits next to the shrinking land, where (x−z)² is small. The shoulder near the support dominates the integral. Across all support stiffnesses, R reached at most 0.046, 0.106 and 0.280 at ap = 0.25, 0.5 and 1.0 mm. In the span variant, which shrinks the whole outer 40 mm, R reached 0.133, 0.297 and 0.747. The confound grows with depth and with how much of the span is cut.

**Support stiffness dilutes the designed contrast.** At the far contact with ap = 0.5 mm, the P/Q log-compliance contrast was:

| Support (N·m/rad) | 10⁵ | 3×10⁵ | 10⁶ | 10⁷ | rigid |
|---|---:|---:|---:|---:|---:|
| P/Q contrast | 0.063 | 0.144 | 0.266 | 0.394 | 0.416 |

The 46% contrast in the proposal assumes a rigid chuck. A chuck as soft as the low end of this illustrative sweep would cut it to about 6%.

**The dynamic picture differs.** All but 2 of the 120 first-mode values lay below 5 kHz, with a range of 1,496 to 5,148 Hz. So the mode sits inside the proposed analysis band.
- Cutting four layers at ap = 0.5 mm **raised** f1 by 183–239 Hz, because mass falls faster than stiffness near the free end.
- The P/Q mode contrast ranged from 16 Hz at 10⁵ N·m/rad to 890 Hz rigid.
- The layer shift was 0.25–0.27 of the P/Q mode contrast with a rigid support, 0.48–0.51 at 10⁶ N·m/rad, 1.17 at 3×10⁵ and 5.7–5.9 at 10⁵.
- In other words, for a soft chuck the layer-driven mode shift exceeds the designed shoulder contrast.

**Camera errors are small against the contrast.** At layer 1, a uniform ±0.10 mm diameter error changed log compliance by 2.2–2.8% of the P/Q contrast. A ±0.50 mm contact error changed it by 5.7–9.8%. The phone targets are adequate for static compliance. The contact or stickout position matters about three times more than diameter.

**Schedules.** With one coupon per profile the layer–visit r is forced to 1. Two pre-turned coupons per profile admit order 3-1-4-2 with r = 0 (9 × 2 × 2 = 36 coupons, INR 16,200 against 8,100 at the proposal's INR 450). Four coupons also reach r = 0, at INR 32,400. Pooled over one alternating P/Q history at the far contact, log compliance versus visit gave r = 0.28 sequentially and 0.22 with the two-coupon order. That pooled r is dominated by P/Q alternation, not layers.

## Decision and next action

**Negative · drop the static layer-confound concern for this assumed drawing.** With the proposal's dimensions and 0.5 mm radial layers, coupon shrinkage moves static compliance by at most about 11% of the designed shoulder contrast. The critique's claim that geometry is confounded with exposure through static compliance is not supported. The result depends on the assumed land positions, cut depth and the Euler–Bernoulli model. It says nothing about wear.

Two findings go forward as separate questions:
1. **Chuck stiffness.** The P/Q contrast depends strongly on root stiffness. Measure the support with a tap or hammer test in the pilot (C21) before treating compliance as a feature.
2. **Bar mode.** The first bending mode lies in the analysis band and shifts with layers by a quarter to several times the P/Q mode contrast. Any band-RMS feature can therefore track layer number. If the pilot shows a soft support or a mode within the band, either use two pre-turned coupons per profile with a zero-correlation order (+INR 8,100 at the proposal's price), or fix the feature band clear of the measured mode.

Radial translational root compliance, tailstock support, land preparation on pre-turned coupons and nonlinear wear trends were not modelled.
