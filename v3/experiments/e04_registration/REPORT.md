# E04 — Image Registration Benchmark & Failure Diagnosis (Wave 2 Track A)

**Status:** Complete (CPU-only, zero disk extraction of TAR archives)  
**Git commit:** `775c3f530c066ae6d0f3128054f0fdbd759973a4`  
**Seed:** `20261227` (RANSAC seed `17` matching frozen baseline scripts)  
**Environment:** Python `3.12.16`, `opencv-python-headless 5.1.0`, `numpy 2.5.5`, `scipy 1.18.1`, `matplotlib 3.11.2`, `pytest 9.2.0`  
**Data (read-only):** `data/public/extradrey-v1/` — `CT017_1.tar`, `CT018_1.tar`, `CT019_1.tar` (all SHA-256 verified against `PROVENANCE.json`)

> **Important scope note:** Image similarity or low descriptor reprojection error **never** proves metrological datum alignment, physical timestamp accuracy, or valid flank-wear width (`VB`). All negative results are reported honestly below.

---

## Executive Summary

1. **Repository baseline failures reproduced exactly (100% verdict parity):**
   - `CT017_1` flank silhouette alignment: **`0/11`** pairs pass (`1/11` met dual-threshold coverage, `1/11` met `p90 ≤ 8 px` at both thresholds; median fitted `p90` = `13.70 px` @ thr=55, `5.73 px` @ thr=90).
   - `CT017_1` datum transfer: **`0/11`** same-time and **`0/11`** earlier routes pass (`25/46` usable links: `H0→L0 1/1`, `H0→H30 1/1`, `H0→Ht 0/11`, `L0→Lt 1/11`, `Ht→Lt 11/11`, `H(t−30)→Lt 11/11`).
   - Missing-mate stress test (`CT018_1` + `CT019_1`): **`23/23`** present controls correct, **`4/42`** texture false selections (**`0/12` `CT018_1` + `4/30` `CT019_1`**, confirming V2's `"4/30"` was the `CT019_1` subset!), **`38/42`** abstentions, and **`1/42`** geometry-only false selection (`CT019_1 570 s`, `−60 s` replacement).
2. **Root-cause diagnosis quantified:**
   - **Static burned-in `100 µm` blue scale bar & annotation strip (`y ≥ 1344`)** accounts for **8.0–13.3%** of all 6,000 SIFT keypoints (**93–158 keypoints** inside the bar+label box alone). On **every** unmasked cross-edge wrong pair (`6/6`) and far-time `0→360 s` pair (`3/3`), **`100.0%` of RANSAC inliers** (`35–45` inliers) locked strictly onto the static bar/label strip. In missing-mate triplets, leaving the strip unmasked raised geometry-only false accepts **4×** (`4/42` vs `1/42`) and pushed **10.9–27.3%** of winning absent-triplet inliers into the annotation strip.
   - **Longitudinal wear evolution erases texture:** Direct `FF(0)→FF(t)` collapses to `1/14` usable (`CT017_1`), `6/15` (`CT018_1`), and `0/20` (`CT019_1`) — falling to `36`, `133`, and `55` inliers after just a single 30 s cut. Same-time `FF(t)→FFL(t)` remains strong throughout (`433–967` inliers).
   - **Optics & interference:** `35.7–42.8%` of cropped frames are clipped black background (`gray < 20`, up to `53.2%`), high-saturation thin-film interference (`HSV S > 120`) spans `7.7–15.3%` of foreground mean (up to **`63.6%`**), and in-crop blue surface patches (`>200` blue pixels above `y=1344`) occur in `24/32` `CT018_1` and `14/42` `CT019_1` frames.
3. **Physical scale calibration (image-bar only — NOT NIST/ISO-traceable):**
   - Across all `104` FF/FFL frames (`52` each):
     - **150× FF:** FWHM `99.055 ± 0.207 px` → **`1.00955 ± 0.01717 µm/px`** (`U95`, bar-only, `k=2`; `1.70%` rel. unc.; integer span `99–101 px`).
     - **100× FFL:** FWHM `66.124 ± 0.208 px` → **`1.51232 ± 0.03854 µm/px`** (`U95`, bar-only, `k=2`; `2.55%` rel. unc.; integer span `67–68 px`).
     - **Ratio `FFL / FF` (FWHM):** **`0.66755`** vs nominal `2/3 = 0.66667` (**`+0.13%`**, vs `+1.17%` bias from hard integer thresholding).
4. **Controlled synthetic benchmark & recommendation:**
   - **Retain `SIFT + RANSAC (similarity / SE(2) rigid)` with mandatory bar masking, foreground interior filtering, and multi-cue abstention** for offline **same-visit cross-magnification QC** (`TRE = 0.117 µm`, `100%` success @ 5 µm across ±40 px / ±15° / 0.90–1.10×, and **`0.632 µm` / `100%` even at blur `σ = 4 px`** where ORB drops to `67%`).
   - **Retain `ORB + RANSAC (similarity)`** as a **5× faster screening option** (`222 ms` vs `1,109 ms`, `TRE = 0.112 µm`, `100%` unblurred) and **`ECC (Euclidean)`** (`31.4 ms`, `0.891 µm`, `100%`) when scale is strictly fixed.
   - **Drop `edge_datum` silhouette alignment** (`0%` on similarity, `TRE = 106.4 µm` with boundary deposit) and **prohibit unconstrained homography / affine warping** for wear metrology.
   - **Mandatory abstention & physical datum:** Never use texture pairing as a standalone completeness check; require an indexed visit manifest and physical datum outside the wear zone.

---

## 1. Baseline Reproduction Confirmation (`reproduce_baseline.py`, `results/baseline_reproduction.json`)

| Baseline Experiment | Frozen Repo Result | E04 Reproduced Result | Verdict Parity | Runtime |
|---|---:|---:|:---:|---:|
| `CT017_1` flank silhouette alignment | `0/11` pass | **`0/11` pass** (`cov both=1/11`, `p90 both=1/11`) | Exact | `16.2 s` |
| `CT017_1` median fitted `p90` (thr=55 / 90) | `13.66 / 5.71 px` | `13.70 / 5.73 px` | Exact decision | — |
| `CT017_1` datum transfer (same / earlier) | `0/11` / `0/11` | **`0/11` / `0/11`** (`25/46` usable links) | Exact (`46/46` flags) | `32.0 s` |
| `CT017_1` usable links (`H0→Ht` / `L0→Lt` / `Ht→Lt` / `Hprev→Lt`) | `0/11`, `1/11`, `11/11`, `11/11` | `0/11`, `1/11`, `11/11`, `11/11` | Exact | — |
| Missing-mate present controls (`CT018_1` + `CT019_1`) | `23/23` correct | **`23/23` correct** | Exact | `63.1 s` |
| Missing-mate texture false accepts (`CT018_1` / `CT019_1`) | `0/12` + `4/30` = **`4/42`** | `0/12` + `4/30` = **`4/42`** | Exact (`4/4` cases) | — |
| Missing-mate geometry false accepts | **`1/42`** (`CT019_1 570 s`) | **`1/42`** (`CT019_1 570 s`) | Exact | — |

Exact 4 reproduced false-selection cases (`CT019_1`, all selecting `−30 s`): `210 s (+60 s rep): 254 vs 58 vs 17`, `510 s (−60 s rep): 144 vs 23 vs 36`, `510 s (+60 s rep): 144 vs 23 vs 17`, `570 s (−60 s rep): 16 vs 6 vs 6` (also geometry false select).

> **Cross-platform reproducibility note:** Frozen runs executed on Windows (`CPython 3.12.10`, `opencv-python-headless 5.1.0.95`); E04 ran on macOS (`CPython 3.12.16`, `opencv-python-headless 5.1.0`). Minor SIFT floating-point/RANSAC build differences caused ±1–31 inlier jitter on individual links (e.g., `CT017_1 60 s`: `644` vs `675`), which is why strict integer-equality flag `exact_parity_with_saved` recorded `False`, while **100% of pass/fail, link-usability, and missing-mate verdicts matched identically**.

---

## 2. Root-Cause Diagnosis & Scale-Bar Calibration (`diagnosis.py`, `results/diagnosis.json`)

### 2.1 Physical Scale Calibration from Blue `100 µm` Bar (104/104 Usable Frames)

| Magnification | Frames | Int Span (px) | FWHM Span (px) | `µm/px` (FWHM) | Bar-only `u_c` (`µm/px`) | Bar-only `U95` (`k=2`) | Label Corr. (min) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `FF` (150×) | `52` | `100.79` (`99–101`) | `99.055 ± 0.207` | **`1.00955`** | `0.00858` (`0.85%`) | `±0.01717` | `0.99974` |
| `FFL` (100×) | `52` | `67.98` (`67–68`) | `66.124 ± 0.208` | **`1.51232`** | `0.01927` (`1.27%`) | `±0.03854` | `0.99975` |

*Uncertainty budget includes Type A across-frame repeatability SD (`0.21 px`) + Type B two-endpoint quantization (`√2/√3 = 0.816 px`). Does **not** include NIST/ISO-traceable stage-micrometer uncertainty, lens distortion, or focus-dependent magnification drift.*

### 2.2 Descriptor Pollution from Burned-In Scale Bar & Annotation Strip (`y ≥ 1344`)

- **Keypoints inside annotation strip:** `479–799` of `6,000` SIFT keypoints (**`8.0–13.3%`**), with **`93–158` keypoints** inside the blue bar + `100 µm` white label box (`x ∈ [1800, 2048], y ∈ [1390, 1510]`).
- **Cross-edge wrong pairs (6 pairs, different inserts):** `raw_full` produced **`36–42` RANSAC inliers with `bar_inlier_frac = 1.000` (100.0% spurious!)** vs `0–2` inliers after cropping + interior mask.
- **Same-edge far-time pairs (`0→360 s`, 3 pairs):** `raw_full` produced **`35–45` inliers with `bar_inlier_frac = 1.000`** vs `2, 26, 2` masked.
- *Why naive `inliers ≥ 12` fails catastrophically without masking + span gating:* The static bar sits inside a tight bottom-right box, so spatial-span checks (`≥ 600 × 200 px`) rejected the 36–42 bar-only matches — any matcher lacking **both** masking and spatial coverage gets fooled 100% of the time.

### 2.3 Longitudinal Wear Decay, Framing Drift & Optical Artifacts

| Edge | `FF(0→30 s)` inliers | `FF(0→60 s)` | `FF(0→180 s)` | `FF(0→end)` | Usable `FF0→FFt` | Consec. median `(|dx|,|dy|)` | Same-time `FF→FFL` | Black bg (`<20`) | High sat (`S>120`) max | Blue patch `>200 px` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `CT017_1` | `36` | `3` | `2` | `2` (`420 s`) | `1/14` | `(72.6, 78.9) px` | `471–829` | `37.4%` | `49.8%` | `0/30` |
| `CT018_1` | `133` | `94` | `50` | `19` (`450 s`) | `6/15` | `(27.8, 32.5) px` | `433–694` | `42.8%` | `53.3%` | `24/32` (max `3,371 px`) |
| `CT019_1` | `55` | `48` | `2` | `2` (`600 s`) | `0/20` | `(62.2, 36.1) px` | `473–967` | `35.7%` | `63.6%` | `14/42` (max `1,230 px`) |

![Scale bar pollution](figures/fig1_scale_bar_pollution.png)

---

## 3. Controlled Synthetic Known-Transform Benchmark (`synthetic_benchmark.py`, `results/synthetic_benchmark.json`)

Strictly separate from real longitudinal pairs. Evaluated on 6 real ExtraDrey FF frames (`0 s` fresh + mid-life worn from each edge, `1024×672` bench resolution with errors converted back to **native 150× px** and **calibrated µm** at `1.00955 µm/px`).

> **Environment note (`AKAZE`):** `opencv-python-headless 5.1.0` omits `AKAZE_create`, `KAZE_create`, and `BRISK_create`. We benchmark `SIFT` (float gradient), `ORB` (binary), `Phase Corr` (translation & log-polar Fourier-Mellin), `ECC` (translation, Euclidean, affine*), `SIFT` (rigid, similarity, homography*), and `Edge-Datum` silhouette alignment. (`*` = non-rigid diagnostic upper bound; **prohibited** for wear metrology because unconstrained warping can erase wear!)

### 3.1 Random Transform Suites

| Method | Full Sim (`30` trials: ±40 px, ±15°, 0.90–1.10×)<br>TRE med µm / succ@5µm / rot / scale | Rigid (`18` trials: ±40 px, ±15°, 1.0×)<br>TRE med µm / succ@5µm | Trans (`12` trials: ±40 px)<br>TRE med µm / succ@5µm | Median Runtime (ms) |
|---|---:|---:|---:|---:|
| **`SIFT + RANSAC (Sim)`** | **`0.117 µm`** / **`100%`** / `0.000°` / `0.000%` | **`0.099 µm`** / **`100%`** | **`0.028 µm`** / **`100%`** | `1,109.1` |
| **`ORB + RANSAC (Sim)`** | **`0.112 µm`** / **`100%`** / `0.003°` / `0.008%` | **`0.101 µm`** / **`100%`** | `0.110 µm` / **`100%`** | **`222.5`** |
| `SIFT + RANSAC (Rigid SE(2))` | `35.393 µm` / `10%` / `0.005°` / `5.387%` | **`0.100 µm`** / **`100%`** | **`0.028 µm`** / **`100%`** | `1,366.2` |
| `ECC (Euclidean)` | `29.725 µm` / `7%` / `0.140°` / `5.387%` | **`0.891 µm`** / **`100%`** | `1.056 µm` / **`100%`** | **`63.4`** (`31.4` rigid) |
| `Phase Corr (Log-Polar)` | `36.157 µm` / `7%` / `0.645°` / `5.107%` | `32.003 µm` / `11%` | `2.316 µm` / **`100%`** | `44.0` |
| `ECC (Translation)` | `78.533 µm` / `0%` / `8.759°` / `5.387%` | `74.536 µm` / `6%` | `1.057 µm` / **`100%`** | `31.0` (`12.4` trans) |
| `Phase Corr (Trans)` | `120.042 µm` / `0%` / `8.759°` / `5.387%` | `89.909 µm` / `6%` | `1.029 µm` / **`100%`** | **`8.6`** |
| `Edge-Datum Silhouette` | `67.236 µm` / `0%` / `2.015°` / `5.387%` | `78.643 µm` / `0%` | `27.143 µm` / `33%` | `16.2` (`4.5` trans) |
| *`SIFT + RANSAC (Homog*)`* | *`0.116 µm` / `100%`* | *`0.101 µm` / `100%`* | *`0.032 µm` / `100%`* | *`1,104.3`* |
| *`ECC (Affine, diag*)`* | *`1.910 µm` / `93%`* | *`1.735 µm` / `83%`* | *`1.622 µm` / `100%`* | *`83.2`* |

### 3.2 Worst-Case Perturbation Robustness (Canonical `dx=22, dy=−18 px, rot=5°, scale=1.04`, 6 frames)

| Perturbation (Worst Level) | `SIFT (Sim)` | `ORB (Sim)` | `ECC (Euclid)` | `Log-Polar PC` | `Edge-Datum` |
|---|---:|---:|---:|---:|---:|
| Occlusion `40%` | **`0.070 µm` (`100%`)** | **`0.050 µm` (`100%`)** | `37.84 µm` (`0%`) | `162.55 µm` (`0%`) | `66.63 µm` (`0%`) |
| Glare/contrast `1.0` | **`0.097 µm` (`100%`)** | **`0.174 µm` (`100%`)** | `37.71 µm` (`0%`) | `88.52 µm` (`0%`) | fail (`0%`) |
| Gaussian blur `σ = 4 px` | **`0.632 µm` (`100%`)** | `2.630 µm` (`67%`) | `23.00 µm` (`0%`) | `19.44 µm` (`0%`) | `42.79 µm` (`0%`) |
| Gaussian noise `σ = 35` | **`0.459 µm` (`100%`)** | **`0.479 µm` (`100%`)** | `22.36 µm` (`0%`) | `21.78 µm` (`0%`) | `82.36 µm` (`0%`) |
| Boundary deposit `75 px` | **`0.070 µm` (`100%`)** | **`0.120 µm` (`100%`)** | `25.43 µm` (`0%`) | `19.82 µm` (`0%`) | **`106.45 µm` (`0%`)** |

![Synthetic error curves](figures/fig3_synthetic_error_curves.png)
![Runtime comparison](figures/fig5_runtime_comparison.png)

---

## 4. Real Longitudinal Pairs & Missing-Mate Stress Test (`real_longitudinal.py`, `results/real_longitudinal.json`)

Evaluated across **all 3 edges** (`36` present triplets, `66` missing-mate triplets: `CT017_1` 13/24, `CT018_1` 7/12, `CT019_1` 16/30) comparing **unmasked `raw_full`** vs **clean `cropped_interior`**.

| Mode & Selector | Present Correct (`CAR`) | Absent False Accept (`FAR`) | `CT018+CT019` (`42`) False Accepts | Absent Mean Bar-Inlier Frac |
|---|---:|---:|---:|---:|
| `raw_full` — Baseline geometry-only | — | — | **`4/42` (`9.5%`)** | `10.9–27.3%` |
| `raw_full` — Baseline texture `2×` | `36/36` (`100%`) | `3/66` (`4.5%`) | `3/42` (`7.1%`) | `10.9–27.3%` |
| `cropped_interior` — Baseline geometry-only | — | — | **`1/42` (`2.4%`)** | **`0.0%`** |
| `cropped_interior` — Baseline texture `2×` | `36/36` (`100%`) | **`4/66` (`6.1%`)** | **`4/42` (`9.5%`)** | **`0.0%`** |
| `cropped_interior` — Multi-cue (`τ=250, m=2.0`) | `36/36` (`100%`) | `1/66` (`1.5%`) | — | **`0.0%`** |
| `cropped_interior` — Multi-cue (`τ=250, m=2.5`) | `34/36` (`94.4%`) | `1/66` (`1.5%`) | `1/42` (`2.4%`) | **`0.0%`** |
| `cropped_interior` — Multi-cue (`τ=300–350, m=2.0`) | **`36/36` (`100%`)** | **`0/66` (`0.0%`)** | — | **`0.0%`** |
| `cropped_interior` — Multi-cue (`τ=350, m=2.5`) | `34/36` (`94.4%`) | **`0/66` (`0.0%`)** | — | **`0.0%`** |

*Note on the gap:* In `cropped_interior`, present winners span `448–967` unique inliers while absent winners peak at `326` (`CT019_1 120 s`, `m=1.05`). **Do NOT overclaim `0/66`:** this threshold is retrospective on only 3 dependent cutting edges from a single turning cell (`Vc 230, f 0.25, ap 1.6`). Even under independence, `0/66` still permits up to `~4.5%` true FAR (rule of 3).

![Real success vs failure](figures/fig2_real_success_vs_failure.png)
![Longitudinal decay and ROC](figures/fig4_longitudinal_decay_and_roc.png)

---

## 5. Tests (`test_e04.py`) & Reproduction

```bash
cd /Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research
PY=../.venv/bin/python
PYTEST=../.venv/bin/pytest
DIR=v3/experiments/e04_registration

$PY -u $DIR/reproduce_baseline.py    # 111.3 s (reproduces 0/11, 0/11, 4/42, 1/42)
$PY -u $DIR/diagnosis.py             # 197.2 s (scale-bar cal, pollution, decay, optics)
$PY -u $DIR/real_longitudinal.py     # 298.5 s (66 missing-mate triplets, raw vs masked, ROC)
$PY -u $DIR/synthetic_benchmark.py   # 495.5 s (3 random suites + 5 perturbation sweeps)
$PY -u $DIR/make_figures.py          # ~12 s   (5 PNG figures)
$PYTEST -v $DIR/test_e04.py          # 7 passed in 6.42 s
```

**Tests (`7/7 PASSED`):** known translation recovery, known rotation+scale recovery, blue scale-bar detection & masking (zero keypoint leakage into `y ≥ 1344`), strict rigid (`det=+1, sv=[1,1]`) and similarity (zero shear, equal scales) constraints, center-evaluated translation error metric, multi-cue missing-mate abstention logic, and baseline reproduction verdict assertions.

---

## 6. Recommendation

1. **Retain `SIFT + RANSAC (similarity / SE(2) rigid)` with mandatory annotation/bar masking (`y < 1344`), interior foreground distance filtering, spatial coverage (`≥ 3 quadrants, hull ≥ 8%, span ≥ 600×200 px`), and physical sanity checks (`|rot| ≤ 5°`, scale within bar ratio `±5%`)** for offline same-visit cross-magnification QC.
2. **Use `ORB + RANSAC (similarity)`** only as a fast pre-screen (`5×` faster) and **`ECC (Euclidean)`** only when scale is fixed (`35×` faster).
3. **Never rely on automated texture pairing as a standalone completeness check, nor on direct `0 s → t s` optical transfer for wear datums.** Require an indexed acquisition manifest + mechanically indexed datum outside the wear zone + traceable stage-micrometer calibration before reporting any confirmatory `VB` measurements.
