# Wave 2 Track C Report: Physics-Informed Deposit Interference Simulation (`E08`), Mechanical Morphology Sensitivity (`E09`), and Downstream Label Corruption (`E14`)

**Directory:** `v3/experiments/e08_e09_e14_sim/`  
**Git commit:** `657e7c7073e25f3be385d0ea95fead500d0edcaa`  
**Seed:** `20261227` (deterministic across all modules)  
**Total runtime:** `142.63 s` (`E08: 2.61 s`, `E09: 8.20 s`, `E14: 131.81 s`)  
**Software:** Python `3.12.16` · NumPy `2.5.5` · SciPy `1.18.1` · pandas `3.1.2` · scikit-learn `1.10.0` · OpenCV `5.1.0` · Matplotlib `3.11.2` (`macOS-26.7.3-arm64`)

> **Epistemic Status — Read First:**  
> `E08` and `E09` are **physics-informed geometric & optical simulation studies**. Every stress-test range (`W_true ∈ [50, 450] µm`, displacement `[-100, +100] µm`, coverage `0–60%`, registration error `0–20 µm`, noise SD `2–20 µm`) is a **provisional stress-testing range — NOT a measured population distribution**. No real paired before/after deposit-removal turning dataset exists publicly (`v3/data/quality_audit.md`). `E14` uses real Vicomtech turning sensor data with **synthetic label corruptions** in **unconfirmed native `Vb` units** (no fabricated µm conversion).

---

## 1. Provenance: Independent Base Images vs. Synthetic Draws

| Component | Independent Real Base Data | Parent Tools / Groups | Split Rule | Synthetic Draws Generated |
|---|---:|---:|---|---:|
| **E08 Real Overlay Substrate** | `9` ExtraDrey `FF` (`150×`) images (streamed from `CT017_1/18_1/19_1.tar`, zero full extraction) | `3` (`CT017`, `CT018`, `CT019`) | Strict tool-level (`train=CT017`, `val=CT018`, `test=CT019`; `0` overlap verified) | `8` gallery renders (`7` analytic + `1` real `CT019_180s` **synthetic overlay**) |
| **E08 Stress-Test Grid** | Analytic parametric `WearLand` (`L_B = 1000 µm`, `11` stations) | — | Pure simulation | `1,840` (`cov×disp: 700`, `reg×noise: 640`, `W_true×disp: 500`) |
| **E09 Sensitivity & Cancellation** | Analytic parametric `WearLand` (`4` geometries) | — | 70/30 held-out split for permutation importance | `8` equal-area + `2,000` multivariate + `3,000` mixed cancellation |
| **E14 Label Corruption** | `2,054` real Vicomtech turning rows × `152` features (`1,142` raw NaNs in `CV3.X_SK`, `CV3.X_KURT`) | `13` tools (`3–7, 9–16`) | Strict **Leave-One-Tool-Out CV** (`13` folds; `0` leakage asserted) | `6` nominal regimes × `2` models + `15` extra sweep configs |

Scale bar read on all `9` ExtraDrey `150×` `FF` reference images (`2048×1536` original): blue `100 µm` bar spans `100–101 px` (`≈ 1.00 µm/px` original, `1.98–2.00 µm/px` at saved half-resolution `1024×768`). Asset hashes are stored in `assets/extradrey_base_manifest.json`.

---

## 2. E08 — Physics-Informed Geometric & Optical Deposit Interference Simulation

**Script:** [interference_sim.py](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/interference_sim.py) · **Outputs:** [e08_interference_sim.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/results/e08_interference_sim.json), [e08_synthetic_draws.csv](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/results/e08_synthetic_draws.csv)

The simulator explicitly separates three states along zone B (`x ∈ [0, 1000] µm`, `11` ISO 3685-style stations):
1. **Latent boundary:** `(p_true(x), q_true(x))`, `W_true`.
2. **Apparent geometric boundary:** `(p_geom(x), q_geom(x))`, `W_geom`, `ΔW_geom = W_geom − W_true` (pure occlusion shift from the `7` deposit morphologies).
3. **Optical & metrological observation:** `W_obs`, `ΔW_obs` including partial occlusion (opacity), Gaussian blur, specular glare, contrast loss, registration error (`0–20 µm`), multiplicative calibration scale drift (`±2%`), per-station measurement noise (`2–20 µm` SD), and visibility-driven missing stations.

### 2.1 Analytic Rectangle Validation (Exact Integral vs. Discrete Simulation)

| Mode | Width `b` (µm) | Height/Depth `h` (µm) | Exact `±b·h/L_B` (µm) | Continuous Sim (µm) | Abs Err (µm) | 11-Station Sim (µm) | Abs Err (µm) | Theoretical Bound `h/10` (µm) | Pass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| `protrude` | `200` | `50` | `+10.000` | `+10.025` | `0.025` | `+13.636` | `3.636` | `5.000` | YES |
| `protrude` | `400` | `80` | `+32.000` | `+32.040` | `0.040` | `+36.364` | `4.364` | `8.000` | YES |
| `mask` | `250` | `60` | `−15.000` | `−15.030` | `0.030` | `−16.364` | `1.364` | `6.000` | YES |
| `mask` | `500` | `40` | `−20.000` | `−20.020` | `0.020` | `−18.182` | `1.818` | `4.000` | YES |
| `protrude` | `300` | `100` | `+30.000` | `+30.050` | `0.050` | `+27.273` | `2.727` | `10.000` | YES |
| `interior_zero` | `300` | `60` | `0.000` | `0.000` | `0.000` | `0.000` | `0.000` | `6.000` | YES |

All `6/6` cases match exact integral shifts within `≤ 0.05 µm` continuously (half-grid endpoint error on `dx = 0.5 µm`) and strictly inside the theoretical 11-station discretization bound.

### 2.2 Canonical Morphology Table (`W_true = 200 µm`, `L_B = 1000 µm`)

| Morphology | Location Class | Area (µm²) | Area Frac | `q_j` Contact (µm) | `p_j` Contact (µm) | Obscured St. | Opacity | `ΔW_geom` Cont. (µm) | `ΔW_geom` 11-St. (µm) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `interior` | `interior` | `15,171.5` | `0.0759` | `0.0` | `0.0` | `0` | `0.92` | `0.000` | `0.000` |
| `boundary_intersecting` | `qj_boundary` | `12,135.6` | `0.0607` | `350.0` | `0.0` | `3` | `0.85` | `+4.513` | `+4.126` |
| `protruding_bue` | `qj_boundary` | `19,417.0` | `0.0971` | `350.0` | `0.0` | `3` | `0.96` | `+14.563` | `+13.314` |
| `boundary_masking_bul` | `qj_boundary` | `15,169.5` | `0.0758` | `350.0` | `0.0` | `3` | `0.94` | `−14.259` | `−13.037` |
| `thin_transfer` | `qj_boundary` | `6,067.8` | `0.0303` | `350.0` | `0.0` | `3` | `0.48` | `−2.670` | `−2.441` |
| `irregular_multipatch` | `qj_boundary` | `21,221.4` | `0.1061` | `316.0` | `0.0` | `3` | `0.85` | `+3.183` | `+2.464` |
| `edge_localised_pj` | `pj_cutting_edge` | `21,995.8` | `0.1100` | `0.0` | `350.0` | `3` | `0.96` | `+14.563` | `+13.314` |

### 2.3 Provisional Stress-Test Grid Summary (`n = 1,840` draws)

- **Overall:** `mean = −0.118 µm`, **`MAE = 10.834 µm`**, `SD = 14.936 µm`, `P(|ΔW_obs| > 15 µm) = 21.79%`, `P(|ΔW_obs| > 30 µm) = 5.00%`, mean missing stations `0.16 / 11`, overall `0.30 mm` flip rate `1.47%` (concentrated around `W_true = 250–350 µm`).
- **Zero-deposit sanity check (`coverage = 0%`):** `mean = +0.036 µm`, `SD = 3.473 µm` (unbiased zero-bias baseline).
- **2D pixel-render failure case (genuine insight!):** A naive vertical-gradient detector reads the clean render accurately (`200.34 µm` vs `200.0 µm` true; degraded `+0.30 µm`), **but fails catastrophically on `interior` (`−29.09 µm` clean / `−39.00 µm` degraded) and `protruding_bue` (`−6.30 µm` vs `+22.92 µm` geometric)** because it locks onto the *inner* dark-bright deposit edge rather than the outer wear boundary! This is a concrete automation risk even when geometric occlusion at `q_j` is zero.
- **Note on small-cell MC variance:** In `e08_stress_grid_heatmap.png` Panel B (`n = 40` draws/cell), the `cov=30%, ±50 µm` organic deposit hovers right near `15 µm`, creating sampling fluctuation between adjacent cells (e.g., `reg=20, noise=2` = `50%` vs `reg=20, noise=5` = `18%`).

**Figures:** [e08_deposit_gallery.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/figures/e08_deposit_gallery.png) · [e08_stress_grid_heatmap.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/figures/e08_stress_grid_heatmap.png)

---

## 3. E09 — Mechanical Morphology Sensitivity & Signed-Effect Cancellation

**Script:** [morphology_sensitivity.py](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/morphology_sensitivity.py) · **Outputs:** [e09_morphology_sensitivity.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/results/e09_morphology_sensitivity.json), [e09_equal_area.csv](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/results/e09_equal_area.csv), [e09_cancellation_sweep.csv](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/results/e09_cancellation_sweep.csv)

### 3.1 Equal-Area Location Experiment (Target `A = 24,000 µm²`, `max rel err = 0.25%`)

| Placement / Shape | Width × Height (µm) | Area (µm²) | Contact Length (µm) | Aspect Ratio | Obscured St. | `ΔW_geom` Cont. (µm) | `ΔW_geom` 11-St. (µm) |
|---|---|---:|---:|---:|---:|---:|---:|
| Interior (no contact) | `300 × 80` | `24,040` | `0.0` | `3.75` | `0` | **`0.00`** | `0.00` |
| Near `q_j` (`8 µm` gap) | `300 × 80` | `24,040` | `0.0` | `3.75` | `0` | **`0.00`** | `0.00` |
| Tall narrow (`q_j` protrude) | `200 × 120` | `24,060` | `200.5` | `1.67` | `3` | **`+24.06`** | `+32.73` |
| Wide thin (`q_j` protrude) | `600 × 40` | `24,020` | `600.5` | `15.00` | `7` | **`+24.02`** | `+25.46` |
| Mid width (`q_j` straddle) | `300 × 80` | `24,040` | `300.5` | `3.75` | `3` | **`+12.02`** | `+10.91` |
| Mid width (`q_j` masking) | `300 × 80` | `24,040` | `300.5` | `3.75` | `3` | **`−24.04`** | `−21.82` |
| Edge `p_j` (outward overhang) | `300 × 80` | `24,040` | `300.5` | `3.75` | `3` | **`+24.04`** | `+21.82` |
| Edge `p_j` (inward masking) | `300 × 80` | `24,040` | `300.5` | `3.75` | `3` | **`−24.04`** | `−21.82` |

Identical deposit area (`24,040 µm²`, `9.6%` of zone B) produces a **`48.1 µm` total swing (`−24.0` to `+24.1 µm`)** solely from boundary contact, side, and `p_j`/`q_j` placement. Also note the discrete-sampling caveat: `tall narrow` (`200 × 120`) inflates the 11-station mean to `+32.73 µm` (`+8.67 µm` discretization overshoot!).

### 3.2 Full 10-Feature Multivariate Sensitivity (`n = 2,000` synthetic corners)

Predicting **`|ΔW_geom|`** (`OLS R² = 0.7483`, held-out `HistGBM R² = 0.9174`):

| Rank | Feature | Univar. `R²` | Pearson `r` | Spearman `ρ` | OLS std. `β` | Perm. Imp. `ΔR²` |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Local protrusion amp. `\|a\|` | `0.5465` | `+0.7392` | `+0.8257` | `+0.4874` | **`1.0754 ± 0.0544`** |
| 2 | Boundary contact length | `0.3845` | `+0.6200` | `+0.7438` | `+0.3737` | **`0.1574 ± 0.0117`** |
| 3 | Deposit aspect ratio | `0.0190` | `−0.1379` | `−0.1151` | `+0.0875` | `0.1001 ± 0.0092` |
| 4 | Dist. from cutting edge | `0.0098` | `+0.0991` | `+0.2034` | `+0.0893` | `0.0938 ± 0.0107` |
| 5 | Obscured stations count | `0.3529` | `+0.5940` | `+0.7283` | `−0.1685` | `0.0675 ± 0.0090` |
| 6 | Deposit area fraction | `0.2690` | `+0.5186` | `+0.3721` | `+0.0654` | `0.0438 ± 0.0035` |
| 7 | Total deposit area | `0.4408` | `+0.6639` | `+0.4307` | `+0.3163` | **`0.0288 ± 0.0027`** |
| 8 | Location (`int/q_j/p_j`) | `0.2113` | `+0.4596` | `+0.7073` | `+0.0313` | `0.0242 ± 0.0039` |
| 9 | Wear-land geometry | `0.0013` | `+0.0365` | `+0.0042` | `+0.0178` | `0.0000 ± 0.0001` |
| 10 | Boundary curvature | `0.0009` | `+0.0298` | `+0.0030` | `+0.0206` | `−0.0007 ± 0.0020` |

**Nuanced physical/geometric conclusion (contact vs. area):**
- **Across the full mixed population**, boundary-intersection variables dominate total area in non-parametric & nonlinear attribution:
  - **Permutation importance (`ΔR²`):** boundary contact length (`0.157`) is **`5.5×` larger** than total deposit area (`0.029`) and **`3.6×` larger** than area fraction (`0.044`), while local protrusion amplitude (`1.075`) dominates everything.
  - **Partial Spearman correlation** (capturing the gating step function): `ρ(contact | area) = +0.6933` vs `ρ(area | contact) = +0.2309` (**`3.0×` stronger**).
  - **Under realistic optical/metrology noise (`|ΔW_obs|`, `HGB R² = 0.7902`):** obscured stations (`0.131`) and boundary contact length (`0.106`) remain **`6.7–8.3×` more important** than total deposit area (`0.016`).
- **Conditioned on contacting deposits only (`n = 1,550`, `77.5%`):** total area `R² = 0.6341` exceeds contact length `R² = 0.2302` — confirming the exact mechanics of `ΔW = ±b·h/L_B`: **boundary contact is the gatekeeper** (zero contact ⇒ zero geometric bias); **once in contact, protruding/masking area `b·h` governs magnitude** (consistent with `partial Pearson r(area | contact) = +0.5745` vs `+0.5124`).
- **For signed `ΔW_geom` (`OLS R² = 0.7358`):** signed protrusion amplitude dominates overwhelmingly (`std β = +0.8335` vs area `+0.0976`).

### 3.3 Signed-Effect Cancellation (`n = 3,000` mixed protruding + masking corners)

| Metric | Value | Interpretation |
|---|---:|---|
| Mean `ΔW_geom` / Mean `ΔW_obs` | `−0.084 µm` / **`−0.098 µm`** | Virtually zero population mean |
| `90% CI` of mean `ΔW_obs` | `[−0.834, +0.639] µm` | **Passes naive TOST `±15 µm` AND `±5 µm`!** |
| At realistic `n = 30` corners | `91.3%` pass TOST `±15 µm` (`72.5%` have `\|mean\| < 5 µm`) | Mean-only audit almost always "passes" |
| `MAE = mean(\|ΔW_obs\|)` / `P95(\|ΔW_obs\|)` | **`22.71 µm`** / **`40.24 µm`** | Large typical individual error |
| Corners with **`\|ΔW_obs\| > 15 µm`** | **`78.10%`** (`2,343 / 3,000`) | Severe individual-level bias hidden by cancellation |
| Corners with `\|ΔW_obs\| > 20 µm` / `> 30 µm` | `56.83%` / `21.50%` | Persistent across **entire** `0%–100%` BUE mixture sweep (`75.8%–79.8%`) |
| `0.30 mm` (`300 µm`) replacement flips | `10.73%` overall; **`23.45%` in `250–350 µm` band** (`n=1,373`) | Nearly 1 in 4 near-threshold corners misclassified |

**Figures:** [e09_equal_area_and_importance.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/figures/e09_equal_area_and_importance.png) · [e09_signed_cancellation.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/figures/e09_signed_cancellation.png)

---

## 4. E14 — Vicomtech Downstream Sensor-Based Label Corruption Study

**Script:** [label_corruption_e14.py](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/label_corruption_e14.py) · **Outputs:** [e14_label_corruption.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/results/e14_label_corruption.json), [e14_severity_sweep.csv](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/results/e14_severity_sweep.csv)

> **Native Unit Notice:** Vicomtech `Vb` spans `0.000–792.346` (`median = 124.690`, `P75 = 187.408`, `P90 = 287.932`, `SD = 116.605`). Because the physical export unit is **unconfirmed** (`vb_unit_confirmed = false`, `si_conversion_applied = false`), all metrics remain strictly in native units. `P75` and `P90` decision flips are **relative native-unit sensitivity proxies — NOT ISO 3685 `0.30 mm`**.

### 4.1 Nominal Regime Results (`severity = 1.0`, 13-Fold LOTO CV, zero tool leakage)

| Model | Regime | Train `Δ` Mean / MAE | Clean-Test RMSE | Clean `R²` | Cal. Slope / Int. | Clean `P75` / `P90` Flip | **Corrupt-Test RMSE** (Illusion Check) |
|---|---|---:|---:|---:|---:|---:|---:|
| Ridge | `(a) clean` | `0.00 / 0.00` | `46.19` | `0.843` | `0.938 / +7.41` | `8.3% / 2.3%` | `46.19` |
| Ridge | `(b) random_gaussian` | `+0.52 / 22.76` | `47.87` | `0.831` | `0.928 / +8.48` | `8.8% / 2.2%` | `56.33` |
| Ridge | `(c) sys_positive` | `+32.60 / 32.60` | **`57.67`** | `0.755` | `0.942 / −23.83` | **`14.2%`** `/ 3.5%` | **`46.19`** (hidden!) |
| Ridge | `(d) sys_negative` | `−31.52 / 31.52` | **`55.11`** | `0.777` | `0.938 / +36.85` | `9.2% / 2.7%` | **`45.84`** (hidden!) |
| Ridge | `(e) wear_dependent` | `+27.30 / 29.83` | **`61.46`** | `0.722` | **`0.791`** `/ +7.59` | **`13.7% / 5.4%`** | `60.82` |
| Ridge | `(f) morphology_bue_bul` | `+0.45 / 32.11` | `46.39` | `0.842` | `0.930 / +7.73` | `9.3% / 2.0%` | `56.34` |
| HGB | `(a) clean` | `0.00 / 0.00` | `36.52` | `0.902` | `1.040 / −5.82` | `6.5% / 1.7%` | `36.52` |
| HGB | `(b) random_gaussian` | `+0.52 / 22.76` | `36.01` | `0.905` | `1.025 / −5.13` | `5.9% / 2.1%` | `46.09` |
| HGB | `(c) sys_positive` | `+32.60 / 32.60` | **`48.74`** | `0.825` | `1.046 / −40.69` | **`9.6% / 4.3%`** | **`36.52`** (hidden!) |
| HGB | `(d) sys_negative` | `−31.52 / 31.52` | **`48.34`** | `0.828` | `1.063 / +23.86` | `8.4% / 2.5%` | **`35.58`** (hidden!) |
| HGB | `(e) wear_dependent` | `+27.30 / 29.83` | **`48.67`** | `0.826` | **`0.891`** `/ −8.83` | **`10.2% / 5.0%`** | `53.93` |
| HGB | `(f) morphology_bue_bul` | `+0.45 / 32.11` | **`39.56`** | `0.885` | `1.018 / −4.14` | **`8.6%`** `/ 2.1%` | `49.79` |

**Key E14 takeaways:**
1. **Zero-mean i.i.d. noise is benign; structured bias is damaging:** Random Gaussian noise (`MAE = 22.76`) barely shifts HGB (`RMSE 36.52 → 36.01`), whereas speed-linked BUE/BUL signed mixture (`mean = +0.45`, near-zero net bias!) raises HGB RMSE to `39.56` (`46.8` at severity `2.0`) and `P75` flips from `6.5% → 8.6%`.
2. **Illusion of apparent accuracy:** Under `sys_positive` / `sys_negative`, evaluating against *similarly corrupted* held-out test labels produces flat `RMSE ≈ 36.5` (`R² ≈ 0.901`) even though **true clean-test RMSE jumps `+33%` (`48.74`)** and intercept shifts by `±32–41` native units!
3. **Proportional/wear-dependent bias breaks calibration slope:** Ridge slope drops `0.938 → 0.791`; HGB slope drops `1.040 → 0.891`; `P90` flips nearly triple (`1.7% → 5.0%` for HGB).

**Figure:** [e14_label_corruption_curves.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e08_e09_e14_sim/figures/e14_label_corruption_curves.png)

---

## 5. Limits on Synthetic-to-Real Transfer

1. **No physical adhesion physics in geometry:** Real BUE/BUL deposits are 3D, exhibit ductile smearing, oxidation tints, shadows, micro-chipping, and partial detachment during cutting; 2D occlusion intervals cannot establish real-world deposit prevalence, sign balance, or alloy-specific amplitudes.
2. **No empirical optical PSF / BRDF:** Blur, glare, and contrast loss are simplified phenomenological terms, not calibrated microscope optics.
3. **No substitute for Track A physical pairs:** E08/E09 establish mathematical properties of the measurement operator and prove why *mean-only checks* and *area-only predictors* fail — **NOT** the empirical magnitude of `Δ_1` on real coated carbide inserts.
4. **Vicomtech `Vb` interpolation & unit caveat:** Native `Vb` units are unconfirmed and parent documentation describes linear interpolation between optical checkpoints; E14 demonstrates relative downstream sensitivity, not calibrated ISO `0.30 mm` error rates.

---

## 6. Verification & Reproduction

- **Run full pipeline (`E08 → E09 → E14` + manifest):**
  ```bash
  cd v3/experiments/e08_e09_e14_sim
  ../../../.venv/bin/python run_all.py
  ```
- **Run unit & regression tests (`10` tests):**
  ```bash
  ../../../.venv/bin/pytest -v test_e08_e09_e14.py
  ```
