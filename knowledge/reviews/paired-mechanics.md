# Can two training cuts improve one wear estimate?

**21 December 2026 · Candidate contribution for supervisor review.** [Proposal, pp. 7–8](../../docs/research-proposal.pdf) · [Pilot](../../docs/pilot-protocol.md) · [Closest evidence](../CLAIMS.md) · [Reproducible comparison](../../experiments/speed-block-order/runs/2026-12-21-01-flow/REPORT.md)

**Question.** During longitudinal turning, does learning from a controlled change in observation speed on the same edge reduce the error of a production-speed vibration estimate of mean flank width on new inserts at an unseen production speed? The comparator gets the same production trace at prediction time. The independent unit is the insert.

The first analysis still asks whether taking observation B at a reference speed earns its cost compared with observation A at production speed. The proposed second analysis, H3, asks whether the team could learn from B during training and estimate wear without reading B at prediction time. The two questions use the same visits and the same optical target.

```mermaid
flowchart LR
  H[Production and earlier probe history] --> W[Prior wear estimate]
  T[Contact, pauses and coolant] --> D[Timing correction]
  A[Production-speed trace A] --> M[Single-trace response]
  D --> M
  W --> P[Estimated pre-pair mean VB]
  M --> P
  subgraph Training inserts only
    O[Optical width] --> C[Within-edge speed contrast]
    R[Reference trace B] --> C
    X[Paired training trace A] --> C
  end
  C -. fitted coefficients .-> M
  P --> E[Score against hidden optical widths]
```

## Evidence that narrows the claim

| Existing evidence | What still needs a test |
|---|---|
| [Abeni](../cards/abeni2025variable.md) combines speed-specific curves. Two schedules reverse the speeds but change durations. [Jemielniak](../cards/jemielniak1985sequence.md) reports a sequence effect on crater depth rate. C137–138, C146. | Neither supplies a matched terminal mean flank width in our experiment. Keep one production speed per main insert. |
| [Tyler](../cards/tyler2016coupled.md) models regeneration and speed-dependent damping. [Albertelli](../cards/albertelli2014modulation.md) reports thermal oscillation under periodic speed modulation. [Lapshin](../cards/lapshin2021thermal.md) couples thermodynamics and vibration. C139–140, C145, C147. | Determine whether a wear-dependent contrast can be resolved above temperature, rotation, mounting and motion effects in a stable cut. |
| [He](../cards/he2026decoupling.md) separates wear and operating conditions. [Pashmforoush](../cards/pashmforoush2024turning.md) combines a force model with inverse estimation. [Stemmer](../cards/stemmer2025informed.md) tests transfer across feeds. C141–143, abstract evidence. | Compare **pair identities** with identical traces used independently, then with deliberately mismatched training pairs. Test both directions of speed transfer on untouched tools. |
| [Umar](../cards/umar2026degradation.md) models an irreversible state in **milling** (C144). [Earlier turning measurements](../cards/daicu2022methodology.md) motivate consistent image stations. | Allow measurement scatter and deposits around a constrained wear trajectory. Never force raw optical widths to increase. |
| [Our public comparison](../../experiments/speed-block-order/runs/2026-12-21-01-flow/REPORT.md) used one measured anchor and known speeds. The hybrid gained at low speed but lost at high speed. C148–152. | Raw acceleration and simultaneous optical labels on paired visits are needed for H3. No pairing can be manufactured from the four fixed-speed histories. |

The distinct candidate is the value of a **controlled within-edge training intervention under equal inference inputs**. Prior studies already support varying a cutting parameter, learning condition-independent features and combining physics with ML. A study that already pairs observation speeds on one insert and tests one-trace deployment on held speeds would directly narrow this claim. Check full texts, supplementary material, training membership and access to target-condition records before any priority statement. [Search trail](../search-log.md).

## Minimal model and competing explanations

### 1. Accumulate wear along the actual path

Record every engaged segment, including earlier probes. Let travel x be in km and width W in mm. A speed-specific affine rate F(W) = a + bW has a closed-form update W + F(W)φ(x), with φ(x) = expm1(bx)/b and limit x. The additive model is b = 0. Two speeds with proportional rates have the same endpoint in either order. The separate slopes must improve prediction enough to support their extra flexibility. In [the order screen](../../experiments/speed-block-order/runs/2026-12-21-01-flow/reversals.csv) the supported ranges always admitted both signs. Retain additive travel as a baseline and make separate shape parameters conditional.

For unseen speed, prespecify a low-capacity rate relation, for example log rate linear in log actual surface speed, with shrinkage toward a common rate. Learn initialization from training only. Never fit a rate using labels from a held production speed. The [public exercise](../../experiments/speed-block-order/runs/2026-12-21-01-flow/held.csv) used a different, explicitly calibrated task. Run a time-only control. Neither model assigns wear to a stopped spindle.

### 2. Check whether the observation is interpretable

For one isolated direction use the candidate dynamic stiffness on [p. 8](../../docs/research-proposal.pdf). Let ω be angular frequency in rad/s, τ = 60/n s, n measured in rev/min and V actual cutting speed in m/s. For chip width b in m and cutting coefficient K in N/m², the regenerative term is Kb(1 − exp(−iωτ)). Its imaginary part divided by ω contributes Kb sin(ωτ)/ω to apparent damping. Subtracting only a structural peak frequency cannot remove that term.

An accelerometer alone observes a power spectrum proportional to ω⁴ times the unknown forcing spectrum divided by squared dynamic stiffness magnitude, plus sensor noise. If the forcing spectrum is unrestricted, a change in stiffness can be exactly offset by changing forcing. **Output power alone cannot identify wear-dependent damping.** Use a stationary response check, bounds on modal mass and stiffness, sensitivity to a locally varying excitation spectrum, equal-speed repeats and idle recordings. Treat K as an uncertain pilot input. Reject the damping interpretation if nearby modes or plausible forcing changes erase the effect. Use log RMS as a prespecified empirical alternative with its own coefficients.

Let d be a reproducibly estimated, regeneration-corrected damping in N·s/m and X = b/V in s. A candidate observation model is

```text
d_ip = c(geometry, mount) + u_i + X_ip (θ0 + θ1 W_i) + γ h_ip + δ z_ip + ε_ip
```

The shared term u_i must be approximately constant within visit i. Define z = −½ for the first cut and +½ for the second. Then z_B − z_A is +1 for AB and −1 for BA. Contrast the two traces directly. Avoid a division by X_B − X_A, which becomes unstable near equal speeds. The middle group is a null control. Repeated probes, changes of diameter and carryover can violate the shared-state assumption.

### 3. Separate reversible drift from permanent wear

Use only separate, approved pilot edges. With fixed geometry and the same observation speed, randomize two permitted waits within matched blocks. Bracket with blinded optical measurements. Include early and late stable windows and no-cut recordings. A first-order heat balance can summarize contact and idle history. In a segment of duration t, use h_out = h_eq + (h_in − h_eq) exp(−t/τ_h). Estimate a decay time only from a separate temperature proxy with independent validation. Record the offset from ambient or coolant and instrument lag. Without a validated channel call h a timing proxy. No temperatures follow from timestamps alone.

A thermal explanation needs a repeatable delay response that weakens within the cut, survives optical bounds and is absent in no-cut and shifted-clock controls. A change in material transfer, tool seating or chatter can have a similar signature. Keep material batch, coating, deposit flags and coolant state with every visit. This avoids adding a second material campaign just to include metallurgy.

### 4. Learn the contrast and test with one trace

Train the width progression and response on fitting inserts. Use measured widths only in fitting and scoring. For A and B response residuals r_A, r_B, standardize with training-only scales. Use equal weight per insert. A possible objective is

```text
mean over inserts of mean over visits [
    progression error² / s_W²
  + (r_A² + r_B²) / (2 s_d²)
  + λ (r_B − r_A)² / s_Δ²
] + ridge penalty on the fitted coefficients
```

The extra term reweights within-visit disagreement. It supplies no extra independent sample. Choose λ from a small prespecified grid including zero by inner whole-insert validation, or freeze one value before scoring. Use the same opportunities to tune each competing model. Avoid learning a free parameter per test visit. A random shared offset can be marginalized using a variance learned on training inserts. The A response then carries that residual uncertainty. A large unobserved offset may make an A-only estimator ineffective even when paired differences are informative.

At evaluation combine the exposure prior with the A likelihood only, as on p. 8. Standardize with the stored training scales. Hide the reference waveform, all held optical widths and all future events from the estimator. Save the estimated width before unblinding. Preserve the assigned order for analysis. A prior B pass influences history in BA. Report first-position estimates separately and never infer the behaviour of a permanently A-only line from these data.

## Five questions a jury should ask

1. **Does B help just because you trained on more signals?** Give a second model all training A and B rows and the same capacity, with λ = 0. Include the production-only model, exposure baselines, θ1 = 0 and partner shuffling within training groups. No held labels enter a shuffle.
2. **Can one trace recover a contrast that required two?** Only if the calibrated single-trace response is repeatable across inserts. Stress new mount offsets. If only paired inference works, count two cuts and price the added observation.
3. **Will this extrapolate?** Holding out an extreme leaves the middle null and only one nonzero direction of speed contrast. Assume a local relation explicitly and challenge its curvature. A symmetric pilot within the training envelope can check local linearity. Do not use a held extreme to tune this condition.
4. **Why is the public model insufficient?** It starts from one measured maximum width and has only four parent tools. No switched histories or simultaneous probe pairs were observed. The result justifies retaining simple models.
5. **What would make you abandon the mechanism?** No isolated mode, insufficient difference relative to repeatability, failure under forcing or delay sensitivity, shuffled pairs as good as real pairs or a gain confined to one held speed. Preserve an empirical primary result even if the damping explanation fails.

The [supervisor sheet](../../docs/measurement-decision.md) owns useful gain, permissible intervention, coverage and time limits. The next three desk questions address learning, dynamics and reversible drift within this single design. None authorizes machining.
