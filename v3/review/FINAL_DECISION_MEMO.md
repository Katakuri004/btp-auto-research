# Final Executive Decision Memorandum (Deliverable O)

**To:** Student Author(s), Academic Supervisor, Machining/Metrology Lab & EHS Office  
**From:** Internal Adversarial Review (`@adv-reviewer`, Wave 5 Track A)  
**Date:** 2026-12-27 · **Repository State:** `HEAD 4760089` (`feat/v3-metrology-overhaul`) vs. V2 `0f1c25c`  
**Transparency Note:** Internal evidence-grounded synthesis — **not** an external human peer review, faculty approval, or EHS clearance.

---

## Executive Answers to All 9 Required Questions

### 1. What can the project legitimately claim today?
Strictly **computational, statistical, metrological-design, and public-dataset forensic findings** backed by `78/78` passing CPU-only pytest tests (`bash v3/run_all_tests.sh`, `~35 s`), SHA-256-verified public archives (`3.28 GB`), and deterministic JSON manifests:
- V2's inverted pilot control gate wrongly accepts `+10 µm` harmful shifts **`71.7%–89.4%`** (`n_clr=10`); 3-state TOST bounds boundary Type I error `≤ 0.05` (`E01`).
- V2's `±4.00 µm` single-mean check understates `24+12` DiD 95% HW by **`1.73×` indep. (`±6.93 µm`), `2.19×` clust. (`±8.77 µm`), and `2.73×` Welch insert-`t` (`±10.90 µm`)**; `5.62×` click savings conflates `2.47×` sample-size reduction with `2.28×` protocol efficiency (`E02`).
- Correlated 16-component JCGM 100:2008 budget (`250k` copula MC `<0.02 µm` parity) proves optical `TUR < 1` at `δ = 5–10 µm` and `TUR = 1.26` (`k=3`) or `0.68` (`12.5 µm` remount proxy) at `δ = 15 µm` (`E03`).
- Naive binary `|ΔW_obs| > 15 µm` labels fail mathematically above `σ_m = 7.653 µm` (`E12`); MNAR heavy-deposit exclusion collapses CCA CI coverage to **`51.3%`** and breaks `±50 µm` envelopes `23.2%–43.8%` (`E10`); population means hide **`78.1%`** individual-corner errors via signed cancellation (`E09`).
- On public turning archives: ExtraDrey's burned-in blue `100 µm` bar traps **`100%`** of unmasked cross-edge RANSAC inliers (`E04`); `IoU = 0.979 / Dice = 0.990` hides an `85 µm` notch (`E06`); **`0`** paired before/after cleaning series and **`0`** `Adhesion=255` pixel masks exist locally (`E05/E07`); strong cross-domain OOD shift (`W1 = 1.41–2.77`) blocks zero-shot transfer (`E07`); systematic label bias inflates clean-test RMSE **`+33%`** while appearing invisible on corrupt test labels (`E14`).
- Under synthetic shift, unguarded ML cleaning-skip rules perform **worse than Always-Clean** (`cost 10:1 = 0.902` vs. `0.623`); the 5-state safe wrapper emits **`0/1,200`** skip calls in default mode and passes `16/16` adversarial probes (`E13`).

### 2. What remains hypothetical or unverified?
- **Every physical turning-insert claim:** actual deposit-induced flank-wear shift ($\hat{\theta}_{\mathrm{DiD}}$), real coating/Co-leaching attack, empirical `σ_rem`, `σ_rdr`, `ICC`, worn-control yield (`Tier 1/2`), dual-grader `κ`, and real cleaning completeness.
- **Traceable optical calibration:** `E04`/`E05` scale-bar numbers derive from a burned-in graphic overlay, **not** a NIST/ISO-traceable stage micrometer.
- **Exact chemical reagent recipe:** bath concentration, temperature, time, and rinse remain `(TBD)` pending EHS.
- **Core unread external references:** `ISO 3685:1993` (§8.3/Annex G), `Bushlya 2024` Fig. 6b, `Bertolini 2023` etching procedure, and a dated Scopus/WoS systematic search.
- **Procurement & scheduling:** all INR figures are unquoted `ESTIMATE` bands; no lab, microscope, 3D/SEM-EDS, fume hood, or vendor quote is secured.

### 3. Which research track is recommended (`Track 1` vs `Track 2` vs `Track 3`)?
- **Do NOT commit to Track 1 today** (unacceptable completion risk with zero confirmed lab access).
- **Primary Conditional Target: `Track 2` (Computational Backbone + `10+10+4` Physical Feasibility Pilot)** — pursue *only if* written confirmation of (a) lathe/retired-insert stream, (b) optical microscope + traceable stage micrometer, and (c) EHS clearance (or approved soft-mechanical-only pilot scope) arrives before milestone **`M1`**. Upgrade to Track 1 *only if* all 8 Pilot Gates PASS and funds/time remain.
- **Hard Guaranteed Fallback: `Track 3` (Computational-Only)** — lock immediately if lab access stays unconfirmed past `M1` (`₹0` lab spend; core `E01`–`E14` study already executable today; strictly reframe title to drop causal physical claims).

### 4. Which experiments succeeded?
- **Positive / verified design solutions:** **`E01`** (TOST control gate), **`E02`** (clustered DiD sizing, equal-`n` decomposition, Riley 2020 audit).
- **Strong diagnostic / exploratory successes:** **`E03`** (16-term correlated GUM + 250k MC), **`E04`** (100% baseline verdict parity + scale-bar root-cause discovery), **`E05`** (`316/316` bar audit + `k=11` mean vs max limits + Zenodo unit firewall), **`E08`** (`6/6` analytic rectangles `≤0.05 µm`), **`E09`** (`48.1 µm` equal-area swing + signed cancellation), **`E13`** (5-state safe wrapper `16/16` safe probes). *(Fix `ADV-06` to sync `E11` to `E03`.)*

### 5. Which experiments failed or produced negative/inconclusive results?
- **`E04` (real longitudinal):** `0/11` baseline silhouette/datum passes; direct `0→t` texture collapses (`1/14, 6/15, 0/20`).
- **`E06` (negative):** Coated-insert classical segmentation floods oxidation zone (`Otsu RMSE=190.2 µm`); `rf_weak_loto` `RMSE=150.88 µm, ρ_vbmax=−0.040`; `IoU=0.979` hides `−85 µm` notch.
- **`E07` (negative):** `0` `Adhesion=255` pixel masks; ELTE milling LogReg fails (`AUROC=0.297` JSON [`0.203` typo in prose, `ADV-01`], `F1=0.000`, `2` positive tools); massive OOD shift (`W1=1.41–2.77`).
- **`E10` (negative):** MNAR CI coverage collapses to `51.3%`; `±50 µm` envelope fails `23.2%–43.8%`.
- **`E11` / `E12` (inconclusive):** `δ ≤ 10 µm` optically unresolvable (`TUR < 1`); `δ = 15 µm` leaves `49.7%–95.4%` single-corner indeterminacy; `WITHIN_TOLERANCE` mathematically impossible if `σ_m ≥ 7.653 µm`.
- **`E13` (shift collapse):** Calibrated HGB `cost 10:1 = 0.902` > Always-Clean (`0.623`) under synthetic regime shift.
- **`E14` (negative):** Systematic bias inflates clean-test RMSE `+33%` while completely masked on corrupt test labels.

### 6. Should the main physical study be approved today?
**NO (`Readiness = 3.2 / 10`).** Main-study approval requires **all 8** prerequisites first:
1. Written lab/lathe/retired-insert access + microscope + **certified stage micrometer** booking (`RES-01`).
2. Signed EHS risk assessment, bench SDS, certified fume hood, PPE, and hazardous-waste plan (HF barred; NaOH barred on Al-PVD).
3. Local INR vendor quotations (replacing `ESTIMATE` bands) + confirmed budget ceiling.
4. Legal full-text verification of `ISO 3685:1993` (§8.3/Annex G), `Bushlya 2024`, and `Bertolini 2023` (`LIT-01..03`).
5. Supervisor sign-off on primary tolerance `δ`, `M1/M2/M3` dates, final title, and target venue.
6. Built kinematic seating fixture demonstrating `σ_rem ≤ 5 µm` and `G ≤ 2–3 µm` registration check.
7. Executed `10+10+4` feasibility pilot **passing all 8 Pilot Gates** (`physical_protocol.md §4.2`).
8. Resolution of V3 documentation bugs (`ADV-01`, `ADV-02`, `ADV-03`, `ADV-06`).

### 7. Are additional data essential?
- **For `Track 3` (computational/methodological audit):** **No** — existing `3.28 GB` SHA-256-verified public archives are sufficient.
- **For ANY physical turning-bias (`RQ1`) or empirical metrology (`RQ2`) claim:** **Yes — strictly essential.** Zero public paired before/after cleaning turning datasets exist; new primary paired physical data must be generated.
- **For ANY validated ML cleaning-skip rule (`RQ3`):** **Massively yes** — requires **`350–560`** dev corners (Riley 2020) plus **`192–759`** independent validation corners (exact Clopper–Pearson), far beyond BTP scope.

### 8. Is further AI/ML development justified right now?
**NO.** Do **not** build deep-learning segmentation models, PyTorch pipelines, or cleaning-skip classifiers today. RGB alone cannot observe deposit thickness or Co-leaching; zero pixel deposit masks exist; domain shift destroys zero-shot transfer; and the project lacks the `540–1,300+` real paired corners needed to train and validate a safe skip rule. Spend zero further compute on ML until real, calibrated, paired physical data (with 3D/SEM-EDS verification) exist.

### 9. Next highest-value research activity (concrete ordered actions)

**For the Student (immediate — zero lab needed):**
1. Fix **`ADV-01`** (`0.203 → 0.297` AUROC + `n_pos_tools=2` caveat across 7 files), **`ADV-03`** (`66/66 → 78/78`, `../.venv/bin/python`, full E04 cmds), **`ADV-08`** (`rf_weak_loto` RMSE/vbmax), **`ADV-09`** (`E04/E05` scale-bar note), and rebuild `CNC-TURNING-PROPOSAL-V3.pdf`.
2. Fix **`ADV-02`** (convert 3 SVGs to PDF/PNG for compilable LaTeX) and **`ADV-11`** (prune/cite 7 `.bib` keys & 3 labels).
3. Fix **`ADV-06`** (wire `E11` to ingest `e03_gum_budget.json`) and add prose-vs-JSON numerical parity assertions to `verify_artifacts.py` (`ADV-14`).
4. Populate `metadata.tex` author/institution/supervisor fields prior to submission and run/log dated Scopus/WoS search once library access is confirmed (`LIT-04`).

**For the Academic Supervisor (at Milestone `M1`):**
1. Decide **Track 2 (Conditional)** vs. **Track 3 (Computational-Only)** based strictly on written lab/EHS confirmation; lock the matching title (`ADV-04`).
2. Confirm primary tolerance `δ` (`15 µm` vs `20 µm` sensitivity), exact `M1/M2/M3` calendar dates, budget ceiling, and target thesis/venue format (`RES-02`).
3. Legally review/obtain `ISO 3685:1993` (§8.3/Annex G), `Bushlya 2024` Fig. 6b, and `Bertolini 2023` (`LIT-01..03`).
4. Perform independent **human** review of V3's statistical assumptions (especially co-primary bootstrap TOST for skew, `ADV-10`) and AI-assisted code.

**For the Lab / Workshop / EHS Office (only if targeting Track 2):**
1. Confirm CNC lathe/retired-insert stream, optical microscope availability, **certified stage micrometer**, and kinematic fixture machining feasibility.
2. Issue 2–3 local INR quotations to replace `ESTIMATE` bands (`tab:budget`).
3. Review and sign EHS risk assessment (SDS, fume hood, PPE, neutralization/waste; confirm **HF excluded**, **NaOH excluded for Al-PVD**), or approve soft-mechanical-only pilot scope.
4. Execute **no-cut remount check** (`σ_rem ≤ 5 µm`) and `10+10+4` Pilot (Forms P0–P6) before any main-study decision (`M2`).
