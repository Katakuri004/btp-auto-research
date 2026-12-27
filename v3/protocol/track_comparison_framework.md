# Track 1 / 2 / 3 Comparison Framework (Phase IX — Completed with Wave 2 `E04`–`E14` Evidence)

**Status:** **Completed with verified Wave 1–2 computational evidence (`E01`–`E14`).** Final track lock still awaits real-world institutional lab-access confirmation (`M1`) and supervisor milestone dates (`M1/M2/M3`).  
**Current lab-access assumption (2026-12-27):** **NO confirmed lab access today.**  
**Cross-references:** [RESULTS_SUMMARY.md](../RESULTS_SUMMARY.md) · [experiment_manifest.json](../experiment_manifest.json) · [physical_protocol.md](physical_protocol.md) · [blocker_B_rq_title.md](../design/blocker_B_rq_title.md) · [blocker_A_controls.md](../design/blocker_A_controls.md) · [quality_audit.md](../data/quality_audit.md) · [v3/stats/REPORT.md](../stats/REPORT.md) · [v3/uncertainty/REPORT.md](../uncertainty/REPORT.md) · [E04](../experiments/e04_registration/REPORT.md) · [E05–E07](../experiments/e05_e07_vision/REPORT.md) · [E08–E09/E14](../experiments/e08_e09_e14_sim/REPORT.md) · [E13](../experiments/e13_cleaning_rule/REPORT.md)

---

## 1. Track Definitions

| Track | Scope & Experimental Footprint | Primary RQs Supported ([blocker_B_rq_title.md](../design/blocker_B_rq_title.md)) | Requires Lab Access? |
|---|---|---|---|
| **Track 1 — Controlled Physical Campaign** | Wave 1–2 computational verification **PLUS** full recommended physical campaign (`18/12/3` inserts → `54 dep + 36 worn ctrl + 8 unused`, recruited `68/45/10`, `k=2`, `W2=12`, stratified 16-corner 3D/SEM-EDS subset), *strictly gated by Pilot PASS*. | **RQ1** (confirmatory mean shift $\hat{\theta}_{\mathrm{DiD}}$), **RQ2** (empirical Gauge R&R + GUM), **RQ4** (computational). **RQ3** remains *exploratory* (Riley 2020 needs `350–560` corners!). | **YES** (lathe/supplier, EHS, microscope, stage micrometer, 3D/SEM-EDS, 5 roles) |
| **Track 2 — Computational + Limited Physical Pilot** | Wave 1–2 computational backbone (`E01`–`E14`) **PLUS** feasibility pilot only (`4/4/2` inserts → `10 dep + 10 worn ctrl + 4 unused`, recruited `12/12/5`, `k=3`, `W2=4`, optional 2–4 SEM/3D checks). | **RQ2** (empirical pilot MSA/GUM + registration/missingness) + **RQ4** (computational verification). **RQ1** *feasibility/preliminary only* (`SE = 7.21 µm`, `95% HW = ±19.90 µm`!). **RQ3** *omitted or exploratory*. | **YES — limited** (1-day trial or intake photos + microscope + stage micrometer + EHS or soft-mech only) |
| **Track 3 — Computational-Only Study** | **ZERO physical turning experiments.** Complete Wave 1–2 computational, optical, registration, simulation, and public-dataset audit suite (`E01`–`E14`, `78/78` passing tests). | **RQ4** (computational & benchmark audit) + methodological **RQ2** bounds (synthetic/public-data). **RQ1 & RQ3 physical claims STRICTLY EXCLUDED.** | **NO** (runs 100% locally in CPU-only `.venv`!) |

---

## 2. Structured 8-Criterion Comparison Matrix *(Updated with Verified `E04`–`E14` Evidence)*

| # | Criterion | **Track 1 — Controlled Physical** | **Track 2 — Computational + Physical Pilot** | **Track 3 — Computational-Only** |
|---:|---|---|---|---|
| **1** | **Scientific validity** | **Highest for `RQ1`** *if and only if* Pilot Gates 1–8 PASS (valid Tier 1/2 worn controls, TOST pass, zero Co-leaching, traceable stage micrometer, `G ≤ 2–3 µm` fiducial, `TUR ≥ 1.5`). `E03` shows `δ=5/10 µm` remain unresolvable (`TUR<1`) optically; `E02` confirms `RQ3` cannot be powered (`350–560` needed). | **High for methodology & MSA (`RQ2`/`RQ4`); Low power for `RQ1`** (`TOST ±15 pwr = 0.235`, `HW95 insert-t = ±19.90 µm`, control pilot `94%` inconclusive at `±5 µm`). Honest feasibility test quantifying real `σ_rem`, registration residual, and worn-control yield without overclaiming. | **High strictly for mathematical, statistical, optical-diagnostic & benchmark claims (`RQ4`)** — verified `E01`–`E14` prove gate inversion, `±4.00` sizing bug, GUM gaps, bar-pollution (`100%` wrong-pair inliers in `E04`), IoU-vs-µm mismatch (`Dice 0.990` vs `−85 µm` notch in `E06`), signed cancellation (`78.1% > 15 µm` despite `mean=−0.098 µm` in `E09`), MNAR collapse (`51.3%` cov. in `E10`), and shift failure (`E13` `cost 10:1=0.902` vs Always-Clean `0.623`). **ZERO validity for estimating physical turning deposit bias $\hat{\theta}_{\mathrm{DiD}}$.** |
| **2** | **Data availability** | Requires creating **new paired private data** — `E05`/`E07` & [quality_audit.md](../data/quality_audit.md) confirm **0 public paired cleaning datasets** and **0 pixel-level `Adhesion=255` or `Flank_Wear=85` masks** in downloaded archives. Currently **0% secured**. | Needs small new paired cohort (`24–29` corners) **plus** local `3.28 GB` checksum-verified archives (`extradrey-v1`, `zenodo-19239341`, `ctu-20696006`, `vicomtech-wear`, `elte-tcm-46k`, `nonastreda-hf`). | **100% AVAILABLE & AUDITED TODAY** (`3.28 GB` local, SHA-256/MD5 verified). Key verified gaps bound claims cleanly: `E05` confirms Zenodo lacks scale bars (`174/277` overlay variants) & has `2.3% ≤ 0.30 mm`; `E07` confirms `0` pixel deposit masks; `E14` uses Vicomtech native units (`si_conversion_applied=false`). |
| **3** | **Novelty** | **Very High** — first signed, same-station mean $\mathrm{VB}_B$ DiD contrast with Tier 1/2 worn controls, TOST gate, 16-term correlated GUM, and 3-state guard-band framework in carbide turning (cf. [prior_art_matrix.md](../lit/prior_art_matrix.md)). | **High** — combines full `E01`–`E14` metrological/forensic audit with empirical pilot variance, real scale-bar vs stage-micrometer offset (resolving `E04`/`E05` non-traceability!), and real deposit/control feasibility evidence. | **Moderate–High (strong methodological/data-hygiene niche)** — first unified forensic audit showing static scale-bar RANSAC capture (`E04`), `IoU`-vs-`µm` failure on coated inserts (`E06`), cross-domain OOD shift (`W1=1.41–2.77`, `E07`), equal-area `48.1 µm` morphology swing & signed cancellation (`E09`), and corrupt-test illusion (`+33%` hidden RMSE, `E14`). Cannot claim novel physical tribology measurement. |
| **4** | **Mechanical engineering depth** | **Very High** — real machining tribology, chip/deposit morphology, BUE/BUL removal behavior, coating integrity, Co-leaching EDS verification, real edge-geometry & surface-roughness evidence. | **High** — real deposit/control specimens, kinematic fixture engineering (`G ≤ 2–3 µm` target from `E03`/`E04`), traceable micrometer calibration, optical/lighting characterization, and real pilot cleaning verification. | **Moderate (analytical/geometric/optical physics only)** — grounded in [mechanical_analysis.md](mechanical_analysis.md), `E08`/`E09` analytic `±b·h/L_B` Zone-B boundary mechanics, `E04`/`E06` real TiAlN oxidation-zone & thin-film interference failure modes, and `E05` `k=11` notch/chipping sampling limits (`62.5%–75.0%` underread). **No** hands-on lathe, metallurgical, or EDS data — requires honest ME framing as metrology/instrumentation engineering. |
| **5** | **Computational contribution** | High (full `E01`–`E14` reproducible pipeline + real empirical fitting + open code). | **Very High** (complete `E01`–`E14` pipeline forms core thesis backbone, upgraded with real empirical pilot ANOVA, traceable calibration, and `SafeCleaningRuleWrapper` tests). | **Highest (primary contribution)** — 14 executed, seeded, CPU-only experiments (`1,457 s` total runtime, `78/78` passing pytest tests, [experiment_manifest.json](../experiment_manifest.json)), scale-bar calibration engine (`316/316`), `SIFT+RANSAC` multi-cue matcher (`TRE=0.117 µm`), `E08`–`E09` deposit simulator, `E13` 5-state safe wrapper (`16/16` safe probes), and `verify_artifacts.py`. |
| **6** | **Experimental cost** *(INR, `ESTIMATE — no vendor quote`)* | **₹77,970 – ₹3,16,080** *(Track A)* or **₹44,275 – ₹2,04,000** *(Track B)* incl. 15–20% contingency; excl. student stipend. Highest cost & procurement burden. | **₹28,750 – ₹1,43,280** *(Pilot Only)* incl. 15–20% contingency; lower end ~₹29k–₹50k if internal lathe/microscope/micrometer/library exist. | **₹0 physical lab spend** (compute runs 100% locally in CPU-only `.venv`; open-access & institutional library resources only). |
| **7** | **Completion risk** *(starting with NO lab access today!)* | **VERY HIGH** — requires confirmed lathe/supplier, EHS approval, fume hood, fixture, 5-role blinding, microscope, stage micrometer, 3D/SEM-EDS, Pilot PASS, AND 2–3 main lathe shifts + 1,248 readings inside BTP calendar. High chance of partial/stalled finish! | **MODERATE** — much smaller physical footprint (`10+10+4`), 1-day trial, soft-mech fallback if EHS delays etching; complete `E01`–`E14` computational backbone guarantees a strong, finished thesis even if pilot pauses or fails! | **LOW — ALREADY 100% EXECUTABLE & TESTED (`78/78`)** — zero external hardware, procurement, supplier, or EHS dependencies. Remaining risks are solely framing/panel alignment, library full-text checks (`LIT-01..04`), and supervisor sign-off. |
| **8** | **Publication potential** | **Strongest** (*CIRP J. Manuf. Sci. Technol.*, *Precision Engineering*, *Wear*, *J. Manuf. Process.*, *Measurement*) *if* Pilot PASS + clean Tier 1/2 + 3D/SEM-EDS succeed. | **Good** (*Measurement Science and Technology*, *Precision Engineering* technical note, *J. Intell. Manuf.*, *IJAMT*, *CIRP* workshop/conference) — strong empirical MSA + forensic public-data audit pairing. | **Good in niche / metrology-methodology / data-hygiene venues** (*Measurement* methodological note, *SoftwareX*, *Data in Brief* audit companion, *J. Manuf. Syst.* perspective/audit, ML-for-manufacturing benchmark paper citing `E04`–`E07`, `E09`, `E13`, `E14`). |

---

## 3. Proportional Recommendation *(Assuming NO Confirmed Lab Access Today)*

> [!IMPORTANT]
> **Recommended Strategy (Post-Wave 2 `E04`–`E14`, Zero Lab Access Confirmed Today):**  
> - **Do NOT commit the BTP schedule to Track 1 today.** Without confirmed lathe/supplier access, EHS sign-off, traceable stage micrometer, indexed fixture (`G ≤ 2–3 µm`), and verified Tier 1/2 worn controls, Track 1 carries unacceptable completion risk.  
> - **Primary Conditional Target: `Track 2` (Computational + Limited Physical Pilot)** — *pursue actively ONLY IF* written institutional access to (a) a turning lathe/retired insert stream, (b) optical microscope + traceable stage micrometer (to replace `E04`/`E05` non-traceable image-bar proxies!), and (c) EHS clearance (or approved soft-mechanical-only pilot scope) arrives before supervisor milestone **`M1`**. Track 2 preserves an **upgrade path to Track 1** *only* if all 8 Pilot Gates PASS and budget/time remain.  
> - **Hard Guaranteed Fallback: `Track 3` (Computational-Only)** — *lock immediately* if lab access remains unconfirmed past `M1`. Because **`E01`–`E14` are already complete, seeded, and verified (`78/78` tests)**, Track 3 delivers an epistemically airtight, zero-delay, reproducible thesis today.

### 3.1 Strict Non-Overclaim Rules for Track 3 (Computational-Only)

If Track 3 is selected, **ALL** of the following claims are **PROHIBITED** from the title, abstract, results, and conclusions:
1. **NO causal physical deposit-bias estimate** ($\hat{\theta}_{\mathrm{DiD}}$, µm shift, or % over/under-read from turning inserts — *no physical cleaning pairs exist!*).
2. **NO validated shop-floor cleaning rule** (*"clean when deposit exceeds X%"* or *"no-clean ok"* — retain [blocker_D_safe_rule.md](../design/blocker_D_safe_rule.md) conservative default!).
3. **NO empirical Co-leaching or reagent-efficacy conclusions** from simulations or unverified `HTTP 403` literature summaries.
4. **NO conflation of public milling/sawing/heavy-wear archives** (`ELTE-TCM-46k`, `Nonastreda`, `Tandler 2026`, `Zenodo 19239341` where only `2.3%` are `≤ 0.30 mm`) with clean/dirty paired carbide turning data.
5. **NO framing of synthetic noise/MNAR/label-error rates** or image-bar `µm/px` proxies (`E04`/`E05`) as "observed shop-floor prevalences" or "traceable NIST/ISO calibrations."

### 3.2 Title Alignment by Final Selected Track *(Cross-Ref. [blocker_B_rq_title.md §5](../design/blocker_B_rq_title.md))*

| Final Track | Recommended Title Framing |
|---|---|
| **Track 1** *(Pilot PASS, Tier 1/2 valid)* | **C2 / C3:** *"Effect of Adhered Material Removal on Optical Flank-Wear Measurement in Carbide CNC Turning: Protocol, Uncertainty, and Feasibility Analysis"* (or **C3** narrowing out *"cleaning-rule"*). |
| **Track 2** *(Pilot complete; Tier 1/2 PASS)* | **C2:** Same neutral framing — emphasizing *Protocol, Uncertainty, and Feasibility Analysis*. |
| **Track 2** *(Pilot complete; Tier 1/2 FAIL!)* | **C4 Fallback:** *"Paired Optical Flank-Wear Shifts and Measurement Uncertainty Before and After Deposit Removal in Carbide CNC Turning"* (drops *"Controlled"*!). |
| **Track 3** *(Computational-Only)* | *"Measurement Uncertainty, Label Corruption, Registration Failure, and Control-Gate Design for Optical Flank-Wear Assessment in CNC Turning: A Computational and Public-Dataset Audit"* *(zero causal cleaning-effect claim!)*. |

---

## 4. Go / No-Go Milestone Decision Triggers *(Dates `[TBD by Supervisor]`)*

| Decision Milestone | Target Date | Concrete Trigger Check | Outcome A → Move To | Outcome B → Fallback To |
|---|---|---|---|---|
| **M1 — Lab & EHS Confirmation** | `[TBD]` | Written workshop/supplier + microscope + stage micrometer + EHS (or soft-mech) sign-off? | **YES → Execute Track 2 Pilot** | **NO → Lock Track 3** |
| **M2 — Pilot Gate Review (§4.2)** | `[TBD]` | All 8 Pilot Gates (`physical_protocol.md §4.2`) = PASS + departmental funds for Main? | **YES → Upgrade to Track 1** | **NO / Inconclusive → Close as Track 2** (with honest fallback estimand if controls failed!) |
| **M3 — Final Thesis Freeze** | `[TBD]` | Supervisor signs off final track, title, `δ` tolerance, and `LIT-01..04` library checks | Freeze submission build | N/A |

---

## 5. Remaining External Placeholders (Human / Supervisor / Library)

- `[TBD by Supervisor]`: Exact M1/M2/M3 calendar deadlines, confirmed departmental budget ceiling in INR, primary tolerance `δ` sign-off (`EXP-05`), and institutional access verification for lathe/microscope/stage-micrometer/3D/SEM-EDS/ISO 3685 (`LIT-03`).
- `[PENDING Local Quotes]`: Replace every `ESTIMATE (no vendor quote)` INR range in [physical_protocol.md §6](physical_protocol.md) before approving any procurement.
- `[PENDING Library Access]`: Resolve `LIT-01` (Bushlya 2024 Fig. 6b), `LIT-02` (Bertolini 2023 etching text), `LIT-03` (ISO 3685:1993 §8.3/Annex G), and `LIT-04` (dated Scopus/WoS search).
