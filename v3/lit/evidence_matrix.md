# Independent Evidence Matrix (Deliverable C)

**Audit date:** 2026-12-27  
**Access policy:** Strictly legal open-access repositories, official BIPM PDFs, Crossref/OpenAlex/Europe PMC APIs, and public search catalogues. No shadow libraries, no bypassing HTTP 403 or Cloudflare challenges.

Companion machine-readable table: [evidence_matrix.csv](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/lit/evidence_matrix.csv).

---

## 1. Access-Status Summary (10 Mandatory Source Groups)

| # | Mandatory Source | Verified DOI / Official ID | Independent Access Level | License | Status vs V2 |
|---|---|---|---|---|---|
| 1 | Bushlya et al. (2024) | `10.1016/j.cirp.2024.04.061` | `VERIFIED-ABSTRACT` (SD & Lund 403) | CC BY 4.0 | Access boundary confirmed; Fig. 6b remains `TO-VERIFY-IN-LIBRARY` |
| 2 | Bertolini et al. (2023) | `10.1016/j.wear.2023.204785` | `VERIFIED-ABSTRACT` (Padua 403) | Elsevier TDM / OpenAlex green `cc-by` | Crossref author transposition caught; etching text `TO-VERIFY-IN-LIBRARY` |
| 3 | Hoier et al. (2018) | `10.1016/j.procir.2018.08.239` | `VERIFIED-FULLTEXT` (Chalmers PDF) | **CC BY-NC-ND 4.0** | **License flag:** NOT CC-BY (no derivative figure reuse) |
| 4 | Seid Ahmed et al. (2017) | `10.3390/coatings7080127` | `VERIFIED-FULLTEXT` (MDPI PDF, Figs. 5–9) | CC BY 4.0 | Primary-paper Table 4 typo caught (`Ni = 8415%`); Fig. 6 anomaly flagged |
| 5 | Ahmed et al. (2017) | `10.3390/ma10111230` | `VERIFIED-FULLTEXT` (PMC5706177 XML) | CC BY 4.0 | Confirmed NO tool etching; Table 1 `HRC 70` typo confirmed |
| 6 | Holmberg et al. (2024; online 2023) | `10.1007/s00170-023-12727-w` | `VERIFIED-FULLTEXT` (Chalmers PDF) | CC BY 4.0 | **New detail:** 37% HCl, ~75 °C, 1 h, stirred every 5 min (§2.5.4) |
| 7 | ISO 3685:1993 | ISO catalogue ref `9151` | `VERIFIED-CATALOGUE` (Cloudflare-gated) | Copyrighted ISO | URL in `library.bib` correct; full text requires library copy |
| 8 | ISO 8688-2:1989 | ISO catalogue ref **`16092`** | `VERIFIED-CATALOGUE` (Cloudflare-gated) | Copyrighted ISO | **CRITICAL V2 BUG:** `library.bib` links `16085` (ISO/IEC/IEEE 16085!) |
| 9 | GUM (`JCGM 100:2008`) & Conformity (`JCGM 106:2012`, `ISO 14253-1:2017`) | `10.59161/JCGM100-2008E`; `10.59161/JCGM106-2012`; ISO `14253-1:2017` | `VERIFIED-FULLTEXT` (BIPM PDFs for 100 & 106); `VERIFIED-CATALOGUE` (14253-1) | JCGM free PDF / ISO copyrighted | `JCGM 106:2012` & `ISO 14253-1` missing from V2 `library.bib`; note no trailing `E` in `JCGM106-2012` DOI |
| 10 | Predictive-model sample-size literature (Riley 2019 Part I/II, Riley 2020, van Smeden 2019, Collins 2024) | `10.1002/sim.7993`, `10.1002/sim.7992`, `10.1136/bmj.m441`, `10.1177/0962280218784726`, `10.1136/bmj-2023-078378` | `VERIFIED-FULLTEXT` (all except Part I `VERIFIED-ABSTRACT`, Keele 404) | CC BY-NC / Free / CC BY 4.0 | All 5 missing from V2 `library.bib` |

---

## 2. Detailed Discrepancies Caught vs V2

### 2.1 Critical citation & factual errors in V2
1. **Wrong ISO URL in `refs/library.bib` (line 868):** `iso8688_2_1989` links to `https://www.iso.org/standard/16085.html`. Web verification confirms **16085** is *ISO/IEC/IEEE 16085* (*Systems and software engineering — Risk management*). The correct ISO catalogue entry for **ISO 8688-2:1989** (*Tool life testing in milling — Part 2: End milling*) is **`https://www.iso.org/standard/16092.html`**.
2. **Wrong workpiece material in `docs/bachelors-proposal/sections/02-literature.tex` (`tab:matrix`):** Row for **Holst 2025** states `Tool steel / ball-end`. Both the repository's own card (`knowledge/cards/holst2025segmentation.md`) and RWTH Aachen machining context identify **`2.4668`** (EN/DIN designation for **Inconel 718**, a precipitation-hardened nickel-base superalloy — NOT tool steel!).
3. **Missing core standards/methods in `refs/library.bib`:** `JCGM 106:2012` (exact DOI `10.59161/JCGM106-2012` — note `JCGM106-2012E` returns HTTP 404 in Crossref!), `ISO 14253-1:2017`, `Riley et al. (2019)` Parts I–II, `Riley et al. (2020)` (`BMJ` vol. `368`, `m441` — note Crossref omits volume `368`), `van Smeden et al. (2019)`, and `Collins et al. (2024)` (TRIPOD+AI) are all absent from V2's bibliography.
4. **License precision (`hoier2018topography`):** OpenAlex and PDF footer confirm **`CC BY-NC-ND 4.0`** (NoDerivatives). It must NOT be treated as CC-BY for figure adaptation/cropping.

### 2.2 Minor bibliographic & primary-source anomalies
- **`bertolini2023uvat`:** Crossref metadata transposes the second author (`given="Ghiotti"`, `family="Andrea"`). Padua repository and V2 `library.bib` correctly render *Andrea Ghiotti*. Also, V2's card mentions "up to 51% in the cited summary" — that exact figure was NOT present in the metadata/abstract snippet independently retrieved here and must stay `TO-VERIFY-IN-LIBRARY`.
- **`holmberg2024alloy`:** Published **online 14 Dec 2023**, **print January 2024** (`130(3-4), 1823–1842`). V2 card name `holmberg2024alloy.md` matches the print year (standard citation practice); online year should be noted explicitly. Our full-text check of the Chalmers OA PDF also recovers §2.5.4's exact etching recipe (**37% HCl, ~75 °C, 1 h total, stirred every 5 min**, LOM verification on *some* inserts only) — a critical warning about unverified WC-Co binder attack! Note also a typo in §3.1 text ("crated wear" for crater/chipping) while Table 4 flags `217*` (chipping failure) under PBF-EB Heat-treated 334.6 m.
- **`seidahmed2017volume`:** Published Table 4 row 6 (EDS 6, uncoated insert before etching, Fig. 9b) prints **`Ni = 8415%`** (typesetting error, missing decimal). Furthermore, visually inspecting **Fig. 6** reveals an internal discrepancy worth highlighting: PVD AlTiN "Wear Volume" rises from ~2.6×10⁸ µm³ *before* etching to ~5.0×10⁸ µm³ *after* etching even though its "BUE Volume" bar in Fig. 6a is tiny (~0.2×10⁸ µm³). Possible explanations include hidden cavities beneath smeared metal, etching attack on the substrate/coating, or 3D registration error — demonstrating *why* unverified etching without clean controls cannot be assumed damage-free!
- **`ahmed2017edge`:** Published Table 1 column header erroneously prints **`Rockwell Hardness HRC = 70`** for AISI 304 (physically HRB ~70). Critically, **no cutting-tool etching** occurs in this paper (only workpiece metallographic etching in Glycergia and electro-etching of machined workpiece surfaces for XRD residual stress).

---

## 3. Source-by-Source Claim Boundaries

### S01 · Bushlya et al. (2024), *CIRP Annals* 73(1), 45–48
- **DOI:** `10.1016/j.cirp.2024.04.061` | **Access:** `VERIFIED-ABSTRACT` | **License:** CC BY 4.0
- **Verified exact abstract (OpenAlex):** Non-aged grey cast iron (GCI) has poor machinability directly after casting vs aged GCI; cutting speed governs formation of a stable protective `Al2O3` and `MnS` build-up layer (BUL) on pcBN tools. Insufficient BUL accelerates diffusion wear; excessive speed degrades `Al2O3` into weaker `(Fe,Mn)2SiO4` and `(Fe,Mn)O`, accelerating oxidation wear.
- **Does NOT support:** Any numerical magnitude from Fig. 6b (pre/post-etch pcBN flank wear), WC-Co carbide transferability, or clean-control / GUM uncertainty claims. **Action:** Open legally in browser/library before citing Fig. 6b.

### S02 · Bertolini et al. (2023), *Wear* 523, 204785
- **DOI:** `10.1016/j.wear.2023.204785` | **Access:** `VERIFIED-ABSTRACT` | **License:** Elsevier TDM (OpenAlex green submittedVersion lists `cc-by`)
- **Verified findings:** Evaluates ultrasonic vibration-assisted turning (UVAT) vs conventional turning of SiC-reinforced metal-matrix composite (MMC); reports reduced progressive wear (abrasion, chipping) and improved surface finish/chip morphology vs conventional turning.
- **Does NOT support:** Etching procedure details or before/after VB contrasts (HTTP 403 on Padua handle). **Action:** Open legally in browser/library before citing etching text.

### S03 · Hoier et al. (2018), *Procedia CIRP* 77, 537–540
- **DOI:** `10.1016/j.procir.2018.08.239` | **Access:** `VERIFIED-FULLTEXT` (Chalmers OA PDF) | **License:** **CC BY-NC-ND 4.0**
- **Supports:** Face turning of age-hardened Alloy 718 (uncoated WC–Co `TCMW 16 T3 04`, 10 vol.% Co, 6–7% emulsion, `vc = 30 m/min`, `f = 0.075 mm/rev`, `ap = 1 mm`, `t = 16.2 min`, single tabulated `VB = 185 µm`). Demonstrates that thin adhered Alloy 718 layers obscure wear topography and that etching in diluted HCl removes the *majority* of deposit to permit WLI/EBSD analysis.
- **Does NOT support:** Paired before/after mean VB shift, HCl concentration/duration, clean-control damage check, uncertainty budget, or derivative CC-BY figure reuse.

### S04 · Seid Ahmed et al. (2017), *Coatings* 7(8), 127
- **DOI:** `10.3390/coatings7080127` | **Access:** `VERIFIED-FULLTEXT` (MDPI PDF) | **License:** CC BY 4.0
- **Supports:** Wet turning of UNS S32750 (32 HRC) with uncoated, PVD AlTiN, and CVD TiCN+Al₂O₃ CNMG432-SM inserts. Alicona 3D wear/BUE volumes before and after HCl etching; Keyence VHX-5000 optical VB (0.3 mm criterion) tracked separately; SEM/EDS local elemental confirmation (AlTiN: EDS 1 Fe 26.3%, Cr 16.04%, Ni 4.25% → EDS 2 Fe 0.11%, Al 49.20%, N 12.50%, Ti 2.54%; CVD: EDS 3 Fe 34.06%, Cr 15.9% → EDS 4 Fe 0.11%, Al 29.13%, O 54.45%).
- **Does NOT support:** Signed same-station linear `VB` before/after contrast, clean-control etching check, reproducible HCl recipe (concentration/temp/time omitted), or undamaged 3D volume conservation (Fig. 6 anomaly!).

### S05 · Ahmed et al. (2017), *Materials* 10(11), 1230
- **DOI:** `10.3390/ma10111230` | **Access:** `VERIFIED-FULLTEXT` (PMC5706177 XML) | **License:** CC BY 4.0
- **Supports:** Wet finish turning of AISI 304 (`vc = 60 m/min`) with uncoated WC–Co CNGG432FS; dynamic BUE height/volume evolution during steady-state wear; cutting-force spikes on BUE detachment; EDS detection of Fe/Cr/Ni on tool; cites ISO 3685 0.3 mm criterion.
- **Does NOT support:** Tool etching or before/after cleaning comparisons of any kind.

### S06 · Holmberg et al. (2024; online Dec 2023), *IJAMT* 130(3–4), 1823–1842
- **DOI:** `10.1007/s00170-023-12727-w` | **Access:** `VERIFIED-FULLTEXT` (Chalmers OA PDF) | **License:** CC BY 4.0
- **Supports:** Okuma LB300-M turning of AM Alloy 718 (PBF-LB & PBF-EB, as-built & heat-treated) with PVD-coated carbide `CNMG 12 0408–TS2500` (`vc = 70 m/min`, `f = 0.075 mm/rev`, `ap = 0.3 mm`, flood coolant). **Explicit §2.5.4 etching protocol:** stepwise submersion in **37% HCl heated to ~75 °C for 1 h total, stirred every 5 min**, with LOM check on *some* inserts; terminal `VB_Max` measured by SEM (×300, Table 4: 52–217 µm).
- **Does NOT support:** Paired pre/post-etch VB deltas, unused/clean-control verification of WC-Co binder integrity under hot 37% HCl, uncertainty intervals, or universal applicability of that aggressive recipe.

### S07 · ISO 3685:1993 — *Tool-life testing with single-point turning tools*
- **ID:** ISO catalogue ref `9151` | **Access:** `VERIFIED-CATALOGUE` (full text copyrighted & unread)
- See full clause analysis in [standards_applicability.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/lit/standards_applicability.md).

### S08 · ISO 8688-2:1989 — *Tool life testing in milling — Part 2: End milling*
- **ID:** ISO catalogue ref **`16092`** (NOT `16085`!) | **Access:** `VERIFIED-CATALOGUE` (clause 7.5 verified via public preview; copyrighted full text unread)
- See full analysis in [standards_applicability.md](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/lit/standards_applicability.md).

### S09 · GUM (`JCGM 100:2008`) & Conformity Assessment (`JCGM 106:2012`, `ISO 14253-1:2017`)
- **`JCGM 100:2008`** (`10.59161/JCGM100-2008E`, `VERIFIED-FULLTEXT`): Type A (4.2), Type B (4.3), uncertainty propagation / RSS (5.1.2, incl. covariance for paired readings!), expanded uncertainty `U = k · u_c` (6.2.1), Welch–Satterthwaite effective degrees of freedom (G.4).
- **`JCGM 106:2012`** (`10.59161/JCGM106-2012`, `VERIFIED-FULLTEXT`): Conformance probability (7.6), simple acceptance / shared risk (8.2), guard bands (8.3.1), guarded acceptance (8.3.2), guarded rejection (8.3.3), consumer's & producer's risk (Clause 9), citing `ISO 14253-1` and `ASME B89.7.3.1`.
- **`ISO 14253-1:2017`** (`VERIFIED-CATALOGUE`): Default GPS 3-zone rule (acceptance shrunk by `U`, rejection pushed out by `U`, indecision/uncertainty zone between).

### S10 · Modern Predictive-Model Sample-Size Literature
- **Riley et al. (2019), Part I — Continuous outcomes** (`10.1002/sim.7993`, *Stat Med* 38(7):1262–1275, `VERIFIED-ABSTRACT`): 4 criteria — shrinkage ≥ 0.90, apparent−adjusted R² ≤ 0.05, residual SD MoE ≤ 10%, precise intercept. (Applied example: p = 25 → n ≥ 918, i.e., 36.7 subjects per parameter!)
- **Riley et al. (2019), Part II — Binary/time-to-event** (`10.1002/sim.7992`, *Stat Med* 38(7):1276–1296, `VERIFIED-FULLTEXT` via PMC6519266): 3 criteria — shrinkage ≥ 0.90, Nagelkerke R² optimism ≤ 0.05, precise overall risk.
- **Riley et al. (2020), *BMJ* 368:m441** (`10.1136/bmj.m441`, `VERIFIED-FULLTEXT`): Practical 4-step procedure implemented in `pmsampsize` (R/Stata).
- **van Smeden et al. (2019), *SMMR* 28(8):2455–2474** (`10.1177/0962280218784726`, `VERIFIED-FULLTEXT` via PMC6710621): Refutes fixed `10 EPV` rule; out-of-sample error depends jointly on n, event fraction, and candidate predictor count.
- **Collins et al. (2024), TRIPOD+AI, *BMJ* 385:e078378** (`10.1136/bmj-2023-078378`, `VERIFIED-FULLTEXT` via PMC11019967): Expanded **27-item reporting checklist** covering regression and ML prediction models, sample-size justification, clustering/heterogeneity, calibration, and open code/data.
- **Direct implication for this project:** These references prohibit claiming a validated ML "cleaning trigger" from a small pilot cohort (~20–40 corners). Any predictive cleaning model trained on a bachelor-thesis physical cohort must be explicitly labelled **exploratory** (unless externally powered per `pmsampsize`, see `v3/stats/`).

---

## 4. Note on Secondary Prior-Art Additions Verified This Run
Beyond the 10 mandatory groups, three verified OA full-text studies were checked directly during adversarial searching and appear in `prior_art_matrix.md`:
- **Saketi et al. (2019)**, *Materials* 12(17):2822 (`10.3390/ma12172822`, CC BY 4.0): Etched Ti-6Al-4V turning carbide inserts in **40% HF for 20 min at room temperature** "to exclude the influence from adhered work material" before measurement (extraordinary safety hazard — HF — and post-etch only, no clean control).
- **Baskutis et al. (2026)**, *Coatings* 16(9):1117 (`10.3390/coatings16091117`, CC BY 4.0): Etched AISI 316L turning carbide inserts in **40% aqueous FeCl₃** to dissolve BUE for rake-face damage inspection (post-etch only, no paired VB).
- **Tandler & Möhring (2026)**, *Production Engineering* (`10.1007/s11740-026-01477-9`, CC BY 4.0, abstract verified): Zone-resolved optical wear assessment with referencing coordinate in metal band sawing (shows colour segmentation collapses under coolant/reflections!).
