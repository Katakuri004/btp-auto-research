# Standards Applicability & 0.30 mm Threshold Audit

**Audit date:** 2026-12-27  
**Access note:** Official ISO catalogue pages (`iso.org`) returned Cloudflare challenges on automated fetch and were **not** bypassed; ISO standards are copyrighted. Scope and clause summaries below are verified from public ISO/iTeh previews and indexed technical citations (`VERIFIED-CATALOGUE`). Official BIPM PDFs for `JCGM 100:2008` and `JCGM 106:2012` **were** downloaded and verified directly (`VERIFIED-FULLTEXT`).

---

## 1. Critical Catalogue Correction (vs V2 `refs/library.bib`)

| Standard | Correct ISO Catalogue URL / DOI | V2 `refs/library.bib` | Audit Verdict |
|---|---|---|---|
| ISO 3685:1993 | `https://www.iso.org/standard/9151.html` | `9151.html` | **OK** |
| **ISO 8688-2:1989** | **`https://www.iso.org/standard/16092.html`** | `16085.html` (**ISO/IEC/IEEE 16085: Software Risk Management!**) | **CRITICAL BUG — fix in `library.bib`!** |
| JCGM 100:2008 (GUM) | `https://doi.org/10.59161/JCGM100-2008E` | `10.59161/JCGM100-2008E` | **OK** (BIPM PDF verified) |
| JCGM 106:2012 | `https://doi.org/10.59161/JCGM106-2012` *(no trailing `E`!)* | *Missing* | **ADD** (BIPM PDF verified) |
| ISO 14253-1:2017 | ISO 14253-1:2017 (GPS decision rules) | *Missing* | **ADD** (cited by JCGM 106:2012 ref [21]) |

---

## 2. Process, Tool, Workpiece & Coating Applicability Matrix

| Feature | ISO 3685:1993 | ISO 8688-2:1989 | Applicability to WC-Co Carbide Turning Study |
|---|---|---|---|
| **Machining process** | Single-point **turning** (continuous) | **End milling** (interrupted) | ISO 3685 directly relevant to turning; **ISO 8688-2 is analogy only** — never cite as normatively governing turning! |
| **Tool materials covered** | HSS, cemented carbide, ceramic | Catalogue scope specifies HSS end mills | ISO 3685 covers cemented carbide; coated modern CVD/PVD grades, cermets, pcBN, and PCD were far less mature in 1993 — verify grade-specific limits |
| **Workpiece materials** | Steel and cast iron | Steel and cast iron | Does **not** natively cover Ni-based superalloys (Alloy 718), Ti alloys, MMCs, or duplex stainless steels without documented adaptation |
| **Deposit / BUE removal clause** | Exact clause wording **NOT verified** (copyrighted text unread — must check institute library PDF before testing!) | **Clause 7.5** ("Assessment of tool deterioration"): explicitly notes BUE/BUL impedes measurement; discourages aggressive mechanical removal; permits soft tools (**thumb nail / fingernail, plastic, wood**); restricts chemical etching to chemically *very different* tool/work pairs; requires reporting exact method | ISO 8688-2 §7.5 provides sound *qualitative* caution (esp. avoid damaging the edge, disclose method) — but **gives NO quantitative chemical recipe, NO cobalt-leaching test, NO clean control, and NO uncertainty allowance** |
| **Edition status** | 2nd edition (1993; >33 yrs old; replaces 1977 ed.) | 1st edition (1989; >37 yrs old) | Both predate modern inline optical/DL metrology, PVD/CVD nano-multilayer coatings, and GUM/JCGM 106 conformity rules |

---

## 3. Wear Metric Definitions (ISO 3685 Zone Taxonomy)

*Note: Exact zone boundary fractions (e.g., exact exclusion of nose radius `C` and notch zone `N`) must be confirmed in the licensed ISO 3685:1993 PDF before locking the lab SOP.*

| Metric | Definition | Typical ISO 3685 Baseline End-of-Life | Metrological Relevance to This Study |
|---|---|---|---|
| **`VB_B`** | **Average (uniform) flank wear width** in principal Zone B (excluding nose corner `C` and depth-of-cut notch `N`) | **0.30 mm** (regular flank wear) | Primary target of a **fixed-station mean-width** protocol; less sensitive to single-point noise than `VB_Bmax` (Daicu & Oancea 2022: 8 µm operator-mean range vs 68 µm local range!) |
| **`VB_Bmax`** | **Maximum flank wear width** anywhere within Zone B | **0.60 mm** (irregular flank wear / localized grooving) | Used by Holmberg 2024, Holst 2025 (milling), Xiang 2026, ExtraDrey workbook — **do NOT equate `VB_Bmax` bias with `VB_B` mean bias!** |
| **`VB_C`** | Flank wear measured at the **tool corner / nose radius** (Zone C) | Process-dependent (often governs finish roughness) | Governs surface finish; distinct from Zone B (note Twardowski & Wiciak-Pikuła 2019 measured corner wear!) |
| **`VB_N`** | **Notch wear width** at the depth-of-cut line (Zone N) | Separate limit (e.g., severe notch failure) | Common in stainless steels & superalloys (Svenningsson 2026, Sirtuli 2025); keep separate from Zone B mean so one notch doesn't masquerade as uniform wear! |

---

## 4. Audit: Is `VB_B = 0.30 mm` a Universal Industrial Threshold?

**Verdict: NO — `0.30 mm` is a conditional *testing baseline*, NOT a universal industrial replacement limit.**

1. **ISO 3685's own caveat for finish turning:** Public previews and literature citing ISO 3685 explicitly note that in **finish turning** (small feed/depth, tight `Ra`/tolerance), **workpiece surface roughness** (or dimensional drift / burr formation) is the preferred end-of-life criterion — minor nose wear, chipping, or BUE destabilisation often ruins surface finish long **before** `VB_B` reaches 0.30 mm.
2. **Too conservative in heavy roughing / stable modern inserts:** Under stable roughing with modern CVD/PVD carbides, ceramics, or pcBN, shops routinely run beyond 0.30 mm (e.g., 0.40–0.60 mm `VB_B` or 0.60–0.80 mm `VB_Bmax`) when thermal/chipping risk permits.
3. **Different materials & failure modes dominate:** In Alloy 718, Ti-6Al-4V, or duplex stainless steels, **notch wear (`VB_N`)**, **chipping**, **coating delamination**, or **plastic deformation** frequently triggers tool change independently of `VB_B = 0.30 mm`.
4. **Consequence for this proposal:** Do **not** frame `VB_B = 0.30 mm` as an absolute universal truth. Treat `0.30 mm` strictly as an **illustrative reference threshold** (labelled *"ISO 3685 reference criterion for regular turning wear tests on steel/cast iron"*), and pair it with sensitivity checks across lower/higher thresholds (see Track 1 E11 `tolerance_sensitivity.py`!).

---

## 5. Uncertainty & Conformity Assessment Standards (`JCGM 100`, `JCGM 106`, `ISO 14253-1`)

### 5.1 `JCGM 100:2008` (GUM) — verified full text (BIPM PDF)
- **Clause 4.2 (Type A)** & **4.3 (Type B):** Statistical evaluation of repeatability/reproducibility (observer, remount, station variation) combined with non-statistical components (pixel calibration, optical distortion, stage drift, datum-edge uncertainty).
- **Clause 5.1.2 (Law of Propagation of Uncertainty):** For a **paired difference** `D = VB_before − VB_after` (or DiD contrast), correlation/covariance between repeated readings **must be included**:
  `u²(x − y) = u²(x) + u²(y) − 2·r(x,y)·u(x)·u(y)` — omitting positive correlation overstates paired-difference uncertainty, whereas treating clustered stations on one insert as independent understates insert-level uncertainty!
- **Clause 6.2.1:** Expanded uncertainty `U = k · u_c` (with coverage factor `k` chosen using effective degrees of freedom `ν_eff` from **Annex G.4** Welch–Satterthwaite formula when finite Type A df dominates — crucial for small turning cohorts!).

### 5.2 `JCGM 106:2012` — verified full text (BIPM PDF)
- **Clause 7.6:** Conformance probability and coverage intervals.
- **Clause 8.2 (Simple acceptance / shared risk):** Acceptance limit equals tolerance limit (`w = 0`). Near the limit, consumer's or producer's error risk approaches **50%**!
- **Clause 8.3 (Guard-banded decision rules):**
  - **8.3.2 Guarded acceptance** (`w > 0`, acceptance zone shrunk inward): reduces **consumer's risk** (e.g., falsely declaring an uncleaned/biased reading "clean enough" or a worn tool "still below 0.30 mm").
  - **8.3.3 Guarded rejection** (`w < 0`, rejection zone pushed outward): reduces **producer's risk** (e.g., wasting destructive chemical cleaning or prematurely scrapping good inserts).
- **Clause 9:** Explicit quantification of consumer's vs producer's risk.

### 5.3 `ISO 14253-1:2017` — verified catalogue / cited in JCGM 106:2012 [21]
- Formalizes the **3-zone decision rule** under default expanded uncertainty `U`:
  1. **Conforming / Acceptance zone:** measurement well inside spec by ≥ `U`.
  2. **Nonconforming / Rejection zone:** measurement outside spec by ≥ `U`.
  3. **Uncertainty / Indecision zone:** within ±`U` of the spec limit → **no unilateral proof** without lower-uncertainty re-measurement (e.g., trigger cleaning/3D SEM!).
- **Direct fit to V3 protocol:** Replaces V2's flawed binary control gate and arbitrary cleaning threshold with a standards-grounded 3-state rule (matches Track 1 TOST gate and `JCGM 106` guard bands!).
