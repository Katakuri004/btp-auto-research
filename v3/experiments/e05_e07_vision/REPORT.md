# Wave 2 Track B Report — Calibrated Measurement Engine, Wear-Land Segmentation & Deposit Recognition (`E05`, `E06`, `E07`)

**Git commit:** `cc69100` · **Seed:** `20261227` · **Compute:** CPU-only (zero PyTorch / zero GPU)  
**Total runtime:** `66.27 s` (`E05`: `32.23 s`, `E06`: `23.86 s`, `E07`: `6.77 s`) · **Peak RSS:** `1037.0 MB`  
**Environment:** Python `3.12.16`, NumPy `2.5.5`, SciPy `1.18.1`, OpenCV `5.1.0`, scikit-learn `1.10.0`, pandas `3.1.2`, Matplotlib `3.11.2`  
**Machine-readable outputs:** [manifest.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e05_e07_vision/results/manifest.json), [e05_measurement_engine.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e05_e07_vision/results/e05_measurement_engine.json), [e06_segmentation.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e05_e07_vision/results/e06_segmentation.json), [e07_deposit_recognition.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e05_e07_vision/results/e07_deposit_recognition.json), [e07_extradrey_heuristic_pilot.csv](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e05_e07_vision/results/e07_extradrey_heuristic_pilot.csv)

---

## 1. Executive Summary & Honest Headline Findings

1. **E05 — Calibrated scale-bar engine (`316/316 = 100.0%` verified):** ExtraDrey's burned-in blue `100 µm` bar and white `100µm` label box were detected on **all 316 images** across `CT002_3`, `CT017_1`, `CT018_1`, and `CT019_1`: **`150×`** gives `99.79 ± 0.26 px` (`1.0021 µm/px`, `u_comb = 0.0070 µm/px`, `U_rel(k=2) = 1.39%`), **`100×`** gives `67.22 ± 0.21 px` (`1.4877 µm/px`, `u_comb = 0.0149 µm/px`, `U_rel(k=2) = 2.01%`). Measured `100×/150×` ratio is **`0.6736`** vs theoretical `0.6667` (`+1.04%` discrepancy).
2. **E05 — Is 11 stations justified?** **YES for mean uniform wear `VB_B`, NO for peak localized wear `VB_Bmax`.** On `240` synthetic ground-truth profiles across 6 morphologies, `k=11` yields **`VB_B` RMSE `0.14 µm` (uniform), `0.20 µm` (wavy_low), `3.03 µm` (all 6 combined)**, but underestimates `VB_Bmax` by **`>15 µm` in `62.5%` of narrow-notch and `75.0%` of chipped profiles** (`RMSE 54.6 µm` and `97.0 µm`). Retain 11 stations strictly as a compact `VB_B` summary; report **continuous boundary integration** for `VB_Bmax` and `Area/L`.
3. **E05 — Strict calibration separation (`zenodo-19239341`):** Refused all µm conversions on Zenodo (no scale bar exists). Out of `277` ZIP images, **`174` burned-in green-overlay variants were automatically abstained**; **`103` clean raw corners (`28` unique insert prefixes)** were measured strictly in **pixel space**, achieving Spearman `ρ = 0.742` (`p = 3.1 × 10⁻¹⁶`, `n=86`) between bright metallic wear area (`px`) and CSV `Area [mm²]`.
4. **E06 — Real optical failure mode & IoU-vs-µm metric mismatch:** On real TiAlN-coated ExtraDrey flank images (`n=47`), **naive low-saturation/low-chroma thresholding bleeds straight into the dark/rough thermal-oxidation zone behind the wear land** (hitting the `300 µm` search cap; `Otsu RMSE = 190.2 µm`, `Texture/Lab/Gabor RMSE = 173.7 µm` with `25.5%` failure rate), whereas **marker-based `Watershed`** tracks the narrow ribbon best (`bias +9.7 µm, MAE 40.4 µm, RMSE 50.5 µm, 0% fail`). **`rf_weak_loto`** (strict leave-one-parent-tool-out) achieves the strongest monotonic tracking of mean wear (`Spearman ρ = 0.831`, `n=45`). Controlled perturbation proof: missing an `85 µm` narrow notch gives **`Dice = 0.9895, IoU = 0.9792, BF1 = 0.9504`** yet **`VB_Bmax` error = `−85.0 µm` (`5.7×` the `15 µm` tolerance)**.
5. **E07 — Negative label-audit finding (zero pixel-level deposit masks exist!):** Although ExtraDrey's `LabelDefinition.txt` declares `Adhesion,255` and `Flank_Wear,85`, **full pixel-histogram inspection across all downloaded archives confirms `0` pixels of `Adhesion=255` and `0` pixels of `Flank_Wear=85`**. Only `CT002_3` has masks (`3` PNGs, `{0: Background, 170: Tool_Area}` only). The only public deposit labels downloaded are **image-level rotating-milling tool labels in ELTE-TCM-46k** (`4` tools in metadata, `2` tools / `4` preview JPGs locally). **RGB microscopy alone CANNOT determine physical deposit thickness or elemental composition.**

---

## 2. E05 — Calibrated Flank-Wear Measurement Engine (`measurement_engine.py`)

### 2.1 ExtraDrey Burned-In `100 µm` Scale-Bar Audit

![ExtraDrey scale bar detection and 11-station wear geometry](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e05_e07_vision/figures/fig1_extradrey_scalebar_and_11station.png)

| Nominal Mag | `n` | Bar Length (px) | `px/µm` | `µm/px` | `u_subpx` (µm/px) | `u_emp` (µm/px) | `u_comb` (µm/px) | `U_rel (k=2)` | Scale `u` at 150 µm | Scale `u` at 300 µm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **150×** (`FF/CE/RF`) | 159 | `99.79 ± 0.26` (`98.60–100.50`) | `0.9979 ± 0.0026` | `1.0021` | `0.0065` | `0.0026` | `0.0070` | **`1.39%`** | `1.04 µm` | `2.08 µm` |
| **100×** (`FFL/CEL/RFL`) | 157 | `67.22 ± 0.21` (`66.38–67.92`) | `0.6722 ± 0.0021` | `1.4877` | `0.0142` | `0.0046` | `0.0149` | **`2.01%`** | `1.51 µm` | `3.01 µm` |

- **Detection & verification:** `316/316` valid, `0` failed, `316/316` white `100µm` text box verified beneath bar.
- **Cross-magnification check:** `L_100× / L_150× = 0.6736` vs theoretical `100/150 = 0.6667` (`+1.04%`). Consistent across all 4 archives (`CT002_3`, `CT017_1`, `CT018_1`, `CT019_1`; per-edge SD ≤ `0.31 px`).

### 2.2 Station-Count Comparison (`k ∈ {3, 5, 7, 11, 21, 51}` vs Continuous & `Area/L`)

![Station count accuracy curves and real ExtraDrey agreement](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e05_e07_vision/figures/fig2_station_count_curves.png)

Across **`240` synthetic ground-truth profiles** (`40` each of `uniform`, `wavy_low`, `wavy_high`, `narrow_notch`, `double_notch`, `tapered_chipped`; `1,600 µm` active edge):

| `k` | `VB_B` Mean Bias (µm) | `VB_B` RMSE (µm) | `VB_B` P95 \|Err\| (µm) | `VB_Bmax` Bias (µm) | `VB_Bmax` RMSE (µm) | `VB_Bmax` Under >15 µm | Placement Jitter SD (mean / max, µm) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | `+0.92` | `13.32` | `33.34` | `−51.36` | `73.81` | `53.8%` | `6.67 / 10.80` |
| 5 | `−0.45` | `7.85` | `15.69` | `−46.70` | `69.60` | `48.8%` | `3.29 / 6.20` |
| 7 | `−0.22` | `7.45` | `14.71` | `−41.50` | `64.21` | `45.4%` | `3.22 / 6.08` |
| **11** | **`+0.05`** | **`3.03`** | **`6.46`** | **`−27.08`** | **`48.93`** | **`33.8%`** | **`1.19 / 3.97`** |
| 21 | `+0.01` | `1.19` | `3.17` | `−11.78` | `26.70` | `19.2%` | `0.25 / 1.25` |
| 51 | `+0.05` | `0.41` | `0.99` | `−1.85` | `3.22` | `0.4%` | `0.08 / 0.50` |

- **`Area / L` vs continuous mean:** `RMSE = 0.008 µm`, `max |err| = 0.029 µm` (mathematically exact modulo grid discretization).
- **By archetype at `k=11` vs `k=51`:**
  - `uniform`: `k=11` mean RMSE `0.14 µm`, max RMSE `1.18 µm` (`0.0%` >15 µm)
  - `wavy_low`: `k=11` mean RMSE `0.20 µm`, max RMSE `2.52 µm` (`0.0%` >15 µm)
  - `wavy_high`: `k=11` mean RMSE `1.13 µm`, max RMSE `6.74 µm` (`5.0%` >15 µm)
  - `double_notch`: `k=11` mean RMSE `4.08 µm`, max RMSE `43.84 µm` (**`60.0%` >15 µm**); `k=51` max RMSE `4.96 µm`
  - `narrow_notch`: `k=11` mean RMSE `2.85 µm`, max RMSE `54.63 µm` (**`62.5%` >15 µm**); `k=51` max RMSE `5.78 µm`
  - `tapered_chipped`: `k=11` mean RMSE `5.37 µm`, max RMSE `96.98 µm` (**`75.0%` >15 µm**); `k=51` max RMSE `1.32 µm`

**Explicit conclusion:** **11 stations IS justified** for mean wear `VB_B` on uniform or low-waviness wear lands, and **is NOT justified** for `VB_Bmax` whenever narrow notches or chips are possible. Use continuous boundary scanning for `VB_Bmax` and `Area/L`, retaining `k=11` solely as a compact human-readable `VB_B` profile.

### 2.3 Real ExtraDrey Calibrated Check (`CT017_1–CT019_1`, `FF` 150× vs `FFL` 100×)

- **150× `FF` (`n=49` non-zero):** `40/49` measured (`18.4%` abstained by datum/continuity gates). `VB_B` 11-station mean tracks Excel `VB_Max` monotonically (**`Spearman ρ = 0.627`**), while continuous `VB_max` saturates near the `300 µm` search cap (**`bias +144.9 µm, RMSE 150.4 µm, ρ = −0.021`**) due to the dark/rough thermal-oxidation zone sharing low saturation behind the wear land.
- **100× `FFL` (`n=49` non-zero):** `31/49` measured (`36.7%` abstained). `VB_B` mean **`Spearman ρ = 0.765`**, continuous `VB_max` **`bias +146.4 µm, RMSE 151.8 µm`**.
- **Cross-magnification Bland-Altman (`n=26` matched pairs, `100× − 150×`):** `VB_B` mean bias **`+23.88 ± 38.51 µm`** (`LoA [−51.6, +99.4] µm`, `r = 0.622`); saturated `VB_max` diff **`−2.04 ± 1.29 µm`**.
- **`0 s` baseline sanity check (`6` images):** `2` abstained as empty (`VALID` zero-wear), `2` flagged false wear (`49.1` and `52.4 µm` from specular/edge-bevel shadows).
- **Spreadsheet data-hygiene note:** `CT019_1` `VB_Max` is repeated flat at `178.549 µm` across `420–570 s` (and `CT018_1` at `390–420 s`).

### 2.4 Separate Uncalibrated Pixel-Space Pipeline (`zenodo-19239341`)

- **Strict unit firewall:** `calibrated = False`, `um_per_px = None` — **ZERO µm numbers reported**.
- **Counts:** `277` ZIP images inspected, **`174` green-overlay images automatically abstained**, **`103` clean raw corners (`28` unique insert prefixes; `1` missing CSV row)**.
- **Pixel-space rank checks (`n=86` paired):** `bright_area_px` vs CSV `Area [mm²]` **`Spearman ρ = 0.742` (`p = 3.1 × 10⁻¹⁶`)**; naive full-height `bbox_height_px` vs `Vbmax [mm]` `ρ = −0.117` (`p = 0.29`, corrupted by edge reflections away from the wear corner).

---

## 3. E06 — Wear-Land Segmentation Baselines (`segmentation.py`)

Strictly CPU-only classical CV + scikit-learn `RandomForestClassifier` (zero PyTorch), with **`assert_no_specimen_leakage()`** enforced before every model fit.

### 3.1 Tier 1 — Synthetic Ground-Truth Flank-Wear Land (`n=12` train / `n=12` test, disjoint IDs)

| Method | Fail Rate | Dice | IoU | BF1 | Hausdorff (µm, med) | `VB_B` Mean RMSE (µm) | `VB_Bmax` RMSE (µm) | `IoU≥0.80` & `\|VB_max err\|>15 µm` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `otsu_sat` | `0.0%` | `0.934` | `0.876` | `0.586` | `18.2` | `14.68` | `15.36` | **`7 / 12`** |
| `adaptive_gray` | `0.0%` | `0.242` | `0.139` | `0.393` | `139.3` | `98.03` | `123.75` | `0 / 12` |
| `canny_morph` | `0.0%` | `0.924` | `0.861` | `0.641` | `55.1` | `13.13` | `7.65` | `1 / 12` |
| `texture_gradient_lab` | `0.0%` | `0.933` | `0.875` | `0.581` | `18.3` | `14.59` | `15.20` | — |
| `watershed` | `0.0%` | `0.991` | `0.982` | **`0.994`** | **`4.1`** | **`0.79`** | `7.87` | `1 / 12` |
| `random_forest` (specimen split) | `0.0%` | **`0.995`** | **`0.990`** | `0.931` | `5.0` | `1.87` | **`3.16`** | **`0 / 12`** |

Top RF features: `local_std9` (`0.255`), `Lab_chroma` (`0.230`), `HSV_S` (`0.185`), `dist_to_edge_px` (`0.154`).

> **Note:** High synthetic scores reflect controlled synthetic texture/chroma contrast; real coated-tool optical boundaries (Tier 3 below) are **dramatically harder**.

### 3.2 Tier 2 — Real `CT002_3` Masks (**Tool-Area Silhouettes ONLY, NOT Flank-Wear Land!**)

Only `3` real PNG masks exist (`CT002_3_0s_{FF,FFL,RF}_mask.png`, single `0 s` baseline edge, values `{0: Bg, 170: Tool_Area}` only):

| Method | Views | Dice | IoU | BF1 | Hausdorff (px) |
|---|---:|---:|---:|---:|---:|
| `canny_contour_fill` | 3 | `0.617` | `0.537` | `0.119` | `554.7` |
| `dark_bg_morph` | 3 | `0.967` | `0.938` | `0.427` | `277.3` |
| `otsu_gray` | 3 | `0.980` | `0.961` | `0.192` | `425.5` |
| `rf_leave_one_view_out_SINGLE_EDGE` | 3 | **`0.985`** | **`0.971`** | **`0.715`** | **`111.9`** |

*(Warning: `rf_leave_one_view_out_SINGLE_EDGE` shares the same single physical edge across folds — not an independent generalization test. Notice `otsu_gray` achieves `Dice = 0.980` yet `BF1 = 0.192`, `HD = 425.5 px`.)*

### 3.3 Tier 3 — Real ExtraDrey `CT017–CT019` Calibrated `VB_Max` Agreement (NO Pixel GT Masks)

![Real ExtraDrey flank-wear overlays comparing classical CV methods](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e05_e07_vision/figures/fig4_real_extradrey_overlays.png)

Evaluated on `47` `FF` (`150×`) non-zero images (`rf_weak_loto` trained on weak classical pseudo-labels of the **other 2 parent tools** — zero tool leakage):

| Method | Measured / Total | Fail Rate | `VB_max` Bias (µm) | MAE (µm) | RMSE (µm) | `ρ` (`VB_max`) | `ρ` (`VB_B` mean 11) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `otsu_sat` | `47 / 47` | `0.0%` | `+186.1` | `186.1` | `190.2` | `−0.083` | `0.623` |
| `canny_morph` | `47 / 47` | `0.0%` | `−15.0` | `58.1` | `70.7` | `0.271` | `0.266` |
| `texture_gradient_lab` | `35 / 47` | `25.5%` | `+132.6` | `158.9` | `173.7` | `−0.366` | `−0.290` |
| **`watershed`** | **`47 / 47`** | **`0.0%`** | **`+9.7`** | **`40.4`** | **`50.5`** | **`0.317`** | `0.580` |
| `rf_weak_loto` | `45 / 47` | `4.3%` | `+145.6` | `145.6` | `150.9` | `−0.040` | **`0.831`** |

Visual inspection (`fig4`) shows immediately why **`Otsu` floods across the oxidized flank** while **`Watershed` constrains the boundary closer to the shiny abraded wear ribbon**, and why `CT017_1_420s_FF`'s protruding flake breaks naive datum fitting without RANSAC.

### 3.4 Explicit IoU/Dice vs Physical `µm` Error Metric Mismatch

![Segmentation comparison and IoU-vs-µm metric mismatch](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e05_e07_vision/figures/fig3_segmentation_and_mismatch.png)

| Controlled Perturbation (`GT: VB_mean=153.2, VB_max=235.0 µm`) | Dice | IoU | BF1 | Hausdorff (µm) | Mean Err (µm) | Max Err (µm) | Fails ±15 µm? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| **`missed_narrow_notch_85um`** | **`0.9895`** | **`0.9792`** | **`0.9504`** | **`85.0`** | `−3.19` | **`−85.00`** | **YES (`5.7×`)** |
| **`false_debris_spike_135um`** | **`0.9909`** | **`0.9819`** | **`0.9285`** | **`135.0`** | `+2.82` | **`+50.00`** | **YES (`3.3×`)** |
| `uniform_bias_plus_18um` | `0.9445` | `0.8949` | `0.5381` | `18.1` | `+18.00` | `+18.00` | **YES** |
| `uniform_bias_minus_18um` | `0.9376` | `0.8825` | `0.5319` | `18.1` | `−18.00` | `−18.00` | **YES** |
| `high_freq_ripple_pm12um` | `0.9752` | `0.9515` | `0.6236` | `12.2` | `+0.00` | `+3.00` | No |
| `coarse_shift_plus_45um` | `0.8719` | `0.7729` | `0.5330` | `45.0` | `+45.00` | `+45.00` | **YES** |

**Takeaway:** Overlap metrics (`IoU`, `Dice`) **cannot** substitute for physical metrology errors (`VB_B` mean/max in `µm`, Hausdorff distance, and abstention/failure rate).

---

## 4. E07 — Adhesion & Deposit Recognition Audit + Baseline + OOD Shift (`deposit_recognition.py`)

### 4.1 Exhaustive Public Deposit-Label Audit

| Dataset | Declares Deposit/Adhesion? | PNG Masks Checked | `Flank_Wear=85` px | `Tool_Area=170` px | **`Adhesion=255` px** | Image-Level Deposit Labels? |
|---|:---:|---:|---:|---:|---:|:---:|
| **`extradrey-v1`** (`CT002_3, CT017–19`) | Yes (`LabelDefinition.txt`) | `3` (all in `CT002_3`) | **`0`** | `5,409,746` | **`0`** | No |
| **`zenodo-19239341`** | No | `0` | `0` | `0` | **`0`** | No (`0` comment hits) |
| **`ctu-20696006`** | No | `0` masks (`8` unique PNGs / `16` total) | `0` | `0` | **`0`** | No |
| **`elte-tcm-46k`** | Image-level only | `0` (whole-tool silhouettes only) | — | — | **`0`** | Yes: `4/115` milling tools (`tool023, tool024, tool039, tool069`); `2` tools (`4` JPGs) locally |

> **Physical modality limit:** RGB optical microscopy images alone **CANNOT** determine physical deposit thickness (`µm`), 3D overhang volume, or elemental composition (adhered workpiece alloy vs oxide film vs coating residue vs debris flake). Quantitative thickness/composition strictly requires paired 3D profilometry/confocal heightmaps and/or SEM-EDS.

### 4.2 Lightweight Feature Baseline Evaluations (Explicit Label Provenance)

1. **`SYNTHETIC_OVERLAY_NON_EXPERT`** (`40` synthetic specimens, `24` train / `16` test, disjoint IDs, metallic smeared BUE blobs):
   - Logistic Regression: **`AUROC = 0.984, F1 = 0.933, Precision = 1.000, Recall = 0.875`**
   - Random Forest: **`AUROC = 0.938, F1 = 0.737, Precision = 0.636, Recall = 0.875`**
   - *Explicitly caveat: synthetic blobs are far easier than real oxide/BUE discrimination; NOT field accuracy.*
2. **`EXTERNAL_DOMAIN_MILLING_IMAGE_LEVEL`** (`ELTE-TCM-46k`, `20` preview JPGs, `10` tools, `2` deposit tools, strict leave-one-tool-out):
   - Logistic Regression: **`AUROC = 0.297, F1 = 0.000`** (`0.296875` exact in JSON) — **clean negative result!** With only `n_pos_tools = 2` rotating milling tools (one chipped-looking, one rainbow-tinted), global image features fail completely to separate deposit tools from fractured/worn/new tools.
3. **`HEURISTIC_NON_EXPERT_RULE`** (`e07_extradrey_heuristic_pilot.csv`, `18` sampled `FF` images, `6`/edge):
   - Flags **`14/18`** images (including real protruding flake candidates like `CT017_1_420s_FF.jpg` = `24,641 px` outside fitted edge, `CT017_1_120s_FF.jpg` = `10,093 px`, `CT018_1_120s_FF.jpg` = `12,624 px`, `CT019_1_60s_FF.jpg` = `23,779 px`). Clearly **NOT expert metallographic labels** — shows high false-alarm susceptibility to nose curvature and edge glare without expert annotation!

### 4.3 OOD Cross-Domain Feature Shift (4 Domains, 16-Feature PCA + Wasserstein-1)

![OOD cross-domain feature shift PCA and Wasserstein heatmap](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e05_e07_vision/figures/fig5_ood_feature_shift.png)

`PCA` explains **`75.3%`** variance (`PC1 = 49.6%`, `PC2 = 25.7%`). Every external domain separates starkly from ExtraDrey turning inserts (`n=49`):

| Target Domain | `n` | Mean KS Statistic | Median Std. Wasserstein-1 | Largest-Shift Feature |
|---|---:|---:|---:|---|
| **`zenodo_turning_raw`** | 40 | **`0.842`** | **`2.772`** | `lab_L_mean` (`W1 = 9.93`), `edge_coverage_canny` (`9.89`) |
| **`elte_milling_preview`** | 20 | **`0.804`** | **`2.395`** | `edge_coverage_canny` (`W1 = 7.48`), `laplacian_abs_mean` (`6.45`) |
| **`ctu_pcbn_glare`** (dedup) | 8 | **`0.734`** | **`1.413`** | `lab_chroma_p90` (`W1 = 5.30`), `lab_chroma_mean` (`4.96`) |

**Implication:** Even *turning-to-turning* (`ExtraDrey` vs `Zenodo`) exhibits massive lighting/texture shift (`W1 = 2.77`); models cannot be transferred zero-shot across datasets without calibration, domain adaptation, or target-domain annotation.

---

## 5. Retention Decisions & Recommendations

| Component | Decision | Rationale |
|---|---|---|
| ExtraDrey blue `100 µm` scale-bar detector | **RETAIN** | `316/316` verified, `1.04%` cross-mag agreement, `<1.5–2.0%` expanded `U (k=2)` |
| RANSAC cutting-edge datum + abstention flags | **RETAIN** | Rejects real edge flakes (`CT017_1_420s_FF`); clean explicit abstention states |
| 11-station wear summary | **RETAIN FOR `VB_B` ONLY** | RMSE `0.14–3.03 µm` for mean; add **continuous scan** for `VB_Bmax` & `Area/L` |
| Zenodo pixel-space firewall | **RETAIN** | Refuses fake µm conversion; filters `174/277` green overlays automatically |
| Classical `Otsu`/`Texture` wear segmentation | **REJECT for real coated inserts** | Floods into thermal-oxidation zone (`RMSE 174–190 µm`); use only as failure baseline |
| Marker-based `Watershed` + specimen-split `RF` | **RETAIN as CPU baselines** | Best real `VB_Max` agreement (`Watershed RMSE 50.5 µm`) and `VB_B` rank tracking (`RF ρ=0.831`) |
| RGB-only automated deposit classifier | **DEFER / DO NOT DEPLOY** | `0` pixel-level `Adhesion=255` masks exist; ELTE `AUROC=0.297`; cannot measure thickness/chemistry |

---

## 6. Tests & Reproduction Command

- **Unit & audit tests (`test_e05_e07.py`):** **`11 passed in 1.85s`** — covers synthetic `100 µm` scale-bar localization, blank-image abstention, `px→µm` / `px²→µm²` unit conversion & uncalibrated `None` safety, uniform midpoint station placement & linear-ramp recovery, RANSAC burr rejection, datum orthogonality/inward sign, local boundary normal slope `atan(-dw/ds)`, abstention on empty/invalid/short/discontinuous masks, specimen-level split leakage guards, exact segmentation metrics & IoU-vs-µm mismatch assertion, zero `Adhesion=255` audit, and deposit feature finiteness.

```bash
cd /Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research
../.venv/bin/python -u v3/experiments/e05_e07_vision/run_all.py
../.venv/bin/pytest -v v3/experiments/e05_e07_vision/test_e05_e07.py
```
