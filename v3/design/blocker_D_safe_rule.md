# Blocker D Redesign: Conservative Safe Decision Logic & Operational Rule States

**Issue ID:** `BLK-D` (P0)  
**Owner:** Wave 1 Track 3 (`@design-scope`)  
**Replaces:** `docs/bachelors-proposal/figures/workflow_tikz.tex:16–46` (especially node `o5`), plus prose in `05-methods.tex:55`, `01-background.tex:10`, `00-front.tex:13`, and `README.md:17`  
**Accompanying diagram:** `v3/design/decision_flowchart_v3.mmd`  
**Status:** Design complete (`in_progress` pending V3 TikZ/prose integration)

---

## 1. Exhaustive Audit of Unsafe Decision Paths in V2

| # | File & Line | Exact V2 Text | Why Unsafe | Required Replacement |
|---|---|---|---|---|
| **1** | `docs/bachelors-proposal/figures/workflow_tikz.tex:32` (`o5`) | `\textbf{Cleaning-rule output}\\Fit held-out deposit-area\\rule; else no-clean ok.` | **Critical safety flaw.** Green outcome node authorizes skipping cleaning (`else no-clean ok`) whenever no rule is fitted or excess spread isn't flagged — even for **inconclusive CIs** (`g4` No!) or unvalidated models! | Delete `else no-clean ok` entirely. Replace with **Conservative Default** (`O_NO_RULE` amber node): *"No reliable rule established; retain existing approved inspection practice."* |
| **2** | `docs/bachelors-proposal/figures/workflow_tikz.tex:28–31,42–44` | `o3` (green: *"Mean negligible ($\pm 15\um$)"*) and `o4` (orange: *"No $\Rightarrow$ inconclusive CI"*) both feed directly into `g5` $\to$ `o5`. | Collapses three distinct epistemic states (negligible mean, meaningful shift, inconclusive CI) into a single exit containing `else no-clean ok`. | Route inconclusive study CI directly to `O_NO_RULE` (conservative default). Gate `G6` (per-corner rule output) strictly behind independent validation meeting minimum sensitivity CI lower bound. |
| **3** | `docs/bachelors-proposal/figures/workflow_tikz.tex:18` (`g1`) | `Clear ctrl 95% CI\\not wholly outside $\pm 5\um$?` | Inverted burden of proof (`BLK-F`): permits a noisy/harmful treatment pilot to proceed into the rule pipeline! | Replace with 3-state TOST equivalence gate (`90% CI wholly inside [-δ_eq, +δ_eq]`): Equivalent / Unacceptable / Inconclusive. Only Equivalent proceeds. |
| **4** | `docs/bachelors-proposal/sections/05-methods.tex:55` | *"The operational output takes the form 'clean when visible deposit exceeds X% of zone B (or touches q_j)'---valid strictly for the tested alloy--grade pair."* | Implies a binary complement (*"otherwise do not clean"*), with zero abstention state for unreadable boundaries, out-of-distribution inserts, guard-band uncertainty, or technical failure. | Replace with the **5 operational rule states** (§3) and state explicitly that absence of a validated rule defaults to existing approved inspection practice. |
| **5** | `docs/bachelors-proposal/sections/01-background.tex:10` | *"An inspector therefore needs to know when cleaning changes $\VB$ enough to matter."* | Balanced framing in intro, but omits the asymmetric cost of false negatives vs. false positives and omits conservative fallback. | Add explicit statement of asymmetric inspection risk and conservative fallback default. |
| **6** | `docs/bachelors-proposal/sections/00-front.tex:13` | *"...and a held-out-insert rule linking uncleaned deposit area to cleaning necessity."* | Abstract presents the cleaning rule as an assured deliverable without qualifying it as exploratory or stating the conservative default. | Qualify as *"exploratory assessment of whether uncleaned-image features flag cleaning necessity; where unvalidated, retain approved inspection practice."* |
| **7** | `docs/bachelors-proposal/README.md:17` | *"Predicts `|Δ1| > 15 µm` and `0.30 mm` flips via leave-one-insert-out CV..."* | Echoes naive binary target without guard-band uncertainty or conservative fallback. | Align README wording with V3 3-state labels and 5 operational rule states. |

---

## 2. Core Conservative Default Policy

> **V3 Conservative Default (Mandatory):**  
> *"No reliable cleaning-skip rule is established. Retain the existing approved shop inspection practice (e.g., clean prior to optical $\mathrm{VB}_B$ reading per standard/SOP, or escalate to verified measurement when cleaning is unsafe/prohibited)."*

Skipping a cleaning step prior to optical flank-wear inspection is **permitted ONLY in State 2** (below), which requires **ALL** of: (a) a passing study-level TOST control gate, (b) an independently validated rule whose **lower 95% confidence bound on sensitivity** meets the supervisor/EHS-approved target, (c) an in-domain specimen, (d) a completely readable uncleaned image free of critical-boundary contact, and (e) zero technical failures.

---

## 3. Five Operational Rule States

| State | Name | Exact Operational Trigger | Required Shop / Inspector Action | Logging & Audit Requirement |
|---|---|---|---|---|
| **State 1** | **Cleaning indicated** | Specimen is in-domain and technically valid, AND any of: (a) deposit touches/intersects $q_j \pm g_q$ or $p_j \pm g_q$; (b) visible deposit exceeds validated threshold $f^*$; (c) validated classifier predicts significant interference (`> δ`) or $0.30\,\mathrm{mm}$ flip risk; (d) near-threshold uncleaned reading within $\pm U_{\text{single}}$ of $0.30\,\mathrm{mm}$. | **Perform approved stepwise removal** (soft mechanical first if authorized, else approved chemical cycle inside EHS controls), verify removal at high magnification, then measure $\mathrm{VB}_B$. | Log pre/post state, cycle count, residual grade, and reader ID. |
| **State 2** | **Cleaning not indicated *(within validated conditions only)*** | **ALL required:** (a) validated rule exists & passes independent validation sensitivity lower CI bound; (b) specimen passes OOD domain check; (c) technical/datum checks pass; (d) 11/11 zone-B stations cleanly readable; (e) zero deposit intersection with $q_j \pm g_q$ or $p_j \pm g_q$; (f) prediction sits strictly outside guard band (demonstrated low interference probability). | **Proceed directly to optical $\mathrm{VB}_B$ reading without cleaning.** *(Never allowed if no validated rule exists!)* | Log rule version ID, feature values, uncleaned image ID, and include in periodic random audit sample (e.g., 5–10% cleaned anyway to monitor drift). |
| **State 3** | **Uncertain or unreadable measurement** | Any of: (a) partial/complete boundary obscuration (`MNAR`); (b) prediction falls inside uncertainty guard band (indeterminate interference); (c) dual-grader disagreement on deposit tier/intersection; (d) missingness bounds straddle $\pm\delta$ or $0.30\,\mathrm{mm}$. | **Abstain from `no-clean` call.** Default to **cleaning indicated** (if safe & permitted) **OR retain existing approved inspection practice**; escalate persistent obscuration to 3D/SEM or conservative tool replacement if near end of life. | Log exact unreadability/indeterminacy code & obscured station count (never drop silently from denominator!). |
| **State 4** | **Out-of-distribution (OOD) specimen** | One or more domain parameters differ from the validated cohort: different workpiece alloy/heat family, carbide grade or coating, chip-breaker/geometry, non-turning insert, coolant regime, excessive wear beyond validated $W_0$ range (e.g., $>0.45\,\mathrm{mm}$), or non-regular wear mode (chipping, notch, fracture, crater breach). | **Do NOT apply the empirical rule.** Retain existing approved inspection practice (or clean per SOP). Flag for separate validation if recurring. | Log OOD mismatch factor(s); exclude from rule-performance drift KPIs and track separately. |
| **State 5** | **Technical failure** | Any of: (a) acquisition manifest mismatch / missing frame / ambiguous pairing (cf. ExtraDrey R21); (b) calibration/micrometer drift out of spec; (c) lighting/focus/blur failure; (d) kinematic seating or fiducial registration failure (`datum-failed`); (e) incomplete deposit removal after max cycles or suspected treatment damage (coating blister, Co-leach). | **Quarantine specimen; do NOT interpret $\Delta W$ or output a rule decision.** Re-capture/re-seat if optical failure; escalate to approved SOP / tool replacement if physical/chemical failure. | Log failure code (`manifest`, `calib`, `focus`, `datum`, `residual`, `damage`); retain row in total intake denominator. |

---

## 4. Asymmetric Consequences: False Positive (FP) vs. False Negative (FN)

In this inspection rule, **"positive"** = *cleaning IS genuinely required* (true measurement interference $|\theta| > \delta$ or true $0.30\,\mathrm{mm}$ replacement reversal).

| Error Type | Definition | Concrete Operational, Economic & Safety Consequences | Typical Severity |
|---|---|---|---|
| **False Positive (FP)** *(Over-cleaning)* | Rule triggers **State 1 (Clean)** when true shift $|\theta| \le \delta$ and no $0.30\,\mathrm{mm}$ reversal occurs. | • Extra operator/technician time (minutes/insert) & microscope re-capture<br>• Marginal reagent, PPE, neutralizer & hazardous-waste disposal cost<br>• Incremental EHS exposure risk (mitigated by fume hood & SOP)<br>• Potential minor Co-binder leaching / substrate wear on repeatedly etched inserts (monitored via Tier 1/2 controls & terminal-only policy; note terminal inspection inserts are not returned to cutting!) | **LOW–MODERATE** *(Bounded, local, reversible operationally, zero workpiece-loss or catastrophic machine risk.)* |
| **False Negative (FN)** *(Missed required cleaning)* | Rule triggers **State 2 (Skip clean)** when true shift $|\theta| > \delta$ or deposit hides an end-of-life tool ($\mathrm{VB}_B \ge 0.30\,\mathrm{mm}$). | • **Missed worn tool stays in service** past ISO 3685 limit → out-of-tolerance workpiece dimensions, degraded surface finish, **batch scrap / rework**<br>• **Accelerated tertiary wear & catastrophic insert fracture** → damaged workpiece/holder/fixture, unscheduled CNC spindle downtime<br>• **Safety hazard:** sudden tool breakage/ejecta at cutting speed<br>• **Silent label corruption:** biased optical $\mathrm{VB}_B$ enters tool-life curves and ML monitoring training sets, poisoning downstream models and tool-change policies across many batches! | **HIGH–CRITICAL** *(Asymmetric, unbounded downstream scrap/downtime/safety/data-corruption cost.)* |

**Design implication:** The cost ratio $C_{\mathrm{FN}} / C_{\mathrm{FP}} \gg 1$ (qualitatively **10:1 to >100:1** depending on part value, cycle criticality, and whether monitoring models inherit the labels). Therefore, the rule **must optimize sensitivity (low FN rate) first**, accepting elevated FP/cleaning rates and explicit State 3 abstentions — **never** symmetric accuracy or balanced accuracy as the sole acceptance gate!

---

## 5. Provisional Sensitivity Targets & Exact Clopper-Pearson Validation Sample Sizes

Suppose an independent validation cohort contains **$n_{\mathrm{pos}}$ truly positive independent corners** (requiring cleaning). Using the **exact binomial (Clopper-Pearson) confidence interval**, the tables below demonstrate **why high sensitivity claims cannot be substantiated with small BTP-scale validation sets**.

### 5.1 Exact Two-Sided 95% Clopper-Pearson CIs at Representative $n_{\mathrm{pos}}$

*(Computed directly via `scipy.stats.beta.ppf` on Python 3.12; rounded to 4 decimals.)*

| Target Sensitivity | $n_{\mathrm{pos}}$ | Observed $k / n_{\mathrm{pos}}$ ($\hat{p}$) | Two-Sided 95% CI | CI Width | One-Sided 95% Lower Bound |
|---|---:|---:|---:|---:|---:|
| **90%** | 10 | 9 / 10 (0.9000) | [0.5550, 0.9975] | 0.4425 | 0.6058 |
| **90%** | 20 | 18 / 20 (0.9000) | [0.6830, 0.9877] | 0.3046 | 0.7174 |
| **90%** | 30 | 27 / 30 (0.9000) | [0.7347, 0.9789] | 0.2442 | 0.7614 |
| **90%** | 50 | 45 / 50 (0.9000) | [0.7819, 0.9667] | 0.1849 | 0.8012 |
| **90%** | 100 | 90 / 100 (0.9000) | [0.8238, 0.9510] | 0.1272 | 0.8363 |
| **90%** | 300 | 270 / 300 (0.9000) | [0.8603, 0.9315] | 0.0712 | 0.8668 |
| **90%** | 500 | 450 / 500 (0.9000) | [0.8703, 0.9249] | 0.0546 | 0.8751 |
| **90%** | 1,000 | 900 / 1,000 (0.9000) | [0.8797, 0.9179] | 0.0382 | 0.8830 |
| **95%** | 10 | 10 / 10 (1.0000) | [0.6915, 1.0000] | 0.3085 | 0.7411 |
| **95%** | 20 | 19 / 20 (0.9500) | [0.7513, 0.9987] | 0.2475 | 0.7839 |
| **95%** | 30 | 28 / 30 (0.9333) | [0.7793, 0.9918] | 0.2126 | 0.8047 |
| **95%** | 50 | 48 / 50 (0.9600) | [0.8629, 0.9951] | 0.1323 | 0.8794 |
| **95%** | 100 | 95 / 100 (0.9500) | [0.8872, 0.9836] | 0.0964 | 0.8977 |
| **95%** | 300 | 285 / 300 (0.9500) | [0.9189, 0.9717] | 0.0529 | 0.9241 |
| **95%** | 500 | 475 / 500 (0.9500) | [0.9271, 0.9674] | 0.0403 | 0.9309 |
| **95%** | 1,000 | 950 / 1,000 (0.9500) | [0.9346, 0.9627] | 0.0281 | 0.9371 |
| **99%** | 10 | 10 / 10 (1.0000) | [0.6915, 1.0000] | 0.3085 | 0.7411 |
| **99%** | 20 | 20 / 20 (1.0000) | [0.8316, 1.0000] | 0.1684 | 0.8609 |
| **99%** | 30 | 30 / 30 (1.0000) | [0.8843, 1.0000] | 0.1157 | 0.9050 |
| **99%** | 50 | 50 / 50 (1.0000) | [0.9289, 1.0000] | 0.0711 | 0.9418 |
| **99%** | 100 | 99 / 100 (0.9900) | [0.9455, 0.9997] | 0.0542 | 0.9534 |
| **99%** | 300 | 297 / 300 (0.9900) | [0.9711, 0.9979] | 0.0269 | 0.9744 |
| **99%** | 500 | 495 / 500 (0.9900) | [0.9768, 0.9967] | 0.0199 | 0.9791 |
| **99%** | 1,000 | 990 / 1,000 (0.9900) | [0.9817, 0.9952] | 0.0135 | 0.9831 |

### 5.2 Minimum Independent Positive Corners ($n_{\mathrm{pos}}$) to Prove Lower 95% Bound ≥ Target

*(Verified exactly via binomial tail inversion in Python 3.12.)*

| Minimum Lower 95% Bound Target | Allowed FN in Validation | Min $n_{\mathrm{pos}}$ (1-sided 95% LB) | Min $n_{\mathrm{pos}}$ (2-sided 95% LB) | Total Validation Corners $N_{\mathrm{val}}$ if Prevalence = 30% *(2-sided LB)* |
|---|---:|---:|---:|---:|
| **≥ 90%** | 0 FN | 29 | 36 | **120** |
| **≥ 90%** | 1 FN | 46 | 54 | **180** |
| **≥ 90%** | 2 FN | 61 | 70 | **234** |
| **≥ 95%** | 0 FN | 59 | 72 | **240** |
| **≥ 95%** | 1 FN | 93 | 110 | **367** |
| **≥ 95%** | 2 FN | 124 | 142 | **474** |
| **≥ 99%** | 0 FN | 299 | 368 | **1,227** |
| **≥ 99%** | 1 FN | 473 | 555 | **1,850** |
| **≥ 99%** | 2 FN | 628 | 720 | **2,400** |

*(Note: Those numbers are **validation-only** independent corners, assuming zero within-insert clustering! Under insert clustering with `DEFF = 1.6`, multiply every $N_{\mathrm{val}}$ by 1.6 — e.g., proving ≥95% sensitivity with 1 FN at 30% prevalence requires **~588 validation corners**, separate from the training/development set!)*

### 5.3 Practical Conclusion for V3
- A **90% sensitivity** validation claim with even 1 false negative needs **≥54 independent positive corners** (~180 total validation corners at 30% prevalence, unclustered).
- A **95% sensitivity** claim needs **≥72–142+ positive corners** (~240–474+ validation corners).
- A **99% sensitivity** claim needs **≥368–720+ positive corners** (~1,227–2,400+ validation corners).
- **Therefore, a 24–60 corner BTP metrological study CANNOT validate a shop-floor `no-clean` rule.** It must default to *"No reliable rule established; retain existing approved inspection practice"* and frame `RQ3` strictly as **exploratory**.

---

## 6. Corrected Ordered Decision Flowchart

See [`decision_flowchart_v3.mmd`](decision_flowchart_v3.mmd) for the complete Mermaid source replacing V2's `workflow_tikz.tex`. Key structural corrections:
1. **Step 0 (`G0`):** Technical, manifest, fiducial, and datum validity gate (`State 5` fail-safe quarantine).
2. **Step 0b (`G_OOD`):** Domain validity check (`State 4` out-of-distribution safe fallback).
3. **Step 1 (`G1`):** Proper 3-state **TOST equivalence gate** (90% CI wholly inside $[-\delta_{\mathrm{eq}}, +\delta_{\mathrm{eq}}]$) on **worn Tier 1/2 controls** — replacing the inverted 95% CI gate!
4. **Step 2 (`G2`):** Missingness & readability check (`State 3` explicit unreadable outcome — never silent dropping or unsubstantiated ±50 µm default!).
5. **Steps 3–4 (`G3`–`G4`):** Study-level TOST & effect classification; **inconclusive CIs route directly to `O_NO_RULE` (conservative default), NEVER to `no-clean ok`.**
6. **Step 5 (`G5`):** Excess-spread check **plus** independent validation sensitivity CI lower-bound requirement. Failing Step 5 terminates in `O_NO_RULE` (*"retain existing approved inspection practice"*).
7. **Step 6 (`G6`):** Per-corner guard-band evaluation outputting strictly **State 1** (*cleaning indicated*), **State 2** (*cleaning not indicated within validated conditions only*), or **State 3** (*uncertain/indeterminate*).
