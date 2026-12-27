# Wave 1 Track 2 Report — Metrology, Uncertainty Propagation, Label Error & Informative Missingness

**Blockers addressed:** C (label error / naive 15 µm thresholding), G (MNAR informative missingness & 7-state outcome taxonomy), H (complete correlated GUM uncertainty budget & registration-gate inconsistency)  
**Experiments:** E03 (`gum_budget.py`), E12 (`label_uncertainty.py`), E10 (`missingness.py`)  
**Git commit:** `0f1c25cd4e53de23e03c685e95d075366522ed0e`  
**Environment:** Python 3.12.16 · NumPy 2.5.5 · SciPy 1.18.1 · Matplotlib 3.11.2 · pytest 9.2.0 (`macOS-26.7.3-arm64-arm-64bit`)  
**Seeds:** E03 = `20261227` · E12 = `20261228` · E10 = `20261229`  
**Total runtime:** `6.104 s` (E03 `1.257 s`, E12 `1.261 s`, E10 `3.582 s`) · **Tests:** `19/19` passing (`1.09 s`)  
**Data disclaimer:** Zero private laboratory measurements exist yet. All planning inputs (e.g., remount SD 5.0 µm target, 12.5 µm Xiang et al. 2026 upper proxy, reader SD 3.157 µm from Daicu & Oancea 2022) are explicitly illustrative and must be replaced by pilot ANOVA estimates prior to confirmatory inference.

---

## Executive Summary

| Blocker / Exp | Core Defect in V2 | Key Quantitative Finding in V3 | Actionable Recommendation |
|---|---|---|---|
| **H / E03** | Incomplete 5-term independent budget; `1.5/√3 = 0.866 µm` registration assumption contradicts `5.0 µm` check-landmark gate | Rebuilt 16-component correlated JCGM 100:2008 model verified by 250,000-draw copula MC (`u_c = 5.970` vs MC `5.962 µm`, `Cov = 4.588` vs MC `4.570 µm²`, `ρ_eff = 0.208`). Gate-consistent uniform ±5 µm raises registration share from **2.67% → 23.38%** and `U(k=2)` from **10.59 → 11.94 µm** (target `k=3`). Under upper `12.5 µm` remount proxy, `U = 22.19 µm`. | **Replace V2 budget.** For `δ = 5 µm` or `10 µm`, TUR < 1 (**unresolvable**). At `δ = 15 µm`, TUR = **1.26** (target `k=3`) or **0.68** (upper proxy). Require fixture/registration tightening (`G ≤ 2–3 µm`, `σ_rem ≤ 3–5 µm`) before claiming single-corner resolution at 15 µm. |
| **C / E12** | Naive binary thresholding `|ΔW_obs| > 15 µm` ignores measurement noise and treatment bias | Above `σ_m = 7.653 µm` (for `k=1.96`) or `9.119 µm` (for `k=1.645`), demonstrating `WITHIN_TOLERANCE` is **mathematically impossible**. At `σ_m = 10.2 µm` (bimodal), naive thresholding gives **19.6% FP, 23.2% FN, Brier = 0.212**; 3-state guard-band cuts unconditional FP to **0.3%** and FN to **0.0%**, but leaves **93.2% indeterminate** (dropping them causes **+53.8 pp** prevalence selection bias!). EB shrinkage lowers Brier to **0.129** (and `k=3` repeats cut naive FP to **6.6%**, indet. to **66.1%**). | **Ban naive binary labels.** Adopt 3-state guard-band reporting (`SIGNIFICANT`, `WITHIN_TOLERANCE`, `INDETERMINATE`) + control-adjusted estimates + EB shrinkage probabilities for exploratory modeling. **Never** drop indeterminates silently. |
| **G / E10** | Heavy-deposit exclusion treated as benign CCA omission; unsubstantiated `±50 µm` neighbour envelope | Under realistic **MNAR** heavy-deposit exclusion, CCA bias worsens from **−0.89 µm (5% miss)** to **−5.71 µm (45% miss)** while nominal 95% CI coverage collapses from **94.1% → 51.3%** (vs MCAR/MAR **94.4–95.9%**). Under localized BUE spikes (45% of corners), V2's `±50 µm` envelope is **violated 23.24%** of the time (43.77% at heavy 80% spikes); forced linear interpolation injects **+20.95 µm bias (RMSE 41.23 µm)**. | **Treat unreadability as an engineering outcome** using the 7-state outcome ledger. Replace fixed `±50 µm` envelopes with empirical pilot station-correlation models, Manski worst-case bounds, and pattern-mixture tipping-point analyses. |

---

## 1. Blocker H / E03 — Correlated GUM Uncertainty Budget (`gum_budget.py`)

### 1.1 Exact Analytical Model

For each ISO 3685 zone-B measurement state $t \in \{0\text{ (before)}, 1\text{ (after)}\}$, the V3 model propagates 16 physical components with explicit Type A/B classification, distribution, divisor, sensitivity coefficient, and before–after correlation $\rho_{01}$:

$$\mathrm{Var}(\Delta W) = \mathrm{Var}(W_0) + \mathrm{Var}(W_1^*) - 2\,\mathrm{Cov}(W_0, W_1^*), \qquad \mathrm{Cov}(W_0, W_1^*) = \sum_{i=1}^{16} c_{i,0} c_{i,1} \rho_{i,01} u_{i,0} u_{i,1}.$$

### 1.2 V2 Baseline Reproduction vs Gate-Consistent V3 Scenarios

| Scenario | $u(W_0)$ (µm) | $u(W_1^*)$ (µm) | $\mathrm{Cov}_{01}$ (µm²) | $\rho_{\mathrm{eff}}$ | $u_c(\Delta W)$ (µm) | $U_{k=2}(\Delta W)$ (µm) | MC $u_c(\Delta W)$ | MC $U_{95\%\text{ q}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V2 Tgt $k=3$ (reg 1.5) | 3.639 | 3.522 | 0.000 | 0.000 | **5.064** | **10.128** | 5.059 | 9.921 |
| V3 Tgt $k=3$ (gate 5 tri) | 4.709 | 4.298 | 4.588 | 0.227 | **5.610** | **11.220** | — | — |
| **V3 Tgt $k=3$ (gate 5 rect)** | **5.133** | **4.298** | **4.588** | **0.208** | **5.970** | **11.939** | **5.962** | **11.648** |
| V3 Tgt $k=2$ (gate 5 rect) | 5.524 | 4.758 | 4.588 | 0.175 | **6.631** | **13.262** | — | — |
| V2 Upr $k=3$ (unreg) | 7.697 | 7.691 | 0.000 | 0.000 | **10.881** | **21.762** | — | — |
| V3 Upr $k=3$ (gate 5 rect) | 8.372 | 7.888 | 4.588 | 0.070 | **11.097** | **22.193** | 11.106 | 21.716 |

MC verification (`n = 250,000` draws with exact Gaussian copula Spearman-to-Pearson calibration $\rho_G = 2\sin(\pi\rho_P/6)$ for uniform marginals) matches analytical `u(W_0)`, `u(W_1^*)`, `Cov_01`, and `u_c(ΔW)` within **< 0.02 µm** (excess kurtosis `−0.065`, confirming normal coverage factor `k = 2` is well-behaved; exact empirical 95% half-width is `11.648 µm` vs `2*u_c = 11.939 µm`).

### 1.3 Full 16-Component Budget (V3 Target $k=3$, Gate ±5 µm Rectangular)

| Component | Type | Dist. | $u_0$ (µm) | $u_1$ (µm) | $\rho_{01}$ | $u(\Delta W)$ (µm) | Var Share (%) |
|---|---|---|---:|---:|---:|---:|---:|
| Remounting error ($k=3$, $\sigma=5.0$) | A | normal | 2.887 | 2.887 | 0.00 | 4.082 | **46.77%** |
| Registration error (gate ±5.0) | B | rect. | 2.887 | 0.000 | 0.00 | 2.887 | **23.38%** |
| Operator / reader variability ($r=3$) | A | normal | 1.823 | 1.823 | 0.15 | 2.377 | **15.85%** |
| Edge localization (±1.5 µm) | B | rect. | 0.866 | 0.866 | 0.00 | 1.225 | 4.21% |
| Treatment-induced shift ($W_1^*$ only) | B | normal | 0.000 | 1.000 | 0.00 | 1.000 | 2.81% |
| Wear-boundary segmentation | B | tri. | 0.735 | 0.408 | 0.00 | 0.841 | 1.98% |
| Focus / depth-of-field | B | u-shaped | 0.566 | 0.566 | 0.00 | 0.800 | 1.80% |
| Short-term static repeatability ($k=3$) | A | normal | 0.462 | 0.462 | 0.00 | 0.653 | 1.20% |
| Optical diffraction | B | rect. | 0.375 | 0.375 | 0.25 | 0.460 | 0.59% |
| Illumination variation | B | rect. | 0.346 | 0.346 | 0.20 | 0.438 | 0.54% |
| Shared calibration drift | B | rect. | 0.289 | 0.000 | 0.00 | 0.289 | 0.23% |
| Missing boundary segments ($W_0$ only) | B | rect. | 0.289 | 0.000 | 0.00 | 0.289 | 0.23% |
| Pixel calibration (shared micrometer) | B | rect. | 0.866 | 0.866 | 0.95 | 0.274 | 0.21% |
| Magnification / telecentricity | B | rect. | 0.520 | 0.520 | 0.90 | 0.232 | 0.15% |
| Lens distortion | B | rect. | 0.289 | 0.289 | 0.90 | 0.129 | 0.05% |
| Original-edge datum $p_j$ (registered) | B | rect. | 1.732 | 1.732 | 1.00 | 0.000 | 0.00% |

*Crucial physical insight:* Shared calibration, magnification, distortion, and datum errors cancel almost completely in $\Delta W$ ($\rho_{01} \in [0.90, 1.00]$) **but do NOT cancel** in single-state `0.30 mm` ISO 3685 wear-limit checks!

### 1.4 Resolving the V2 Registration vs Gate Inconsistency (`1.5 µm` vs `5.0 µm`)

An acceptance gate that rejects pairs only when check-landmark residual exceeds $G = 5.0\,\mu\text{m}$ produces a truncated residual population on $[-5, +5]\,\mu\text{m}$, **not** $[-1.5, +1.5]\,\mu\text{m}$:

| Registration Residual Model | $u_{\mathrm{reg}}$ (µm) | $u_c(\Delta W)$ (µm) | $U_{k=2}(\Delta W)$ (µm) | Reg. Var Share (%) | Gate Accept (%) |
|---|---:|---:|---:|---:|---:|
| V2 assumed (±1.5 µm uniform) | 0.866 | 5.297 | 10.593 | 2.67% | — |
| Truncated normal ($\sigma_{\mathrm{raw}}=1.5$, gate ±5.0) | 1.492 | 5.434 | 10.868 | 7.54% | 99.9% |
| Gate-consistent triangular (±5.0 µm) | 2.041 | 5.610 | 11.220 | 13.24% | — |
| Truncated normal ($\sigma_{\mathrm{raw}}=2.5$, gate ±5.0) | 2.199 | 5.669 | 11.338 | 15.05% | 95.4% |
| Truncated normal ($\sigma_{\mathrm{raw}}=4.0$, gate ±5.0) | 2.596 | 5.834 | 11.669 | 19.79% | 78.9% |
| Truncated normal ($\sigma_{\mathrm{raw}}=6.0$, gate ±5.0) | 2.755 | 5.907 | 11.814 | 21.75% | 59.5% |
| Gate-consistent uniform (±5.0 µm) | 2.887 | 5.970 | 11.939 | 23.38% | — |

### 1.5 One-at-a-Time (OAT) Sensitivity Ranking (Top 8 Drivers of $U_{k=2}$)

1. **Remount SD (`2.0 → 12.5 µm`):** `[9.30, 22.19] µm` (span `12.89 µm`)
2. **Remounts per state $k$ (`5 → 1`):** `[10.76, 16.61] µm` (span `5.84 µm`)
3. **Reader SD (`1.5 → 8.0 µm`):** `[11.18, 16.28] µm` (span `5.10 µm`)
4. **Treatment-induced $u$ (`0 → 5.0 µm`):** `[11.77, 15.45] µm` (span `3.67 µm`)
5. **Registration gate half-width (`1.5 → 7.5 µm`):** `[10.59, 13.57] µm` (span `2.98 µm`)
6. **Focus / DOF half-width (`0.2 → 4.0 µm`):** `[11.84, 14.28] µm` (span `2.44 µm`)
7. **Number of readers $r$ (`5 → 1`):** `[11.55, 13.70] µm` (span `2.15 µm`)
8. **Missing boundary segments (`0 → 5.0 µm`):** `[11.93, 13.25] µm` (span `1.32 µm`)

### 1.6 Distinguishing $u$, $U$, CI (Mean), and PI (Single Corner)

Assuming `u_c = 5.970 µm`, between-corner true heterogeneity `10.0 µm` (`s_tot = 11.646 µm`), and clustering `DEFF = 1.6`:

| $n$ corners | $n_{\mathrm{eff}}$ | $u_c$ (µm) | $U_{k=2}$ (µm) | 95% CI mean (indep.) | 95% CI mean (clust.) | 95% PI single corner (clust.) |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 6.25 | 5.970 | 11.939 | ±8.331 | ±11.806 | ±31.788 |
| 24 | 15.00 | 5.970 | 11.939 | ±4.918 | ±6.450 | ±25.798 |
| 36 | 22.50 | 5.970 | 11.939 | ±3.941 | ±5.099 | ±24.717 |
| 45 | 28.12 | 5.970 | 11.939 | ±3.499 | ±4.505 | ±24.312 |
| 60 | 37.50 | 5.970 | 11.939 | ±3.009 | ±3.855 | ±23.921 |

### 1.7 Honest Optical Resolution Assessment ($\mathrm{TUR} = \delta / U_{k=2}$)

| Scenario | $\delta=5\,\mu\text{m}$ | $\delta=10\,\mu\text{m}$ | $\delta=15\,\mu\text{m}$ | $\delta=20\,\mu\text{m}$ | $\delta=30\,\mu\text{m}$ |
|---|---:|---:|---:|---:|---:|
| V2 Tgt $k=3$ (`U=10.13`) | 0.49 (unresolv.) | 0.99 (unresolv.) | 1.48 (weak) | 1.98 (weak) | 2.96 (marginal) |
| **V3 Tgt $k=3$ (`U=11.94`)** | **0.42 (unresolv.)** | **0.84 (unresolv.)** | **1.26 (weak)** | **1.68 (weak)** | **2.51 (marginal)** |
| V3 Tgt $k=2$ (`U=13.26`) | 0.38 (unresolv.) | 0.75 (unresolv.) | 1.13 (weak) | 1.51 (weak) | 2.26 (marginal) |
| V3 Upr $k=3$ (`U=22.19`) | 0.23 (unresolv.) | 0.45 (unresolv.) | 0.68 (unresolv.) | 0.90 (unresolv.) | 1.35 (weak) |

**No optical scenario tested achieves classical metrology `TUR ≥ 4` even at `δ = 30 µm`.** At the V2/V3 `δ = 15 µm` threshold, single-corner claims are **weak/guard-band-wide** at best and **unresolvable** under the `12.5 µm` remount proxy.

**Figures:** [e03_variance_contributions.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/figures/e03_variance_contributions.png) · [e03_oat_sensitivity_tornado.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/figures/e03_oat_sensitivity_tornado.png) · [e03_paired_vs_single_crossing.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/figures/e03_paired_vs_single_crossing.png) · [e03_mc_verification_and_tur.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/figures/e03_mc_verification_and_tur.png)

---

## 2. Blocker C / E12 — Label Uncertainty & 3-State Guard-Band Framework (`label_uncertainty.py`)

### 2.1 Formal Definitions (JCGM 106:2012-style)

- **Latent quantity:** $\theta_i = W_{0,i}^{\mathrm{true}} - W_{1,i}^{\mathrm{true}}$
- **Observed / adjusted quantity:** $\Delta W_{\mathrm{obs},i} = \theta_i + \mu_{\mathrm{treat}} + \varepsilon_i$, $\Delta W_{\mathrm{adj},i} = \Delta W_{\mathrm{obs},i} - \hat{\mu}_{\mathrm{clr}}$, with $u_{\mathrm{obs}} = \sqrt{\sigma_m^2/k + u_{\mathrm{clr}}^2}$
- **Guard band:** $g = k_{\mathrm{cov}}\,u_{\mathrm{obs}}$ ($k_{\mathrm{cov}} = 1.96$ two-sided 95%, or $1.645$ one-sided 95%)
- **3-state decision rule** against $\delta = 15\,\mu\text{m}$:
  1. `SIGNIFICANT`: $|\Delta W_{\mathrm{adj}}| - g > \delta$
  2. `WITHIN_TOLERANCE`: $|\Delta W_{\mathrm{adj}}| + g \le \delta$ (**mathematically impossible whenever $\sigma_m \ge 7.653\,\mu\text{m}$ at $k=1.96$, or $9.119\,\mu\text{m}$ at $k=1.645$!**)
  3. `INDETERMINATE`: otherwise — **must be reported explicitly; never drop silently!**

### 2.2 Selected Simulation Results (`N = 100,000` per latent distribution)

| Latent Dist. | $\sigma_m$ (µm) | Naive FP (%) | Naive FN (%) | Naive Prev. Bias (pp) | Naive Brier | GB95 Indet. (%) | GB95 FPu (%) | GB95 Drop Sel. Bias (pp) | EB Brier | EB ECE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Zero-centered | 5.0 | 7.4 | 30.1 | +5.1 | 0.088 | 57.2 | 0.1 | −4.28 | 0.039 | 0.002 |
| Zero-centered | 10.2 | 22.4 | 38.4 | +18.7 | 0.234 | 99.3 | 0.4 | +45.00 | 0.052 | 0.001 |
| Zero-centered | 15.0 | 36.4 | 40.9 | +31.7 | 0.367 | 99.1 | 0.7 | +22.40 | 0.056 | 0.001 |
| Bimodal | 5.0 | 5.0 | 11.4 | −2.2 | 0.078 | 52.3 | 0.1 | −6.28 | 0.058 | 0.051 |
| Bimodal | 10.2 | 19.6 | 23.2 | +0.7 | 0.212 | 93.2 | 0.3 | +53.76 | 0.129 | 0.075 |
| Bimodal | 15.0 | 35.0 | 29.4 | +6.6 | 0.325 | 95.7 | 0.5 | +48.80 | 0.172 | 0.075 |
| Heavy-tailed | 10.2 | 23.4 | 23.9 | +12.5 | 0.235 | 94.1 | 0.4 | +71.37 | 0.124 | 0.088 |
| Skewed | 10.2 | 25.2 | 25.3 | +9.9 | 0.252 | 93.9 | 0.5 | +63.54 | 0.145 | 0.068 |

### 2.3 Repeated Measurements ($k=1..5$, Bimodal, Base $\sigma_m = 10.2\,\mu\text{m}$) & Treatment Adjustment

- Repeat averaging lowers effective noise from `10.20 µm` (`k=1`) → `7.21 µm` (`k=2`) → `5.89 µm` (`k=3`) → `5.10 µm` (`k=4`) → `4.56 µm` (`k=5`), dropping GB95 indeterminate share from **93.1% → 84.2% → 66.1% → 53.6% → 44.8%** and EB Brier from **0.128 → 0.051**.
- Under uncompensated treatment bias (`μ_treat = +4.0 µm`, `n_clr = 24`), naive unadjusted labels overestimate prevalence by **+7.38 pp** (FP **23.8%**, FN **13.8%**); subtracting the control mean drops prevalence bias to **+1.13 pp** (EB ctrl-adjusted Brier **0.130**, ECE **0.075**).

**Figures:** [e12_naive_vs_guardband.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/figures/e12_naive_vs_guardband.png) · [e12_method_comparison.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/figures/e12_method_comparison.png) · [e12_selection_bias_and_treatment.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/figures/e12_selection_bias_and_treatment.png)

---

## 3. Blocker G / E10 — MNAR Informative Missingness & 7-State Outcomes (`missingness.py`)

### 3.1 Seven Distinct Measurement Outcome States

1. `fully_measurable_wear_land` — 11/11 stations valid, registered, removal verified, no damage
2. `partially_obscured_wear_land` — 1–10/11 stations readable; remaining occluded
3. `completely_unreadable_boundary` — 0/11 stations readable (primary engineering outcome!)
4. `registration_failure` — check-landmark residual > gate `G` or insufficient unworn features
5. `incomplete_deposit_removal` — residual deposit persists after max approved cycles
6. `treatment_damage` — etching, Co-leaching, micro-chipping, or coating loss
7. `unresolved_measurement_state` — reader disagreement, lighting artefact, missing metadata

### 3.2 MCAR vs MAR vs MNAR Bias & 95% CI Coverage (`1,500` campaigns × `60` corners)

| Mechanism | Target Miss | Achieved Miss | CCA Bias (µm) | CCA RMSE (µm) | CCA 95% CI Cov. (%) | Partial-Map Bias (µm) | Manski Width (µm) [Contain.] |
|---|---:|---:|---:|---:|---:|---:|---:|
| MCAR | 15% | 14.9% | +0.01 | 1.62 | **95.9%** | −0.39 | 89.5 [99.9%] |
| MCAR | 35% | 35.0% | −0.04 | 2.19 | **95.0%** | −0.98 | 209.8 [100.0%] |
| MAR | 15% | 20.0% | −0.04 | 1.76 | **94.4%** | −0.55 | 120.1 [100.0%] |
| MAR | 35% | 33.8% | −0.07 | 2.12 | **95.5%** | −1.06 | 202.6 [100.0%] |
| **MNAR** | 5% | 5.1% | **−0.89** | 1.70 | **94.1%** | −0.61 | 30.7 [96.1%] |
| **MNAR** | 15% | 15.0% | **−2.23** | 2.86 | **83.4%** | −1.40 | 90.0 [100.0%] |
| **MNAR** | 25% | 24.5% | **−3.44** | 3.99 | **72.5%** | −2.12 | 146.9 [100.0%] |
| **MNAR** | 35% | 34.9% | **−4.65** | 5.19 | **59.7%** | −2.77 | 209.4 [100.0%] |
| **MNAR** | 45% | 45.4% | **−5.71** | 6.25 | **51.3%** | −3.25 | 272.4 [100.0%] |

### 3.3 Quantitative Critique of V2's `±50 µm` Neighbour Envelope

| Profile Regime | `±10 µm` Viol. | `±25 µm` Viol. | **`±50 µm` Viol. (V2)** | `±100 µm` Viol. | `±150 µm` Viol. | Linear Interp. Bias / RMSE (µm) |
|---|---:|---:|---:|---:|---:|---:|
| Smooth AR(1) only | 29.28% | 0.92% | **0.00%** | 0.00% | 0.00% | +0.02 / 6.80 |
| Realistic localized BUE (45%) | 56.94% | 35.85% | **23.24%** | 6.14% | 1.01% | **+20.95 / 41.23** |
| Heavy BUE spikes (80%) | 80.73% | 66.49% | **43.77%** | 11.58% | 2.10% | **+39.29 / 56.11** |

- **Station-correlation models** (2-station gap, `σ = 20 µm`) imply 95% conditional half-bands of `37.26 µm` (`AR1 ρ=0.30`), `29.96 µm` (`ρ=0.60`), `18.09 µm` (`ρ=0.85`), `10.24 µm` (`ρ=0.95`), `27.23 µm` (`RBF ell=1.0`), and `1.75 µm` (`ell=2.0`) — all **dependent on unverified smoothness** that breaks down under localized BUE spikes.
- **Pattern-mixture tipping point** (at observed mean `12.0 µm`, missing fraction `20%`): unobserved corners need only average `+15.0 µm` higher (`δ_tip = +15.0 µm`) to push the true population mean past the `15 µm` decision threshold!

**Figures:** [e10_mechanisms_bias_coverage.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/figures/e10_mechanisms_bias_coverage.png) · [e10_neighbor_envelope_critique.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/figures/e10_neighbor_envelope_critique.png) · [e10_pattern_mixture_tipping.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/figures/e10_pattern_mixture_tipping.png)

---

## Limitations & Reproduction

**Limitations:** All simulation parameters (remount/reader proxies, latent shift distributions, BUE spike amplitudes, and MNAR severity slopes) are pre-pilot planning assumptions, not empirical lab measurements. Spatial correlation across the 11 zone-B stations assumes equal spacing and stationary covariance. Non-normal MC copula draws approximate exact multivariate rank structures.

**Reproduction:**
```bash
cd /Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty
../../.venv/bin/python run_all.py
../../.venv/bin/pytest -v test_uncertainty.py
```

**Artifacts:** [manifest.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/results/manifest.json) · [e03_gum_budget.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/results/e03_gum_budget.json) · [e12_label_uncertainty.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/results/e12_label_uncertainty.json) · [e10_missingness.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/uncertainty/results/e10_missingness.json)
