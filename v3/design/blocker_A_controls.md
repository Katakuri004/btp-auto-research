# Blocker A Redesign: Track A & Track B Control Architecture

**Issue ID:** `BLK-A` (P0)  
**Owner:** Wave 1 Track 3 (`@design-scope`)  
**Replaces:** `docs/bachelors-proposal/sections/05-methods.tex:12–13` (V2 unused-insert / unused-sibling-corner control & un-stress-tested ≤5% Track B rule)  
**Status:** Design complete (`in_progress` pending V3 integration & physical feasibility pilot)

---

## 1. Mathematical Proof: Why Unused Inserts/Corners Cannot Be Primary Contrast Controls

Under the V2 fixed-station protocol (`05-methods.tex:18–22`), at each normal station $j \in J$ ($|J| = 11$ across ISO 3685 zone B) with calibrated scale $s$ (mm/px), original cutting-edge coordinate $p_j$, and lower wear-land boundary coordinate $q_j$:

$$w_j = s\,(q_j - p_j), \qquad W = \frac{1}{|J|}\sum_{j \in J} w_j, \qquad \Delta_1 = W_0 - W_1^*.$$

The primary controlled estimand (`01-background.tex:16–19`) is:

$$\hat{\theta}_{\mathrm{DiD}} = \bar{\Delta}_1^{\mathrm{dep}} - \bar{\Delta}_1^{\mathrm{clr}}.$$

For a valid Difference-in-Differences (DiD) counterfactual, the control arm must identify the **non-deposit treatment effect** $\tau_{\mathrm{trt}}(\text{worn}) = E[W_0 - W_1^* \mid \text{worn, no deposit}]$, i.e., the optical shift caused by the cleaning procedure acting on an exposed carbide wear land with a defined boundary $q_j$.

**Proof of failure for an unused corner ($u$):**
1. **Degenerate / undefined boundary $q_j$:** On an unused, coated carbide corner, there is no worn-to-unworn transition along the flank face. Let $\mathcal{T}_u$ be the flank surface domain before treatment. Because no wear land exists, the set of boundary transition points is empty ($\{q_j^{\mathrm{true}}\} = \emptyset$). Any recorded coordinate $\tilde{q}_j$ is either forced equal to $p_j$ (degenerate zero, $w_j \equiv 0$) or measures edge-hone/lighting artefact unrelated to flank wear.
2. **Undefined $W$ and truncated $\Delta_1$:** Even if a reader forces $w_j^{(0)} = 0$ on an intact corner, physical removal cannot produce negative wear width ($W_1^* \ge 0$). Thus:
   $$W_0^{(u)} = 0, \qquad W_1^{*(u)} = 0 \quad (\text{boundary-censored at } 0), \qquad \Delta_1^{(u)} \equiv 0 \text{ (or pure edge-glare noise)}.$$
   Because $\Delta_1^{(u)}$ is **censored at zero width** (and lacks a wear-land boundary $q_j$ that can recede or blur during etching), it has **zero sensitivity** to:
   - chemical recession/blunting of an exposed WC–Co wear-land transition $q_j$,
   - optical contrast change between exposed WC–Co and surrounding PVD/CVD coating after acid exposure,
   - cobalt binder leaching inside the abraded wear land.
3. **Wrong material-surface regime (bias non-cancellation):** Let $a_{\mathrm{coat}}$ denote the chemical/optical shift on intact coating (TiN/TiAlN/Al₂O₃/TiCN) and $a_{\mathrm{worn}}$ denote the chemical/optical shift on a worn flank (breached coating, exposed WC grains + Co binder, micro-cracks, thermal oxidation, tribochemical films). For the primary contrast:
   $$E[\hat{\theta}_{\mathrm{DiD}}^{\text{unused}}] = E[B + a_{\mathrm{worn}} - a_{\mathrm{coat}}] = B + \underbrace{(a_{\mathrm{worn}} - a_{\mathrm{coat}})}_{\neq 0,\text{ unidentifiable bias}}.$$
   Because intact CVD/PVD ceramic coatings are engineered to resist mild acids (e.g., dilute HCl) that readily attack metallic cobalt binder in exposed WC–Co, $a_{\mathrm{coat}} \approx 0$ even when $a_{\mathrm{worn}} \neq 0$. Thus **unused inserts systematically fail to detect substrate attack at the wear land**, producing false reassurance on the control gate and attributing treatment damage $a_{\mathrm{worn}}$ directly to adhered deposit $B$.

**Conclusion:** Unused inserts/corners are **mathematically and physically invalid** as primary $\bar{\Delta}_1^{\mathrm{clr}}$ contrast controls for $\hat{\theta}_{\mathrm{DiD}}$. They must be restricted strictly to **Tier 4** (coating-integrity, bulk-edge-hone, and gross treatment-damage checks).

---

## 2. Four-Tier Control Hierarchy

Every specimen entering V3 must carry an explicit `control_tier` tag (`1`, `2`, `3`, or `4`). **Only Tier 1 (preferred) or Tier 2 (with sensitivity analysis) may enter the primary causal contrast $\hat{\theta}_{\mathrm{DiD}}$.**

| Tier | Description | Role in V3 | Enters Primary $\hat{\theta}_{\mathrm{DiD}}$? | Track A Source | Track B Source |
|---|---|---|---|---|---|
| **Tier 1** | **Naturally worn, deposit-free corners** ($f_{\mathrm{dep}} = 0\%$ optically, verified $0$ boundary intersections, matched $W_0$ & cutting regime) | **Primary causal control** (gold-standard counterfactual for worn-substrate treatment effect) | **YES** | Controlled higher-$V_c$ / low-adhesion cutting passes (same insert grade, alloy, wear level) | Same-supplier retired stream corners graded optically deposit-free ($0\%$) |
| **Tier 2** | **Naturally worn, low-adhesion corners** ($0\% < f_{\mathrm{dep}} \le 5\%$ non-intersecting, stratified & sensitivity-checked at 0%, 2%, 5%, 10%) | **Co-primary / pragmatic worn control** when Tier 1 yield is insufficient; requires bias-attenuation disclosure | **YES (with mandatory sensitivity sweep & attenuation note)** | Controlled passes yielding minor isolated flecks away from $q_j$ | Same-supplier retired corners with isolated specks away from $q_j$ |
| **Tier 3** | **Artificially generated wear lands** (e.g., diamond-ground, polished, or EDM-created flank flats simulating worn width $W_0 \approx 0.15\text{--}0.35\,\mathrm{mm}$) | **Supplementary material-response / etching-kinetics control ONLY** (never assumed equivalent to naturally worn lands!) | **NO** — supplementary diagnostic arm only | Lab-prepared insert corners (exposed WC–Co without turning) | Same (if grinder/EDM available) |
| **Tier 4** | **Unused inserts / unused sibling corners** (intact coating, $W_0 = 0$) | **Coating-integrity, fixture-repeatability & gross treatment-damage check** (plus optical zero-wear edge baseline in Track A) | **NO** — strictly excluded from $\hat{\theta}_{\mathrm{DiD}}$ | Unworn corners photographed prior to cutting | Unworn sibling corners (if any survive intact) |

> [!WARNING]
> **Tier 3 non-equivalence rule:** Artificially generated wear lands (Tier 3) may be used *solely* to screen gross reagent attack on exposed WC–Co or measure optical edge-detection repeatability on clean geometry. They must **never** be pooled with Tier 1/2 controls or assumed equivalent to naturally turned flank wear lands without empirical verification across the eight physical dimensions below.

---

## 3. Engineering Analysis of Tier 3 (Artificial vs. Naturally Worn Lands)

To document why Tier 3 cannot substitute for Tier 1/2 primary controls, Table A1 evaluates artificial wear lands against naturally turned flank wear lands across all **8 required engineering dimensions**:

| # | Physical / Metrological Dimension | Naturally Turned Worn Land (Tier 1/2) | Artificially Generated Land (e.g., Ground / Polished, Tier 3) | Impact on Chemical Treatment & Optical Contrast |
|---|---|---|---|---|
| **1** | **Surface morphology** | Directionally scored abrasive grooves along cutting direction, micro-spalling, adhesive smear tracks, plastic flow lips, thermal micro-cracks (comb/transverse). | Uniform grinding striations or smooth polished plateau; absent tribological smear, plastic flow, and thermal-shock crack networks. | Real cracks/grooves create capillary crevices trapping etchant, accelerating local attack and post-rinse staining vs. smooth artificial flats. |
| **2** | **Coating removal** | Progressive, irregular delamination at $q_j$; feathered transition zone with fractured coating edges, residual TiN/Al₂O₃ islands, and micro-chipping. | Sharp, abrupt, geometrically clean cutoff between intact coating and flat substrate (or full-face removal). | Feathered/fractured real edges delaminate faster under etchant and produce ambiguous optical boundaries $q_j$; artificial edges artificially inflate repeatability. |
| **3** | **Carbide (WC) exposure** | Unevenly exposed WC grains with pull-out pits, attritious flat-wear facets, cracked grains, and possible carbon-depleted zones from diffusion/oxidation. | Freshly fractured or cleanly lapped WC grains with uniform planar truncation; no diffusion/oxidation depletion. | Exposed fractured grains exhibit different reflectance and etch-pitting rates than attritiously worn/oxidized grains. |
| **4** | **Cobalt (Co) binder exposure** | Binder selectively smeared, thermally softened, oxidized, or depleted in the near-surface cutting zone (often enriched/depleted unevenly by cutting temperature). | Uniform metallic Co binder fraction matching bulk nominal composition (e.g., 6–10 wt% Co). | **Critical:** Acid (e.g., dilute HCl) dissolves metallic Co. Bulk-like artificial binder levels can either *over*-predict (no oxide barrier) or *under*-predict (no thermal cracking/depletion) real leaching. |
| **5** | **Residual stresses** | Complex thermomechanical gradient: compressive plastic-deformation zone mixed with tensile cooling micro-stress from high interfacial temperature ($>600\text{--}900\,^\circ\mathrm{C}$). | Grinding-induced compressive (gentle) or tensile (abusive) surface stress with zero cutting-thermal gradient; EDM produces brittle recast layer. | Stress corrosion / stress-assisted etching and micro-crack opening differ markedly between turning-induced and mechanically ground states. |
| **6** | **Surface roughness** | Spatially heterogeneous ($R_a$ differs from edge corner to trailing flank and mid-land; deep isolated scratches near $q_j$). | Controlled, spatially stationary roughness determined by grit size / feed; optically uniform across all 11 stations. | Roughness governs both diffuse optical scattering (affecting boundary segmentation $q_j$) and true wetted surface area (affecting reaction rate per projected $\mathrm{mm}^2$). |
| **7** | **Chemical susceptibility** | Altered surface chemistry: adsorbed cutting-fluid residues, oxidized W/Co oxides, Fe/Mn/S/Cr/O transfer films (even when optically "clean"; cf. Hoier 2019), diffused workpiece elements. | Chemically fresh, unoxidized WC–Co (except grinding coolant residue or EDM recast oxide); zero workpiece-element diffusion. | Optically invisible sub-micron transfer/oxide layers passivate or alter etch initiation, inducing lag times absent on fresh artificial flats. |
| **8** | **Edge geometry** | Real edge hone evolution, micro-rounding, flank-land inclination matching clearance angle, slight wear-induced recession of $p_j$, nose-radius transition curvature. | Idealized planar facet at prescribed angle; pristine original edge $p_j$ unless intentionally beveled. | Lighting angle / depth-of-field shadows at $p_j$ and $q_j$ behave differently on rounded/recessed real edges vs. crisp artificial planes, biasing paired optical shifts. |

**Operational takeaway:** If Tier 3 is run, it must be analysed in a **separate table** labelled *"Supplementary artificial-land material-response diagnostic"*, never subtracted from $\bar{\Delta}_1^{\mathrm{dep}}$ as the primary causal control.

---

## 4. Operational Eligibility Criteria for Deposit-Free (Tier 1) and Low-Deposit (Tier 2) Controls

Every candidate control corner is graded **before treatment** by **two independent non-reader graders** (≥20% overlap; Cohen's $\kappa$ / ICC reported) using standardized high-magnification optical imaging (fixed lighting + polarized/brightfield check where available) across the full ISO 3685 zone B grid (11 stations).

### 4.1 Eligibility Checklist
A worn corner qualifies as **Tier 1 (deposit-free)** if **ALL** criteria pass:
1. **Valid turning insert & matching stream:** Verified ISO turning designation (no milling inserts), same carbide grade, coating, chip breaker, alloy family, coolant regime, and (for Track B) same supplier stream.
2. **Valid wear mode & range:** Regular abrasive flank wear in zone B ($0.10\,\mathrm{mm} \le W_0 \le 0.45\,\mathrm{mm}$), free of gross fracture, catastrophic chipping, or depth-of-cut notch intruding into zone B.
3. **Complete visibility:** 11/11 stations cleanly readable in the pre-treatment image (`W0`).
4. **Visible deposit area fraction:** $f_{\mathrm{dep}} = 0\%$ (no detectable adhered workpiece metal, smear, or build-up patch anywhere in zone B at high magnification).
5. **Critical-boundary-intersection exclusion:** **0 of 11 stations** show any deposit/smear/discolouration touching, crossing, or lying within a **guard margin $g_q = \pm 15\,\mu\mathrm{m}$** (or $\pm 2\times u_{\text{pixel/edge}}$, whichever is larger — provisional pending Track 2 GUM budget) of the visible lower wear-land boundary $q_j$ OR the original cutting edge $p_j$.
6. **Sub-surface / optical-invisibility caveat recorded:** Corner flagged `chemically_unverified` unless included in the stratified SEM/EDS subset (acknowledging Hoier 2019: optically clean flanks can harbour sub-micron O-rich transfer layers!).

A worn corner qualifies as **Tier 2 (low-deposit)** if criteria 1–3, 5, and 6 pass, **AND**:
- $0\% < f_{\mathrm{dep}} \le 5\%$ (zone-B projected area fraction), **AND**
- **Critical-boundary-intersection exclusion (MANDATORY):** **0 of 11 stations** intersect $q_j \pm g_q$ or $p_j \pm g_q$! (A tiny 1% speck seated *on* $q_j$ **automatically disqualifies** the corner from Tier 2, even though $1\% \le 5\%$!)

### 4.2 Stress-Testing the 5% Coverage Threshold (0% vs. 2% vs. 5% vs. 10%)

Why did V2 select 5% (`05-methods.tex:13`), and how sensitive is the contrast to that cutoff?

| Threshold | Expected Attenuation Risk (Contamination by Hidden Deposit Bias) | Expected Yield / Recruitment Feasibility | Recommended Use in V3 |
|---|---|---|---|
| **0% (strict Tier 1)** | **Lowest optical contamination** (only optically invisible films remain, e.g., Hoier 2019). Zero visible deposit mass to remove. | **Low–Moderate** (risk of zero yield at low $V_c$ or in sticky stainless/alloy streams; easier at high $V_c$ dry/semi-dry steel turning). | **Primary ideal benchmark & mandatory sensitivity stratum** whenever $n_{\text{Tier 1}} \ge 10$ (or report all Tier 1 corners individually). |
| **≤ 2% (non-intersecting)** | **Very low** — e.g., on a $0.30 \times 1.00\,\mathrm{mm}$ zone B ($0.30\,\mathrm{mm}^2$), 2% is $0.006\,\mathrm{mm}^2$ ($\approx 80 \times 75\,\mu\mathrm{m}$ patch) located strictly inside the interior wear land or flank background away from $p_j, q_j$. | **Moderate** — captures corners with occasional dust/micro-flecks. | **Primary tightening sensitivity check** (replaces V2's binary 0%-only check). |
| **≤ 5% (non-intersecting)** | **Low–Moderate** — 5% of $0.30\,\mathrm{mm}^2$ is $0.015\,\mathrm{mm}^2$ ($\approx 122 \times 122\,\mu\mathrm{m}$). Safe **only if** strictly excluded from $p_j \pm g_q$ and $q_j \pm g_q$. Without the intersection rule, 5% smeared along $q_j$ across 1.0 mm spans **15 µm width — 100% of $\delta$!** | **Moderate–High** — pragmatic ceiling for shop/retired streams (Track B). | **Provisional Tier 2 ceiling** *only paired with the mandatory boundary-intersection exclusion*. |
| **≤ 10% (non-intersecting)** | **Unacceptable as primary** — 10% is $0.030\,\mathrm{mm}^2$; even if nominally separated from $q_j$, glare/halos and edge-contrast shifts during etching become plausible, risking attenuation of $\hat{\theta}_{\mathrm{DiD}}$ toward zero. | **High** | **Exploratory upper-bound sensitivity only** (to check sample-size/selection robustness; never primary control). |

**Quantitative proof of why area fraction alone fails:** Suppose zone B has length $L_B = 1.0\,\mathrm{mm}$ and wear width $W = 0.30\,\mathrm{mm}$ (area $0.30\,\mathrm{mm}^2$). A thin deposit ribbon of thickness **$15\,\mu\mathrm{m}$** running along the entire lower boundary $q_j$ covers only:
$$f_{\mathrm{dep}} = \frac{1.0 \times 0.015}{1.0 \times 0.30} = 5.0\%,$$
yet it shifts the mean wear reading by **$\mathbf{15\,\mu\mathrm{m}}$ (100% of $\delta$)**. Even a $2\%$ ribbon along $q_j$ shifts mean width by **$6\,\mu\mathrm{m}$ (40% of $\delta$)**! Therefore, **coverage % alone is NEVER sufficient** — the **critical-boundary-intersection rule** ($q_j \pm g_q$ and $p_j \pm g_q$) is mandatory.

### 4.3 Mandatory Sensitivity & Confounding Analysis for Tier 1/2
- Report **control-arm mean $\bar{\Delta}_1^{\mathrm{clr}}$ stratified by** $f_{\mathrm{dep}} = 0\%$, $(0,2\%]$, and $(2,5\%]$, plus **regression slope** of $\Delta_1^{\mathrm{clr}}$ against continuous $f_{\mathrm{dep}}$ inside Tier 2.
- If the matched control arm in Track A comes from a **higher cutting speed ($V_{c,\mathrm{high}}$)** while deposits come from a **lower cutting speed ($V_{c,\mathrm{low}}$)**, cutting speed is **partially confounded** with wear morphology / oxide layer / residual stress! Explicitly record and disclose this: *match by $W_0$ stratum AND perform SEM/EDS comparison on $\ge 6$ control corners (3 low-$V_c$ if available, 3 high-$V_c$).* Ideally, obtain within-speed deposit-free corners (from interrupted passes or shorter engagement) where physically achievable.

---

## 5. Physical Feasibility Pilot Specifically Testing Worn-Control Generation

Before committing main-study inserts or claiming causal $\hat{\theta}_{\mathrm{DiD}}$ estimability, **Phase II (Feasibility Pilot)** must execute an explicit **Control-Generation Gate** (amending `06-results.tex:11` and `EXP-01`):

### 5.1 Pilot Protocol for Controls
- **Track A (controlled lathe trial, 1 day):** Machine a minimum of **4–6 fresh inserts** across the candidate low-$V_c$ (deposit-prone) and high-$V_c$ (low-adhesion) regimes spanning $W_0 \in [0.15, 0.35]\,\mathrm{mm}$, generating at least **10 candidate deposit corners** and **10 candidate worn control corners** (plus **4 unused Tier 4 corners** strictly for coating-integrity check).
- **Track B (retired stream screening):** Screen at least **40 candidate retired corners** from the single named supplier stream with standardized intake photos (non-reader dual grading).
- **Verification steps:**
  1. Grade $f_{\mathrm{dep}}$ and boundary intersection ($p_j \pm g_q$, $q_j \pm g_q$) on every candidate corner.
  2. Measure dual-grader agreement (Cohen's $\kappa$ for Tier 1/2/dep classification; continuous $f_{\mathrm{dep}}$ ICC).
  3. Apply identical stepwise treatment + high-magnification recheck (+ SEM/EDS on a subset of ≥4 control & ≥4 deposit corners if available).
  4. Apply the **TOST equivalence control gate** (from Wave 1 Track 1, `v3/stats/control_gate.py`): 90% CI of $\bar{\Delta}_1^{\mathrm{clr}}$ against $[-\delta_{\mathrm{eq}}, +\delta_{\mathrm{eq}}]$.

### 5.2 Explicit Pass / Fail / Inconclusive Gates & Fallback Estimand

| Gate Outcome | Trigger Criteria (ALL required for Pass) | Action & Consequence |
|---|---|---|
| **PASS** | (1) Yield $\ge 8/10$ usable Tier 1/2 worn controls matching deposit $W_0$ strata within $\pm 0.05\,\mathrm{mm}$; (2) Dual-grader agreement $\kappa \ge 0.70$ on intersection/tier; (3) Tier 1/2 control TOST 90% CI **wholly inside** $[-\delta_{\mathrm{eq}}, +\delta_{\mathrm{eq}}]$; (4) Tier 4 shows zero coating stripping/blistering; (5) Complete residual removal on $\ge 75\%$ of deposit corners after $\le 3$ cycles. | **Proceed to main campaign** with Tier 1 (or Tier 2 + sensitivity) as primary $\bar{\Delta}_1^{\mathrm{clr}}$ arm. |
| **INCONCLUSIVE** | Yield is adequate (e.g., 5–7/10 or Tier 2 only with 0% yield $<3$) **OR** TOST 90% CI straddles $\pm\delta_{\mathrm{eq}}$ (underpowered/noisy, not clearly unacceptable) **OR** $\kappa \in [0.50, 0.70]$. | **Do NOT commit main-study causal claims.** Revise fixture/optics/lighting, adjust cutting speed or stream, or expand control pilot (one bounded iteration) before re-evaluating gate. |
| **FAIL** | (1) **Zero or severely deficient worn-control yield** ($<5$ matched Tier 1/2 corners attainable after speed/stream check), **OR** (2) TOST 90% CI shows **unacceptable treatment shift** outside $\pm\delta_{\mathrm{eq}}$ on worn controls (e.g., confirmed Co-leaching/recession), **OR** (3) Tier 4 coating damage, **OR** (4) Persistent residuals across $>25\%$ of deposit corners. | **Declare controlled causal deposit attribution UNAVAILABLE** under this reagent/alloy system. Execute **fallback estimand** (below). |

### 5.3 Mandatory Fallback Estimand When Valid Worn Controls Cannot Be Obtained
If the gate returns **FAIL** (no usable Tier 1/2 controls or treatment attacks worn substrate):
1. **Primary fallback estimand:** Report the **uncontrolled paired optical removal shift** $\bar{\Delta}_1^{\mathrm{dep}} = \overline{W_0 - W_1^*}$ (with insert-clustered 95% CI, spread, and readability losses), explicitly labelled:
   > *"Combined optical shift from deposit removal and any unquantified substrate/etching effect. Controlled causal attribution to adhered material alone is unavailable."*
2. **Diagnostic reporting:** Present Tier 3 artificial-land response (if run) and Tier 4 coating-integrity results separately as non-causal bounds, plus any SEM/EDS surface-chemistry findings (Co-leaching / residual O-rich film).
3. **Alternative removal route:** Pivot to soft mechanical removal (wood/plastic stylus, adapted from ISO 8688-2 cl. 7.5) and re-run the feasibility pilot on a clean subset if chemical etching is the cause of failure.
