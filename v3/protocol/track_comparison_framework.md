# Track 1 / 2 / 3 Comparison Framework (Phase IX Scaffold)

**Status:** **Framework scaffold — Wave 2 empirical cells marked `[PENDING E04–E09]`.** Final track lock occurs in Wave 4 after integrating Wave 2 computational results and real-world lab-access confirmation.  
**Current lab-access assumption (2026-12-27):** **NO confirmed lab access today.**  
**Cross-references:** [physical_protocol.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/protocol/physical_protocol.md) · [blocker_B_rq_title.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_B_rq_title.md) · [blocker_A_controls.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_A_controls.md) · [v3/data/quality_audit.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/quality_audit.md) · [v3/stats/REPORT.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/stats/REPORT.md) · [v3/uncertainty/REPORT.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/REPORT.md)

---

## 1. Track Definitions

| Track | Scope & Experimental Footprint | Primary RQs Supported ([blocker_B_rq_title.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_B_rq_title.md)) | Requires Lab Access? |
|---|---|---|---|
| **Track 1 — Controlled Physical Campaign** | Wave 1–2 computational verification **PLUS** full recommended physical campaign (`18/12/3` inserts → `54 dep + 36 worn ctrl + 8 unused`, recruited `68/45/10`, `k=2`, `W2=12`, stratified 16-corner 3D/SEM-EDS subset), *strictly gated by Pilot PASS*. | **RQ1** (confirmatory mean shift $\hat{\theta}_{\mathrm{DiD}}$), **RQ2** (empirical Gauge R&R + GUM), **RQ4** (computational). **RQ3** remains *exploratory*. | **YES** (lathe/supplier, EHS, microscope, 3D/SEM-EDS, 5 roles) |
| **Track 2 — Computational + Limited Physical Pilot** | Wave 1–2 computational backbone (`E01–E03`, `E10–E12`, **`E04–E09`**) **PLUS** feasibility pilot only (`4/4/2` inserts → `10 dep + 10 worn ctrl + 4 unused`, recruited `12/12/5`, `k=3`, `W2=4`, optional 2–4 SEM/3D checks). | **RQ2** (empirical pilot MSA/GUM + registration/missingness) + **RQ4** (computational verification). **RQ1** *feasibility/preliminary only* (wide SE = `7.21 µm`, `95% HW = ±19.90 µm`!). **RQ3** *omitted or descriptive*. | **YES — limited** (1-day trial or intake photos + microscope + EHS or soft-mech only) |
| **Track 3 — Computational-Only Study** | **ZERO physical turning experiments.** Complete Wave 1 analytical/MC verification (`E01–E03`, `E10–E12`) + Wave 2 public-dataset audits, geometric/optical/segmentation simulations, registration & label-error stress tests (**`E04–E09`**). | **RQ4** (computational & benchmark audit) + methodological **RQ2** bounds (synthetic/public-data). **RQ1 & RQ3 physical claims STRICTLY EXCLUDED.** | **NO** (runs 100% on local Python/public CC datasets!) |

---

## 2. Structured 8-Criterion Comparison Matrix *(Wave 2 Cells Marked `[PENDING E04–E09]`)*

| # | Criterion | **Track 1 — Controlled Physical** | **Track 2 — Computational + Physical Pilot** | **Track 3 — Computational-Only** |
|---:|---|---|---|---|
| **1** | **Scientific validity** | **Highest for `RQ1`** *if and only if* Pilot Gates 1–8 PASS (valid Tier 1/2 worn controls, TOST pass, zero Co-leaching, `TUR ≥ 1.5`). Invalid if controls fail or `V_c` confounding is ignored. Still cannot validate shop-floor `RQ3` rule (`350–560` corners needed per Riley 2020!). | **High for methodology & MSA (`RQ2`/`RQ4`); Low power for `RQ1`** (`TOST ±15 pwr = 0.235`, `HW95 insert-t = ±19.90 µm`, control pilot `94%` inconclusive at $\pm 5\,\mu\mathrm{m}$). Honest feasibility characterization without overclaiming. | **High strictly for mathematical/statistical/benchmark claims (`RQ4`)** — proves gate inversion, GUM gaps, label corruption, MNAR bias, and public-data leakage. **ZERO validity for estimating physical turning deposit bias $\hat{\theta}_{\mathrm{DiD}}$.** `[PENDING E04–E09]` |
| **2** | **Data availability** | Requires creating **new paired private data** (zero public datasets exist — [v3/data/quality_audit.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/quality_audit.md)!). Currently **0% secured**. | Needs small new paired cohort (`24–29` corners) **plus** local public archives (`3.28 GB`: ExtraDrey, Zenodo 19239341, CTU, Vicomtech, ELTE, Nonastreda). | **100% AVAILABLE TODAY** locally (`3.28 GB` audited, checksum-verified public datasets + synthetic engines). **Confirmed gap:** zero public paired before/after cleaning turning images. `[PENDING E04–E09]` |
| **3** | **Novelty** | **Very High** — first signed, same-station mean $\mathrm{VB}_B$ DiD contrast with Tier 1/2 worn controls, TOST gate, 16-term correlated GUM, and 3-state guard-band framework in carbide turning (cf. [prior_art_matrix.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/lit/prior_art_matrix.md)). | **High** — combines full rigorous metrology/statistical audit with real empirical variance/control-feasibility data showing what optical turning metrology *actually* achieves vs. theoretical assumptions. | **Moderate–High (methodological niche)** — strong forensic audit of public TCM data leakage/bias, optical uncertainty limits, and safe decision-rule theory; *cannot* claim novel physical tribology measurement. `[PENDING E04–E09]` |
| **4** | **Mechanical engineering depth** | **Very High** — real machining tribology, chip/deposit morphology, BUE/BUL removal behavior, coating integrity, Co-leaching EDS verification, real edge-geometry & surface-roughness evidence. | **High** — real deposit/control specimens, kinematic fixture engineering, real optical/lighting/registration characterization, and real cleaning-method verification on a pilot subset. | **Moderate (theoretical/geometric only)** — rich physics/tribology analysis & optical forward modeling ([mechanical_analysis.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/protocol/mechanical_analysis.md)), **no** hands-on lathe/metallurgical/EDS data. May face ME-panel skepticism if poorly framed! `[PENDING E04–E09]` |
| **5** | **Computational contribution** | High (full Wave 1–2 reproducible pipeline + real empirical fitting + open code). | **Very High** (Wave 1–2 pipeline forms core thesis backbone, grounded by empirical pilot ANOVA/GUM calibration). `[PENDING E04–E09]` | **Highest (primary contribution)** — comprehensive simulation, public-benchmark stress-testing, segmentation/registration failure audits, reproducible Python suite & synthetic datasets. `[PENDING E04–E09]` |
| **6** | **Experimental cost** *(INR, `ESTIMATE — no vendor quote`)* | **₹77,970 – ₹3,16,080** *(Track A)* or **₹44,275 – ₹2,04,000** *(Track B)* incl. 15–20% contingency; excl. student stipend. Highest cost & procurement burden. | **₹28,750 – ₹1,43,280** *(Pilot Only)* incl. 15–20% contingency; lower end ~₹29k–₹50k if internal lathe/microscope/micrometer/library exist. | **₹0 physical lab spend** (compute runs locally in existing Python `.venv`; library/open-access resources only). |
| **7** | **Completion risk** *(starting with NO lab access today!)* | **VERY HIGH** — requires confirmed lathe/supplier, EHS approval, fume hood, fixture, 5-role blinding, microscope, 3D/SEM-EDS, Pilot PASS, AND 2–3 main lathe shifts + 1,248 readings inside BTP calendar. High chance of partial/stalled finish! | **MODERATE** — much smaller physical footprint (`10+10+4`), 1-day trial, soft-mech fallback if EHS delays etching; computational backbone guarantees a complete, strong thesis even if pilot pauses/fails! | **LOW** — zero external hardware, procurement, supplier, or EHS dependencies. Execution risk is strictly analytical/framing/scope quality. `[PENDING E04–E09]` |
| **8** | **Publication potential** | **Strongest** (*CIRP J. Manuf. Sci. Technol.*, *Precision Engineering*, *Wear*, *J. Manuf. Process.*, *Measurement*) *if* Pilot PASS + clean Tier 1/2 + 3D/SEM-EDS succeed. | **Good** (*Measurement Science and Technology*, *J. Intell. Manuf.*, *IJAMT*, *Precision Eng.* technical note / protocol+pilot paper, *CIRP* workshop/conference). `[PENDING E04–E09]` | **Good in niche / data-hygiene venues** (*SoftwareX*, *Data in Brief*, *Measurement* methodological note, *J. Manuf. Syst.* perspective/audit, ML-for-manufacturing benchmark paper). `[PENDING E04–E09]` |

---

## 3. Provisional Recommendation *(Assuming NO Confirmed Lab Access Today)*

> [!IMPORTANT]
> **Provisional Strategy (Pending Wave 2 `E04–E09` & Institutional Access Confirmation):**  
> - **Do NOT commit the BTP schedule to Track 1 today.** Without confirmed lathe/supplier access, EHS sign-off, calibrated optics, and verified Tier 1/2 worn controls, Track 1 carries unacceptable completion risk.  
> - **Primary Conditional Target: `Track 2` (Computational + Limited Physical Pilot)** — *pursue actively ONLY IF* written institutional access to (a) a turning lathe/retired insert stream, (b) optical microscope + stage micrometer, and (c) EHS clearance (or approved soft-mechanical-only pilot scope) is obtained before the supervisor's go/no-go milestone date (`[TBD]`). Track 2 preserves an **upgrade path to Track 1** *only* if all 8 Pilot Gates PASS and funds/time remain.  
> - **Hard Guaranteed Fallback: `Track 3` (Computational-Only)** — *lock immediately* if lab access remains unconfirmed past the milestone deadline, ensuring a zero-delay, 100%-reproducible, epistemically honest thesis with strong methodological depth.

### 3.1 Strict Non-Overclaim Rules for Track 3 (Computational-Only)

If Track 3 is selected, **ALL** of the following claims are **PROHIBITED** from the title, abstract, results, and conclusions:
1. **NO causal physical deposit-bias estimate** ($\hat{\theta}_{\mathrm{DiD}}$, µm shift, or % over/under-read from turning inserts — *no physical cleaning pairs exist!*).
2. **NO validated shop-floor cleaning rule** (*"clean when deposit exceeds X%"* or *"no-clean ok"* — retain [blocker_D_safe_rule.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_D_safe_rule.md) conservative default!).
3. **NO empirical Co-leaching or reagent-efficacy conclusions** from simulations or unverified `HTTP 403` literature summaries.
4. **NO conflation of public milling/sawing/heavy-wear archives** (`ELTE-TCM-46k`, `Nonastreda`, `Tandler 2026`, `Zenodo 19239341` where only `2.3%` are $\le 0.30\,\mathrm{mm}$) with clean/dirty paired carbide turning data.
5. **NO framing of synthetic noise/MNAR/label-error rates** as "observed shop-floor prevalences" — always label them *model-based operating characteristics under explicit planning assumptions*.

### 3.2 Title Alignment by Final Selected Track *(Cross-Ref. [blocker_B_rq_title.md §5](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_B_rq_title.md))*

| Final Track | Recommended Title Framing |
|---|---|
| **Track 1** *(Pilot PASS, Tier 1/2 valid)* | **C2 / C3:** *"Effect of Adhered Material Removal on Optical Flank-Wear Measurement in Carbide CNC Turning: Protocol, Uncertainty, and Feasibility Analysis"* (or **C3** narrowing out *"cleaning-rule"*). |
| **Track 2** *(Pilot complete; Tier 1/2 PASS)* | **C2:** Same neutral framing — emphasizing *Protocol, Uncertainty, and Feasibility Analysis*. |
| **Track 2** *(Pilot complete; Tier 1/2 FAIL!)* | **C4 Fallback:** *"Paired Optical Flank-Wear Shifts and Measurement Uncertainty Before and After Deposit Removal in Carbide CNC Turning"* (drops *"Controlled"*!). |
| **Track 3** *(Computational-Only)* | *New dedicated title required in Wave 4* — e.g., *"Measurement Uncertainty, Label Corruption, and Control-Gate Design for Optical Flank-Wear Assessment in CNC Turning: A Computational and Public-Dataset Audit"* *(zero causal cleaning-effect claim!)*. |

---

## 4. Go / No-Go Milestone Decision Triggers *(Dates `[TBD by Supervisor]`)*

| Decision Milestone | Target Date | Concrete Trigger Check | Outcome A → Move To | Outcome B → Fallback To |
|---|---|---|---|---|
| **M1 — Lab & EHS Confirmation** | `[TBD]` | Written workshop/supplier + microscope + EHS (or soft-mech) sign-off? | **YES → Execute Track 2 Pilot** | **NO → Lock Track 3** |
| **M2 — Pilot Gate Review (§4.2)** | `[TBD]` | All 8 Pilot Gates (`physical_protocol.md §4.2`) = PASS + departmental funds for Main? | **YES → Upgrade to Track 1** | **NO / Inconclusive → Close as Track 2** (with honest fallback estimand if controls failed!) |
| **M3 — Wave 4 Final Synthesis** | `[TBD]` | Integrate `[PENDING E04–E09]` results into §2 matrix & lock final title/thesis structure | Freeze track & final claims | N/A |

---

## 5. Placeholders Reserved for Wave 4 Sign-Off

- `[PENDING E04–E09]`: Wave 2 computational & public-dataset experiment results (registration/matching audits, ExtraDrey geometric/interference analysis, optical/segmentation stress tests, label-leakage audits on Zenodo/Vicomtech/Nonastreda, etc.).
- `[TBD by Supervisor]`: Exact M1/M2/M3 calendar deadlines, confirmed departmental budget ceiling in INR, and institutional access verification for lathe/microscope/3D/SEM-EDS/ISO 3685.
- `[PENDING Local Quotes]`: Replace every `ESTIMATE (no vendor quote)` INR range in [physical_protocol.md §6](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/protocol/physical_protocol.md) before approving any procurement.
