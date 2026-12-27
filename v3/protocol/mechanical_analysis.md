# Mechanical Engineering & Tribological Analysis (Deliverable I — Phase VII)

**Status:** Design-level engineering analysis (`NO physical turning inserts measured yet`).  
**Cross-references:** [blocker_A_controls.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_A_controls.md) · [blocker_B_rq_title.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_B_rq_title.md) · [blocker_D_safe_rule.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_D_safe_rule.md) · [standards_applicability.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/lit/standards_applicability.md) · [evidence_matrix.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/lit/evidence_matrix.md) · [v3/uncertainty/REPORT.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/REPORT.md) · [v3/data/quality_audit.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/quality_audit.md)

---

## 1. Purpose & Engineering Scope

Measuring optical flank wear ($\mathrm{VB}_B$) on cemented-carbide CNC turning inserts is **not** a passive geometric edge-finding exercise. The imaged flank face is an evolving tribological boundary where **mechanical abrasion, adhesive seizure, plastic flow, thermally activated diffusion, coating delamination, metallic binder softening/exposure, and adhered workpiece deposits** coexist across sub-micron to hundred-micron length scales.

This document establishes the physical, metallurgical, chemical, and geometric foundations required to:
1. Explain *when and how* adhered material shifts the apparent optical wear-land boundary $q_j^{\mathrm{app}}$ relative to the true physical wear boundary $q_j^{\mathrm{true}}$;
2. Define cutting parameters ($V_c, f, a_p$), tool geometry, and workpiece state unambiguously as experimental factors, confounders, blocking variables, or diversity descriptors;
3. Formulate a mechanically faithful 2D/3D flank-wear coordinate model and separate what 3D topography resolves from what single-image 2D RGB fundamentally cannot infer;
4. Document the 8 physical non-equivalence dimensions prohibiting artificially ground wear lands (Tier 3) from acting as causal controls; and
5. State the practical industrial stakes honestly — **without** fabricating INR or cycle-time savings.

---

## 2. Cutting-Zone Tribology, Wear Mechanisms & Surface Chemistry

### 2.1 Adhesive Wear & Material Transfer

At the tool–workpiece flank interface, the freshly generated, oxide-free workpiece surface slides under high normal contact stress ($\sigma_n$) and elevated interfacial temperature ($T_{\mathrm{int}}$). Asperities experience severe local plastic flow, squeezing through residual cutting-fluid films and establishing true atomic-scale contact. **Microwelding (adhesive junction formation)** occurs whenever interatomic bonding across the tool–workpiece interface exceeds the yield strength of one mating body.

Two distinct fracture locations follow during continued relative sliding:
- **Cohesive shear inside the softer workpiece** $\implies$ **material transfer** onto the tool flank/edge (smearing, patches, flakes, or nucleating BUE/BUL).
- **Sub-interface fracture inside the coating or carbide** $\implies$ **adhesive plucking / pull-out**, stripping coating islands or WC grains and carrying them away with the chip/workpiece while leaving jagged cavities masked behind fresh smear.

Crucially, **absence of thick visible metal does not imply a chemically clean carbide surface.** Hoier (2019) demonstrated via SEM/EDS on AISI 316L turning inserts that sub-micron **O-rich transfer layers persist even after etching** on one steel supplier's insert while appearing optically clean. These ultra-thin transfer/glaze layers alter both optical reflectance (contrast at $q_j$) and chemical etchant initiation kinetics.

### 2.2 Built-Up Edge (BUE) vs. Built-Up Layer (BUL)

Conflating BUE and BUL obscures both the optical bias mechanism and the appropriate removal method:

| Characteristic | Built-Up Edge (BUE) | Built-Up Layer (BUL) |
|---|---|---|
| **Primary location** | Cutting edge apex, primary rake stagnation zone, and **upper flank overflow** (overhanging $p_j$ and upper $w_j$) | Thin, continuous or patchy **tribochemical/thermoplastic film** across rake contact zone and/or **flank wear land & lower boundary $q_j$** |
| **Microstructure & composition** | Severely strain-hardened layers of workpiece metal welded sequentially (lamellar flow structure; hardness can reach $2\text{--}3\times$ bulk workpiece) | Often mixed non-metallic / oxide / sulfide / silicate phases (e.g., $\mathrm{Al_2O_3}$, $\mathrm{MnS}$, $(\mathrm{Fe,Mn})_2\mathrm{SiO_4}$) or smeared thermoplastic alloy film (cf. Bushlya et al. 2024 on GCI/pcBN; Hoier 2019 on 316L) |
| **Mechanics & dynamics** | Dynamically cyclic: **nucleation $\to$ growth $\to$ work-hardening $\to$ fracture/detachment**, inducing cutting-force spikes and sudden surface-finish degradation (cf. Ahmed et al. 2017, AISI 304) | Quasi-steady or speed-stabilized glaze; can act as a **protective diffusion barrier** at intermediate $V_c$ (Bushlya et al. 2024) or destabilize/oxidize at excessive $V_c$ |
| **Effect on effective geometry** | Increases apparent edge radius $r_\beta$, alters effective rake angle $\gamma_{\mathrm{eff}}$ (more positive initially, blunter on collapse), **protrudes laterally/downward** past $p_j$ or across the flank | Minimal geometric height ($<1\text{--}10\,\mu\mathrm{m}$), **large optical reflectance/contrast shift** — may camouflage coating breach or simulate a wider wear land |
| **Optical $\mathrm{VB}_B$ failure mode** | Severe **protrusion** ($\Delta_1 > 0$), **occlusion/masking** ($\Delta_1 < 0$), unreadable edge $p_j$ or boundary $q_j$ (MNAR), or **localized spikes** violating smooth neighbour bounds | Systematic **boundary-contrast shift** across many stations simultaneously, or **false "clean" appearance** hiding an underlying coating delamination or cavity |
| **Removal sensitivity** | Bulky BUE may partially yield to **soft mechanical dislodgement** (wood/plastic stylus) if weakly bonded, though root welds often remain | Generally **resists soft wiping**; chemical dissolution risks attacking coating/binder if reagent lacks selectivity (e.g., FeCl₃/HCl vs. Co, NaOH vs. AlCrN/AlTiN) |

### 2.3 Abrasive Wear, Diffusion Wear & Plastic Deformation

- **Abrasive wear (two-body and three-body):** Hard second-phase particles in the workpiece (carbides, nitrides, $\mathrm{Al_2O_3}$/silicate inclusions, $\delta$-phase precipitates in Alloy 718) and **detached, work-hardened BUE fragments** plough directional scoring grooves parallel to the cutting velocity vector $\mathbf{v}_c$. These grooves define the classic regular ISO 3685 Zone-B flank wear land (`VB_B`), yet also create **capillary micro-crevices** that trap chemical etchants during cleaning and generate anisotropic diffuse/specular light scattering.
- **Diffusion and chemical wear:** Above critical interfacial temperatures (strongly tied to $V_c$), thermally activated mass transport follows Arrhenius-like kinetics across the intimate tool–chip/flank contact zone. Metallic Fe, Ni, and Cr diffuse into the Co binder while W and C migrate into the flowing workpiece, causing **carbon depletion** (brittle $\eta$-phase $\mathrm{Co_3W_3C}$ formation), grain weakening, and accelerated crater/flank recession. Note that chemical wear leaves a **compositionally altered near-surface layer** inside a naturally worn land that does not exist on an unworn insert or a ground flat.
- **Plastic deformation (cutting-edge sag / flank bulging):** Under combined high compressive stress and thermal softening of the metallic Co binder phase (typically beginning around $700\text{--}850\,^\circ\mathrm{C}$ for conventional WC–Co grades, grade-dependent), the cutting wedge deforms plastically **without mass removal**. Downward collapse of the cutting edge shifts the physical rake–flank intersection relative to the original datum $p_j$, while outward bulging along the flank creates localized contact ridges that accelerate secondary wear and alter optical tilt/defocus in 2D microscopy.

### 2.4 Coating Delamination, WC Grain Exposure & Cobalt (Co) Binder Chemistry

Modern turning inserts pair a tough cemented carbide substrate ($\mathrm{WC}$ hard grains, $0.5\text{--}5\,\mu\mathrm{m}$, embedded in $6\text{--}12\text{ wt}\%$ metallic $\mathrm{Co}$ binder) with thin wear-resistant coatings:
- **CVD coatings** (e.g., $\mathrm{TiCN}/\alpha\text{-Al}_2\mathrm{O}_3/\mathrm{TiN}$, typically $8\text{--}20\,\mu\mathrm{m}$): high thermal/abrasion stability, often carrying tensile cooling residual stress and thermal micro-crack networks; $\mathrm{Al}_2\mathrm{O}_3$ is relatively inert to mild acids, whereas breached edges expose reactive $\mathrm{WC}$–$\mathrm{Co}$ underneath.
- **PVD coatings** (e.g., $\mathrm{TiAlN}/\mathrm{AlTiN}/\mathrm{AlCrN}$, typically $2\text{--}5\,\mu\mathrm{m}$): compressive residual stress and sharper edges; however, **Al-rich PVD coatings are chemically vulnerable to strong bases** — Kretschmer et al. (2023) confirmed rapid selective attack by $\mathrm{NaOH}$ on $\mathrm{Al}/\mathrm{AlCrN}$ interlayers while leaving $\mathrm{WC}$–$\mathrm{Co}$ intact.

Along a naturally worn flank land, **coating delamination** rarely creates a razor-straight cutoff. Instead, it forms an irregular, **feathered transition zone** around $q_j$ with undermined coating overhangs, fractured islands, exposed attritiously flattened $\mathrm{WC}$ grains, pull-out pits, and thermally smeared/oxidized $\mathrm{Co}$ binder.

**Critical chemical mechanism — cobalt binder leaching:**  
Once the coating is breached (as in *every* worn flank land!), metallic $\mathrm{Co}$ is directly exposed to cleaning reagents. In hydrochloric acid:
$$\mathrm{Co(s)} + 2\,\mathrm{HCl(aq)} \longrightarrow \mathrm{CoCl_2(aq)} + \mathrm{H_2(g)}\uparrow$$
Because the intact CVD/PVD coating on an **unused insert (Tier 4)** shields the substrate, **Tier 4 exhibits near-zero reaction even while exposed $\mathrm{Co}$ inside a worn land (Tier 1/2/deposit) is actively leached.** Leaching weakens the skeletal $\mathrm{WC}$ network, causes edge micro-recession/blunting, drops surface reflectance, and creates porous pitting that looks indistinguishable from "newly revealed wear" in post-etch microscopy! This is precisely why:
1. Aggressive recipes such as **Holmberg et al. (2024)** (`37% HCl, ~75 °C, 1 h`, stirred every 5 min) — lacking any clean-insert control — pose severe unquantified substrate-attack risk;
2. **Seid Ahmed et al. (2017) Fig. 6** shows PVD AlTiN 3D wear volume nearly doubling ($\sim 2.6 \to 5.0 \times 10^8\,\mu\mathrm{m}^3$) after HCl etching despite negligible BUE volume ($\sim 0.2 \times 10^8\,\mu\mathrm{m}^3$) — illustrating the confounding between hidden cavities, substrate/coating attack, and 3D registration error; and
3. **Only naturally worn controls (Tier 1/2)** — never unused inserts (Tier 4) — can identify non-deposit treatment recession $a_{\mathrm{worn}}$ (proof in [blocker_A_controls.md §1](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_A_controls.md)).

### 2.5 Tool–Workpiece Chemical Affinity, Cutting Temperature & Contact Pressure

- **Chemical affinity:** Mutual solid solubility and oxide/carbide formation thermodynamics dictate both **adhesion severity** and **selective etchant feasibility**.
  - *Carbon / low-alloy steels (e.g., C45, 42CrMo4):* High Fe–Co affinity at moderate $V_c$ produces weldable steel deposits; dilute HCl attacks Fe fast *but also attacks Co*, requiring strict ambient-temp/time control and worn controls.
  - *Austenitic / duplex stainless steels (AISI 304, 316L, UNS S32750):* Severe work hardening, low thermal conductivity, and Cr/Ni smearing promote persistent adhesive buildup and notch wear ($\mathrm{VB}_N$), plus O-rich transfer films (Hoier 2019). Ferric chloride ($\mathrm{FeCl_3}$, e.g., Baskutis 2026) dissolves stainless steel via redox ($\mathrm{Fe}^{3+}/\mathrm{Fe}^{2+}$) but still risks attacking metallic Co.
  - *Ni-base superalloys (Alloy 718):* Extreme thermal load, $\gamma'/\gamma''$ precipitation strengthening, severe BUE/smear and notch wear (Hoier 2018; Holmberg 2024; Holst 2025 EN `2.4668` milling).
  - *Ti alloys (Ti-6Al-4V):* Extreme chemical reactivity with WC–Co and low thermal conductivity; prior literature resorted to **40% HF** (Saketi 2019) — **explicitly excluded in V3** due to extreme lethality/EHS risk.
- **Cutting temperature ($T_{\mathrm{int}}$) & Peclet number:** Heat partition into the tool scales nonlinearly with $V_c$ and feed $f$. At **low $V_c$**, interfacial temperature lies below the thermal-softening ceiling of the adhered workpiece, stabilizing hard, protruding **BUE**. At **intermediate $V_c$**, thermal softening shears the BUE away, shifting deposits toward thinner **BUL / smear**. At **high $V_c$**, diffusion, oxidation, coating cracking, and plastic deformation dominate, while macroscopic BUE disappears — **creating the exact confounding hazard if Tier 1 controls are harvested at high $V_c$ and deposits at low $V_c$!**
- **Contact pressure ($\sigma_n$):** On the flank wear land, normal stress peaks near the cutting edge ($p_j$) and decays toward the lower trailing boundary ($q_j$). High hydrostatic compression near $p_j$ suppresses cracking and drives seizure/cold-welding, whereas lower pressure and oxygen ingress near $q_j$ favour micro-abrasion, fretting oxidation, and thin feathered smear ribbons right on top of the optical boundary $q_j$!

---

## 3. Explicit Roles of Cutting Parameters, Tool Geometry & Workpiece State

A common methodological error in machining studies is treating cutting parameters casually — varying $V_c$ to "get deposits" and then making unpowered causal claims about cutting speed. Table M1 formally locks the inferential role of every physical variable in V3.

| Variable | Symbol / Spec | Formal Study Role in V3 | Mechanistic Effect on Adhesion & Flank Wear | Statistical Handling & Confounding Warning |
|---|---|---|---|---|
| **Cutting speed** | $V_c$ (m/min) | **Condition-generator / partial CONFOUNDER** *(NOT a powered confirmatory factor!)* | Governs $T_{\mathrm{int}}$, Peclet number, BUE-to-BUL transition, diffusion/oxidation rate, and residual stress | If Track A uses low $V_c$ to induce deposits and high $V_c$ to obtain Tier 1 controls, $V_c$ is **partially confounded** with wear morphology, oxide film, and Co state. **Strictly NO unpowered confirmatory hypothesis test claiming "$V_c$ changes $\Delta_1$ by $X\,\mu\mathrm{m}$."** Match on $W_0$ stratum; compare $\ge 6$ controls (low vs high $V_c$ if available) via SEM/EDS. |
| **Feed rate** | $f$ (mm/rev) | **Held FIXED** *(control/nuisance variable; diversity note in Track B)* | Sets uncut chip thickness $h = f\sin\kappa_r$, edge load per unit width, feed-mark roughness, and contact-length ratio relative to $r_\beta$ | Hold constant in Track A across both arms. In Track B, restrict to one nominal operation/range or log as unmeasured shop diversity (blocking by lot if recorded). |
| **Depth of cut** | $a_p$ (mm) | **Held FIXED** *(must exceed $r_\varepsilon$ to define Zone B cleanly)* | Sets engaged cutting-edge length ($L_B$ inside ISO 3685 Zone B) and position of notch-wear Zone N | Hold constant in Track A. Exclude notch Zone N from the 11 Zone-B stations. Flag corners where notch intrudes into Zone B as ineligible/OOD (`State 4`). |
| **Workpiece alloy & heat lot** | 1 steel family (TBD) | **Fixed scope boundary (blocking variable if >1 bar)** | Controls chemical affinity, work-hardening exponent $n$, inclusions ($\mathrm{MnS}$, $\mathrm{Al_2O_3}$, carbides), hardness, and etchant selectivity | **One alloy family / single heat lot** preferred in Track A to avoid lot-to-lot adhesion jumps. If multiple bars are used, block/stratify by bar ID. Generalization outside tested alloy is **prohibited** (`State 4 OOD`). |
| **Workpiece hardness** | HV / HB / HRC | **Measured covariate / verification check** | Higher hardness raises flank normal stress $\sigma_n$, accelerates abrasion, alters BUE stability window and chip segmentation | Measure at multiple radial positions across each bar end before Track A machining (report radial gradient!). Do not extrapolate to hardened steels unless tested. |
| **Carbide grade & coating** | 1 ISO turning grade | **Fixed scope boundary** | WC grain size, Co wt%, CVD vs PVD architecture control adhesion, delamination mode, and **chemical vulnerability** (e.g., NaOH vs AlCrN, HCl vs Co) | Single ISO turning designation (exclude milling inserts!). Record manufacturer batch/lot code. Never pool coated and uncoated inserts in primary $\hat{\theta}_{\mathrm{DiD}}$. |
| **Tool geometry & edge prep** | $\gamma, \alpha, \kappa_r, r_\varepsilon, r_\beta$ | **Fixed scope boundary & optical projection parameter** | Clearance angle $\alpha$ governs optical foreshortening ($\cos\alpha$ if flank not tilted normal to optical axis!) and flank contact length; hone $r_\beta$ controls ploughing vs shearing & BUE nucleation; nose radius $r_\varepsilon$ bounds Zone C | Document nominal geometry + verify holder clamping orientation. Enforce identical optical tilt angle via kinematic fixture across `W0`, `W1*`, and `W2`. |
| **Coolant / lubrication** | Dry / flood / MQL (1 mode) | **Fixed scope boundary (or confounder in Track B)** | Reduces $T_{\mathrm{int}}$ (can paradoxically **extend** low-$V_c$ BUE window by cooling!) and leaves adsorbed oil/additives affecting optical glare & etch wetting | Lock **one** regime (Track A). In Track B, confirm single shop regime; degrease gently in non-etching solvent (e.g., IPA/ethanol ultrasonic brief rinse — pending EHS check) before optical grading if oil film obscures flank. |
| **Wear level stratum** | $W_0 \in [0.10, 0.45]\,\mathrm{mm}$ | **Matching / stratification variable (blocking)** | Larger $W_0$ increases contact area, thermal load, breached-coating fraction, and exposed Co surface area reacting with etchant | Frequency-match Tier 1/2 controls to deposit corners within $\pm 0.05\,\mathrm{mm}$ $W_0$ strata (`0.10–0.20`, `0.20–0.30`, `0.30–0.45 mm`). |
| **Surface roughness (flank)** | $R_a / S_a$ (subset 3D) | **Mechanistic nuisance & diagnostic covariate** | Controls diffuse/specular optical BRDF, thin-film interference banding, capillary etchant retention, and true wetted reaction area per projected $\mathrm{mm}^2$ | Measure only on the stratified 3D profilometry subset (if secured). Report $\Delta S_a$ pre/post-treatment as a surface-damage diagnostic. |
| **Specimen diversity (Track B)** | Machine / batch / shift | **Uncontrolled diversity (cluster & OOD metadata)** | Shop-floor variation across shifts, toolholders, coolant aging, and idle corrosion | Record all available metadata; assign `insert_id` as the mandatory clustering unit (`DEFF` adjustment). Never claim causal parameter effects from Track B. |

---

## 4. Mechanically Meaningful Geometric Model of Optical Flank Wear

### 4.1 Coordinate Frame, Datum & Station Definitions

On the tool flank face viewed normal to the flank plane (camera optical axis aligned perpendicular to the nominal flank face within kinematic fixture repeatability; residual tilt angle $\Delta\theta_{\mathrm{tilt}}$ enters magnification/projection uncertainty), define a local 2D Cartesian frame $(x, y)$ where:
- $x$ runs parallel to the **nominal unworn major cutting edge** across ISO 3685 **Zone B** (length $L_B$, excluding nose-radius Zone C and depth-of-cut notch Zone N; exact clause boundaries to be confirmed in licensed ISO 3685:1993 §8.3 / Annex G prior to lab execution);
- $y$ runs outward down the flank face along the **local normal** to the original cutting edge (pointing from rake–flank edge toward unworn flank body).

Define $|J| = 11$ equally spaced fixed normal stations $x_j$ ($j \in \{0, 1, \dots, 10\}$, spacing $\Delta x = L_B / 10$, including both endpoints). Let $s$ denote the calibrated image scale ($\mathrm{mm/px}$, traceable to a stage micrometer certificate, with residual drift entering the 16-component GUM budget).

At each station $j$ and measurement state $t \in \{0\text{ (pre-removal)}, 1^*\text{ (verified post-removal)}, 2\text{ (optional repeat check)}\}$:

1. **Original cutting-edge datum $p_j$:**  
   The nominal position of the unworn cutting edge along station $j$. In Track A, $p_j$ is photographed directly **before cutting**. In Track B (or when edge recession/plastic sag occurs), $p_j$ is reconstructed from collinear unworn edge segments flanking Zone B and marked **once per registered `(W0, W1*)` pair** using unworn flank fiducials outside Zone B.
   - *Physical caveat:* True edge recession or plastic sag ($\Delta p_j^{\mathrm{phys}}$) shifts the *physical* edge away from the nominal datum. While $\Delta p_j^{\mathrm{phys}}$ cancels out of the paired difference $\Delta_1$ (provided the same registered $p_j$ is reused: $\rho_{01} = 1.00$ in [v3/uncertainty/REPORT.md §1.3](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/REPORT.md)), it **does NOT cancel** out of single-state $0.30\,\mathrm{mm}$ ISO 3685 limit classification!

2. **True physical lower wear-land boundary $q_j^{\mathrm{true}}$:**  
   The actual physical locus along station $j$ where the breached/abraded flank wear land terminates against the intact flank coating (or unworn flank surface for uncoated inserts). It is **latent** — never observed directly with certainty prior to verified deposit removal, and still subject to chemical-etching shift $a_{\mathrm{worn},j}$ if the reagent attacks the feathered transition zone.

3. **Apparent optical boundary $q_j^{\mathrm{app}}(t)$:**  
   The lower wear-land boundary selected by a blinded reader on optical image $t$. Physically:
   $$q_j^{\mathrm{app}}(0) = q_j^{\mathrm{true}} + \delta_{\mathrm{dep},j} + \varepsilon_{\mathrm{opt},j}^{(0)}, \qquad q_j^{\mathrm{app}}(1^*) = q_j^{\mathrm{true}} + \delta_{\mathrm{res},j} + a_{\mathrm{worn},j} + \varepsilon_{\mathrm{opt},j}^{(1^*)},$$
   where:
   - $\delta_{\mathrm{dep},j}$ is the **signed optical shift induced by adhered material** ($>0$ protruding downward past $q_j^{\mathrm{true}}$; $<0$ masking/brightening the land so the reader stops short; undefined/`NaN` when the boundary is completely occluded!),
   - $\delta_{\mathrm{res},j}$ is any **residual unremoved deposit** after max cycles (cf. Hoier 2019 O-rich film),
   - $a_{\mathrm{worn},j}$ is **non-deposit treatment-induced recession/contrast shift** on the exposed WC–Co wear land (identifiable *only* via Tier 1/2 naturally worn controls!),
   - $\varepsilon_{\mathrm{opt},j}^{(t)}$ captures remount, registration, reader, edge-localization, focus/DOF, diffraction, and illumination errors (propagated in the 16-component correlated GUM budget).

4. **Deposit geometry descriptors (pre-treatment image, non-reader grader):**
   - *Spatial zone class:* `(Z1)` overhanging edge ($y < p_j$), `(Z2)` interior wear land ($p_j < y < q_j$), `(Z3)` **critical-boundary straddling** ($|y - q_j| \le g_q$ or $|y - p_j| \le g_q$, with provisional guard margin $g_q = 15\,\mu\mathrm{m}$), `(Z4)` isolated trailing flank ($y > q_j + g_q$).
   - *Signed deposit projection $\delta_{\mathrm{proj},j}$:* Normal distance that a protruding deposit extends beyond the adjacent continuous wear-land curve (strictly visible only *laterally* in 2D; **normal height $h_d(x,y)$ requires 3D!**).
   - *Projected area fraction $f_{\mathrm{dep}}$:* $f_{\mathrm{dep}} = A_{\mathrm{dep,B}} / A_{\mathrm{VB,apparent}} \in [0, 1]$.

   > **Geometric proof — why area fraction $f_{\mathrm{dep}}$ alone fails ([blocker_A_controls.md §4.2](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_A_controls.md)):**  
   > Consider a typical Zone B of length $L_B = 1.00\,\mathrm{mm}$ and wear width $W = 0.30\,\mathrm{mm}$ ($A_{\mathrm{VB}} = 0.30\,\mathrm{mm}^2$). A thin ribbon of smeared metal just **$15\,\mu\mathrm{m}$ wide** seated along $q_j$ across the full $1.00\,\mathrm{mm}$ covers only:
   > $$f_{\mathrm{dep}} = \frac{1.00 \times 0.015}{0.30} = \mathbf{5.0\%},$$
   > yet shifts the station-averaged wear width $\mathrm{VB}_B$ by **$15\,\mu\mathrm{m}$ (100% of $\delta$!)**. Therefore **location relative to $q_j$ and $p_j$ dominates raw area fraction** in both control eligibility and exploratory cleaning rules.

5. **Station-level width $w_j^{(t)}$, mean width $W^{(t)}$, integral area $A_{\mathrm{VB}}^{(t)}$, and local displacement $\Delta q_j$:**
   $$w_j^{(t)} = s\,(q_j^{\mathrm{app},(t)} - p_j) \qquad (j = 0,\dots,10)$$
   $$W^{(t)} = \frac{1}{|J|}\sum_{j \in J} w_j^{(t)} \quad (\text{fixed-station }\mathrm{VB}_B\text{ estimator; complete-map }|J|=11)$$
   $$A_{\mathrm{VB}}^{(t)} = \int_{0}^{L_B} w^{(t)}(x)\,dx \approx \Delta x \left[\frac{w_0^{(t)} + w_{10}^{(t)}}{2} + \sum_{j=1}^{9} w_j^{(t)}\right] \quad (\text{trapezoidal quadrature})$$
   $$\Delta q_j = s\!\left(q_j^{\mathrm{app},(0)} - q_j^{\mathrm{app},(1^*)}\right) = w_j^{(0)} - w_j^{(1^*)}, \qquad \Delta_1 = W^{(0)} - W^{(1^*)} = \frac{1}{|J|}\sum_{j \in J} \Delta q_j.$$

   **Expected controlled DiD contrast** (assuming matched Tier 1/2 worn controls cancel $a_{\mathrm{worn}}$):
   $$E\!\left[\hat{\theta}_{\mathrm{DiD}}\right] = E\!\left[\bar{\Delta}_1^{\mathrm{dep}} - \bar{\Delta}_1^{\mathrm{clr}}\right] = E\!\left[\delta_{\mathrm{dep}} - \delta_{\mathrm{res}}\right] + \underbrace{\left(a_{\mathrm{worn}}^{\mathrm{dep}} - a_{\mathrm{worn}}^{\mathrm{clr}}\right)}_{\approx 0\text{ only if }W_0, V_c, \text{ Co state match!}}.$$

   Notice the **critical metric distinction** verified across Wave 1 literature:
   - **$\mathrm{VB}_B$ (fixed-station mean)** averages out zero-mean local segmentation jitter (Daicu & Oancea 2022: `8 µm` 6-operator mean range vs `68 µm` local point range!).
   - **$\mathrm{VB}_{B\max}$** (extreme-order statistic used by Holmberg 2024, Holst 2025, Xiang 2026, ExtraDrey) is driven by a *single* protruding flake, chip, or groove — its deposit bias is strictly larger and far noisier than $\mathrm{VB}_B$ mean bias! **Never equate $\mathrm{VB}_{B\max}$ shifts with $\mathrm{VB}_B$ shifts.**
   - **3D Wear Volume ($V_w$)** integrates depth *and* area; it reacts strongly to hidden subsurface craters/cavities and Co-leaching pitting (cf. Seid Ahmed 2017 Fig. 6 jump!).

### 4.2 What 3D Topography Resolves vs. What Single-Image 2D RGB Fundamentally Cannot Infer

| Physical / Metrological Quantity | Single-Image 2D Optical RGB | 3D Optical Profilometry (Focus-Variation / Confocal / WLI) | SEM / EDS *(Add-on Chemistry)* |
|---|---|---|---|
| **Projected boundary position ($p_j, q_j^{\mathrm{app}}$)** | Yes (subject to contrast, glare, DOF, tilt; $\mathrm{TUR} = 1.26$ at $\delta=15\,\mu\mathrm{m}$ target $k=3$, `0.68` upper proxy) | Yes, with height-threshold segmentation separating plane steps from lighting artefacts | Yes (high resolution, free of RGB thin-film interference; requires vacuum/tilt calibration) |
| **Height sign (protruding lump vs. recessed pit/cavity)** | **CANNOT infer reliably** — bright/dark shading flips with ring-light angle; flat smear mimics protruding ridge | **Directly resolves** signed $z(x,y)$ relative to fitted nominal unworn flank plane | Qualitative (SE/BSE tilt shading); quantitative only with stereo/3D reconstruction |
| **Hidden subsurface cavity beneath smeared metal** | **CANNOT infer** — completely opaque occlusion | **Partial** (only *after* deposit removal, exposing true cavity volume $V_w$!) | Only *after* removal (shows fractured grains/pits) |
| **Coating-breach depth vs. optical discolouration** | **CANNOT infer** — heat tint, oil, oxide, and thin-film rainbow interference banding (observed in ExtraDrey CT017–CT019!) produce false boundaries | **Directly resolves** step height matching coating thickness ($2\text{--}20\,\mu\mathrm{m}$) | **Directly resolves** via BSE Z-contrast + EDS elemental drop (e.g., Ti/Al/O $\to$ W/Co) |
| **Actual BUE volume ($V_{\mathrm{BUE}}$) vs. wear volume ($V_w$)** | **CANNOT infer** (2D projected area $A_{\mathrm{dep}}$ ignores thickness $h_d(x,y)$) | **Directly resolves** positive/negative volume integrals relative to unworn reference CAD/plane | **CANNOT** directly measure volume |
| **Cutting-edge radius ($r_\beta$) & plastic sag ($\Delta p_j^{\mathrm{phys}}$)** | **CANNOT infer** — normal flank view collapses edge rounding & droop along optical axis | **Directly resolves** cross-sectional profile orthogonal to cutting edge | Qualitative edge view only |
| **Clearance-angle tilt error ($\cos\alpha$ foreshortening)** | **Uncompensated** unless fixture rigorously sets optical axis normal to flank | **Software-compensated** via 3D plane leveling on unworn flank | Requires calibrated stage tilt |
| **Surface roughness ($S_a, S_z$) & groove depth** | **CANNOT infer** (texture contrast confounded with illumination) | **Directly resolves** ISO 25178 areal roughness (validates pre/post-etch roughening!) | Qualitative topography only |
| **Selective Co binder leaching & thin O-rich transfer films** | **CANNOT infer** (invisible at sub-micron thickness; cf. Hoier 2019!) | **CANNOT infer** chemistry (may detect gross bulk recession/pitting only) | **Directly resolves** elemental ratios (Fe/Cr/Ni removal; W/Co shift indicating leaching; persistent O-rich film) |
| **Residual stress state** | **CANNOT infer** | **CANNOT infer** | **CANNOT infer** (requires XRD / micro-Raman / EBSD) |

**Engineering takeaway:** Because single-image 2D RGB is fundamentally ill-posed for height sign, chemical composition, and thin-film interference, **visual cleanliness alone in 2D RGB is NEVER sufficient** to certify either complete deposit removal or absence of Co-binder attack. That is why V3 mandates Tier 1/2 worn controls, Tier 4 coating checks, and a stratified 3D/SEM-EDS verification subset (if secured).

---

## 5. Non-Equivalence of Naturally Worn vs. Artificially Ground Wear Lands (8 Dimensions)

To prevent invalid control substitution in physical testing, Table M2 summarizes the **8 physical non-equivalence dimensions** proving why diamond-ground, polished, or EDM-created flank flats (**Tier 3**) cannot replace naturally turned worn lands (**Tier 1/2**) as primary causal controls (full matrix in [blocker_A_controls.md §3](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_A_controls.md)):

1. **Surface morphology:** Real lands carry directional abrasive grooves, micro-spalling, adhesive smear, plastic flow lips, and comb/transverse thermal cracks that act as capillary etchant traps; ground flats have uniform grinding striations lacking tribological damage.
2. **Coating removal:** Real $q_j$ is an irregular, feathered delamination zone with fractured coating overhangs vulnerable to accelerated chemical undercutting; artificial flats have crisp planar cutoffs that inflate optical repeatability.
3. **Carbide (WC) grain exposure:** Turned lands show attritiously flattened, cracked, pulled-out, and potentially carbon-depleted WC grains with altered reflectance and etch-pitting; ground flats expose freshly fractured, stoichiometric WC grains.
4. **Cobalt (Co) binder exposure:** Thermally softened, smeared, oxidized, or locally depleted Co in real lands dissolves at very different rates from bulk-composition metallic Co (6–10 wt%) exposed uniformly on ground flats — risking either *over*- or *under*-estimation of leaching.
5. **Residual stresses:** Real turning generates coupled compressive plastic deformation and tensile thermal-shock gradients ($>600\text{--}900\,^\circ\mathrm{C}$); grinding leaves uniform mechanical stress (no cutting thermal gradient) and EDM creates a brittle oxide recast layer, altering stress-assisted etching.
6. **Surface roughness:** Spatially heterogeneous real roughness (deep localized scratches near $q_j$) governs both diffuse light scattering (segmentation error) and actual wetted reaction surface area per projected $\mathrm{mm}^2$; ground flats are spatially stationary.
7. **Chemical susceptibility:** Real lands carry adsorbed coolant films, W/Co oxides, and diffused Fe/Mn/S/Cr/O transfer films (passivating or creating etch lag; Hoier 2019); ground flats are chemically fresh (aside from grinding coolant or EDM recast).
8. **Edge geometry:** Real turning alters hone radius $r_\beta$, induces slight edge recession $\Delta p_j^{\mathrm{phys}}$, and curves smoothly into nose Zone C; artificial facets preserve pristine $p_j$ and planar shadowing, biasing paired optical shifts.

*Mandatory rule:* Tier 3 may serve **only** as a separate *"Supplementary artificial-land material-response diagnostic"*, never pooled into Tier 1/2 primary causal controls.

---

## 6. Practical Industrial Significance *(No Fabricated Savings)*

> **Honesty disclaimer:** This study holds **zero** plant-floor time-study or cost-accounting data. Accordingly, **no INR-per-insert, minutes-per-check, or scrap-reduction numbers are fabricated below.** All industrial relevance is expressed structurally as decision-risk mechanisms tied to Wave 1 verified statistics.

1. **Inspection reliability & ISO 14253-1 / JCGM 106 indecision zone:**  
   Even under an optimistic target remount precision ($\sigma_{\mathrm{rem}} = 5.0\,\mu\mathrm{m}, k=3$), our correlated 16-component GUM budget ([v3/uncertainty/REPORT.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/REPORT.md)) yields $U_{k=2}(\Delta W) = \mathbf{11.94\,\mu\mathrm{m}}$ ($\mathrm{TUR} = \mathbf{1.26}$ at $\delta = 15\,\mu\mathrm{m}$), rising to $\mathbf{22.19\,\mu\mathrm{m}}$ ($\mathrm{TUR} = \mathbf{0.68}$) under the $12.5\,\mu\mathrm{m}$ remount proxy. Near a wear limit, optical inspection **without** guard-banding faces consumer/producer misclassification risk approaching 50% (JCGM 106:2012 cl. 8.2).
2. **Wrong wear classification:**  
   Protruding BUE overhanging a flank face can be misread as excessive $\mathrm{VB}_B$ or micro-chipping, whereas thin smeared metal hiding a breached coating or cavity causes an active failure mode (delamination, notch $\mathrm{VB}_N$ encroachment, or tertiary wear) to be misclassified as benign uniform wear. Note also that **`VB_B = 0.30 mm` is a conditional ISO 3685 testing baseline for steel/cast iron, NOT a universal industrial limit** ([standards_applicability.md §4](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/lit/standards_applicability.md)): finish turning often stops on workpiece $R_a$/tolerance before 0.30 mm, while roughing or modern CVD/PVD grades frequently run well beyond 0.30 mm.
3. **Premature vs. delayed tool replacement (asymmetric risk):**  
   - *False positive (over-cleaning / premature scrap — producer's risk):* Bounded, local cost (minutes of cleaning/re-imaging, minor consumable/waste/EHS handling, or premature indexing of a still-usable corner).
   - *False negative (missed required cleaning / delayed replacement — consumer's risk):* Asymmetric, potentially unbounded downstream cost — running a worn insert past functional end-of-life triggers out-of-tolerance part scrap, surface-finish failure, accelerated tertiary wear, catastrophic tool fracture damaging the workpiece/holder, unscheduled spindle downtime, and safety hazards from ejecta ([blocker_D_safe_rule.md §4](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/design/blocker_D_safe_rule.md)). Qualitatively $C_{\mathrm{FN}} / C_{\mathrm{FP}} \gg 1$.
4. **Inspection time & repeated-measurement trade-off:**  
   Repeating remounts reduces variance ($\sigma_{\mathrm{rem}}/\sqrt{k}$): dropping from $k=3$ to $k=2$ adds `+1.32 µm` to gate-consistent $U_{k=2}$ (`11.94 → 13.26 µm`, [v3/uncertainty/REPORT.md §1.2](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/REPORT.md)) while cutting optical capture/reading burden by **`1.50×`** at equal $n$ ([v3/stats/REPORT.md §3.5](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/stats/REPORT.md)). Registering `W0 ↔ W1*` and marking $p_j$ once adds a **`1.71×`** click reduction without losing paired precision (combined **`2.35–2.40×`** at equal $n$). Real shop-floor minutes-per-insert must be timed empirically during the pilot.
5. **Tool Condition Monitoring (TCM) & ML label quality:**  
   Shop-floor optical $\mathrm{VB}_B$ measurements routinely become ground-truth training labels for force/vibration/vision TCM models. If heavy-deposit occlusion causes **MNAR complete-case omission**, Wave 1 simulations ([v3/uncertainty/REPORT.md §3.2](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/REPORT.md)) prove CCA bias worsens from **−0.89 µm (5% miss)** to **−5.71 µm (45% miss)** with 95% CI coverage collapsing to **51.3%**. If noisy binary thresholding (`|ΔW_obs| > 15 µm`) is used at $\sigma_m = 10.2\,\mu\mathrm{m}$, pure measurement noise creates **19.6% FP and 23.2% FN** (`Brier = 0.212`). Public-dataset forensics ([v3/data/quality_audit.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/quality_audit.md)) confirm how real datasets inherit these exact hazards: **Nonastreda** exhibits 71 force-vs-visual label mismatches, **Zenodo 19239341** has only 2/87 (`2.3%`) numeric `VBmax ≤ 0.30 mm` plus insert-prefix leakage (`104` corners across `28–29` inserts), and **Vicomtech** lacks confirmed SI units and measured-vs-interpolated flags. Cleaning-state governance directly protects downstream TCM data integrity.
