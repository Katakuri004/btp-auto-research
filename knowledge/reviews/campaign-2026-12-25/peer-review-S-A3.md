# Peer review of proposal S-A3 (deposit-induced and reader-dependent error in turning VB_B labels)

**25 December 2026 · Campaign 2026-12-25 · Independent methods-and-novelty referee report on `proposal-S-A3.md` · working draft for the accountable human.**

The reviewer played a referee for a manufacturing or metrology venue (CIRP JMST, Precision Engineering, Wear, J. Manuf. Processes). The reviewer did not write the proposal. **Verdict: REVISE (major), before any preregistration.** Three CRITICAL issues are open. Section 7 states the verdict, and the CRITICAL issues are in §4.1.

## 0. Scope, materials and provenance

**Materials read in full:**
- `proposal-S-A3.md`, `attack-S-A2.md` and `RESEARCH-LOG.md` (stop criteria and iterations 1–2 to the end).
- The Angle-E rows of `lit-E-metrology.md`.
- The relevant parts of `synthesis.md`: Theme 5, the K2 feasibility risks and the Q-table.
- From the registered screen `experiments/label-structure-flip/runs/2026-12-25-05-structure/`: `REPORT.md`, `result.json`, the arm definitions in `structure.py` (lines 81–139) and `summary.json`, parsed read-only.
- The independent **`result-review.json`** (reviewer result-review-label-25, status **revise**). It was written at 23:18, *after* the proposal was last saved at 23:03, so the proposal could not take it into account.
- Repo context: AGENTS.md; `knowledge/reviews/wear-boundary.md`; the ledger rows C34, C45 and C61–C72 in `knowledge/CLAIMS.md`; and the hypothesis and outcome files of `experiments/deposit-boundary`, `extradrey-cross-speed-coverage` and `extradrey-exposure-baseline`.

`attack-S-A.md` was used only through the summary of its verdicts in RESEARCH-LOG.md.

**Skills used:**
- `peer-review` (K-Dense). The intake validator returned `READY_FOR_LOCAL_REVIEW`. The basis is the author's request, and the review is local only. The structure of §4 follows its location–observation–consequence–remedy format.
- `scientific-critical-thinking`, for validity threats and claim–evidence alignment.
- `statistical-power` and `experimental-design`, for §4.1 C2, §4.2 and §5. All numbers in §5 were recomputed with SciPy 1.15.3 and statsmodels 0.14.6 on CPython 3.12, or by Monte Carlo where stated.
- `academic-research-skills:academic-paper-reviewer` was loaded. Its panel requires the user to confirm reviewer cards before Phase 1 and is built for manuscripts, so as a subagent with no user channel I did not run it. Only its devil's-advocate and "so what?" dimensions were borrowed, in §3 and Appendix B.

**Disclosure:**
- This report was drafted by an AI agent of the same model family as the campaign agents that wrote the proposal, so errors can be correlated.
- Persona separation is not statistical independence.
- A human must check every location, number and citation before the report is relied on.

**Searches** (Appendix A has the log):
- Three WebSearch queries (extended mode), one Crossref keyword query and eight Crossref DOI look-ups.
- The client was generic (`generic-review-client/1.0`). No proposal text and no personal data went into any query.
- Each search tested one specific novelty doubt raised in §2.

**Repo state.** No file other than this one was edited, and nothing was committed. The scratch scripts sit in `C:\Users\HP\AppData\Local\Temp\claude\s\602293843539\scratchpad\pr_sa3\`, which is temporary. §5 gives every input needed to reproduce them.

---

## 1. Summary of the claim

S-A3 proposes two measurements and one conditional desk propagation.

**Phase 1a (primary, no lathe).** Corners of retired carbide turning inserts are read before and after one terminal chemical cleaning.
- **Groups:** about 40–50 deposit-bearing corners, and about 26 "etch-only" control corners. The control mixes corners with no visible deposit and corners cleaned a second time.
- **Estimand:** the mean paired ΔVB_B of the deposit group minus that of the etch-only group, with a 95% interval, plus its regression on logged Vc "where available".
- **Precision claim:** at an assumed SD(ΔVB) of 10 µm, 46 corners give ±3 µm, and 26 per group detect an 8 µm shift with 80% power. A 10-corner pilot re-estimates the SD.

**Phase 1b.**
- **Readers:** about 20 student and staff readers, about 30 images each.
- **Other factors:** two remounts and two repeats "on a subset", two instruments (a toolmaker's microscope and a USB microscope), and a stage micrometer.
- **Analysis:** REML variance components, with χ²-based interval multipliers of [0.76, 1.46] at 20 readers and [0.60, 2.87] at 5. A wear-stage variance function and a deposit interaction are added.

**Phase 2 (conditional).**
- **Trigger:** only if Phase 1a gives about 16 µm or more, or "aligned" reader and deposit offsets.
- **Work:** re-run the registered label screen with the measured components, then re-score the ExtraDrey sensor ranking of Schibsdat 2026 (about 5 µm gaps). The download needs the user's approval.

**Claimed contribution: "domain-empirical, moderate".** It has four parts:
1. A paired same-corner ΔVB_B in turning.
2. The dependence of ΔVB_B on Vc.
3. A crossed readers × remounts × repeats × instruments study of turning VB_B, stratified by wear stage and deposit.
4. Propagation of *measured, structured* error, conditional on parts 1–3.

The proposal frames the work honestly in two respects. It cites the general mechanisms as known (Northcutt, Maier-Hein, Castro, JCGM 106) and credits Pusma Jurado 2026 for the iid version. These are real strengths, as are its preregistration intent, terminal cleaning, the existence of an etch-only control, and the pre-stated "reversal is expected" prior.

---

## 2. Novelty verdict

**Per component:**

| Item | Verdict | Reason |
|---|---|---|
| 1. Paired same-corner ΔVB_B after removing adhered material (turning) | **Moderate, defensible** | Not located by the campaign (attack-S-A2 §3, line 1) or by my three targeted tests (Appendix A). The procedure is not new: pre-measurement etching is routine (Saketi 2019; Hoier 2018/2019). Same-edge before/after work exists for BUE *volume* (Seid Ahmed 2017, C63) and topography (Hoier 2018, C65), and my search S1 adds a same-insert NaOH before/after inspection in turning (Shabani 2017, 10.3390/coatings7100165, FT-fetch) that gives no VB comparison. The *number* (µm, with an etch artefact bound) is the open contribution. Venues accept such a number if the sampling frame and measurand are well defined, and C3 below shows they are not yet. |
| 2. Dependence of ΔVB_B on Vc | **Weak as designed** | Plausibly unoccupied, but the design cannot identify it: Vc is "logged where available" on retired workshop inserts and confounded with material, grade, feed, coolant and stage (C1, I1). Novelty you cannot deliver is not a contribution. |
| 3. Crossed reader × remount × repeat × instrument MSA of turning VB_B | **Weak** (a necessary input, not a contribution on its own) | MSA or GRR of wear measurement is an established method (Loizou 2015, broaching, Snip-level). The turning pieces already exist separately: operators (Daicu 2022, C34) and remount (Xiang 2026, C45). Combining them with stage and deposit strata is incremental. A referee at Precision Engineering would accept it as supporting material, not as the headline. |
| 4. Propagation of measured structured error | **Weak and conditional** | The general mechanism is known, and the iid turning version is done (Pusma Jurado 2026, 10.3390/machines14111378, re-verified on Crossref). The registered screen found no harm call at literature magnitudes, and the result review corrects its mechanism (C1). The named target uses machine-vision VB_Max labels and has known alignment and coverage defects in this repo (I5). |

**Overall: moderate but narrow. It rests on item 1 alone, and only once C1–C3 are fixed.**

As written, the four-part claim overstates the contribution:
- Item 2 is not identifiable.
- Item 3 is incremental.
- Item 4 is a simulation with imported inputs.

The defensible headline is: *"a measured, etch-controlled, same-corner ΔVB_B in turning under a stated reading protocol, with its measurement-system floor."* Speed dependence and propagation should be framed as secondary or exploratory, unless a controlled-Vc arm is added (C1).

**Specific novelty doubts I tested** (Appendix A):
1. *Do aluminium or MMC dry-turning studies already compare VB before and after NaOH removal of the built-up layer?* No VB comparison was located. One turning study (Shabani 2017) inspected before and after NaOH cleaning and reported VB without a before/after contrast. This **strengthens item 1's "not located" status** and adds one more "procedure is routine" citation.
2. *Is there a turning GRR or MSA of flank wear readers?* None located beyond the already-screened trade-press item (Schmitt 2012) and Pusma Jurado's estimate made without a repeat design.
3. *Do Ti, Ni or stainless turning studies report VB larger after etching?* None located. Two snippet-only leads (unread and **not used as evidence**) suggest that adhered layers on the flank can be optically invisible but EDS-detectable. If that holds, it threatens the "no visible deposit" control (C3).

Absence statements mean "not located in the queries in Appendix A and in the campaign's logs", nothing more.

---

## 3. Significance: would a negative result be publishable or informative?

**For the project: yes, if precise enough.**
- A bound on |ΔVB_B| that excludes the Phase 2 gate magnitude lets the project skip Phase 2 on evidence.
- A crossed reader and remount floor gives S-C its label floor.
- This is the strongest argument for the study. It needs no publication to pay off.

**For practitioners: moderately.** "Do I need to etch before reading VB_B?" is a real decision. A tight null (for example, a 95% interval inside ±5 µm, the repo margin) for a stated material and etchant would be citable. But ISO 3685:1993 §8.3 is unread (R5 in the proposal). If the standard already prescribes cleaning, the result measures the cost of non-compliance. That is still useful, given the mixed practice documented in attack-S-A2 §4.3(4), but it has lower novelty.

**For a journal:**
- A **negative item-1 result** from a well-characterised sample would suit a short communication or technical note (Precision Engineering, Measurement, or as a section of a J. Manuf. Processes paper).
- From a convenience sample of retired workshop inserts, with unknown material, grade and Vc, a CIRP JMST or Wear referee would ask "bias under which conditions?" and the answer would be "unknown". That is the main publishability risk, and the I1 remedy addresses it.
- A **negative item-4 result** adds little: the screen already gives "no harm call at literature magnitudes".

**Precision decides informativeness.** At the realistic SDs in §5, the planned n gives a ±5–7 µm half-width on the stated estimand. That can exclude about 16 µm, which is enough for the Phase 2 decision. It cannot exclude the proposal's own R1 margin of 4 µm (C2). As planned, the negative result is informative for the gate but not for the practice claim.

**"So what?" test (devil's advocate).**
- The screen and its result review place the only near-material channel in a **coherent train-to-test label offset**, from a speed-linked deposit or a reader change, of roughly 16–20 µm (C1).
- A retired-insert study with unlogged Vc cannot measure the speed-linked part.
- The likely output is therefore one pooled ΔVB_B of uncertain relevance to any published comparison.
- Unless the design adds a controlled-Vc or provenance-verified arm, the project spends its scarce human steps (safety approval, 20 readers, ISO reading) on a number that cannot open or close the Phase 2 gate.

---

## 4. Issues

Each issue gives its location, the observation, the consequence and a feasible remedy. Locations are sections of `proposal-S-A3.md` unless stated.

### 4.1 CRITICAL

**C1. The Phase 2 gate and §3 rest on a mechanism reading that the independent result review has since corrected, and the gate quantity is not Phase 1a's estimand.**

*Location:* §3 (all bullets), §4 Phase 2 trigger, §4 "Because published turning model gaps are small … a reversal … is *expected*", §5 R4.

*Observations:*
1. **The result review revises the mechanism** (`result-review.json`, status **revise**, R1–R7).
   - Rank is **not** carried by a learned speed slope. Per-fold rank contrasts are about equal: deposit_−16 +0.087 (fold 0) and +0.086 (fold 1). In fold 0 no slope is learned, and the deposit arm's labels *equal* a −16 µm train-to-test reader offset.
   - "A pure reader offset was nearly inert for rank" holds only for **b ≥ 0**, the only signs the screen tested. The reviewer's probe gives reader_−16 rank **+0.072 [0.063, 0.080]**, a review sensitivity only.
   - The rank channel is therefore a **coherent negative test-label offset, whatever its source.**
2. **The transfer contrast has the opposite meaning from the one §3 implies.** I confirmed this from `summary.json`, config 0, `structured` and `shape` blocks.
   - The structured arms' own transfer distortion against truth is small: +0.39 µm (deposit_−16), +0.12 µm (combined) and +0.13 µm (deposit_−8).
   - The shape controls show +3.35, +2.29 and +0.86 µm.
   - "Transfer −2.96 µm" therefore means *iid reasoning overstates transfer distortion*. It is not a harm the structure causes. The learned-slope attribution is limited to transfer (review R2–R3).
3. **The gate quantity is a train-to-test offset, not the pooled mean ΔVB.**
   - The screen's deposit arm applies its bias **only at the lowest speed** (`structure.py` l.134–135: `arm["bd"] * low`).
   - A deposit bias that is uniform across speeds creates no train-to-test offset and is close to inert.
   - The quantity that would open the gate is the *condition contrast* of the bias, combined with the sign of any reader change.
   - Phase 1a's primary estimand is the pooled mean, and the Vc regression is secondary and "where available". **Phase 1a as designed cannot answer the question that gates Phase 2.**
4. **"About 16 µm" sits in the sub-threshold zone**, and the threshold depends on unswept parameters. My power-law interpolation of the screen's own deposit arms (config 0, extrapolation beyond 16 µm) gives:
   - rank 0.05 at about 10 µm;
   - rank 0.10 at about **18 µm**;
   - at σx 0.01 mm, rank 0.10 at about **12 µm**. The combined arm's whole interval [0.112, 0.131] is already above 0.10 there (review R1).

   The truth speed gain (0.10) was not swept (limitation k). The sign matters too: deposit_+16 gives rank +0.054, against +0.087 for −16.
5. **"Aligned with reader offsets" cannot be measured in Phase 1.** Alignment is a property of which reader labelled the training and the test conditions in a *target* study.
6. **The §4 prior that "a reversal is expected" contradicts the screen.** It comes from attack-S-A2 §4.3(5), written *before* the screen ran. At reader_8 the screen gave a rank contrast of only +0.018.

*Consequence:*
- The decision rule that links Phase 1 to Phase 2 is unfounded.
- Phase 2 could be skipped wrongly. A uniform 16 µm, or a precise-feature target where about 12 µm already matters, are two such cases.
- Phase 2 could also be triggered wrongly, by a pooled ≥16 µm with no condition link.
- Phase 1b is under-prioritised, because a signed reader change matters about as much as a deposit.

*Remedy (desk work plus design; all feasible):*
- **Rewrite §3** from the revised result: wait for the revised REPORT.md and result.json and their fresh result review, as the review's `next_action` requires.
- **Redefine the gate quantity** as the size and sign distribution of the **train-to-test label offset** a target study would carry. That is the condition contrast of deposit bias, plus the pairwise reader-offset distribution and its sign.
  - Make **the condition contrast of ΔVB_B co-primary** with the pooled mean.
  - Phase 1b's estimand becomes the **distribution of pairwise reader offsets with sign**, not only σ_R. For scale, at σ_R ≈ 3.2 µm (implied by Daicu's 8 µm range over six operator means; range-to-SD factor 2.54), P(test-minus-train offset ≤ −8 µm) ≈ 0.04. At σ_R = 8 µm it is ≈ 0.24.
- **Set the gate numerically before Phase 1 data exist.** Run the cheap desk sweep the review asks for: truth speed gain, σx and negative reader offsets. State the rule as an interval rule, for example: *run Phase 2 if the upper 95% bound of |train-to-test offset| reaches the sweep-derived value at which a rank interval crosses 0.05.*
- **Make the speed contrast identifiable.** Options, in increasing cost:
  - (a) Restrict the deposit sample to jobs whose commanded Vc can be recovered from the CNC program (G96 value) or job card, with **job as the unit**. §5 shows that only about 5 or more jobs per Vc level give useful power.
  - (b) A two-stage decomposition: bias per unit deposit extent (measured in Phase 1a with extent as a continuous covariate), times deposit extent by Vc in the target dataset. ExtraDrey has an "Adhesion" mask class, but only at Snip level, so it must be verified first.
  - (c) A small controlled terminal-cleaning arm at the end of life of S-C's inserts, at known Vc, if lathe access is confirmed.

  Otherwise, **downgrade item 2** to exploratory and remove it from the novelty claim.
- **Delete or rewrite the "reversal is expected" sentence.**

**C2. The precision and power statements do not match the stated estimand, ignore clustering, and assume an SD below the measurement-noise floor implied by the campaign's own remount evidence.**

*Location:* §4 Phase 1a "Precision"; §5 R1; RESEARCH-LOG "S-A3 Phase 1 precision"; result-review R5.

*Observations* (§5 gives the numbers):
1. **±3 µm is a one-sample half-width.** It is t(45)·10/√46 = 2.97 µm, correct as arithmetic. The *stated* estimand is a **difference of two group means**.
   - At SD 10 µm in both groups and n = 46 vs 26, the 95% half-width is **±4.9 µm**.
   - It is ±3.5 µm only if the etch-only SD is 5 µm. (The 26-per-group power figure is correct for d = 0.8 and gives 0.895 at 46:26.)
2. **The R1 falsifier ("interval excludes values ≥ 4 µm") is under-powered.**
   - Even when the true difference is exactly 0, the probability of meeting it is **0.35** (SD 10/10), **0.60** (10/5) or **0.70** (10/3). With a one-sided 95% bound these rise to 0.48, 0.72 and 0.80.
   - At a true difference of 2 µm the probability falls to 0.12–0.23.
   - Reaching 80% at SD 10/10 needs about **99 corners per group**.
3. **The SD of 10 µm is not anchored.** RESEARCH-LOG names Holst 2025 as "the only anchor", but C72 is a milling *automated-vs-manual VBmax MAE*, not an SD of paired differences.
   - Each ΔVB contains a remount on both sides, because the insert must leave the holder for etching. Its measurement-only SD is √(2(σ_rem² + σ_e²/r)).
   - At C45's **late-wear** remount SD of about 12 µm, which fits *retired* inserts, it is **about 19 µm** even with three readers averaged (σ_e = 10 µm).
   - Real between-corner variation in masking then adds to that.
   - A realistic SD of the deposit-group ΔVB is **15–20 µm**. At that SD the planned n gives a **±4.8 to ±7.1 µm** half-width on the stated estimand.
4. **Pseudoreplication.**
   - Corners of one insert share material, Vc, grade and history, and inserts of one job share Vc. With 3 corners per insert and an intra-insert correlation of 0.3, the effective n of 46 falls to about 29, and even the one-sample half-width becomes ±3.8 µm.
   - For the Vc regression the unit is the **job or Vc setting**, not the corner. With 3 jobs per level (8 corners each, ICC 0.2), the power to detect a 16 µm low-vs-high contrast is **0.45**.
5. **The pilot has no prespecified rule.** An SD from 10 corners has a 95% multiplier of [0.69, 1.83], and the terminal cleaning consumes those corners.

*Consequence:*
- The central quantitative claim of Q4 is not met.
- The negative result that §6 calls useful is unlikely to be reachable at the R1 margin.

*Remedy:*
- **Reduce SD(ΔVB) by design.**
  - Take k ≥ 3 remount captures per state with a repositioning fixture or fiducial, and average them.
  - Have every reader of a corner read both of its states (I3).
  - Use a **within-corner** etch control on the deposit corners themselves: a second cleaning after the "after" capture, so that Δ₂ = after₁ − after₂ bounds the etch artefact on the same corner type. Report it as a paired component, not as an independent group (I2).
- **Recompute precision for the stated estimand with a mixed model** (insert, corner within insert, reader, reader × state, remount). Report a sensitivity table over SD 10–20 µm and ICC 0–0.5, and a DEFF-adjusted n.
- **Turn R1 into an equivalence test** (TOST, 90% CI) with a justified margin. The repo's 5 µm useful margin fits better than an unexplained 4 µm. Size n for it; about 70 deposit and 40 control corners are needed at SD 10/5.
- **Prespecify the pilot.** State whether pilot corners enter the final analysis. Re-estimate n from the *upper* 80% confidence limit of the pilot SD, not from its point estimate.
- **Tie RESEARCH-LOG's planning numbers to their source** (result-review R5).

**C3. The measurand and estimand are not operationally defined. Obscured boundaries, readability losses, residual layers and deposit classification can each drive the result.**

*Location:* §4 Phase 1a "Measurement" and "Groups"; §8 "the cleaned edge is a different measurand".

*Observations:*
1. **There is no reading rule for an obscured boundary.** The deposit bias is, by definition, what readers do where adhered material hides the wear-land boundary. Whether a reader extrapolates, reads the visible edge of the deposit, or flags "unreadable" *defines* ΔVB. The proposal gives no instruction.
2. **Readability losses are informative missingness.**
   - The most heavily deposited corners are the ones most likely to be unreadable before cleaning. Dropping them biases ΔVB toward zero.
   - The repo's own rule (`wear-boundary.md` §"Proposed measurement rule", items 2 and 4) requires readability flags and separately reported visibility losses. "An unseen boundary supplies no measured wear stage."
3. **Removal is not verified.** C70 (Hoier 2019, 316L, FT) shows an oxygen-rich transfer layer that **persisted after etching** at the worn-to-unworn transition. "After" is therefore not deposit-free by construction.
4. **"Visible deposit" is itself a reading, and it may misclassify.**
   - Who grades it, and blind to what?
   - The snippet leads in Appendix A, which are not evidence, suggest that flank adhesion can be optically invisible. If so, "no visible deposit" control corners also lose material when etched, which pulls the contrast toward zero.
5. **The measurand differs from the Phase 2 target.** Phase 1 reads VB_B (the mean), while ExtraDrey labels are VB_Max (I5). The screen already had to assume a VBmax-to-mean transfer for C45.

*Consequence:* the headline number would be protocol-dependent, biased toward zero in a direction that cannot be bounded, and not reproducible by another lab. A Precision Engineering referee would reject the result on this alone.

*Remedy:*
- **Preregister the reading instruction** (VB_B per ISO 3685 zone B, as read in the standard). Give readers an explicit "unreadable" option, and require them to mark the boundary positions and the assumed original cutting-edge line.
- **Record VB_B and VB_Bmax** for every reading.
- **Report readable and unreadable counts by state and group.** Run a prespecified sensitivity analysis, such as worst-case bounds or the readable-in-both-states subset with both denominators.
- **Grade deposit extent** (area fraction, ordinal or continuous) *before* reading, by a person who is not a reader. Measure grading agreement on a subset.
- **Verify removal after cleaning** with an optical recheck at higher magnification on all corners, plus EDS on a subset if the institute has it. Record the residual-deposit grade as a covariate.
- **Adopt the station-map rule** of `wear-boundary.md` (fixed stations normal to the original edge) so that "before" and "after" are measured at the same support.

### 4.2 IMPORTANT

**I1. The sampling frame, selection, provenance and confounding of an observational sample are not addressed.**

*Location:* §4 "Units"; §8 bullet 1.

*Observation:* Retired workshop inserts come with several problems:
- Unknown histories, with end-of-life wear over-represented (synthesis §7.1 risk 4).
- Failure modes such as chipping, notching and fracture, for which VB_B is not defined.
- Possible milling inserts in the bin (AGENTS rule 6).
- Mixed workpiece materials, which need different etchants.

The deposit and no-deposit groups will differ systematically in material, grade, coating, Vc and wear stage. The *paired* within-corner Δ is an experiment on the measurement. The between-group contrast and the Vc slope are observational.

*Consequence:*
- The between-group estimand and the Vc regression are confounded.
- Item 1 cannot be generalised ("bias for which material?").
- The wear-stage variance function may lack the necessary spread.

*Remedy:*
- Write a sampling frame: how many inserts are screened, how corners are selected (random within strata, at most 1–2 corners per insert), and eligibility criteria (turning insert verified by ISO designation; regular flank wear in zone B; VB_B range, e.g. 0.10–0.50 mm).
- Record an attrition log.
- **Restrict the primary analysis to one workpiece-material family and one etchant**, for example carbon and low-alloy steel with dilute HCl. Match control corners to deposit corners on material, grade, coating and VB range, within the same inserts where possible.
- Record grade, coating, chip breaker and any job data.
- Make the **insert** (or the job, for Vc) the independent unit, as `wear-boundary.md` already prescribes ("Use the insert as the independent unit").
- Label the between-group and Vc analyses as observational.

**I2. The etch-only control mixes two different controls, and the etch artefact is chemistry- and stratum-specific.**

*Location:* §4 "an etch-only control … corners with no visible deposit … plus a second cleaning of already-cleaned corners".

*Observations:*
- The two controls answer different questions. The no-deposit corners bound the etch artefact on a different population (other material and wear mechanism). The second-clean corners bound it on the same population, but they are the *deposit corners themselves* and so are not an independent group.
- The etch effect depends on the etchant and the substrate. HCl leaches cobalt binder where WC-Co is exposed on the wear land. HF (used by Saketi for Ti) is a serious laboratory hazard. NaOH is used for Al.
- Twenty-six control corners split across two or three etchants leave about 9–13 per stratum.

*Consequence:* the subtraction in the estimand mixes artefact bounds that may not apply to the deposit corners, so R2's claim ("directly comparable") does not hold.

*Remedy:*
- Make the **within-corner second clean** the primary artefact bound, and analyse it in the paired mixed model.
- Keep matched no-deposit corners as a secondary control for the same etchant only.
- One etchant in the primary analysis (I1). Exclude HF unless the safety approval explicitly covers it.
- Record etchant concentration, temperature and time.

**I3. Reader allocation, pairing, blinding, the reading budget and the instrument mode are unspecified, and the stated budget is too small.**

*Location:* §4 Phase 1a "blinded reader panel"; Phase 1b first and second bullets.

*Observations:*
1. **Pairing must be within reader.** If different readers read the "before" and "after" images, reader offsets enter ΔVB and do not cancel.
2. **Readers cannot be blind to state**, because the deposit is visible. They can be blind to corner identity, to pairing and to the hypothesis.
   - Order effects need care: "before" is always captured first.
   - **Remedy:** capture all images first, then read before and after images intermixed, in randomised order, in one session block. Include hidden duplicates to measure within-reader repeatability.
3. **The budget does not cover the work.**
   - 20 readers × 30 images is about 600 readings.
   - Phase 1a alone needs 144 images (72 corners × 2 states) × 3 readers, about 430 readings. With 2 remount captures per state it needs about 860.
   - A crossed Phase 1b set of 20 readers × 30 common images needs another 600.
4. **The instrument mode is unclear.** A toolmaker's microscope is usually read *live* (crosshair and stage micrometers), not from stored images. Live reading needs every reader at the instrument with the physical insert.

*Consequence:*
- Without a design, the reader component can be confounded with state or with corner.
- The variance components may be inestimable, and the paired estimand inflated.

*Remedy:* use a two-panel plan.
- **(a) A small fixed panel of trained readers** (3–4) reads *all* Phase 1a images, crossed with corner and state. This panel carries the deposit estimand.
- **(b) A 20-reader panel** reads a **common set** of about 30 images, fully crossed with readers and stratified by stage and deposit, for σ_R, reader × deposit and the pairwise-offset distribution (C1).

Also state whether the toolmaker's microscope is used live (then it enters only the remount and instrument sub-study) or with a camera. Stratify readers by training. Record consent and anonymisation (human step 4). Keep the readings local (AGENTS rule 7).

**I4. Phase 1b's factors, counts and claimed precision are underspecified, and the χ² multipliers are a best case.**

*Location:* Phase 1b bullets 2–4.

*Observations:*
- The remount and repeat subset has no size. With 2 remounts per corner, the remount SD over m corners has df = m, so 10 corners give [0.70, 1.75]. A stage-dependent variance function needs that df *per stage stratum*.
- Two instruments cannot give a variance component. The instrument should be a **fixed effect** (a bias between the two), calibrated against the stage micrometer. The micrometer calibrates scale, not edge definition or resolution.
- The [0.76, 1.46] and [0.60, 2.87] multipliers are correct for a χ² with k − 1 df (my recomputation matches). They assume reader means free of within-reader noise. My Monte Carlo, with 20 readers crossed with 30 common images, gives the 2.5–97.5% range of σ̂_R/σ_R as:
  - [0.69, 1.32] in the ideal case;
  - **[0.52, 1.41]** at σ_R 3 µm and σ_e 10 µm;
  - **[0.14, 1.53]** at σ_e 15 µm.
  - With 5 readers, a zero estimate occurs 10% of the time.
- The purpose of the "fresh unworn set" is not stated. VB_B of an unworn corner is 0 by definition.

*Consequence:* Phase 1b's precision is overstated, and its design cannot be executed as written.

*Remedy:*
- Specify n per factor and per stage stratum, for example ≥10 corners × 3 remounts per stage.
- Treat the instrument as fixed.
- Report REML or MLS intervals from a simulation of the planned design, at plausible σ_e.
- State the purpose of the unworn set (e.g. location of the original-edge line and a false-positive floor) or drop it.

**I5. Phase 2's named target cannot carry the claim.**

*Location:* §4 Phase 2, bullets 2–4.

*Observations:*
- ExtraDrey labels are **VB_Max from a machine-vision program** (attack-S-A2 §2a; synthesis Theme 5). Phase 1 measures human VB_B, so a measured human deposit bias may not apply to the program's output.
- The repo has already found ExtraDrey structurally unsuitable for cross-condition questions:
  - `extradrey-cross-speed-coverage`: **negative/drop, "zero eligible matched speed pairs"**.
  - `extradrey-exposure-baseline`: **negative/drop**, archive members missing for the matched cohort.
- Schibsdat 2026 was read at abstract level only, so its split protocol is unknown. If it used random or mixed splits, a condition-linked label bias is learned and *reproduced* in the test labels. No train-to-test offset then exists, and per C1 no reversal follows.
- The physical ExtraDrey inserts are not available for cleaning. "Re-scoring" is therefore a simulation with imported Phase 1 components, not a measurement.

*Consequence:* item 4's only concrete target is likely infeasible, or only weakly interpretable.

*Remedy:*
- Before preregistration, read the Schibsdat full text for its split and label pipeline. It is open to the institute library, or ask the human.
- State Phase 2 plainly as a *simulation with measured inputs* (synthesis §7.1 risk 5 already says so).
- Choose a target whose labels are human VB_B, with a documented split, or drop item 4 from the claimed contribution.

**I6. The proposal duplicates an existing repo hypothesis and bypasses the repo's validation sequence.**

*Location:* §4 "Preregistration"; front matter.

*Observations:*
- `experiments/deposit-boundary` (M05, on hold) already poses the same question: *"Suspected deposits can bias a readable mean flank-width measurement."* Its next_action lists prerequisites that S-A3 omits:
  - independent retired turning edges;
  - a validated boundary reference;
  - matched clear controls;
  - no-cut repeats;
  - coverage;
  - an error margin in mm before design review.
- `wear-boundary.md` adds the insert as the unit and "never clean between A and B" (relevant if S-C later reuses these corners).
- The screen result is under **revise**. The result review notes that `proposal-S-A3.md` is untracked and that the RESEARCH-LOG edits it relies on are uncommitted.

*Consequence:* parallel, inconsistent hypotheses, and a proposal built on an unpromoted result.

*Remedy:*
- Merge S-A3 Phase 1a into M05, or supersede it explicitly with a DECISIONS.md entry by the integrator.
- Carry M05's prerequisites over.
- Re-bind the proposal to the *revised* result commit once its fresh result review passes.

**I7. Four citations are misused or under-tagged (Q5).**

*Location:* §2 list, §4 Phase 1a "Groups", §4 Phase 2.

*Observations:*
- **Saketi 2019** is cited for removal of WC grains *by the cleaning*. Attack-S-A2 §4.3(2) records that Saketi **attributes the torn-out grains to the chip** and etched in 40% HF *before all* measurements. It does not show an etch artefact.
- **Deng 2020** is **micro-milling (PCD) and Snip-only**. Attack-S-A2 lists it under "Not used as evidence (Snip only)". The proposal uses it as evidence without the milling tag, contrary to AGENTS rule 6.
- **Holst 2025** is described as "the cleaning effect … 30 µm → 12 µm discrepancy". It is an *automated-vs-manual VBmax MAE in ball-end milling* (C71–C72), not a cleaning-induced ΔVB.
- **Wan 2026** is a non-peer-reviewed preprint, which is not flagged.

*Consequence:* the justification for the etch control rests partly on sources that do not support it.

*Remedy:*
- Cite Saketi only for "etching before measurement is practised".
- Tag Deng as milling and Snip-only lead, or drop it.
- Reword Holst exactly as C72.
- Flag Wan as a preprint.
- Add a reference table with citekey, DOI, access level and process tag for every source.

**I8. Several rivals and falsifiers are not operational.**

*Location:* §5 table.

*Observations:*
- **R1:** the 4 µm margin is unjustified against the repo's 5 µm margin and the 16 µm gate, and it is under-powered (C2).
- **R2:** "directly comparable" does not hold (I2).
- **R3:** "reported side by side" is not a falsifier, because it states no criterion.
- **R4:** "already supported by the screen" must be restated per the result review. Structured error was *less* harmful than iid for transfer and *more* harmful for rank under a negative test offset.
- **R5:** depends on a human step that has not been done.

*Remedy:*
- Give each rival a prespecified statistic, threshold and decision, for example R3: "reader SD's upper 95% bound < |ΔVB| lower bound".
- Restate R4 from the revised screen.

### 4.3 MINOR

| # | Location | Observation | Remedy |
|---|---|---|---|
| M1 | RESEARCH-LOG precision table | Two cells are conservative: s 5 µm / h 5 µm needs **7** corners (log: 11), and s 10 / h 5 needs **18** (log: 19). All others reproduce. | Correct them. |
| M2 | §2 "five search passes (lit-E, attack-S-A, attack-S-A2, synthesis, lit-A)" | synthesis.md is a synthesis, not a search, and lit-A searched a different question. Counting it inflates Q1. | Name the searches, databases and patent search actually run. |
| M3 | §6 last line, "None was located in the literature" | Measured turning label-noise pieces do exist: operators (C34) and remount (C45). | Say "no crossed, stratified estimate was located". |
| M4 | throughout | AGENTS prescribes VB in mm, but the proposal uses µm. "Deposit −16" also implies under-reading, while deposit_+16 gives a larger |transfer contrast| (−3.31 µm). | Use mm, or state the convention, and treat the sign as two-sided. |
| M5 | §3 | The Daicu "8 µm" is the range of six operator means (implied SD ≈ 3 µm), not a typical offset. | State it when setting expectations for Phase 1b. |
| M6 | §4 | Many secondary estimands (Vc slope, stage variance function, deposit interaction, instrument bias). | Name one primary per phase and label the rest exploratory. |
| M7 | §3 "design approved after five reviews" | It was approved at the fifth design review, after four revise rounds. | Reword. |
| M8 | §7 | Human steps 2–4 (safety, ISO, consent) gate preregistration but appear only as a list. | Make them explicit preconditions in the plan's `ready` gate. |

---

## 5. Check of every quantitative statement

A ✓ means it reproduces. A ✗ means it is wrong or misinterpreted. ~ means the arithmetic is correct but the statement is incomplete.

| # | Statement (location) | Source checked | Recomputed or found | Status |
|---|---|---|---|---|
| 1 | "5000 seeds, valid, design approved after five reviews" (§3) | REPORT.md; result.json | 5000 seeds; all validity checks passed; approved at review 05 | ✓ (M7 wording) |
| 2 | Magnitudes: 8 µm reader, remount ramp to 12.5 µm, 8 µm low-speed deposit (§3) | REPORT.md; `structure.py` l.83–95, 134–135 | As stated. The deposit acts at the lowest speed only. | ✓ |
| 3 | Thresholds: 10 points or 5 µm (§3) | REPORT.md rubric | 0.10 for rates, 5 µm for transfer | ✓ |
| 4 | deposit −16: rank +0.087, transfer −2.96 µm (§3) | result.json; summary.json | +0.0866 [0.079, 0.095]; −2.961 [−3.064, −2.858] µm | Numbers ✓. **Interpretation ✗**: the structured arm's own transfer is +0.39 µm against +3.35 µm for the shape control, so iid reasoning overstates transfer (result-review R3). |
| 5 | Aligned reader plus deposit: rank +0.076 (§3) | result.json | +0.0755, interval [0.067, 0.084] (review R6 rounding) | ✓ |
| 6 | Rank > 0.10 at σx 0.01 mm (§3) | REPORT.md; summary.json config_1 | deposit_−16 +0.141; combined +0.121, interval [0.112, 0.131] wholly above 0.10 (a harm hit in that configuration) | ✓, and stronger than stated |
| 7 | "A pure reader offset was nearly inert for rank and transfer" (§3) | summary.json; result-review R2 | reader_8 +0.018 and reader_16 +0.040 hold for **b ≥ 0 only**. The review probe gives reader_−16 rank +0.072. | **✗ as a general statement** |
| 8 | "No structure changed … by more than its error size alone" (§3) | result-review R1 | Should read "no harm call at the primary configuration (σx 0.03 mm)" | ~ |
| 9 | Gate "≥ about 16 µm, or aligned" (§3, §4) | My interpolation of the deposit arms | rank 0.10 at about 18 µm (σx 0.03) and about 12 µm (σx 0.01); transfer is not a harm channel; the speed gain is unswept | **✗ as a decision rule** (C1) |
| 10 | SD(ΔVB) 10 µm, 46 corners → ±3 µm (§4) | t-interval | t(45)·10/√46 = **2.97 µm** for a *one-sample* mean | ~ arithmetic ✓; **✗ for the stated two-group estimand**: ±4.92 µm (SD 10/10), ±3.53 µm (10/5), ±5.90 µm (15/10), ±7.06 µm (20/10) |
| 11 | 26 per group detect 8 µm, 80%, α 0.05 (§4) | statsmodels TTestIndPower | d = 0.8 → 25.5 → **26** ✓; power at 46:26 = 0.895 | ✓ |
| 12 | 20 readers: [0.76, 1.46]; 5 readers: [0.60, 2.87] (§4) | χ², df = k − 1 | [0.760, 1.461]; [0.599, 2.874]. Also 10 → [0.688, 1.826] and 30 → [0.796, 1.344] (log) ✓ | ✓ as the ideal case. **Best case only.** By Monte Carlo (20 readers × 30 common images), σ̂_R/σ_R spans [0.52, 1.41] at σ_R 3 / σ_e 10 µm and [0.14, 1.53] at σ_e 15 µm (I4). |
| 13 | RESEARCH-LOG paired table (n for h at s) | t-based search | s5: 27/14/**7**; s10: 99/46/**18**; s15: 219/99/38 | ✓ except two conservative cells (M1) |
| 14 | RESEARCH-LOG two-sample: 8/5 → 8; 8/10 → 26; 4/5 → 26; 4/10 → 100 | statsmodels | 7.23 → 8; 25.5 → 26; 25.5 → 26; 99.1 → 100 | ✓ |
| 15 | R1 falsifier "interval excludes ≥ 4 µm" (§5) | Normal approximation, Welch SE | P(success \| true 0) = 0.35 / 0.60 / 0.70 at SD 10/10, 10/5, 10/3 (one-sided: 0.48 / 0.72 / 0.80). About 99 per group needed at SD 10/10. | **✗ under-powered** (C2) |
| 16 | Measurement-noise floor of ΔVB (implied by C45; not in the proposal) | √(2(σ_rem² + σ_e²/r)) | σ_rem 6 / σ_e 10 / r 3 → 11.8 µm; σ_rem 12 → 18.8 µm; σ_rem 2 / σ_e 5 → 5.0 µm | The SD 10 assumption is optimistic for late-wear corners |
| 17 | Clustering (not in the proposal) | DEFF = 1 + (m − 1)ICC | m 3, ICC 0.3 → n_eff 28.8, one-sample half-width 3.82 µm; m 4, ICC 0.5 → 18.4 and 4.91 µm | Not addressed (C2) |
| 18 | Vc dependence (not sized in the proposal) | statsmodels; Monte Carlo at job level | Detect a 16 µm contrast: 15 corners per group at SD 15. Half-width ≤ 5 µm: 71 per group. With jobs as units (8 corners each, ICC 0.2): power 0.45 at 3 jobs per level, 0.78 at 5. | Not addressed (C1) |
| 19 | Schibsdat sensor gaps of about 5 µm (§4) | attack-S-A2 §2a (Crossref abstract): forces 9.68 µm, others about 15 µm | Gap about 5.3 µm. DOI 10.1515/zwf-2026-1068 re-verified (ZWF 121(5):385–390). | ✓ (abstract level) |
| 20 | Wan 2026 gaps 0.2–1.7 µm (§4) | attack-S-A2 (abstract): 4.4 vs 4.6–4.8 vs 6.1 µm | 0.2–0.4 and 1.7 µm. DOI 10.20944/preprints202611.2487.v1 re-verified. | ✓; preprint not flagged (I7) |
| 21 | Holst 2025: 30 → 12 µm (§2) | C72 (FT) | Automated-vs-manual VBmax MAE, milling | Numbers ✓, descriptor ✗ (I7) |
| 22 | Pusma Jurado: iid VBmax noise of 5 and 10 µm (§2) | attack-S-A2 (FT-fetch); Crossref | Machines 14(11):1378, 10.3390/machines14111378 | ✓ |
| 23 | Saketi 2019 bounds etch removal of grains (§4) | attack-S-A2 §2a and §4.3 | Grains attributed to the chip; 40% HF before all measurements | **✗** (I7) |
| 24 | "a reversal … is expected even from modest components" (§4) | Screen and review | reader_8 rank +0.018. Only negative test offsets of about 16 µm approach 0.07–0.09. | **✗** (C1) |
| 25 | 20 readers × 30 images in 1–2 h each (§4) | Arithmetic | About 600 readings against about 430–860 needed for Phase 1a alone, plus 600 for a crossed Phase 1b set | **✗ budget** (I3) |

Recomputation inputs: t- and χ²-quantiles from SciPy; Welch degrees of freedom; Monte Carlo with 200,000 draws for σ̂_R (ANOVA estimator truncated at 0, crossed design), 4,000 replicates per cell for the job-cluster power, and seed 20261225 or 1 as noted in the scripts. The screen numbers come from `summary.json`, `contrasts.config_0` and `config_1`, `delta_vs_shape`, `structured` and `shape`, read only.

---

## 6. Stop criteria Q1–Q6 (RESEARCH-LOG.md, item by item)

| ID | Criterion | Evidence | Status |
|---|---|---|---|
| **Q1** Novelty | ≥3 independent adversarial searches (different databases), one patent search and one cited-by chase from the closest paper. The closest work and the exact difference are written down. | Different databases: WebSearch, Crossref, Europe PMC full text, DataCite and Zenodo in attack-S-A2; OpenAlex earlier. Patents: DEPATISnet P1–P8. Cited-by chases: Daicu 2022 (OpenCitations) and Holst 2025 (0 citing works). Closest works and differences are written down (attack-S-A2 §4.2). My three targeted tests found nothing that pre-empts item 1. | **Partly met.** Met for item 1, with gaps: (a) no cited-by chase from the closest *item-1* papers (Seid Ahmed 2017; Latifzada 2013) or from Pusma Jurado 2026 for item 4; (b) Loizou 2015 is still Snip-only (item 3); (c) OpenAlex, Scopus and WoS keyword search and Google Patents did not run. |
| **Q2** Significance | Changes a decision; a negative result is informative. | Gates Phase 2 and S-C's margin; "etch or not" for practice. | **Partly met.** Informative for the Phase 2 gate if C1 is fixed. Not informative for the practice claim at the planned precision (C2). The decision link (gate) is unfounded until C1 is fixed. |
| **Q3** Feasibility | B.Tech resources. | No lathe; retired inserts; microscope; readers. | **Partly met.** Phase 1a and 1b are feasible in principle, but four human checks are open: insert access and provenance, etchant safety, consent, and ISO reading. The reading budget is short (I3). Item 2 cannot be identified without Vc provenance (C1). The Phase 2 target is likely infeasible (I5). |
| **Q4** Rigor | Preregistered plan in repo format; power or sensitivity analysis showing the planned N detects the stated effect; controls for confounds already found in this repo. | No plan or design review yet. The precision analysis does not match the estimand and ignores clustering (C2). The repo's known confounds are missing: the insert as unit, visibility losses and the residual layer (C70, `wear-boundary.md`), and the M05 prerequisites. | **Not met.** |
| **Q5** Verified evidence | Every citation resolves; no number quoted that was not read. | Eight DOIs re-verified on Crossref: Pusma Jurado, Schibsdat, Saketi, Loizou, Seid Ahmed, Hoier 2018, Wan, and the new Shabani. | **Not met.** All of these resolve, but Saketi and Deng are misused, Deng is a Snip-level milling source used as evidence, and Holst is mis-described (I7). ISO 3685 §8.3 and the content of "Annex G" are unread. |
| **Q6** Independent review | No unresolved CRITICAL; novelty at least "moderate, defensible". | This review. | **Not met.** C1–C3 are unresolved. Novelty is moderate and defensible **only for item 1**; the four-part claim is weak to moderate. |

**The candidate does not yet meet the campaign's stop rule.**

---

## 7. Verdict

**REVISE (major).** This is not "accept-as-plan" and not "reject".

**Why not reject:**
- Item 1, a measured, etch-controlled, same-corner ΔVB_B in turning, is genuinely not located after the campaign's searches and my targeted tests.
- It is cheap, needs no lathe, and directly serves the project (the Phase 2 gate and S-C's label floor).
- Every CRITICAL issue can be fixed at the design stage. None needs new data.

**Why not accept:**
- The gate that links Phase 1 to Phase 2 rests on a superseded reading of the screen. It also uses an estimand that cannot open or close the gate (C1).
- The precision claims do not apply to the stated estimand, under realistic SDs or clustering (C2).
- The measurand is not defined well enough to give a reproducible number (C3).

**Minimum changes for "accept-as-plan":**
1. **Rewrite §3 and the gate.** Wait for the revised screen result and its fresh review. Run the desk sweep (truth speed gain, σx, negative reader offsets). Redefine the gate as an interval rule on the train-to-test offset.
2. **Make the condition contrast co-primary, with a source of Vc** (CNC-program Vc with the job as unit, the extent-decomposition, or a controlled S-C arm), or downgrade item 2.
3. **Redo the precision plan for the stated estimand.** Use a mixed model with insert, corner, reader, reader × state and remount. Add a sensitivity table over SD 10–20 µm and ICC 0–0.5, replace R1 with an equivalence test, and prespecify the pilot rule.
4. **Preregister the reading protocol.** Cover the obscured-boundary rule and "unreadable" flag, VB_B plus VB_Bmax, readability losses, independent deposit grading, removal verification and the station map.
5. **Write the sampling frame and fix the control and panels.** State eligibility and attrition, use one material family and one etchant, make the within-corner second clean the primary control, and set out the two-panel reader allocation and the instrument mode.
6. **Settle Phase 2's target** with the Schibsdat full text, or drop item 4 from the claim.
7. **Reconcile the proposal with `experiments/deposit-boundary` (M05)** and fix the citation uses (I7).
8. **Complete the human preconditions** (§7 steps 1–4) before the plan is registered.

Once these changes are made, a fresh design review should be able to rate the plan "moderate, defensible" for item 1.

---

## Appendix A. Search log (25 Dec 2026, generic client, no personal data)

| # | Tool | Query | Hits | Kept / finding |
|---|---|---|---:|---|
| S1 | WebSearch (extended) | `dry turning aluminium alloy built-up layer removed NaOH flank wear measured before and after removal insert UNS A92024` | 9 | **shabani2017multilayer**: Coatings 7(10):165, 10.3390/coatings7100165 (Crossref ✓). **Turning** (dry, Mori Seiki CNC lathe; Al6061–15 vol% Al₂O₃; CVD diamond). Inserts analysed before and after cleaning in 30 vol% NaOH, with **no before/after VB values** (FT-fetch, WebFetch summary). Adds to "procedure is routine". It does not pre-empt item 1. |
| S2 | WebSearch (extended) | `"gauge repeatability and reproducibility" OR "gage R&R" flank wear measurement turning insert operators microscope study` | 9 | 0 new. Only Schmitt 2012 trade press (already screened) and Pusma Jurado 2026 (screened). |
| S3 | WebSearch (extended) | `flank wear width larger after etching adhered layer revealed underestimated turning cemented carbide Ti-6Al-4V OR Inconel 718 OR 316L "after etching" VB values` | 9 | 0 pre-empting. **Leads only, Snip, unread, not evidence:** "The Origin of Flank Wear in Turning Ti-6Al-4V" (ResearchGate; the summary says adhered flank material was not visible optically but was EDS-detected), and "Analysis of tool wear patterns in finishing turning of Inconel 718" (Wear, ScienceDirect PII S0043164812003420; rake-face adhered-layer width after etching). Both bear on C3(4) and should be read before preregistration. |
| S4 | Crossref `query.bibliographic` | `flank wear measurement error adhered material cleaning etching turning insert`, from 2025-01-01, top 25 by relevance | 3,678 | 25 titles screened, 0 relevant |
| V1–V8 | Crossref `/works/{doi}` | 10.3390/machines14111378; 10.1515/zwf-2026-1068; 10.3390/coatings7100165; 10.3390/ma12172822; 10.1016/j.jmsy.2015.04.005; 10.3390/coatings7080127; 10.1016/j.procir.2018.08.239; 10.20944/preprints202611.2487.v1 | — | All resolve. Title, first author, venue and year match the campaign records. |

## Appendix B. Strongest counter-argument (devil's advocate, condensed)

**The argument:**
- The only near-material channel in the registered screen is a coherent, negatively signed shift between the label frame of the training conditions and that of the test conditions. In that screen it is roughly 16–20 µm at a moderately precise feature, or about 12 µm at a precise one.
- Two things produce such a shift: a deposit bias that differs *between* conditions, and a change of reader of the right sign. Neither is the pooled mean ΔVB_B that Phase 1a estimates.
- Retired workshop inserts with unlogged Vc cannot measure the first.
- A 20-student panel measures a reader population that does not label published turning datasets, so it bears only weakly on the second.
- The named re-scoring target uses machine-vision VB_Max labels, lacks replicated speed cells (repo M13), and may use a split under which a condition-linked bias is invisible.

**Most likely outcome as written:** one pooled ΔVB_B (±5–7 µm) on a mixed convenience sample. It neither opens nor closes Phase 2, and it is too heterogeneous for a strong metrology paper.

**Rebuttal available to the authors:** item 1 is still worth measuring. The fix is to design for the gate quantity (C1) and to define the measurand (C3), not to abandon the study.
