# Adversarial Novelty Challenge (Phase III)

**Audit date:** 2026-12-27  
**Target:** V2 narrowed research gap in [03-synthesis.tex](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/docs/bachelors-proposal/sections/03-synthesis.tex):

> *"No verified carbide-turning study combines (i) fixed-station mean VB before and after verified removal, (ii) matched clean controls to isolate treatment side effects, (iii) noise-adjusted spread and a paired-difference GUM uncertainty budget, and (iv) a held-out-insert rule telling an inspector when the uncleaned image warrants cleaning."*

---

## 1. Verdict: **PARTIALLY SURVIVES — MUST BE NARROWED & REVISED**

Every **individual** building block already exists in prior art — the proposal MUST NOT claim novelty for etching, before/after imaging, edge registration, uncertainty budgets, or decision rules in isolation. Furthermore, clause **(iv)** as written in V2 (*"a held-out-insert rule telling an inspector when the uncleaned image warrants cleaning"*) is **statistically over-claimed** if framed as a validated predictive classifier trained on a small bachelor-thesis cohort (see Riley et al. 2019/2020 & van Smeden et al. 2019!).

---

## 2. Attack-by-Attack Breakdown

| Component | Attempt to Disprove | Result | Evidence |
|---|---|---|---|
| **Clean/etch before measuring wear** | Does turning literature already clean/etch inserts before measuring flank wear? | **DISPROVED (not novel)** | Hoier 2018 (`HCl`), Seid Ahmed 2017 (`HCl`), Saketi 2019 (`40% HF`), Hoier 2019 thesis, Parsi 2020, Holmberg 2024 (`37% HCl, 75 °C, 1 h`), Baskutis 2026 (`40% FeCl₃`), plus ISO 8688-2 cl. 7.5 (milling). |
| **Before/after same-insert imaging** | Do studies already image the same insert before and after removal? | **DISPROVED (not novel)** | Seid Ahmed 2017 Figs. 5, 7a–b, 8a–b (with local EDS verification!); Hoier 2018 Fig. 1b–c; Bushlya 2024 Fig. 6b (*pending library PDF*); Holst 2025 (milling `VB_Max` MAE 30→12 µm). |
| **Edge registration to unworn datum** | Is registering worn views to an unworn cutting edge novel? | **DISPROVED (not novel)** | Lazar et al. 2024 (*Sensors*) uses unworn reference edges against 2 experts; Tandler & Möhring 2026 uses datum-referenced zones (sawing); *MaskLenNet* 2026 uses tool-disjoint segmentation splits (milling). |
| **Coating/binder damage warning** | Is reagent selectivity risk unknown? | **KNOWN HAZARD (implementation requirement, not novel)** | Kretschmer et al. 2023 (*Surf. Coat. Technol.*) shows **NaOH** rapidly attacks Al/AlCrN interlayers/coatings; mineral acids risk WC-Co cobalt leaching (e.g., Holmberg 2024 used 37% HCl at 75 °C for 1 h with *zero* clean-control check!). |
| **Component (i): Signed same-station mean `VB_B` before/after contrast in carbide turning** | Found in any verified source? | **SURVIVES (narrowed)** | Checked sources report either 3D volumes (Seid Ahmed 2017 — with unexplained Fig. 6 jump!), post-etch `VB_Max` only (Holmberg 2024), single value (Hoier 2018), unsigned milling `VB_Max` MAE (Holst 2025), or gated figures (Bushlya 2024 `TO-VERIFY`). |
| **Component (ii): Matched clean/unused treatment controls + TOST equivalence gate** | Found in any verified etching-for-VB turning study? | **SURVIVES (genuine gap)** | **None** of the audited turning studies ran clean/unused insert controls through their etching bath to rule out coating attack, binder leaching, or optical reflectivity shifts! (Note: Seid Ahmed 2017 Fig. 6 and Holmberg 2024's hot 37% HCl recipe make this gap *consequential*, not pedantic!) |
| **Component (iii): Paired-difference GUM (`JCGM 100`) + variance-component (Gauge R&R/ICC) budget** | Found in any verified cleaning-bias turning study? | **SURVIVES (genuine gap)** | Prior studies report zero uncertainty budget separating actual deposit removal from datum-edge picking, reader disagreement (Daicu 2022), remount seating (vs clamped Xiang 2026), and residual layers (Hoier 2019). |
| **Component (iv): "Held-out-insert rule telling an inspector when to clean"** | Is a validated predictive ML rule feasible in a BTP cohort? | **MUST REVISE (feasibility + overclaim)** | Per **Riley et al. (2019, 2020)** (`pmsampsize`) and **van Smeden et al. (2019)**, a ~24–40 corner pilot cohort cannot reliably train & externally validate a multivariable predictive classifier without severe overfitting/optimism. **Reframe (iv)** as a **JCGM 106:2012 / ISO 14253-1 guard-banded inspection rule** (plus *explicitly exploratory* feature screening, e.g., optical occlusion cues), NOT a "validated cleaning predictor"! |

---

## 3. What Is Genuinely Novel vs Merely an Implementation Choice

### Genuinely defensible contribution (after narrowing)
A **metrological validation protocol and controlled empirical estimate** for carbide-turning flank wear that integrates:
1. **Registered same-station signed `VB_B` contrast** (separating boundary shift from edge-datum shift and separating missing/unreadable stations as an explicit failure mode),
2. **Matched treatment-damage controls** (worn-clear + unused reference corners gated by **TOST equivalence** rather than V2's flawed outside-CI rule), and
3. **Paired-difference GUM (`JCGM 100:2008`) + variance-component uncertainty budget** coupled to a **`JCGM 106:2012` / `ISO 14253-1` 3-state conformity/cleaning rule** (Clean enough / Must clean / Indecision → inspect).

### Merely implementation choices (do NOT pitch as novel!)
- Using 11 lateral stations specifically (any justified dense grid works; note station-count sensitivity!).
- Selecting a specific microscope brand, lighting rig, or open-source registration library.
- Using chemical etching in general (established practice since ≥2017 / ISO 8688-2:1989).
- Running a small exploratory logistic/tree classifier on ~30 corners (useful only as **hypothesis generation**, never a validated industrial rule).

---

## 4. Recommended Revised RQ & Gap Statement (for V3)

> **Revised Gap (conditional on Scopus/WoS + Bushlya/Bertolini full-text check):**  
> While chemical/mechanical deposit removal prior to tool-wear inspection is established in turning and milling practice, verified WC-Co carbide-turning studies rarely measure **signed same-station mean flank wear (`VB_B`) before and after removal**, and none verified here simultaneously incorporate **(a) TOST-gated clean/unused insert controls to bound chemical/optical treatment side effects**, **(b) a correlated paired-difference GUM (`JCGM 100:2008`) uncertainty budget separating deposit shifts from datum, reader, and remount variance**, and **(c) a `JCGM 106:2012` / `ISO 14253-1` guard-banded 3-state decision framework** (marking any data-driven cleaning-trigger classifier as *exploratory* unless externally sized per Riley et al. 2020 `pmsampsize`).

**Mandatory gates before freezing novelty for journal submission:**
1. Run dated **Scopus** and **Web of Science** searches (not available in this environment).
2. Legally retrieve and inspect **Bushlya et al. (2024)** Fig. 6b (`10.1016/j.cirp.2024.04.061`) and **Bertolini et al. (2023)** etching section (`10.1016/j.wear.2023.204785`) via institutional browser/library.
