# Public Dataset Quality Audit (Deliverable E)

**Audit date:** 2026-12-27 · **Total local storage:** `3.28 GB` (`data/public/`, gitignored)  
**Machine-readable metrics:** [audit_summary.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/audit_summary.json) · **Registry:** [dataset_registry.csv](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/dataset_registry.csv)

## 1. Key Headline Finding

**NO public dataset provides paired before/after deposit-removal optical images of the same physical turning cutting edge.** Consequently, controlled causal estimation of deposit-induced flank-wear bias (`RQ1`) still strictly requires the physical lathe/cleaning experiment. Public datasets are strong for **evaluation hygiene, split-leakage verification, registration/optical-artefact stress-testing, segmentation benchmarking, and label-corruption simulation (`RQ2`/`RQ4`)**.

## 2. Dataset-by-Dataset Audit

### 2.1 ExtraDrey v1.0 — TU Hamburg (`extradrey-v1`)
- **Source & Licence:** DOI `10.15480/882.17237`, v1.0 (2026-06-02), **CC0 / Public Domain Mark 1.0**.
- **Downloaded subset (`3.18 GB`):** `readme.txt`, `LabelDefinition.txt`, `Experiment_Documentation.xlsx` (`SHA-256: 6c44272f...`), `CT017_1.tar` (`923 MB`), `CT018_1.tar` (`965 MB`), `CT019_1.tar` (`1.24 GB`), and `CT002_3.tar` (`43 MB`). All MD5 checksums match the TUHH DSpace API; all TARs pass full member walk.
- **Counts verified from workbook & archives:**
  - Workbook: `687` ES rows, `627` positive numeric `VB_Max` labels (`33.80–1,319.29 µm`), `60` missing labels, `24` parent tools (`M`), `66` unique edges (`N`; note README states "67 edges total" across 67 archives — minor 1-edge discrepancy), materials `C45` (`521`) and `X5CrNi18-10` (`166`).
  - `CT017_1.tar` (`180` files): `90` JPGs (`15` each of `CE/CEL/FF/FFL/RF/RFL`), `90` `.csv.gz` heightmaps, **`0` `.mat` sensor files**, **`0` masks**.
  - `CT018_1.tar` (`192` files): `96` JPGs (`16` each), `96` `.csv.gz` heightmaps, **`0` `.mat`**, **`0` masks**.
  - `CT019_1.tar` (`251` files): `126` JPGs (`21` each), `125` `.csv.gz` heightmaps, **`0` `.mat`**, **`0` masks**.
  - `CT002_3.tar` (`16` files): `4` JPGs, `4` heightmaps, **`3` real PNG masks** (`1536×2048` mode `L`) with pixel values `{0: Background, 170: Tool_Area}` (confirming the `LabelDefinition.txt` schema: `Background=0, Flank_Wear=85, Tool_Area=170, Adhesion=255`; `Adhesion=255` is absent on this `0 s` baseline edge).
- **Image quality (`180` audited, `60`/archive):** `0` corrupt, uniform `2048×1536` RGB (`4:3`), `0` exact duplicates, `113` near-duplicate pairs (dHash Hamming ≤4, expected from consecutive 30 s intervals of the same edge).
- **Optical artefacts & calibration:** Contact sheet ([extradrey_ct017_ct019.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/contact_sheets/extradrey_ct017_ct019.png)) confirms a **burned-in blue `100 µm` scale bar** at bottom-right (pixel-per-µm not embedded as metadata; must be measured and uncertainty-checked). Strong **thin-film rainbow interference banding** and specular edge glint appear on 120 s / 180 s flank views (`clipped_high` ≤0.11%, `clipped_low` >10% in **98/180** images due to black out-of-focus background, median `12.1%`, max `45.2%`; Laplacian variance `60.1–179.4`).
- **Leakage risk:** HIGH if split by image or 30 s timestamp. Must split strictly by **parent tool ID (`CT017`, `CT018`, `CT019`)**.

### 2.2 Microscopic Dataset of Cutting Tool Flank Wear (`zenodo-19239341`)
- **Source & Licence:** Concept DOI `10.5281/zenodo.19239341` → record `19239342`, **CC BY 4.0** (`87.37 MB` full download, MD5-verified).
- **Counts & forensic findings:**
  - `277` JPGs, `0` corrupt, uniform `1920×1080` RGB (`16:9`), `0` exact duplicates.
  - **`250` near-duplicate pairs (excluding exact)** — each corner has up to 3 variants: `(1)` raw, `(2)` `VBmax` green line overlay, `(3)` area/perimeter green polygon overlay. **NO binary segmentation masks exist.**
  - **CRITICAL SPECIMEN-LEAKAGE CATCH:** The ReadMe calls the `104` entries *"104 unique cutting tool inserts"*, but filenames are `11A..39D` — **`104` corner IDs across only `28` numeric insert prefixes in the CSV (`11..38`) and `29` in `images.zip` (`11..39`; insert `39` has images in the ZIP with NO matching CSV row!)**. Random corner-level splitting leaks the same physical insert across splits.
  - **CSV schema & missingness bugs:** Semicolon-delimited with **multi-line quoted headers** (`"Vbmax\n[mm]"`, `"Area\n[mm2]"`) and **European decimal commas** (`0,77`). `Perimeter C [mm]` (documented in ReadMe) is **completely missing from the CSV** even though `C:` values are burned onto overlay images. **`17/104` rows lack numeric `Vbmax`** (`3` blank + `14` literal `'/'`).
  - **Severe label-noise/contradiction catch:** Row `21A` has `Comment="Not used"` alongside `Expert opinion="3 - damaged"`. Minor formatting inconsistency: `'1- ok for FINE machining'` vs `'2 - ok for ROUGH machining'`.
  - **Class & wear regime imbalance:** `0 - new`: **1**, `1 - ok for FINE`: **13**, `2 - ok for ROUGH`: **40**, `3 - damaged`: **50**. Numeric `Vbmax` (`n=87`): `min=0.20`, `median=1.20`, `max=2.44 mm` — **only `2/87` (`2.3%`) are ≤ 0.30 mm**!
- **Optical artefacts & calibration:** Sharp (`Laplacian var = 151.8–609.2`), low glare (`clipped_high` >5% in `0/277`), **NO scale bar and NO pixel calibration metadata**. Contact sheet: [zenodo_19239341.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/contact_sheets/zenodo_19239341.png).

### 2.3 CTU Prague Edge-Prep Dataset (`ctu-20696006`)
- **Source & Licence:** DOI `10.5281/zenodo.20696006`, v1.0 (2026-06-15), **CC BY 4.0** (`7.81 MB`, MD5-verified).
- **Counts:** `411` files (`224` `.rtf`, `168` `.csv`, `16` `.png`, `3` stray `Thumbs.db`). Covers 8 edge-prep variants (`EDM/REDM/Grinding/Laser × PCBN/PCD`).
- **CRITICAL QUALITY DEFECTS:**
  - **`8` exact duplicate groups out of `16` PNGs (`50%` exact duplicates!)**: folders `01/` and `02/` inside every `*_PCBN` variant hold byte-identical `FlankWearMeasurement.png` and `RakeFaceWearMeasurement.png`. All four `*_PCD` variants contain **`0` PNGs**.
  - Low-resolution RGBA screenshots (`603×269` to `619×278`, aspect `~2.24:1`).
  - **Heavy specular glare:** `4/16` images exceed `5%` clipped white pixels (up to `9.8%` blown-out central band on `Grinding_PCBN` and `EDM_PCBN`).
  - Contact sheet: [ctu_20696006.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/contact_sheets/ctu_20696006.png).

### 2.4 Vicomtech Machine-Tool Wear (`vicomtech-wear`)
- **Source & Licence:** GitHub commit `fa7941101847541cdd31339d6481ee61d152d80f`, **CC BY-SA 4.0** per README (`3.35 MB`).
- **Counts:** `2,054` rows × `154` feature columns, `13` unique tool IDs, `0` missing `Vb`, `0` exact duplicate rows. Native `Vb` spans `0.0–792.346` (**physical export unit unconfirmed**; preserved as `value_si_m=None` in `schema.py`).
- **Key limitations:** No images, no timestamps, no measured-vs-interpolated flag (parent paper describes linear interpolation between optical checkpoints). Excellent for **E14 split-leakage and label-corruption experiments**.

### 2.5 ELTE-TCM-46k (`elte-tcm-46k`) — External Domain Only
- **Source & Licence:** HF `alirezafalah/ELTE-TCM-46k` (DOI `10.57967/hf/6145`), **CC BY 4.0**. Full raw image archive is **`418.88 GB`** (`115` ZIPs); downloaded metadata + `20` preview JPGs (`5.12 MB`).
- **Mask meaning verified:** README explicitly confirms `masks_tilted.tar.gz` provides **2D whole-tool silhouette masks — NOT deposit/BUE masks**.
- **Composition:** `115` rotating tools (`70` endmill, `19` taper/tap, `14` drill, `7` chamfer, `2` central_drill, `2` reamer, `1` t_slot — **`0` turning inserts**). Condition counts: `fractured=66, used=25, new=14, worn=6, deposit=4` (`tool023, tool024, tool039, tool069`).
- Contact sheet: [elte_tcm_46k_samples.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/contact_sheets/elte_tcm_46k_samples.png).

### 2.6 Nonastreda (`nonastreda-hf`) — External Domain Only
- **Source & Licence:** HF `hubtru/nonastreda` (mirror of Mendeley `10.17632/m892d2wtzh.1`, *Data in Brief* 2025), **CC BY 4.0**. Downloaded `README.md`, `metadata.csv`, and `6` sample `tool/` JPGs (`4.45 MB`).
- **Composition:** `512` milling records across `10` tools (`T1..T10`); `image_label` (`sharp=197, used=160, dulled=155`), `force_phase_label` (`71` samples out of sync with visual label!), regression target `flank_wear` (unit **not stated in README** — verify in DiB PDF before SI conversion). Heavy white letterboxing in `3100×1000` tool crops. Contact sheet: [nonastreda_samples.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/data/contact_sheets/nonastreda_samples.png).

## 3. Suitability Matrix

| Dataset | Training (Core RQ1) | Validation / External Test | Geometric / Metrology Sim (E04–E09) | Transfer / Aux Vision | Qualitative / Label-Audit Only |
|---|:---:|:---:|:---:|:---:|:---:|
| `extradrey-v1` (CT017–19, CT002_3) | No (no cleaning pairs) | **Yes** (tool-held-out, 3 edges) | **Yes** (scalebar, 100×/150× pairs, interference artefacts) | **Yes** (turning flank) | Yes |
| `zenodo-19239341` | No (no masks, severe VB) | **Partial** (heavy wear only, insert-grouped!) | No (no scalebar, overlays burned in) | **Partial** (usability class) | Yes |
| `ctu-20696006` | No | No | No (50% dup PNGs, low res) | No | **Yes** (glare/edge-prep) |
| `vicomtech-wear` | No (no images) | No (optical bias) | No | No | **Yes** (E14 split/label audit) |
| `elte-tcm-46k` | No (milling silhouettes) | No (domain shift) | No | External silhouette only | **Yes** (4 deposit examples) |
| `nonastreda-hf` | No (milling) | External milling only | No | External multimodal | **Yes** (71 out-of-sync labels) |
| `matwi-kuleuven` | **Blocked (SSO)** | **Blocked (SSO)** | No | No | Docs only |
| `zenodo-22098899` | **Blocked (restricted)** | **Blocked (restricted)** | No | No | Metadata only |

## 4. Specimen-Level Leakage Rules for Wave 2

1. **ExtraDrey:** Group strictly by parent tool (`CT017`, `CT018`, `CT019`) — never split across 30 s intervals or `FF`/`FFL` magnifications.
2. **Zenodo 19239341:** Group strictly by **numeric insert prefix (`11..39`)**, NOT corner ID (`11A..39D`) and never across `(1)/(2)/(3)` overlay variants!
3. **CTU 20696006:** Deduplicate by SHA-256 first (`01/` and `02/` are byte-identical in PCBN variants).
4. **Vicomtech:** Group strictly by `tool` ID (`13` groups).
5. **Nonastreda:** Group strictly by `tool_id` (`T1..T10`).
6. Use `schema.assert_no_specimen_leakage()` before any model fitting.
