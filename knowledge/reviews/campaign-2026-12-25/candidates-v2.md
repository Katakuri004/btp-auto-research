# Candidates, version 2 (after literature angles A–E)

Skills: hypothesis-generation and scientific-critical-thinking (K-Dense), working from the ARS deep-research lit-review outputs. Everything here is still a **candidate**. "Not located" means not located within the bounded searches recorded in lit-A to lit-E, several of which hit API rate limits.

## Status of v1 candidates

| ID | Status | Reason (log entry) |
|---|---|---|
| K1 | **merged into S-A** as a section | The general audit idea exists in Tavares 2026 (122 studies, OOD testing 31.1%) and Ting 2026 (PHM labels smoothed). The specific axis, reported error against a measured repeatability floor, has not been located. |
| K2 | **refined into S-A** | The open gap is empirical and *structured* label error. Independent-noise MSE inflation is textbook. |
| K3 | rejected | Smakova 2026 and Zhang 2026 already compare split designs. |
| K4 | **kept as S-B** | No multi-study test of speed extrapolation with coverage was located. Karandikar 2014 covers only in-range combinations. |
| K5 | rejected for now | Public turning data has fewer than 3 replicated inserts per speed (angle D). |
| K6 | rejected | Park & Ulsoy 1993 and Nouioua 2026 (Zenodo) already combine sparse inspections with a state-space model. |
| K7 | weakened, dropped | Paired cheap-sensor and dynamometer turning data already exist (Mitrović 2025 and others), and it needs a dynamometer. |
| K8 | **merged into S-A** | Decision consequences become S-A's significance test. |
| K9 | blocked | No public mechanism labels per tool. |
| K10 | **kept as S-C** (lab follow-up) | No paired A/B design located. Okuma JP5543890B2, Fanuc and Avantec make it "a short step". The 5 µm margin is at or below the measured label floors (2–12 µm remount SD), so it is gated on S-A. |

---

## S-A. Structured flank-wear label error in turning: measured, then propagated to model rankings and replacement decisions

**Claim to be tested (descriptive plus a simulation built on measured inputs).** Turning mean-VB label error is *structured*, and that structure changes conclusions in ways that independent noise of the same total variance does not. Three structures:

1. **Reader-specific systematic bias**, a consistent offset or slope per reader. When training and test labels come from different readers or labs, MAE inflates by roughly the bias, not by σ. Models with different calibration slopes can swap rank.
2. **Wear-stage heteroscedasticity.** Remount error grows with wear (Xiang 2026 trend), so label error concentrates near the replacement criterion (VB = 0.3 mm in ISO 3685). Decision error at the criterion is then larger than an iid model predicts.
3. **Deposit-linked error.** Built-up edge or adhesion obscures the boundary more at low cutting speed. Label bias then becomes **condition-dependent and confounded with cross-speed transfer**: a model can look like it "fails to transfer" to a held-out low speed partly because that speed's labels are biased. This links metrology directly to the project's transfer question.

**Design.**
- **Phase 1: measurement system analysis.** No lathe is needed.
  - *Units:* corners of retired turning inserts from the institute workshop, with provenance logged. Each insert offers several corners, so units are cheap.
  - *Sampling:* stratified across wear stage and visible deposit.
  - *Factors:* corner × reader (≥5, blinded, randomised order) × remount (≥2) × repeat (≥2) × instrument (institute toolmaker's microscope vs a low-cost USB microscope).
  - *Calibration:* a stage micrometer.
  - *Analysis:* ANOVA/REML variance components with intervals, reader bias against a consensus reference, a variance function of the wear stage, and a deposit-flag interaction. Report %GRR relative to a stated decision range.
- **Phase 2: propagation (desk).** Inject the measured error structure, versus iid noise of equal variance, into:
  - (a) wear histories from the repo's simulator, and
  - (b) a public turning set with measured VB where available.

  Outputs: probability of model-ranking reversal as a function of the true model gap, decision error at VB = 0.3 mm, and apparent "transfer failure" induced by condition-dependent bias. The **iid-equal-variance arm is the control** that separates the new effect from textbook inflation.
- **Phase 3: literature audit (K1).** Compare reported turning errors in µm against the measured floor. Two raters code a subset.

**Rivals.**
- (R1) The error is effectively iid, so structured injection equals iid injection, and the contribution reduces to "textbook".
- (R2) Total GRR is small relative to the decision range, so nothing flips.
- (R3) Instrument choice dominates, which makes this a low-cost-microscope paper instead.

**Falsifiers.** %GRR below 10% of the decision range, or structured and iid injection giving indistinguishable ranking and decision outcomes within simulation uncertainty.

**Why a negative result is still useful.** It bounds the precision any turning study on this class of optics can claim, and sets the minimum useful margin for S-C.

**Feasibility.** High. It needs roughly 30–60 corners, 5+ readers, two instruments, a stage micrometer, and weeks rather than months. No machine time.

**Ethics note.** The readers are volunteers measuring objects. Minimal risk, but record supervisor approval and consent to use their anonymised readings.

## S-B. Does wear-law speed extrapolation hold its stated uncertainty? A multi-study test on published turning data

**Claim (predictive, desk only).** Fit Taylor/Colding (or Usui-rate) models on two speeds of a published turning study and predict the third speed's tool life or VB(t). Across studies, the nominal 90% intervals under-cover, and the failures cluster where the authors report a change of wear mechanism.

**Units.** Study × held-out speed, for studies reporting wear curves or tool lives at ≥3 speeds with the same tool and material. Values are digitised from figures (data extraction only; no figures reproduced).

**Rivals.** (R1) Digitisation error dominates. (R2) Coverage is fine, so the classic laws extrapolate adequately within the tested range. (R3) Failures are random, not mechanism-linked.

**Falsifier.** Coverage within the binomial interval of nominal and no mechanism clustering.

**Feasibility.** Desk only. Sample size depends on how many usable studies exist, which is unknown. Digitisation repeatability must be measured with a re-digitisation subset.

**Main risk.** Taylor-exponent variability and the limits of extrapolation are classic textbook knowledge. A multi-study coverage test may still be new, but the significance may be judged low.

## S-C. Paired A/B reference-speed cut (the existing project), gated on S-A

It is unchanged from the repo's design, with two changes:
1. The useful VB margin is restated as a multiple of S-A's measured label floor.
2. Stops are equalised across arms (Pereira 2009: fewer stops gave *shorter* mean tool life, 1,095 s at about 11 stops vs 686 s at 2; corrected 25 Dec).

A priority check is still owed: Fanuc US10705000B2 and Avantec DE102020203375A1 full texts, the Okuma JP5543890B2 family, and an Espacenet search under CPC B23Q17/09.

**Coherent BTP story.** S-A is Phase 1 and needs no lathe. It also yields the noise floor and the label protocol that S-C needs. S-C becomes Phase 2 only if lathe access and the margin check pass. S-B is the desk fallback if S-A fails its novelty attack.
