# Blocker B Redesign: Research Questions, Objective Hierarchy & Title Selection

**Issue ID:** `BLK-B` (P1)  
**Owner:** Wave 1 Track 3 (`@design-scope`)  
**Replaces:** `docs/bachelors-proposal/metadata.tex:3–4`, `00-front.tex:13`, `01-background.tex:14,23–28`  
**Status:** Design complete (`in_progress` pending V3 integration and Phase III/IV evidence confirmation before locking final title)

---

## 1. Diagnosis of V2 Title / RQ / Objective Mismatch

In V2 (`proposal-2026-12-27`), three elements contradict each other in scope and inferential strength:
- **Title (`metadata.tex:3`):** *"When Must a Turning Insert Be Cleaned Before Flank Wear Is Measured?"* — implies a **general, validated, prescriptive classification rule** ready for shop-floor deployment.
- **Compound RQ (`01-background.tex:14`):** Bundles (a) controlled mean-width shift estimation ($\hat{\theta}_{\mathrm{DiD}}$) and (b) individual-corner predictive classification (`|Δ1| > 15 µm` or `0.30 mm` flip) into a single sentence.
- **Powered design (`06-results.tex`, `07-conclusions.tex` Table VI):** Sizes **only** the mean contrast $\hat{\theta}_{\mathrm{DiD}}$ (and even that uses the wrong single-mean check for Track A). **Zero sample-size calculation exists** for predictive rule development or independent validation, nor for measurement-system robustness/missingness or computational characterization.

---

## 2. Formal Separation of RQ1–RQ4

Each distinct question is separated below with its exact estimand, metric, required dataset, feasibility at BTP scale, and formal design-level classification.

| ID | Research Question (Operationalized) | Primary Estimand / Metric | Required Dataset & Unit | Realistic Feasibility (BTP Scale) | Design-Level Classification |
|---|---|---|---|---|---|
| **RQ1** | **Controlled Deposit-Removal Shift:** For one carbide insert grade/coating turning one steel alloy family, what is the signed paired shift in fixed-station zone-B mean flank width ($\mathrm{VB}_B$) after verified stepwise removal of adhered material, relative to matched naturally worn deposit-free/low-deposit controls? | Controlled DiD contrast $\hat{\theta}_{\mathrm{DiD}} = \bar{\Delta}_1^{\mathrm{dep}} - \bar{\Delta}_1^{\mathrm{clr}}$ (µm) with insert-clustered 95% CI, pre-specified TOST 90% CI vs. $\pm\delta$, plus excess spread $\hat{\sigma}_{\mathrm{exc}}$ and separate $p_j$ vs. $q_j$ shifts. | Physical turning inserts (Track A preferred or Track B fallback), independent insert as cluster, $k=2\text{--}3$ remounts, 3 readers, 11 fixed stations. *(Zero data yet.)* | **Feasible** if lathe/supplier, EHS, microscope, and Tier 1/2 worn controls pass pilot gate (`blocker_A_controls.md`). Note: precision target & attrition determined by Track 1 `sample_size.py`. | **CONFIRMATORY (Primary)** — pre-registered estimation + TOST equivalence (conditional on pilot gate PASS). |
| **RQ2** | **Measurement Robustness, Uncertainty & Missingness:** What are the variance components (insert, corner, remount, reader, registration), paired-difference vs. single-state GUM uncertainty ($u_c, U$), noise-floor inflation, and sensitivity to informative station missingness (MNAR) when optical $\mathrm{VB}_B$ is measured before and after cleaning? | Gauge R&R variance components (ANOVA/REML), ICC, correlated GUM budget $u(\Delta_1)$ and $u(W_{\text{single}})$, folded-normal null floor, 7-state measurement outcome counts, Manski/pattern-mixture bounds across envelopes. | Same physical cohort + no-removal remount repeats + computational simulation (`v3/uncertainty/`). | **Feasible** — computational portion already executable in Wave 1; empirical variance components populate directly from pilot & main campaign without extra specimens. | **SECONDARY (Methodological / Characterisation)** — descriptive & diagnostic; confirmatory only for variance-gate decision ($k=2$ vs $k=3$). |
| **RQ3** | **Predictive Cleaning-Necessity Rule:** Can pre-cleaning optical image features (uncleaned deposit area fraction $f_{\mathrm{dep}}$, critical-boundary contact $q_j$/$p_j$, apparent wear $W_0$, readability flag) reliably predict uncertainty-aware significant measurement interference (or $0.30\,\mathrm{mm}$ threshold reversal) on unseen inserts? | Out-of-insert sensitivity, specificity, balanced accuracy, calibration slope, Brier score, indeterminate rate, and exact **Clopper-Pearson lower 95% CI bound on sensitivity** on an **independent validation cohort**. | Large, independent cohort of worn inserts with known 3-state guard-band ground-truth labels (development + separate locked validation set; whole-insert holdout). | **LOW / UNLIKELY confirmatory** at BTP scale! (See §3 below: Riley et al. 2020 sizing + exact binomial CI requirements in `blocker_D_safe_rule.md` show hundreds of positive events are needed for tight sensitivity bounds.) | **EXPLORATORY ONLY** — pilot/feasibility curve & threshold candidate generation; **cannot** support shop-floor confirmatory rule claims at BTP sample size. |
| **RQ4** | **Computational & Operational Characterization (Sensitivity / Design Verification / Benchmark Re-audit):** How do statistical control-gate rules, sample-size/clustering choices, tolerance definitions ($\delta \in \{5\text{--}30\}\,\mu\mathrm{m}$), measurement-error label corruption, MNAR missingness, and registration safeguards (e.g., ExtraDrey R17–R21 diagnostics) govern study validity and decision risk? | Operating-characteristic curves (TOST vs. inverted 95% gate), MC-verified sample-size tables, label FP/FN/indeterminate/Brier curves, missingness bias curves, ExtraDrey benchmark verification counts. | Deterministic/Monte Carlo simulation (`v3/stats/`, `v3/uncertainty/`) + public TUHH ExtraDrey v1.0 diagnostic archive (R17–R21). | **FULLY FEASIBLE NOW** — requires zero physical lab access; completes during Wave 1. | **SECONDARY (Computational / Design-Verification)** — establishes theoretical validity bounds and design rationale; **NOT** physical evidence on turning inserts! |

---

## 3. Why RQ3 and RQ4 Cannot Be Confirmatory Claims

### 3.1 Why RQ3 (Predictive Cleaning Rule) Must Remain Exploratory
1. **Event-rate & shrinkage sample-size demand (Riley et al. 2020):** Even with only $p = 3$ candidate predictors (`f_dep`, boundary contact, `W_0`), reliable logistic-model development targeting shrinkage $\ge 0.90$, small calibration slope optimism, and modest prevalence (e.g., 20–40% true significant interference) typically requires **hundreds of independent inserts/corners** — far exceeding a 24–60-corner BTP metrological cohort! *(Exact numeric `pmsampsize`-style calculation owned by Wave 1 Track 1, `v3/stats/sample_size.py`.)*
2. **Independent validation sensitivity precision (`blocker_D_safe_rule.md` §4):** Proving a safety-relevant sensitivity target (e.g., **lower 95% CI bound ≥ 90% or 95%**) requires at least **36–72+ independent positive events even with zero false negatives** (2-sided 95% Clopper-Pearson), and **110–142+ positive events** with 1–2 false negatives! At 30% prevalence, 72 positives implies **~240 independent validation corners** *in addition to* the development set!
3. **Label uncertainty (`BLK-C`):** Without first measuring the actual physical noise $\sigma_{\Delta_1}$ and bias distribution in RQ1/RQ2, ground-truth labels cannot even be defined without risking severe noise corruption (14–45% pure-noise false positives at $\sigma = 10.2\text{--}20\,\mu\mathrm{m}$).
4. **Generalisability:** One alloy/grade/coating pair cannot establish a universal shop rule *"When Must a Turning Insert Be Cleaned..."*.

**Verdict on RQ3:** **Strictly EXPLORATORY.** Deliverable is a candidate risk-stratification curve / exploratory LOIO-CV diagnostic with wide CIs and an explicit statement: *"No validated shop-floor cleaning rule is established; retain existing approved inspection practice."*

### 3.2 Why RQ4 (Computational / Public-Data Work) Is Secondary, Not Physical Confirmation
- Computational simulations (`v3/stats/`, `v3/uncertainty/`) quantify **mathematical properties** of estimators, gates, uncertainty models, and missingness bounds under explicit assumptions.
- ExtraDrey diagnostics (R17–R21) test **one** edge (`CT017`) and **two** reused parent histories (`CT018_1`, `CT019_1`) — they falsify naive automated matching, but cannot estimate field rates or measure physical deposit bias.
- Neither substitutes for physical measurement of turned, cleaned carbide inserts. Framing RQ4 as **secondary computational characterization / design verification** enforces clean epistemic honesty.

---

## 4. Adopted Objective Hierarchy

1. **Primary Objective (Confirmatory, RQ1):** Estimate the controlled, fixed-station optical flank-wear shift ($\hat{\theta}_{\mathrm{DiD}}$) and noise-adjusted spread ($\hat{\sigma}_{\mathrm{exc}}$) after verified stepwise removal of adhered material versus matched naturally worn controls (Tier 1/2), with insert-clustered 95% CI, pre-specified TOST 90% CI against $\pm\delta$, and separate $p_j$/$q_j$ diagnostics — *gated on the physical feasibility pilot*.
2. **Secondary Objectives (Methodological & Computational, RQ2 + RQ4):**
   - **2a (RQ2):** Quantify correlated JCGM 100:2008 measurement uncertainty ($u_c, U$ for both $\Delta_1$ and single-state $0.30\,\mathrm{mm}$ crossing), Gauge R&R variance components, 7-state readability/missingness outcomes, and MNAR sensitivity bounds.
   - **2b (RQ4):** Verify statistical decision gates (TOST vs. inverted 95% CI), clustering-aware sample sizes, tolerance sensitivity ($\delta \in \{5\text{--}30\}\,\mu\mathrm{m}$), guard-band label error propagation, and registration/missing-mate safeguards (ExtraDrey R17–R21).
3. **Exploratory Objective (Hypothesis-Generating, RQ3):** Characterize whether uncleaned-image features (deposit area fraction, boundary contact, apparent $W_0$, readability) correlate with uncertainty-aware interference states via leave-one-insert-out evaluation, **without claiming a validated shop-floor decision rule**, and evaluate soft-mechanical vs. chemical removal on a small exploratory subset.

---

## 5. Evaluation of Title Candidates

*Note:* Per Wave 1 discipline, **no title is locked blindly** before Phase III/IV evidence confirms what the physical cohort can actually execute (e.g., Track A vs. Track B, whether Tier 1/2 controls pass, and whether predictive modeling remains exploratory or is omitted entirely).

| # | Candidate Title | Scope Match | Overclaim Risk | Accuracy if Pilot Fails / Falls Back? | Verdict |
|---|---|---|---|---|---|
| **C0 (V2 Current)** | *When Must a Turning Insert Be Cleaned Before Flank Wear Is Measured?* | **Poor** — promises a prescriptive shop rule (`RQ3`), hiding primary `RQ1` estimation. | **HIGH** — implies validated rule & general turning validity. | **No** (fails completely if RQ3 is exploratory or pilot fails). | **REJECT** |
| **C1 (Prompt Candidate)** | *How Adhered Material Affects Flank-Wear Measurement in CNC Turning: A Controlled Removal, Uncertainty, and Cleaning-Rule Feasibility Study* | **Strong** — explicitly names controlled removal (`RQ1`), uncertainty (`RQ2`), and *feasibility* of a cleaning rule (`RQ3`). | **Low–Moderate** — note *"Affects"* slightly implies non-zero causal effect before measurement (better if neutral or conditioned on Tier 1/2 passing). | **Partial** (if controls fail, *"Controlled"* must soften to *"Paired"*). | **STRONG CANDIDATE (await Phase III/IV confirmation)** |
| **C2 (Neutral / Jury-Aligned)** | *Effect of Adhered Material Removal on Optical Flank-Wear Measurement in Carbide CNC Turning: Protocol, Uncertainty, and Feasibility Analysis* | **Strong** — completely neutral on direction/size of effect; fits zero/null/inconclusive results cleanly. | **Very Low** — matches exact BTP evidence ceiling. | **High** (stands even as a protocol + uncertainty + feasibility thesis!). | **RECOMMENDED DEFAULT FOR V3 PROPOSAL** |
| **C3 (Narrow Metrology)** | *Measuring Adhered-Material Interference in Optical Flank Wear of Carbide Turning Inserts: A Controlled Metrological Protocol and Uncertainty Analysis* | **Very Strong** — zeroes in on `RQ1` + `RQ2`, drops *"cleaning-rule"* from headline so exploratory `RQ3` cannot be over-read. | **Minimal** — clearest match for CIRP/Precision Eng. referee standards. | **Very High** (if `RQ3` yields too few events, title still fits 100%). | **TOP ALTERNATIVE (recommended if RQ3 is minimal)** |
| **C4 (Fallback if Tier 1/2 Controls Fail)** | *Paired Optical Flank-Wear Shifts and Measurement Uncertainty Before and After Deposit Removal in Carbide CNC Turning* | **Exact fallback** — drops *"Controlled"* if pilot fails Tier 1/2 control gate. | **Zero** — honest uncontrolled paired reporting. | **Exact** | **RESERVE FALLBACK** |

**Recommendation for `@coordinator` & Team:** Adopt **C2** or **C3** as the working V3 proposal title (neutral on effect sign and clearly scoping `RQ3` as feasibility/exploratory rather than a validated rule), keep **C1** as a strong finalist pending Phase III/IV review, and retain **C4** if the physical feasibility pilot cannot obtain valid Tier 1/2 worn controls.
