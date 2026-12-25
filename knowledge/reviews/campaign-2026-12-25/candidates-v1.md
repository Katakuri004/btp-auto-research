# Candidate contributions, version 1 (before literature results)

Skill: hypothesis-generation (K-Dense). Every item here is a **candidate**: a proposal to be challenged, not a finding. The novelty of each one is unresolved until the angle A–E searches and the novelty attacks in step 4 are done. Following the skill, there is no automatic score or ranking. The triage notes at the end are reasoned judgments tied to criteria Q1–Q6 in RESEARCH-LOG.md, and the final choice stays with the team.

Rejected ideas from iteration 0 are not repeated: pairing gains for single-trace transfer, the static layer confound, energy inversion, texture-as-boundary, and timing-only thermal attribution.

---

## K1. Do reported turning VB errors sit below the label noise floor? (meta-research)

- **Question.** Across published turning flank-wear regression studies, what fraction of reported errors (RMSE/MAE in µm) are smaller than the repeatability of the VB label they were scored against, measured or reported for that instrument class?
- **Claim type.** Descriptive (an audit of the literature).
- **Unit.** One reported result: a study, model and split. This is a cheap, high-count unit (likely 50–150 results).
- **Rivals.** (R1) Labels are much more precise than assumed, for example with a high-magnification toolmaker's microscope, so the reported errors are real. (R2) Errors are low because of leaky splits (random windows), not label precision; that is a different artifact with the same symptom. (R3) The studies report VB on a coarse grid, so the noise is quantised.
- **Discriminating prediction.** If K1 holds, a substantial share of results report an error below the instrument-class repeatability. R2 predicts the low-error results concentrate in random-split studies. R1 predicts the low-error results concentrate in studies reporting a high-precision instrument and their own repeatability.
- **Measurement.** Extract the error, unit, split type, instrument, magnification, whether repeatability was reported, and the number of tools, all coded blind to the hypothesis where possible. Code two raters on a subset and report kappa.
- **Falsifier.** Few results (below a preregistered share) sit below the floor, or the floor itself is not measurable from the literature.
- **Resources.** Desk only. Needs verified access to full texts, mostly open access (MDPI Sensors/Machines are common).
- **Negative-result value.** High: "turning TCM accuracy claims are mostly resolvable" is also useful.

## K2. Gauge R&R of mean VB on retired turning inserts, and its effect on model ranking

- **Question.** For mean VB read from low-cost and standard optics, how large are the repeatability, reproducibility (between observers) and remount components? How do they change with wear stage and built-up edge? Is the resulting label noise large enough to flip the ranking of published-scale model differences?
- **Claim type.** Descriptive (measurement system analysis) plus simulation (ranking stability).
- **Unit.** Readings: inserts × observers × remounts × repeats. No lathe time is needed; **retired inserts can come from the institute workshop's used stock**, recorded with provenance.
- **Rivals.** (R1) Noise is dominated by the observer's boundary choice (reproducibility), not the instrument. (R2) Noise is dominated by remounting or focus (repeatability). (R3) Noise is negligible relative to wear range (%GRR below 10%).
- **Discriminating prediction.** An ANOVA-based GRR separates the components. R1 predicts that observer variance dominates and grows with BUE or unclear boundaries. R2 predicts remount variance dominates and is independent of the observer.
- **Measurement.** The AIAG MSA-style crossed design (insert × observer × trial), with an extra remount factor. A calibrated stage micrometer gives the scale. Readers are blinded to insert ID and previous readings.
- **Falsifier for "label noise matters".** %GRR relative to the useful VB decision range is below 10%, and ranking simulations show no flips at published effect sizes.
- **Resources.** About 20–40 retired inserts, 3+ observers, one microscope, a stage micrometer, a few weeks. This is very feasible.
- **Negative-result value.** High: it bounds the margin any turning study can claim on this setup.

## K3. How much do split choices inflate turning wear-model accuracy on public data?

- **Question.** On public turning datasets, what is the optimism of random-window splits relative to leave-one-tool-out?
- **Unit.** Model × split × dataset.
- **Prior concern.** Leakage critiques are already common, and the repo lists whole-tool holdouts already used (C03, C06, C10). This is likely **incremental**. It is kept only as a control analysis inside K1.

## K4. Does Taylor/Colding extrapolation to an unseen speed hold its stated uncertainty? (published curves)

- **Question.** Using wear curves digitised from published turning studies that report at least three speeds, does a two-speed fit predict the third speed's time-to-VB criterion within its stated (Bayesian or bootstrap) interval?
- **Unit.** A study × held-out speed (perhaps 20–60).
- **Rivals.** (R1) Extrapolation fails because the wear mechanism changes across speeds. (R2) Digitisation error dominates.
- **Discriminating prediction.** Interval coverage at the nominal 90% versus systematically under-covered. R1 predicts that failures cluster where the papers report a change in mechanism.
- **Resources.** Desk work with figure digitisation (WebPlotDigitizer-like). Copyright allows data extraction; reproduce no figures.
- **Concerns.** Taylor-exponent variability is classic knowledge (Colding, Ståhl). Angle C must check for prior multi-study validation of the extrapolation.

## K5. Conformal coverage of wear estimates under a cutting-speed shift in turning

- **Question.** Do split-conformal intervals for VB keep their coverage when the test tool is at an unseen speed?
- **Unit.** A tool (few in public turning data). The low count is a threat.
- **Status.** Depends on angle A and D: is there public turning data with enough tools per speed? Otherwise it is infeasible.

## K6. Is the sparse-inspection wear curve identifiable? How many inspections do three-stage parameters need?

- **Question.** How many VB inspections per insert are needed to estimate the break-in, steady and accelerated stage parameters, or the time to criterion, within ±X%, given measured label noise?
- **Concern.** It overlaps the repo's label-thinning-gain and wear-grid-offset runs, and probably ISO 3685 practice. It is likely incremental unless tied to K2's measured noise.

## K7. Low-cost sensor information retention against a dynamometer under speed shift

- **Resources.** It needs a lathe and a dynamometer, and Kim 2024 (smartphone sensors) already exists. It is weak on F1 and N1. Kept only if angle D finds a public dataset with simultaneous sensors.

## K8. Does an inspection policy based on measured label noise reduce wasted tool life? (decision analysis)

- **Question.** Given measured GRR (K2) and published wear-rate spread, how much tool life is lost by replacing at a VB threshold read with noise, compared with count-based replacement?
- **Claim type.** Decision-analytic simulation with measured inputs.
- **Unit.** A simulated tool life with parameters from K2 and the literature.
- **Concern.** The value depends on K2. It could be the "so what" section of K2 rather than a separate paper.

## K9. Mechanism change as the hidden cause of cross-speed transfer failure

- **Question.** In public or published turning data, are failures of cross-speed transfer concentrated where the dominant wear mechanism changes (BUE, crater, notch)?
- **Concern.** It needs images or mechanism labels per tool, and few datasets have them. The repo found ExtraDrey has images but alignment problems. Feasibility is unknown.

## K10. The current paired A/B reference cut, rescoped as a measurement-first pilot

- **Question.** It is unchanged from the project. Run it only after K2 sets the noise floor, with the useful margin restated as a multiple of measured GRR.
- **Status.** Kept as the lab follow-up if lathe access is confirmed, and narrowed by angle B's prior-art results.

---

## Prediction and rival matrix for K1 and K2

See `prediction-matrix-v1.csv`, which is validated with the skill's `validate_prediction_matrix.py`.

## Triage notes (reasoned, not a score; for team review)

- **Strongest on S1, C2 and F1:** K2, then K1. Their units are cheap and high-count, neither needs the lathe, and they directly address the repo's biggest unmeasured quantity (label repeatability).
- **K1 + K2 together** form one coherent contribution: *"Measured VB label noise versus reported accuracy in turning TCM"*. K2 supplies a measured floor, K1 audits the literature against it, and K8 supplies the decision "so what". Novelty depends on angles A and E.
- **K4** is a credible desk alternative if angle C finds no multi-study extrapolation test.
- **K3, K6 and K7** look incremental or infeasible before the evidence arrives.
- **K5 and K9** depend on data availability (angle D).
