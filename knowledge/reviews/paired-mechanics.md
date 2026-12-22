# Can two training cuts improve one wear estimate?

**22 December 2026 · Reviewed simulations and a proposed follow-up.** [Proposal, pp. 7–9](../../docs/research-proposal.pdf) · [Pilot](../../docs/pilot-protocol.md) · [Closest evidence](../CLAIMS.md) · [Reproducible comparison](../../experiments/speed-block-order/runs/2026-12-21-01-flow/REPORT.md)

**Outcome.** The [single-trace test](#what-the-five-checks-changed) missed its prediction criterion. The [two-reading comparison](#when-do-two-speeds-beat-a-repeat) below targets a different decision. All findings are analytical or simulated.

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
| [Nouioua](../cards/nouioua2026modal.md) already tracks damping and natural frequency across two turning edges, with a second spectral feature on one axis. [Kim and Ahmadi](../cards/kim2019operational.md) target the stability margin. C153–156, abstract evidence. | Prespecify the axis and reject unresolved peaks. A dimensionless operating damping ratio or a rank association cannot directly supply a damping coefficient or a width error in mm. |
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

### 5. What does the training loss actually do?

This is a design derivation, using the response model above. Write $q=1/(2s_d^2)$ and $t=\lambda/s_\Delta^2$ for positive scales and $\lambda\ge0$. Expanding the two response terms gives the weight matrix for $r=(r_A,r_B)^\mathsf{T}$.

$$
r^\mathsf{T}
\begin{bmatrix}q+t&-t\\-t&q+t\end{bmatrix}
r
= q(r_A^2+r_B^2)+t(r_B-r_A)^2 .
$$

The common direction has weight $q$ and the difference direction has weight $q+2t$. This matrix is proportional to inverse covariance weighting for two errors of equal variance with correlation $\rho=t/(q+t)$. This is the response part of generalized least squares. Overall scaling relative to the progression loss and ridge penalty still matters. We therefore cannot claim a new learning algorithm from the squared contrast alone.

**Fair comparison.** Fit a training-only covariance model as a check on the tuned contrast. Match total response weight or tune regularization equally. Fit the zero-weight control on the same A and B rows. For a shuffle, permute only the partner residual index within permitted training groups. Preserve each reading and its own optical target. Count unchanged pairings and strata too small to shuffle. If A and B have different noise scales, check a two-variance covariance model. Neither a positive correlation nor a gain from pairing is guaranteed.

### 6. When should one trace change the answer?

At a fixed held visit write the calibrated response as $d_A=\alpha+\beta W+\epsilon$, with $\beta=X_A\theta_1$ and $\alpha$ including the predicted mount, timing and order effects. Let $W^-$ be the prediction from earlier exposure. Setting the derivative of the objective on page 8 to zero gives the update before restricting the width to the prespecified range.

$$
G=\frac{\beta s_W^2}{s_d^2+\beta^2s_W^2},
\qquad \widehat W=W^-+G\left[d_A-\alpha-\beta W^-\right].
$$

The term in brackets is the difference between observed and expected response. When the trace contains no wear slope, $G=0$. A noisy mount increases the single-trace variance $s_d^2$ even if its contribution cancels exactly in training differences. Never substitute the variance of a paired difference for the noise of A alone.

For a planning check assume known coefficients, independent centred errors $W^--W$ and $\epsilon$ with variances $s_W^2$ and $s_d^2$, and no clipping. Define $R=(\beta s_W/s_d)^2$. Expanding the updated error as $(1-G\beta)(W^--W)+G\epsilon$ gives

$$
\frac{\operatorname{MSE}(\widehat W)}{s_W^2}
=\frac{1}{1+R}.
$$

An unmodelled fixed response shift $m$ adds $Gm$ to the estimate and $G^2m^2$ to its mean squared error. For $R>0$, a shift of magnitude $s_d\sqrt{1+R}$ erases the ideal mean squared gain over exposure. This makes independent mounting and timing checks part of the prediction question. Under independent Gaussian errors with no shift the ideal ratio of expected absolute errors on true widths is $1/\sqrt{1+R}$. An independent, centred Gaussian optical error with variance $s_o^2$ changes the ratio against measured widths to $\sqrt{[s_W^2/(1+R)+s_o^2]/[s_W^2+s_o^2]}$. Noisy optics can therefore hide a real signal. Parameter estimation, correlation with exposure error, range restriction or changed speeds can invalidate these calculations. The calculation describes a model with known parameters. Pair identity still needs its own test. Compare held-insert errors against both the exposure and unpaired models even if the pilot suggests a strong response.

## What the five checks changed

All five tests below used constructed inputs. Results through [C180](../CLAIMS.md) set limits on interpretation. None measures the benefit of B on a lathe.

| Test and scope | Result | Consequence for the proposal |
|---|---|---|
| [One force component](../../experiments/flank-load-identifiability/runs/2026-12-21-01-load/REPORT.md) | At the same 100 N and initial load split, two permissible load histories differed in predicted width by 24.17 µm at 1 km. | Keep multi-axis force and the [feed/cutting ratio](../cards/choudhury2000ratio.md) as optional predictors. A [regional decomposition](../cards/ee2001decomposition.md) uses extra observations. [Flank area](../cards/sikdar2002area.md) and normal load are distinct quantities. |
| [Coverage](../../experiments/insert-interval-coverage/runs/2026-12-22-01-bands/REPORT.md) | Pooling six inserts gave 89.60% coverage per inspection and 70.64% per complete insert. With nine independent calibration inserts, a ±5% wear-rate change reduced complete coverage from 89.96% to about 70%. | Use the six held-insert errors and sensitivity bounds. Do not count visits as independent tools. The imposed rate difference has no measured conversion to Vc. |
| [Training pairs](../../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/REPORT.md) | Better recovery of the imposed interaction fell short of the prediction criterion. | Drop a useful one-trace gain for this model. Preserve the same-row controls if a pilot warrants reopening H3. |
| [Damping](../../experiments/damping-speed-contrast/runs/2026-12-22-02-modal/REPORT.md) | All 20 perturbed signs were right. The mean slope errors missed the target. At ±2% force power, three cases admitted the opposite sign. | Keep the empirical vibration feature. Require separate excitation and stability evidence for a physical label. The [failed first attempt](../../experiments/damping-speed-contrast/runs/2026-12-22-01-modal/REPORT.md) illustrates why three sampled delays cannot certify a continuous interval. |
| [Pauses](../../experiments/pause-wear-separation/runs/2026-12-22-01-cooling/REPORT.md) | Settling with no thermal input to vibration passed the cooling signature in 40 of the same 48 campaigns. | Standardize waits. A lagged proxy responding to time cannot establish that heat caused the vibration change. Challenge heat and settling independently at matched waits. |

### What the learning comparison isolates

In [192 simulated campaigns](../../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/plan.json) we held out each extreme speed in turn. The model used A at inference and the same exposure prior throughout. All training pairs shared an optical target. Moving whole B rows within each speed and visit kept each observation with its own width. Two different partner rotations challenged pairing. [Every insert score](../../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/insert.csv) and the [independent least-squares reconstruction](../../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/independent_check.py) are available.

| Held speed (m/min) | Paired MAE (µm) | Gain over exposure (µm) | Gain over unpaired, same rows (µm) | Gain over wrong partners (µm) |
|---:|---:|---:|---:|---:|
| 120 | 15.825 | +4.490 | +0.879 [0.309, 1.450] | +0.226 [0.036, 0.415] |
| 270 | 26.896 | +2.347 | −0.116 [−0.431, 0.200] | +0.054 [−0.206, 0.314] |

Gains are comparator MAE minus paired MAE. Brackets are pointwise Monte Carlo means ±3 standard errors across campaigns. The two speed comparisons share inputs. First-position A gains over unpaired were +0.879 and −0.187 µm. Pairing cut the mean absolute error of the imposed interaction coefficient by 26.8% and 27.1%, yet none of 192 campaigns gained 5 µm over both same-data controls at both speeds. A cleaner coefficient can still leave single-trace noise and extrapolation error. The supervised outcome is wear prediction. Keep coefficient recovery as a mechanism check.

![Paired training coefficient and prediction outcomes](../../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/gain.svg)

## When do two speeds beat a repeat?

**Question for the next design.** Imagine the operator can afford two measurements. Is changing speed useful after accounting for the precision a second reading at the same speed would buy? The primary study compares A alone with B alone. The calculation below changes the number of readings at inference and gives the repeat comparator its full benefit.

Consider two observations of one width $W$ after removing known deterministic offsets. Assume a linear local response, fixed slopes, no change of wear within a pair and zero-mean residuals independent of the common exposure prior. Write $a>b>0$ for the larger and smaller signal slopes per unit width. Here the letters denote sensitivities, unrelated to chip width. Give repeated and mixed pairs the same marginal variance $\sigma^2$ and correlation $-1<\rho<1$. If the second sensitivity is $c$, subtract $\rho$ times the first centred signal from the second. The transformed observation has slope $c-\rho a$, variance $\sigma^2(1-\rho^2)$ and zero covariance with the first. The linear precision is therefore

$$
J(a,c)=\frac{a^2}{\sigma^2}
 +\frac{(c-\rho a)^2}{\sigma^2(1-\rho^2)}.
$$

The same independent prior would add the same precision to either option. Subtract the stronger same-speed repeat. Then

$$
J(a,b)-J(a,a)
=\frac{(b-a)\,[b+(1-2\rho)a]}{\sigma^2(1-\rho^2)}.
$$

Since $b-a<0$, mixing increases linear precision exactly when $\rho>(1+b/a)/2$. At equal slopes both policies coincide under these assumptions. For example, at zero correlation the stronger repeat wins. High positive correlation makes subtracting a common disturbance valuable if the sensitivities differ.

**A useful coincidence in the existing generator.** The [primary law](../../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/contrast.py) gives sensitivities per 0.10 mm of 12, 8 and 16/3 N·s/m at 120, 180 and 270 m/min. The stronger repeat is AA for the low-speed holdout and BB for the high-speed holdout. Both have $b/a=2/3$. The shared mount and visit terms contribute variance $(2^2+4^2)/3$. A separate reading adds $2^2/3$. Extending the same error sharing to repeats gives $\rho=20/24=5/6$, exactly the boundary at both speeds. If the mount offset were known and removed, the ratio would fall to $16/20$.

**Check and limits.** On 22 December an independent reviewer recomputed the difference by conditioning the second reading on the stronger signal and checked the two slope ratios and moments against the registered law. The fitted loss weight 0.8 and an empirical residual correlation estimate have different roles. The simulation draws are uniform. Equal linear precision implies neither equal MAE nor equal likelihoods. The [original trial](../../experiments/paired-training-transfer/runs/2026-12-22-01-contrast/result-review.json) hid B at evaluation and never tested AA or BB. Real repeats could have different variances, correlation, drift, delays and stock costs. For unequal covariance use a separate positive-definite residual matrix for each policy. Estimate it on training tools only, evaluate the actual out-of-sample errors and report conditioning. A near-singular matrix can amplify even tiny offset errors.

### Which follow-up would change the decision?

1. **Use the second measurement.** Compare AB and BA with AA and BB on independent synthetic inserts. Fit slopes and covariance using training tools, then score pre-pair mean VB at each held speed. Count all readings, order effects and switching time. If averaging or a noisy covariance estimate explains the gain, stop there.
2. **Reuse the first observation.** Test whether a previous A trace from the same edge can remove a persistent mounting offset without an extra current cut or an optical anchor. Compare absolute, first-relative and shrunk estimates on the same later visits. A remount or visit-specific shift may remove any advantage. [Pusma Jurado](../cards/pusmajurado2026fewshot.md) already evaluates first-part normalization. The question is when the correction survives a shift in speed and mount.
3. **Check what an equal mean hides.** Under an ideal local wedge law an integral of squared flank width depends on profile spread as well as the mean. Compare two histories at equal loss volume and test whether the planned optical grid can resolve the implied difference. A model that learns a wear-volume proxy could miss the mean even when the load were calibrated. This is a geometric hypothesis. It requires independent profile and angle measurements before physical use.

These are design questions. The [physical validation](../../experiments/paired-mechanics-residual/hypothesis.json) and [same-speed pilot](../../experiments/same-speed-thermal-carryover/hypothesis.json) remain on hold. Preserve the one-cut A versus B comparison. Trial conditions and physical thresholds require supervisor approval.

## Five questions a jury should ask

1. **Does B help just because you trained on more signals?** Give a second model all training A and B rows and the same capacity, with λ = 0. Include the production-only model, exposure baselines, θ1 = 0 and partner shuffling within training groups. No held labels enter a shuffle.
2. **Can one trace recover a contrast that required two?** Only if the calibrated single-trace response is repeatable across inserts. Stress new mount offsets. If only paired inference works, count two cuts and price the added observation.
3. **Will this extrapolate?** Holding out an extreme leaves the middle null and only one nonzero direction of speed contrast. Assume a local relation explicitly and challenge its curvature. A symmetric pilot within the training envelope can check local linearity. Do not use a held extreme to tune this condition.
4. **Why is the public model insufficient?** It starts from one measured maximum width and has only four parent tools. No switched histories or simultaneous probe pairs were observed. The result justifies retaining simple models.
5. **What would make you abandon the mechanism?** No isolated mode, insufficient difference relative to repeatability, failure under forcing or delay sensitivity, shuffled pairs as good as real pairs or a gain confined to one held speed. Preserve an empirical primary result even if the damping explanation fails.

The [supervisor sheet](../../docs/measurement-decision.md) owns useful gain, permissible intervention, coverage and time limits. All machining requires a separately approved physical plan.
