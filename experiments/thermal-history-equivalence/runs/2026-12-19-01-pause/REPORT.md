# Can a previous pause matter after the same final wait?

## Scope and provenance

[q-0004](../../hypothesis.json) asks whether total production time, nominal output, total idle time and the last delay fully describe the state just before a turning probe. The [frozen plan](plan.json) and [design review](design-review.json) were committed at `c3a9055c80f9e4cac0f360c28904307c1682987d` before preflight. The calculation used the unchanged [script](history.py) from `86705a6`. C24 and C28 motivate transient response. C48 concerns a separate probe-order effect. No physical insert or machine trace was used.

## Method and quality checks

Let T be total cutting time. Compare cutting for ¼T, pausing for ½T and cutting for ¾T with the reverse split, keeping the same pause. Both wait another ⅛T before inspection. Each has the same total contact, nominal travel, removal and absorbed energy PT. P is the assumed constant heat rate into the modelled state. No effort was made to infer that rate from spindle power.

![Timing and normalized response across the primary time ratios](timing.svg)

For heat capacity C and cutting conductance G, define r = C/(GT) and idle conductance kG. The temperature rise y is scaled by P/G. Over a cutting fraction s, y approaches 1 exponentially. During idle it decays toward 0. In units of T, the early-minus-late response for early pause fraction a, gap g and final delay d is

```text
D = exp(−kd/r) × (1 − exp(−kg/r)) × [exp(−a/r) − exp(−(1−a)/r)].
```

The first term discounts the effect before inspection. The second vanishes if the pause causes no cooling. The last reflects how much of the interrupted history survives the final production cut. A common starting state cancels. Under identical forcing during the next T/4, the mean difference is D × 4r × [1 − exp(−1/(4r))].

The calculation enumerated 2,340 matched parameter cells with no exclusions. All verified equal on-time and passed the zero-gap, no idle cooling, matched schedule, swapped sign, shared hot start, attenuation and precision checks. The primary set has 13 time ratios times three idle conductances. These are constructed cases with no statistical replication. The numerical comparison tolerance is 0.00000001.

## Results

| Time constant / T | Minimum at start across k | Minimum during common probe, averaged over T/4 |
|---:|---:|---:|
| 1/16 | 0.000335 | 0.000082 |
| 1/8 | 0.017974 | 0.007771 |
| 1/4 | 0.114876 | 0.072616 |
| 1/2 | 0.133130 | 0.104765 |
| 1 | 0.063676 | 0.056341 |
| 2 | 0.022232 | 0.020898 |
| 8 | 0.001793 | 0.001765 |

The [13-row table](primary.csv) uses k = 0.5, 1 and 2. Of the 12 adjacent pairs, (¼, ½) and (½, 1) clear the 0.05 screen at every k. The strongest pair has R = 0.114876354799115. Its minimum remains above 0.05 after the numerical allowance. The largest primary contrast is 0.201072728455700. The [full grid](history.csv) maximum is 0.604823875727389 at a = ⅛, g = 2, d = 0, k = 2, r = ½. The grid does not meet the negative condition.

**Where this weakens.** With the primary split and gap but a final delay of 4T, every initial contrast is below 0.01 (maximum 0.00917343). A fast state can forget a pause by the probe. A very slow state changes little during it. Neither observation sets a delay in seconds.

## Decision and next action

Advance **recording and matching the history**. For a single interruption, retain the duration of uninterrupted cutting after the pause as well as the gap and final wait. For multiple interruptions keep all start and stop times with coolant state. Compare histories before interpreting first-position differences. If the same-speed pilot cannot separate these effects from ordinary repeats, leave heat as an unresolved explanation. A thermal proxy alone cannot establish a vibration or wear effect.

Reproduce from the project root with `py -3.12 experiments/thermal-history-equivalence/runs/2026-12-19-01-pause/history.py experiments/thermal-history-equivalence/runs/2026-12-19-01-pause`. Use a fresh output directory for a separate rerun. CPython 3.12.10 used 6.237 seconds of elapsed time and wrote 214,827 bytes of CSV. No GPU, external packages or deviations. The [result record](result.json) identifies the provisional snapshot inputs.
