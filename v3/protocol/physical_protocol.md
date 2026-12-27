# Revised Physical Protocol, Feasibility Pilot, Workload & INR Budget (Deliverable J — Phase VIII)

> [!CAUTION]
> **NO LABORATORY ACCESS IS CONFIRMED TODAY.**  
> No CNC lathe, carbide insert lot, steel bar stock, optical microscope, 3D profilometer, SEM-EDS slot, kinematic fixture, chemical reagent, fume hood, EHS risk assessment, vendor quote, or retired-insert shop supplier has been secured or approved as of this writing. **Nothing in this document asserts confirmed equipment, model numbers, approvals, or pricing.** Every rupee figure is explicitly tagged **`ESTIMATE (no vendor quote)`**.

**Companion bench sheets:** [recording_templates.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/protocol/recording_templates.md)  
**Verified Wave 1 inputs:** [blocker_A_controls.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_A_controls.md) · [blocker_D_safe_rule.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_D_safe_rule.md) · [decision_flowchart_v3.mmd](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/decision_flowchart_v3.mmd) · [v3/stats/REPORT.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/stats/REPORT.md) · [v3/uncertainty/REPORT.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/REPORT.md) · [standards_applicability.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/lit/standards_applicability.md) · [evidence_matrix.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/lit/evidence_matrix.md)

---

## 1. Confirmed vs. Proposed/Unsecured Resources & Procurement Checklist

| Resource / Prerequisite | Status Today | Needed For | Actionable Confirmation / Procurement Artefact | Blocking Gate |
|---|---|---|---|---|
| Wave 1 stats, GUM, literature, public-data audits | **CONFIRMED** (local repo) | Design, gates, Track 3 | Git-tracked files in `v3/stats/`, `v3/uncertainty/`, `v3/lit/`, `v3/data/` | None |
| **ISO 3685:1993 full text** (§8.3 & Annex G Zone B) | **UNSECURED** | Exact Zone B / notch rule | Library loan PDF or purchased copy (`ref 9151`; note ISO 8688-2 is `ref 16092`, analogy only) | Blocks Step 5 & Form P4 |
| **Bushlya (2024) & Bertolini (2023) full texts** | **UNSECURED** (`HTTP 403`) | Final literature check | Legal browser/institutional library PDF inspection | Blocks final thesis lit. |
| **Institutional EHS risk assessment & approval** | **UNSECURED** | Any chemical cleaning | Written risk assessment signed by supervisor + EHS officer; SDS binder at bench; waste manifest | **HARD STOP on etching** |
| **Certified fume hood, PPE & neutralizer/waste drum** | **UNSECURED** | Any chemical cleaning | Lab-safety walk-through sign-off + hood face-velocity tag + labeled hazardous-waste container | **HARD STOP on etching** |
| **CNC lathe + operator (Track A)** | **UNSECURED** | Fresh-insert cutting | Written departmental workshop slot booking (1-day trial + 2–3 main shifts) | Selects Track A vs B |
| **Named retired-insert supplier (Track B fallback)** | **UNSECURED** | Retired shop stream | Letter/email confirming single alloy/grade/coating/operation + **≥40 intake photos** | Selects Track B vs Track 3 |
| **Carbide turning inserts (1 ISO grade/coating, 1 lot)** | **UNSECURED** | Pilot / Track A (+ Tier 4) | Purchase order + manufacturer grade/coating datasheet + batch ID (no milling inserts!) | Blocks Step 1 |
| **Traceable steel bar lot (Track A)** | **UNSECURED** | Track A cutting | Material test certificate (MTC) / heat number + hardness check across bar face | Blocks Step 3 |
| **Optical microscope + camera + stage micrometer** | **UNSECURED** | All optical imaging | Confirmed model/NA/pixel pitch, lighting stability check, certified stage micrometer serial ID | Blocks Step 4 |
| **Kinematic seating fixture** | **UNSECURED** | Repeatable remounting | Workshop CAD drawing, machined dowel-stop block, clamp torque spec, pilot repeatability check | Blocks Step 4 |
| **3D optical profilometer / confocal / WLI slot** | **UNSECURED** | Height/roughness/volume subset | Confirmed CIF/lab booking for ≥4 pilot + 12–16 main corners (else optical-only scope fallback) | Blocks 3D verification |
| **SEM-EDS instrument & technician slot** | **UNSECURED** | Co-leaching / residual film | Confirmed booking for ≥4–8 pilot + 12–16 main corners (else mark `chemically_unverified`) | Blocks EDS verification |
| **Trained personnel (5 distinct roles)** | **UNSECURED** | Blinding firewall | Written availability + anonymization consent: 1 Coordinator, 2 Graders, 1 Etcher, 3 Readers | Blocks Step 6 & 14 |

---

## 2. Cleaning-Method Validation Framework (Design Level Only)

> [!WARNING]
> **MANDATORY CHEMICAL SAFETY RULE:**  
> This protocol **does NOT prescribe operational execution** (exact recipes, bath volumes, immersion times, or heating procedures) for hazardous chemical reagents. **Zero chemical cleaning may proceed** until: (1) written institutional EHS risk assessment is signed, (2) supplier **SDS** are posted at the bench, (3) work is confined strictly inside a **certified fume hood**, (4) approved **PPE** (nitrile gloves, chemical splash goggles, lab coat, face shield if splash risk) is worn, (5) **neutralization & labeled hazardous-waste storage** are active (**zero drain disposal**), and (6) a **qualified supervisor/lab technician** is present. **Hydrofluoric acid (HF) is EXPLICITLY EXCLUDED** without specialized institutional HF authorization, dedicated hood, calcium gluconate kit, medical emergency protocol, and trained supervision.

### 2.1 Candidate Removal Methods Compared (Design-Level Evaluation)

| Method & Lit. Context | Coating Impact | WC Substrate Impact | Co Binder Impact | Wear Morphology & Roughness | Edge Geometry & Optical Contrast | EHS Risk Class | V3 Protocol Status |
|---|---|---|---|---|---|---|---|
| **1. Soft mechanical stylus** (hardwood/bamboo/soft PTFE/plastic; adapted from **ISO 8688-2:1989 cl. 7.5** *end-milling analogy*, `ref 16092`) | Very low risk if softer than coating (verify no brass/steel wire used!) | Negligible | Zero chemical leaching | Leaves strongly welded roots & thin O-rich smears intact; may smear soft metal across grooves | Preserves $p_j$ & edge hone; may fail to clean critical $q_j$ ribbon cleanly | **Low** (dust/eye PPE; standard shop debris) | **MANDATORY FIRST-PASS SUB-BLOCK** (8–12 dep. corners imaged *before* any chemical step) |
| **2. Dilute HCl** *(design candidate only — exact conc./temp./time TBD post-EHS & pilot!)* Cf. Hoier (2018) *unspec. diluted HCl*; Seid Ahmed (2017) *unspec. HCl*; **CAUTION:** Holmberg (2024) used **`37% HCl, ~75 °C, 1 h`** (extreme — NO clean control!) | CVD $\mathrm{Al_2O_3}$ relatively resistant; TiN/TiAlN/PVD edges may undercut at breaches | WC grains fairly inert, **but** grain pull-out occurs once Co matrix dissolves | **HIGH RISK if concentrated/heated/prolonged** ($\mathrm{Co}+2\mathrm{HCl}\to\mathrm{CoCl_2}+\mathrm{H_2}\uparrow$); ambient dilute stepwise exposure *must* be tested on Tier 1/2 controls! | Can open capillary pits/cracks and alter $S_a$ if over-etched; may miss passive O-rich films (Hoier 2019) | Potential edge blunting/recession of $q_j$; bright metallic contrast change on exposed WC–Co | **High** (corrosive acid, HCl vapor, $\mathrm{H_2}$ micro-bubbles; fume hood + neutralization req.) | **PRIMARY CANDIDATE** *for carbon/low-alloy steel only*, strictly ambient/low-conc., stepwise, **gated by Tier 1/2 TOST & SEM-EDS** |
| **3. Aqueous $\mathrm{FeCl_3}$** *(design candidate only)* Cf. **Baskutis et al. (2026)** `40% aq. FeCl₃` on AISI 316L WNMG carbide (rake-face post-etch only, NO clean control!) | Typically milder on ceramic coatings than hot conc. HCl; check PVD edges on Tier 4 | WC inert; check for staining/salt deposition | **Moderate–High risk** (oxidative dissolution of metallic Co via $\mathrm{Fe^{3+}}$ reduction; unquantified in Baskutis 2026!) | Risk of brownish iron-oxide/hydroxide staining inside grooves mimicking deposit/discoloration | Good contrast if rinsed thoroughly; staining degrades optical edge segmentation | **Moderate–High** (corrosive oxidizer, heavy staining, metal-salt haz-waste) | **ALTERNATIVE CANDIDATE** (esp. stainless steels; requires Tier 1/2 worn-control & stain-free rinse validation) |
| **4. Alkaline solutions / $\mathrm{NaOH}$** Cf. **Kretschmer et al. (2023)** (saturated LiOH/NaOH/KOH/CsOH recycling study) | **SEVERE HAZARD on Al-bearing PVD coatings** (`AlCrN`, `AlTiN`, `TiAlN` interlayers dissolve rapidly!) | WC–Co largely intact under mild recycling conditions (check specific grade) | Generally lower Co leaching than strong acids | Rapid stripping of Al-containing coating changes apparent $q_j$ catastrophically! | Destroys coating-to-land boundary on Al-PVD inserts; unsuitable unless verified uncoated/Al-free | **High** (caustic corrosive, severe eye/skin burn hazard; neutralization req.) | **EXCLUDED for Al-containing PVD coatings**; consider *only* for uncoated or non-Al ceramic coatings after EHS & Tier 4 check |
| **5. Hydrofluoric acid (HF)** Cf. **Saketi et al. (2019)** `40% HF, 20 min, RT` on Ti-6Al-4V (post-etch only, NO clean control!) | Can attack oxide/$\mathrm{Al_2O_3}$ coatings aggressively | Risk of binder/grain-boundary attack depending on grade | Unverified without worn controls | Severe corrosion/etch risk | Severe damage risk | **EXTREME / FATAL** (penetrating systemic $\mathrm{F^-}$ toxicity, hypocalcemia, cardiac arrest, bone necrosis) | **EXPLICITLY EXCLUDED** in V3 BTP baseline (no Ti-6Al-4V or HF work permitted without specialized institutional approval) |

### 2.2 Measurable Treatment-Success Criteria *(Visual Cleanliness Alone Is NOT Sufficient!)*

Per Hoier (2019), an optically "clean" insert can retain sub-micron O-rich transfer films that alter reflectance and boundary position. Therefore, treatment **success** on deposit-bearing corners requires **ALL** applicable metrics below:

| Criterion Level | Measurable Metric | Provisional Pass Threshold *(confirm post-EHS/pilot)* | Applies To |
|---|---|---|---|
| **Optical Residual Area** | Post-cycle remaining visible deposit area fraction $f_{\mathrm{dep,post}}$ at high mag. | $f_{\mathrm{dep,post}} \le 2\%$ of Zone B *(ideal $0\%$)* | 100% of deposit corners (post each cycle) |
| **Critical-Boundary Clearance** | Number of 11 Zone-B stations with visible residual inside $q_j \pm 15\,\mu\mathrm{m}$ or $p_j \pm 15\,\mu\mathrm{m}$ | **$0 / 11$ stations** intersecting boundary guard margin | 100% of deposit corners |
| **Stepwise Convergence (`W2` subset)** | Absolute mean shift between terminal cycle and extra repeat cycle: $\|W_1^* - W_2\|$ | Median $\|W_1^* - W_2\| \le \delta_{\mathrm{conv}}$ *(provisional $\le 5\,\mu\mathrm{m}$ or within $U_{k=2}$ repeat floor)* | $W_2$ stability subset (4 pilot / 12 main) |
| **Cohort Completeness Rate** | Share of recruited deposit corners achieving verified clear state within $\le 3$ cycles | **$\ge 75\%$** *(below 75% pauses/fails pilot gate!)* | Pilot & main cohort |
| **Chemical Removal Verification (EDS subset)** | Relative drop in workpiece-unique element counts (e.g., $\mathrm{Fe/Cr/Ni}$ at former deposit site vs. baseline; cf. Seid Ahmed 2017) | **$\ge 90\%$ reduction** to near-background *(flag persistent $\mathrm{O}$-rich/$\mathrm{Fe}$ trace as `residual_film` — do NOT claim 100% bare carbide!)* | Stratified subset (≥4 pilot; ≥12–16 main; if SEM-EDS secured) |
| **3D Height Verification (3D subset)** | Residual protrusion height $z_{\max}$ above fitted unworn flank / wear-land plane | Removal of macroscopic positive bump ($h_{\mathrm{res}} \le$ baseline roughness $3 S_q$ or $\le 5\,\mu\mathrm{m}$) | Stratified subset (if 3D secured) |

### 2.3 Measurable Treatment-Damage Criteria *(Linked to Tiers 4, 1/2 & 3D/SEM-EDS)*

| Control Tier / Arm | Measurable Damage Metric | Acceptable Limit (NO Damage) | Trigger Action if Violated |
|---|---|---|---|
| **Tier 4 (Unused coated corners)** | Optical blistering, delamination, peeling, pinhole corrosion, colour shift, or edge-hone alteration at high mag. | **Zero ($0/n_{\mathrm{T4}}$)** corners showing coating loss/blistering/pitting | **Immediate STOP** — reagent incompatible with coating! Pivot method/abort etching. |
| **Tier 1/2 (Naturally worn controls)** | **TOST equivalence gate** on insert-level mean $\bar{\Delta}_1^{\mathrm{clr}}$ (90% CI vs. $[-\delta_{\mathrm{eq}}, +\delta_{\mathrm{eq}}]$) | **90% CI wholly inside $[-\delta_{\mathrm{eq}}, +\delta_{\mathrm{eq}}]$** (`±5.0 µm` target, or `±7.5 µm` if pre-specified; see §4.2!) | **FAIL / INCONCLUSIVE** — causal attribution BLOCKED; pivot or report uncontrolled shift only. |
| **Tier 1/2 (Worn control micro-defects)** | New micro-chipping, notch expansion, or boundary blur causing loss of readable stations | **Zero** new chipped stations; $\le 1$ control corner dropping below 11/11 readability | Quarantine affected specimen; audit cycle exposure. |
| **3D Profilometry Subset** *(if secured)* | Roughness change $\Delta S_a$ inside clean worn land & **3D wear-volume jump audit** (explicitly screening for the *Seid Ahmed 2017 Fig. 6* anomaly!) | $\Delta S_a$ within pre-pilot baseline measurement noise; no unexplained wear-volume increase $>15\%$ on Tier 1/2 controls | Flag chemical etching attack / hidden-cavity confounding; withhold causal volume claims. |
| **SEM-EDS Subset** *(if secured)* | Atomic/wt% **$\mathrm{Co/W}$ ratio drop** inside worn land (pre vs. post treatment, Tier 1/2) & new intergranular WC pull-out pits | No statistically consistent $\mathrm{Co/W}$ depletion *(provisional alert threshold: $>20\%$ relative drop in $\mathrm{Co/W}$, refine on pilot)* + no widespread WC pull-out | **Confirmed Co binder leaching** — mark `treatment_damage`, halt aggressive chemical route, pivot to soft mechanical or report limitation! |

---

## 3. Complete 18-Step Standard Operating Procedure (SOP)

**Role definitions (strict separation of duties for blinding integrity):**
- **`Coordinator`:** Owns specimen roster, randomization script, blinding key (`raw_id ↔ blind_id`), manifest hashes, and gate checks. **Never reads `VB_B`.**
- **`Machinist`:** Executes Track A cutting trial/passes (or intakes Track B retired batch).
- **`Grader` (`G1`, `G2`):** Two *non-reader* personnel scoring pre-treatment deposit fraction $f_{\mathrm{dep}}$, boundary intersection, and eligibility tier (`1/2/dep/excluded`). **Never reads `VB_B`.**
- **`Etcher`:** EHS-authorized technician performing soft mechanical sub-block, approved chemical cycles, rinsing/drying, and high-mag post-cycle checks. **Never reads `VB_B`.**
- **`Reader` (`R1`, `R2`, `R3`):** Three trained measurers reading **anonymized, intermixed** images (`W0`, `W1*`, `W2`) without knowing treatment state or deposit grade.
- **`SEM-Tech`:** Operates 3D profilometer / SEM-EDS on blinded IDs (if secured).

| Step | Activity | Key Technical Rules & Checks | Role | Blinded? | Randomized? | Repeated? | Form / Output |
|---:|---|---|---|:---:|:---:|:---:|---|
| **1** | **Specimen ID assignment** | Assign permanent laser/tray-etched `insert_id` (parent cluster!) + corner ID (`A/B/C/D`), keeping ISO turning grade verified (no milling inserts). | `Coordinator` | No | No | No | **Form P1** |
| **2** | **Intake eligibility & Tier check** | Verify single alloy/grade/coolant regime, regular wear mode ($0.10 \le W_0 \le 0.45\,\mathrm{mm}$, no gross fracture/notch intrusion into Zone B), OOD check (`State 4`). | `Coordinator` + `G1` | No | No | No | **Form P1** |
| **3** | **Fresh-edge baseline / cutting** *(Track A)* or **stream intake** *(Track B)* | Track A: photograph fresh unworn corners *before* cutting (exact $p_j$ datum!), then machine controlled passes at fixed $f, a_p$, logged $V_c$, MTC-verified bar lot. Track B: receive ≥40 intake-screened retired corners from single supplier. | `Machinist` + `Coordinator` | No | Run order randomized across bars/inserts | No | **Form P1** + cutting log |
| **4** | **Kinematic fixture & optical calibration** | Seat calibrated stage micrometer; verify X/Y scale (`mm/px`), distortion check, lighting intensity, and tilt alignment **pre- and post-session**. Log micrometer serial ID. | `Coordinator` | No | No | **YES** (start & end of every session) | **Form P2** |
| **5** | **Zone B & check-landmark definition** | Confirm exact ISO 3685 Zone B boundaries (post-library PDF check), exclude Zones C & N; define 11 stations (10% spacing) + stable unworn flank fiducials + **≥1 held-back check landmark** outside Zone B. | `Coordinator` | No | No | No | **Form P2** |
| **6** | **Pre-treatment optical capture (`W0`)** | Capture wide overview + high-mag Zone B view. Unclamp, rotate/clear, **re-seat kinematically** for $k=3$ (pilot) or $k=2$ (main) independent remounts. Verify focus/no saturation (prevent ExtraDrey/CTU glare!). | `Coordinator` / Operator | No | Capture order randomized within session | **YES** ($k=3$ pilot / $k=2$ main) | **Form P2** + raw TIFF/PNG |
| **7** | **Pre-treatment deposit grading** | Score `f_dep`, spatial zone (`Z1–Z4`), **critical-boundary intersection** ($q_j \pm 15\,\mu\mathrm{m}$, $p_j \pm 15\,\mu\mathrm{m}$), and assign `Tier 1 / Tier 2 / Deposit / Tier 4`. **≥20% dual-grader overlap** (`G1`, `G2`); compute Cohen's $\kappa$ & ICC. | `G1`, `G2` *(non-readers!)* | Blinded to downstream reads | Image order randomized | **YES** (≥20% overlap by `G2`) | **Form P3** |
| **8** | **Control matching & subset selection** | Frequency-match Tier 1/2 controls to deposit corners within $\pm 0.05\,\mathrm{mm}$ $W_0$ strata. Randomly select: (a) soft-mechanical sub-block (8–12 dep.), (b) `W2` stability subset (4 pilot / 12 main), (c) stratified 3D/SEM-EDS subset (≥4–8 pilot / 12–16 main, incl. hard cases & controls). | `Coordinator` | No | **YES** (stratified random draw, fixed seed!) | No | **Form P1** + seed log |
| **9** | **Optional soft-mechanical pre-pass** *(subset)* | Gently wipe deposit subset with clean hardwood/plastic stylus (ISO 8688-2 cl. 7.5 analogy); log pressure qualitatively; **re-image high-mag + `W_mech`** *prior* to any chemical step. | `Etcher` | No | Subset random | No | **Form P5** |
| **10** | **Stepwise chemical removal** *(EHS-gated!)* | **ONLY after signed EHS approval.** Apply approved reagent inside fume hood ($\le 3$ stepwise cycles). **Process matched Tier 1/2 & Tier 4 controls through the EXACT IDENTICAL cycle sequence!** Rinse thoroughly (DI water + dry); neutralize & store spent reagent in haz-waste drum. | `Etcher` | **Partial** (coded tray IDs where safe) | **YES** (interleave dep. & ctrl trays per batch!) | **YES** ($\le 3$ cycles until stop rule) | **Form P5** |
| **11** | **Post-cycle removal & damage check** | High-mag optical check after **every** cycle. Stop when (a) $f_{\mathrm{dep}} \le 2\%$ & $0/11$ boundary hits, OR (b) residual persists unchanged across 2 consecutive cycles, OR (c) max 3 cycles reached, OR (d) **any Tier 4 / visible damage appears** (immediate STOP!). | `Etcher` (+ `G1` check) | No | No | **YES** (after each cycle) | **Form P5** |
| **12** | **Post-removal capture (`W1*` & `W2`)** | Re-image every corner with identical fixture, lighting, objective, and **$k$ independent remounts** (`W1*`). On `W2` subset, execute 1 additional approved cycle + `k` remounts (`W2`). Pre/post micrometer check per session. | `Coordinator` / Operator | No | Capture order randomized | **YES** ($k=3$ pilot / $k=2$ main) | **Form P2** + raw TIFF/PNG |
| **13** | **3D profilometry & SEM-EDS verification** *(subset)* | Measure signed height profile, $S_a$, wear volume, $\mathrm{Co/W}$ ratio, and residual $\mathrm{Fe/Cr/Ni/O}$ on the stratified subset (ideally paired pre/post on ≥4 pilot corners if booked!). | `SEM-Tech` | **YES** (blind IDs only) | **YES** (intermixed run order) | Optional repeat on 2 corners | **Form P5** + raw exports |
| **14** | **Pair registration & manifest locking** | Register `W0 ↔ W1*` (and `W2`) on unworn flank features outside Zone B; compute held-back **check-landmark residual**. Flag any pair exceeding gate `G` (`5.0 µm` provisional; tighten to `2–3 µm` if achievable!) as `registration_failure` (`State 5`). Compute SHA-256 hashes & bind manifest (prevents ExtraDrey R21 mismatches!). | `Coordinator` | No | No | Check against held-back landmark | **Form P2** + SHA-256 manifest |
| **15** | **Blinding, renaming & block randomization** | Strip filenames, metadata, timestamps, and cycle tags. Assign random `blind_img_id`. **Intermix all groups, states (`W0`/`W1*`/`W2`), and remounts into one locked reading block** (or balanced sub-blocks). Lock `key_file` offline until Step 17! | `Coordinator` | **YES (creates firewall)** | **YES** (full permutation, fixed seed) | No | Locked `key_file` (escrowed) |
| **16** | **Blinded fixed-station reading (`p_j`, `q_j`)** | Readers mark $p_j$ **once per registered pair** (on `p_j` reference overlay) and click $q_j$ across 11 stations on every blinded image. Log **exact 7-state outcome code** + **perceived-cue flag** (e.g., "could guess pre/post?"). No communication among readers! | `R1`, `R2`, `R3` | **YES (double-blind to state & tier!)** | **YES** (unique random order per reader) | **YES** (3 readers + ≥10% intra-reader dupes) | **Form P4** |
| **17** | **Unblinding & statistical execution** | After **all** reader logs are SHA-256 locked, unblind via `key_file`. Execute V3 analysis pipeline: insert-clustered DiD, TOST control gate (90% CI), excess spread $\hat{\sigma}_{\mathrm{exc}}$, ANOVA Gauge R&R, correlated 16-term GUM, 3-state guard-band labels, MNAR bounds, and exploratory `RQ3` LOIO-CV *(no validated rule claim!)*. | `Coordinator` + Analyst | Unblinded *only* after lock | N/A | Scripted & unit-tested | Locked results JSON + report |
| **18** | **Handling failures, quarantine & missingness** | **ZERO silent deletions!** Every recruited corner stays in the intake denominator and receives **exactly 1 of the 7 outcome states** (`fully_measurable`, `partially_obscured`, `completely_unreadable`, `registration_failure`, `incomplete_removal`, `treatment_damage`, `unresolved`). Compute Manski & pattern-mixture tipping-point bounds whenever missingness $>0\%$. | `Coordinator` + Analyst | Audit trail permanent | N/A | Re-audit 100% of excluded rows | **Form P6** + CONSORT-style flow |

---

## 4. Feasibility Pilot Design & Prespecified Stop/Go Gates

> **NON-NEGOTIABLE RULE: DO NOT AUTO-PROCEED TO MAIN STUDY.**  
> Pilot corners are **excluded from confirmatory main-study estimates**. The main study cannot begin until the supervisor reviews the signed pilot report and checks every gate below.

### 4.1 Pilot Cohort & Main-Study Design Options *(Exact Wave 1 Figures — [v3/stats/REPORT.md §3.4](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/stats/REPORT.md))*

| Design Option | Inserts (`dep/clr/unused`) | Analyzable Corners (`dep/clr/unused`) | Recruit w/ Attrition | `k` / `W2` | Assumed SD (`dep/clr`, µm) | SE (µm) | 95% HW normal / insert-t (µm) | TOST ±15 pwr (`θ=0 / 5`) | Captures / Read. / Clicks (analyz.) | Clicks w/ Attr. |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| **Pilot (Feasibility & MSA)** | `4 / 4 / 2` | `10 / 10 / 4` | `15% → 12/12/5` | `3` / `4` | `15 / 10` | `7.21` | `14.13 / 19.90` | `0.235 / 0.195` | `156 / 468 / 5,940` | `7,095` |
| **Lean Track A** | `12 / 8 / 2` | `36 / 24 / 6` | `20% → 45/30/8` | `2` / `8` | `12 / 8` | `3.27` | `6.40 / 6.86` | `0.994 / 0.903` | `280 / 840 / 11,418` | `14,223` |
| **Primary Recommended Main** | **`18 / 12 / 3`** | **`54 / 36 / 8`** | **`20% → 68/45/10`** | **`2` / `12`** | **`15 / 10`** | **`3.33`** | **`6.53 / 6.83`** | **`0.994 / 0.900`** | **`416 / 1,248 / 16,962`** | **`21,087`** |
| **High-Precision Main** | `40 / 40 / 4` | `120 / 120 / 10` | `20% → 150/150/13` | `2` / `16` | `15 / 15` | `2.45` | `4.80 / 4.88` | `1.000 / 0.992` | `1,032 / 3,096 / 42,306` | `52,701` |

*(All rows assume $m=3$ corners/insert, $\mathrm{ICC}=0.30$, $r=3$ readers, 11 stations, mark-once registration; $W_2$ uses $k$ remounts per corner: e.g., Pilot `(10+10+4)×2×3 + 4×3 = 156` captures. Click formula: `nt×r×11 + readings×11`.)*

### 4.2 Eight Pilot Evaluation Dimensions & Prespecified Pass / Inconclusive / Fail Gates

| # | Pilot Dimension Tested | Metric / Diagnostic | **PASS** *(Eligible to proceed)* | **INCONCLUSIVE** *(Pause — 1 bounded fix/re-pilot)* | **FAIL** *(Halt causal main study — fallback!)* |
|---:|---|---|---|---|---|
| **1** | **Worn-control availability** *(Blocker A)* | Matched Tier 1/2 corners ($W_0 \pm 0.05\,\mathrm{mm}$) + dual-grader $\kappa$ | $\ge 8/10$ usable Tier 1/2 controls **AND** $\kappa \ge 0.70$ | $5\text{--}7/10$ controls OR Tier 2 only ($0\%$ yield $<3$) OR $\kappa \in [0.50, 0.70]$ | $<5/10$ matched worn controls attainable OR $\kappa < 0.50$ |
| **2** | **Removal completeness** | Share of dep. corners passing §2.2 after $\le 3$ cycles (+ `W2` conv.) | $\ge 75\%$ clear ($f_{\mathrm{dep}} \le 2\%$, $0/11$ boundary hits) | $60\text{--}74\%$ clear OR minor unverified film on EDS | $<60\%$ clear ($>25\%$ persistent residuals per V2/V3 gate) |
| **3** | **Substrate & coating damage** *(Blocker F TOST!)* | **Tier 1/2 insert-level TOST 90% CI** vs. $[-\delta_{\mathrm{eq}}, +\delta_{\mathrm{eq}}]$ + **Tier 4** + **SEM/EDS** | **90% CI wholly inside $[-\delta_{\mathrm{eq}}, +\delta_{\mathrm{eq}}]$** (`±5 µm` or pre-set `±7.5 µm`) **AND** $0/4$ Tier 4 damage **AND** no $\mathrm{Co/W}$ drop $>20\%$ | **90% CI crosses $\pm\delta_{\mathrm{eq}}$** (noisy/underpowered pilot; e.g., at $n=10, \text{SD}=10.2\,\mu\mathrm{m}$, TOST is `94%` inconclusive!) with $0/4$ Tier 4 damage | **90% CI wholly outside $\pm\delta_{\mathrm{eq}}$** (unacceptable shift!) OR **any** Tier 4 coating loss OR confirmed Co leaching |
| **4** | **Optical resolution vs. $\delta$** | Measured pilot GUM $U_{k=2}(\Delta W)$ and $\mathrm{TUR} = \delta / U_{k=2}$ | $\mathrm{TUR} \ge 1.5$ at chosen $\delta$ *(e.g., $U \le 10\,\mu\mathrm{m}$ at $\delta=15$, or adopt $\delta=20\text{--}30\,\mu\mathrm{m}$!)* | $\mathrm{TUR} \in [1.0, 1.5)$ (weak resolution — tighten fixture/k/G or soften claim to group-mean only!) | $\mathrm{TUR} < 1.0$ (unresolvable single-corner shift; e.g., $U > 15\,\mu\mathrm{m}$ at $\delta=15$) |
| **5** | **Registration reliability** | % pairs passing held-back check-landmark gate `G` ($\le 5.0\,\mu\mathrm{m}$, tighter if achievable) | $\ge 80\%$ pairs pass **AND** median residual $\le 3.0\text{--}5.0\,\mu\mathrm{m}$ | $65\text{--}79\%$ pass (improve fiducials/fixture/optics) | $<65\%$ pass ($>20\text{--}35\%$ `datum-failed`) |
| **6** | **Repeatability & re-sizing** *(Upper-80% SD limit!)* | ANOVA $\sigma_{\mathrm{rem}}, \sigma_{\mathrm{rdr}}, \mathrm{ICC}$; re-size main $N$ using **one-sided upper 80% SD limit** (`×1.293` at `df=9` corners; `×1.728` at `df=3` inserts; `×1.177` at `df=19` pooled) | Required main dep. corners **$\le 150$ cap** for target HW; pick **`k=2`** if $\sigma_{\mathrm{rem}} < \sigma_{\mathrm{rdr}}$, else keep `k=3` | Required dep. corners $90\text{--}150$ (feasible only if scope/budget approved) | Required dep. corners **$> 150$** (noise swamps feasible BTP cohort!) |
| **7** | **Workload realism** | Timed actual minutes/capture, clicks/min, reader fatigue error drift | Projected main study fits supervisor-approved hours/semester | Exceeds 1 reader/week plan → reduce $m$/add semi-auto assisted trace (pilot-benchmarked!) | Exceeds semester window |
| **8** | **Affordability** | Actual pilot spend extrapolated to main study vs. departmental budget cap | Projected total INR $\le$ confirmed departmental grant | Within 125% of grant → shift to **Lean Track A** or optical-only subset | Exceeds confirmed funds → cap at **Track 2 Pilot** or pivot to **Track 3** |

*Note on Pilot TOST power:* Per [v3/stats/REPORT.md §2.2](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/stats/REPORT.md), a tiny $n_{\mathrm{clr}}=10$ pilot at $\mathrm{SD}=10.2\,\mu\mathrm{m}$ yields `94.0%` **Inconclusive** (not false-PASS!) at $\delta_{\mathrm{eq}}=\pm 5\,\mu\mathrm{m}$. That is a **feature, not a bug** — it prevents declaring equivalence prematurely and informs whether $\delta_{\mathrm{eq}}=\pm 7.5\,\mu\mathrm{m}$ or a larger main control arm (`n_clr = 36–60`) is needed! If Gate 3 fails, execute the **mandatory fallback estimand** in [blocker_A_controls.md §5.3](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_A_controls.md) (*uncontrolled paired shift*, never causal deposit attribution).

---

## 5. Equal-Specimen-Count Workload Decomposition *(Matches Wave 1 `e02_sample_size.json`)*

V2's headline **`5.62×`** click reduction (`87,912 → 15,642`) conflated two completely different mechanisms. Table W1 cleanly separates **sample-size reduction** from **true protocol efficiency at equal $n$**:

| Comparison Tier | Cohort (`dep + clr + unused`) | `k` | Edge Marking | `W2` | Captures | Readings | Point Clicks | Click Ratio | Source of Saving |
|---|---|:---:|---|---:|---:|---:|---:|---:|---|
| V2 Reference (old protocol) | `111 + 111 + 0 = 222` | `3` | Twice (`p_j` + `q_j` each) | `0` | `1,332` | `3,996` | `87,912` | `1.00×` | Baseline |
| **Equal-$n$ @ 222: mark-once only** | `222` | `3` | **Once** per pair | `0` | `1,332` | `3,996` | `51,282` | **`1.71×`** | **True protocol efficiency** |
| **Equal-$n$ @ 222: `k=3→2` only** | `222` | `2` | Twice | `0` | `888` | `2,664` | `58,608` | **`1.50×`** | **True protocol efficiency** *(+1.32 µm U!)* |
| **Equal-$n$ @ 222: combined (no `W2`)** | `222` | `2` | **Once** | `0` | `888` | `2,664` | `36,630` | **`2.40×`** | **True protocol efficiency** |
| **Equal-$n$ @ 222: combined + `W2=12`** | `222` | `2` | **Once** | `12` | `912` | `2,736` | `37,422` | **`2.35×`** | **True protocol efficiency** |
| *Sample-size only (`222 → 90`, old proto)* | `45 + 45 + 0 = 90` | `3` | Twice | `0` | `540` | `1,620` | `35,640` | **`2.47×`** | **NOT efficiency!** *(bought by widening 95% HW `±5.0 → ±7.84 µm`)* |
| Equal-$n$ @ 90: V3 protocol + `W2=12` | `45 + 45 + 0 = 90` | `2` | **Once** | `12` | `384` | `1,152` | `15,642` | `2.28×` vs old-90 | Combined V2 headline: `2.467 × 2.278 = 5.62×` |
| **Equal-$n$ @ 98: V3 Rec. Main (old proto)** | `54 + 36 + 8 = 98` | `3` | Twice | `0` | `588` | `1,764` | `38,808` | `1.00×` | Reference for recommended cohort |
| **Equal-$n$ @ 98: V3 Rec. Main (V3 proto)** | `54 + 36 + 8 = 98` | `2` | **Once** | `12` | **`416`** | **`1,248`** | **`16,962`** | **`2.29×`** | **True protocol efficiency on V3 cohort** |

**Illustrative human-time check (`ESTIMATE`, NOT measured — replace in Pilot Step 7!):** At an illustrative manual clicking pace of `20–30 clicks/min` (including zoom/pan/7-state logging), `16,962` analyzable clicks (`21,087` w/ 20% attrition) equals roughly **`9.4–17.6 hours` total across all 3 readers combined** (`~3.1–5.9 h/reader`), *excluding* imaging capture (`~30–50 h` microscope session time depending on remount speed), setup, etching, and training! Semi-automatic edge-boundary assistance (reviewed by the blinded reader) will be benchmarked against manual clicking during the pilot.

---

## 6. Realistic Itemized Budget in INR *(ALL Values `ESTIMATE — no vendor quote`!)*

> [!NOTE]
> Ranges span **low-end (internal IIT/NIT/institute subsidized facility + library ISO access)** to **high-end (external commercial/CIF facility rates + direct purchase)**. **Zero vendor quotes have been obtained.** Do not commit funds without formal local quotations.

| # | Budget Category | Specification & Planning Basis | **Pilot Only** (`10–12` inserts) *(INR)* | **Rec. Main — Track A** (`33–42` inserts) *(INR)* | **Track B — Retired Stream** *(INR)* | Tag |
|---:|---|---|---:|---:|---:|---|
| 1 | **Consumables** | Lint-free wipes, lens paper, vials, sample trays, labels, degreaser, swabs, protective cases | ₹2,500 – ₹6,000 | ₹5,000 – ₹12,000 | ₹4,500 – ₹11,000 | `ESTIMATE (no vendor quote)` |
| 2 | **Carbide inserts** | 1 ISO turning grade/coating, single lot (est. ₹600–₹1,200/insert; Track B uses retired stream + 5–10 unused Tier 4) | ₹6,000 – ₹14,400 | ₹19,800 – ₹50,400 | ₹3,000 – ₹12,000 | `ESTIMATE (no vendor quote)` |
| 3 | **Steel bar lot** | Single traceable heat lot (~50–80 mm dia; 0.5–1.0 m pilot, 1.5–3.0 m main; MTC incl.) | ₹2,500 – ₹6,000 | ₹7,000 – ₹18,000 | ₹0 (N/A) | `ESTIMATE (no vendor quote)` |
| 4 | **Machining / CNC lathe time** | Internal workshop subsidized vs. external job-shop (1 shift pilot; 2–3 shifts / 12–24 h main) | ₹1,500 – ₹12,000 | ₹5,000 – ₹36,000 | ₹0 (N/A) | `ESTIMATE (no vendor quote)` |
| 5 | **Microscope, 3D & SEM-EDS slots** | Optical (int. ₹0–small fee); 3D/SEM-EDS (2–4 pilot / 16 main corners at CIF vs. external rate) | ₹2,000 – ₹16,000 | ₹12,000 – ₹55,000 | ₹12,000 – ₹55,000 | `ESTIMATE (no vendor quote)` |
| 6 | **Calibration artefact** | Certified glass stage micrometer / resolution reticle (reusable across phases) | ₹4,000 – ₹15,000 | ₹4,000 – ₹15,000 | ₹4,000 – ₹15,000 | `ESTIMATE (no vendor quote)` |
| 7 | **Kinematic fixture** | Machined steel/Al seating block, hardened dowel pins, clamp, fasteners (wire-EDM/CNC) | ₹3,500 – ₹12,000 | ₹5,000 – ₹16,000 | ₹5,000 – ₹16,000 | `ESTIMATE (no vendor quote)` |
| 8 | **Reagents, PPE & haz-waste** | Reagent (small lab grade), neutralizer, DI water, nitrile gloves, goggles, coat, waste drum disposal, wood/plastic styli | ₹3,000 – ₹10,000 | ₹6,000 – ₹18,000 | ₹6,000 – ₹18,000 | `ESTIMATE (no vendor quote)` |
| 9 | **Labour / tech / reader support** | Machinist/chem/SEM technician overtime or small reader honoraria *(excl. BTP student time = ₹0)* | ₹0 – ₹10,000 | ₹4,000 – ₹25,000 | ₹4,000 – ₹25,000 | `ESTIMATE (no vendor quote)` |
| 10 | **Standards access** | ISO 3685:1993 (`ref 9151`; ₹0 institute library vs. direct purchase; *no purchase of ISO 8688-2 required if library preview suffices*) | ₹0 – ₹18,000 | ₹0 – ₹18,000 | ₹0 – ₹18,000 | `ESTIMATE (no vendor quote)` |
| — | **Subtotal (pre-contingency)** | — | **₹25,000 – ₹1,19,400** | **₹67,800 – ₹2,63,400** | **₹38,500 – ₹1,70,000** | `ESTIMATE (no vendor quote)` |
| 11 | **Contingency (15%–20%)** | Re-cuts, broken corners, extra microscope/re-etch slots, shipping, GST variance | **₹3,750 – ₹23,880** | **₹10,170 – ₹52,680** | **₹5,775 – ₹34,000** | `ESTIMATE (no vendor quote)` |
| — | **TOTAL PLANNING BAND** | *(Excl. student stipend & overhead; verify GST & local institutional exemptions)* | **₹28,750 – ₹1,43,280** | **₹77,970 – ₹3,16,080** | **₹44,275 – ₹2,04,000** | `ESTIMATE (no vendor quote)` |

*Key budget note:* If the student's institute already owns a calibrated stage micrometer, library ISO 3685 access, internal CNC lathe, optical microscope, and basic PPE/fume-hood stock, **actual out-of-pocket Pilot spend can land near the lower end (~₹29k–₹50k)** — whereas **fully external commercial rates** (notably SEM-EDS + 3D + external CNC) push Track A Main toward ₹2.0–3.2 lakh. **Track 3 (Computational-Only) = ₹0 physical lab spend** (compute runs locally in existing Python venv).

---

## 7. Actionable Pre-Pilot Sign-Off Sequence

1. **Supervisor / Department check:** Confirm whether CNC lathe, optical microscope, stage micrometer, 3D/SEM-EDS, and ISO 3685 PDF exist internally (turns `UNSECURED` $\to$ `CONFIRMED`).
2. **EHS check:** Submit formal chemical risk assessment + reagent choice (matching selected alloy & coating!). Obtain written approval before purchasing or pouring any acid/oxidizer.
3. **Obtain 2–3 real vendor quotes** for carbide inserts, steel bar lot, fixture machining, and any external SEM/3D slots — overwrite every `ESTIMATE (no vendor quote)` cell before purchase.
4. **Execute Feasibility Pilot (10+10+4 corners)** strictly behind the **Form P0–P6** bench templates in [recording_templates.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/protocol/recording_templates.md).
5. **Convene formal Pilot Gate Review (§4.2):** Explicitly vote **PASS / INCONCLUSIVE / FAIL** — never auto-proceed!
