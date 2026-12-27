# Wave 2c Report: Exploratory Cleaning-Rule Benchmark & 5-State Safe Operational Wrapper (`E13`, P2)

**Status:** **`EXPLORATORY_ONLY` — NOT an industrially validated cleaning rule (`industrially_validated = false`).**  
**Directory:** `v3/experiments/e13_cleaning_rule/`  
**Git commit:** `be86634704f2ca91146c1e001593c339b5100791`  
**Seed:** `20261301` · **Runtime:** `30.901 s` (CPU-only) · **Tests:** **`7/7` passed (`15.27 s`)**  
**Environment:** Python `3.12.16` · NumPy `2.5.5` · SciPy `1.18.1` · pandas `3.1.2` · scikit-learn `1.10.0` · Matplotlib `3.11.2` · pytest `9.2.0`

> **Mandatory Conservative Default (`v3/design/blocker_D_safe_rule.md`):**  
> *"No reliable cleaning-skip rule is established. Retain the existing approved shop inspection practice."*  
> This experiment tests *mathematical and generalization properties* of lightweight cleaning-flag models on physics-informed synthetic data. **Zero real paired before/after deposit-removal turning inserts exist yet.** Per Riley et al. (2020) sizing (`v3/stats/REPORT.md`), a BTP-scale physical cohort (`24–90` corners) **cannot** power confirmatory model development (`350` indep. / `560` clustered corners) or high-sensitivity validation (`132–581` corners via exact Clopper-Pearson bounds).

---

## 1. Provenance, Parent-Base Isolation & Feature Discipline

- **Existing archive linkage:** `v3/experiments/e08_e09_e14_sim/results/e08_synthetic_draws.csv` (`1,840` draws; `P(|ΔW_geom|>15 µm) = 0.1196`, `P(|ΔW_obs|>15 µm) = 0.2179`, `0.30 mm` flip rate `0.0147`). Because that CSV omits `deposit_area_fraction` and `boundary_intersection_length_um`, `E13` imports `interference_sim.py` (read-only) to generate fresh insert-grouped cohorts.
- **Strict parent-base grouping (zero leakage asserted):**
  - **In-domain cohort (`INDOM_ins_000`..`059`):** `60` independent base inserts × `20` corners = **`1,200` rows**, `y_latent` (`|ΔW_geom| > 15 µm`) prevalence = **`0.2600`**, `y_naive_obs` (`|ΔW_obs| > 15 µm`) prevalence = `0.2317`, `flip_300_geom` = `0.0483`, noise SD `2.0–6.8 µm`, reg. error `0–5.0 µm`, `μ_treat = 0.0 µm`. Evaluated with **`GroupKFold(n_splits=5)`** on `base_group` (zero overlap verified per fold and inside `CalibratedClassifierCV`'s inner 3-fold group CV).
  - **Shifted OOD cohort (`SHIFT_ins_000`..`029`):** `30` disjoint base inserts × `20` corners = **`600` rows**, `y_latent` prevalence = **`0.3767`**, `y_naive_obs` prevalence = `0.2850`, `flip_300_geom` = `0.0267`. Regime shift increases `notched` lands (`40%`), `edge_localised_pj` (`20%`), `thin_transfer` (`14%`), narrows/heightens protruding spikes (`w ∈ [140, 380] µm, h ∈ [68, 155] µm`), raises noise SD to `6.0–16.5 µm`, reg. error `3.0–14.0 µm`, and adds `μ_treat = +4.0 µm`.
- **Observable-only feature discipline (9 features):** `deposit_area_fraction`, `boundary_intersection_length_um`, `n_obscured_stations`, `dist_from_cutting_edge_clipped_um`, `min_dist_to_qj_clipped_um`, `log_deposit_aspect_ratio`, `touches_boundary`, `mean_opacity`, `w_obs_uncleaned_um`. **Excluded oracle features:** `local_protrusion_amp_abs_um` and `delta_w_geom_um` (unobservable beneath an opaque deposit in an uncleaned image).

---

## 2. Primary Benchmark: Baselines First, Then Lightweight CPU Models

All models evaluated on ground-truth latent target **`y_latent = (|ΔW_geom| > 15 µm)`** to avoid E14's corrupt-test illusion. Fitted 1D cost-optimal thresholds (`10:1` FN:FP on in-domain): `deposit_area_fraction ≥ 0.0480` (`4.8%`), `boundary_intersection_length_um ≥ 245.78 µm`.  
*(Note: Always-clean Brier = `1 − prev` because hard constant `p = 1.0` incurs `(1 − y)^2 = 1` on every negative corner; Bayes-optimal cost is evaluated at `τ* = 1 / (1 + r)` in FP-cost units `(FP + r·FN)/N`.)*

### 2.1 In-Domain Held-Out (`GroupKFold`, `n = 1,200`, `n_pos = 312`, prev = `0.260`)

| Model | ROC AUC | Sens [95% CP CI] | Spec | PPV | NPV | FNR | Brier | ECE | Cal. Slope / Int. | Cost `5:1` / `10:1` / `20:1` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (a) Always-clean baseline | 0.500 | 1.000 [0.988, 1.000] | 0.000 | 0.260 | — | 0.000 | 0.7400 | 0.7400 | — / — | 0.740 / 0.740 / 0.740 |
| (b) Conservative existing practice | 0.500 | 1.000 [0.988, 1.000] | 0.000 | 0.260 | — | 0.000 | 0.7400 | 0.7400 | — / — | 0.740 / 0.740 / 0.740 |
| (c) Area-frac threshold (10:1) | 0.817 | 0.978 [0.954, 0.991] | 0.434 | 0.378 | 0.982 | 0.022 | 0.1549 | 0.0692 | 1.006 / +0.004 | 0.421 / 0.648 / 0.740 |
| (d) Contact-len threshold (10:1) | 0.829 | 0.997 [0.982, 1.000] | 0.466 | 0.396 | 0.998 | 0.003 | 0.1454 | 0.0520 | 1.007 / +0.000 | 0.388 / 0.423 / 0.484 |
| (e1) Single-pred LogReg (area) | 0.817 | 0.298 [0.248, 0.352] | 0.923 | 0.578 | 0.789 | 0.702 | 0.1549 | 0.0692 | 1.006 / +0.004 | 0.421 / 0.648 / 0.740 |
| (e2) Single-pred LogReg (contact) | 0.829 | 0.404 [0.349, 0.461] | 0.890 | 0.563 | 0.809 | 0.596 | 0.1454 | 0.0520 | 1.007 / +0.000 | 0.388 / 0.423 / 0.484 |
| (f) Regularized LogReg (L2) | 0.956 | 0.760 [0.708, 0.806] | 0.932 | 0.798 | 0.917 | 0.240 | 0.0760 | 0.0342 | 1.237 / +0.040 | 0.187 / 0.241 / 0.294 |
| (g) Decision Tree (`depth≤3`) | 0.901 | 0.702 [0.648, 0.752] | 0.872 | 0.658 | 0.893 | 0.298 | 0.1081 | 0.0408 | 0.600 / +0.069 | 0.242 / 0.282 / 0.348 |
| (h) Random Forest (shallow, `d=4`) | 0.947 | 0.779 [0.729, 0.824] | 0.912 | 0.757 | 0.922 | 0.221 | 0.0872 | 0.0512 | 1.790 / +0.120 | 0.217 / 0.273 / 0.335 |
| (i) HistGradientBoosting (`d=3`) | 0.960 | 0.811 [0.763, 0.853] | 0.927 | 0.796 | 0.933 | 0.189 | 0.0715 | 0.0174 | 1.115 / +0.072 | 0.188 / 0.227 / 0.251 |
| (j) Calibrated HGB (GroupCV sigm.) | **0.963** | 0.821 [0.773, 0.862] | 0.934 | 0.813 | 0.937 | 0.179 | **0.0689** | 0.0333 | 1.194 / +0.063 | **0.177 / 0.199 / 0.219** |

### 2.2 Shifted OOD Regime (`n = 600`, `n_pos = 226`, prev = `0.377`) — Synthetic-to-Shift Gap

| Model | ROC AUC | Sens [95% CP CI] | Spec | PPV | NPV | FNR | Brier | ECE | Cal. Slope / Int. | Cost `5:1` / `10:1` / `20:1` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| (a) Always-clean baseline | 0.500 | 1.000 [0.984, 1.000] | 0.000 | 0.377 | — | 0.000 | 0.6233 | 0.6233 | — / — | 0.623 / **0.623** / **0.623** |
| (b) Conservative existing practice | 0.500 | 1.000 [0.984, 1.000] | 0.000 | 0.377 | — | 0.000 | 0.6233 | 0.6233 | — / — | 0.623 / **0.623** / **0.623** |
| (c) Area-frac threshold (10:1) | 0.883 | 1.000 [0.984, 1.000] | 0.428 | 0.514 | 1.000 | 0.000 | 0.1781 | 0.1472 | 2.326 / +2.357 | 0.383 / 0.533 / 0.623 |
| (d) Contact-len threshold (10:1) | **0.668** | 0.730 [0.667, 0.787] | 0.553 | 0.497 | 0.772 | **0.270** | 0.2880 | 0.2676 | 0.674 / +0.856 | 1.355 / 0.948 / 0.472 |
| (e1) Single-pred LogReg (area) | 0.883 | 0.226 [0.173, 0.286] | 0.989 | 0.927 | 0.679 | 0.774 | 0.1781 | 0.1472 | 2.326 / +2.357 | 0.383 / 0.533 / 0.623 |
| (e2) Single-pred LogReg (contact) | 0.668 | **0.000** [0.000, 0.016] | 0.984 | 0.000 | 0.620 | **1.000** | 0.2880 | 0.2676 | 0.674 / +0.856 | 1.355 / 0.948 / 0.472 |
| (f) Regularized LogReg (L2) | 0.915 | 0.597 [0.530, 0.662] | 0.939 | 0.854 | 0.794 | **0.403** | 0.1339 | 0.0940 | 0.892 / +0.825 | 0.473 / 0.317 / 0.237 |
| (g) Decision Tree (`depth≤3`) | **0.716** | 0.637 [0.571, 0.700] | 0.896 | 0.787 | 0.803 | 0.363 | 0.1873 | 0.1644 | 0.107 / +0.029 | 0.730 / **1.268 / 2.385** |
| (h) Random Forest (shallow, `d=4`) | 0.900 | **0.323** [0.263, 0.388] | 0.952 | 0.802 | 0.699 | **0.677** | 0.1651 | 0.1552 | 1.441 / +1.520 | 0.288 / 0.325 / 0.310 |
| (i) HistGradientBoosting (`d=3`) | 0.919 | 0.500 [0.433, 0.567] | 0.973 | 0.919 | 0.763 | **0.500** | 0.1652 | 0.1675 | 0.828 / +1.620 | 0.668 / **1.097 / 1.180** |
| (j) Calibrated HGB (GroupCV sigm.) | 0.925 | **0.478** [0.411, 0.545] | 0.973 | 0.915 | 0.755 | **0.522** | **0.1586** | 0.1626 | 0.875 / **+1.645** | 0.587 / **0.902 / 0.953** |

**Devastating negative finding:** Despite strong in-domain performance (`AUC = 0.963`, `Cost 10:1 = 0.199`), under synthetic regime shift **every un-guarded ML model suffers severe sensitivity collapse and calibration drift** (`Calibrated HGB` Brier jumps **`2.3×`: `0.0689 → 0.1586`**, calibration intercept shifts **`+0.063 → +1.645`**, FNR jumps **`17.9% → 52.2%`**). At asymmetric `10:1` and `20:1` FN:FP cost ratios, **Calibrated HGB (`0.902 / 0.953`), HGB (`1.097 / 1.180`), and Decision Tree (`1.268 / 2.385`) are ALL strictly WORSE than Always-Clean (`0.623`)!** Meanwhile, `Contact-len` collapses on narrow-tall spikes (`AUC 0.829 → 0.668`, `FNR 0.003 → 0.270`), confirming E09's nuance that contact gates existence while protruding height×width drives magnitude.

---

## 3. Naive `|ΔW| > 15 µm` vs. Guard-Band & Noisy Labels

**Label audit:**
- **In-domain (`u_obs` med `4.307 µm`):** `naive_obs` (`|ΔW_obs| > 15 µm`) misses **`15.71%` FN** (`1.69%` FP, prev `0.2317` vs true `0.2600`). 3-state guard-band (`k=1.96`) yields `53.92%` `WITHIN`, **`35.42%` `INDETERMINATE`**, `10.67%` `SIGNIFICANT`, cutting definitive FN to `0.96%` and FP to `0.00%` — **dropping indeterminates shifts prevalence by `−9.10 pp` (`0.2600 → 0.1690`)!**
- **Shifted (`u_obs` higher, `μ_treat = +4 µm`):** `naive_obs` suffers **`44.25%` FN** and **`12.03%` FP** (prev `0.2850` vs true `0.3767`). Guard-band marks **`98.33%` `INDETERMINATE`** (`0.33%` `WITHIN`, `1.33%` `SIGNIFICANT`); dropping indeterminates causes **`+42.33 pp` selection bias (`0.3767 → 0.8000`)!**

**Downstream training-label impact (Calibrated HGB, scored on true `y_latent`):**

| Training Label Regime | In-Domain AUC | In-Dom Sens / FNR | In-Dom Brier | Shifted AUC | Shifted Sens / FNR | Shifted Brier | Illusion Brier (vs naive) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `latent_true` (oracle target) | 0.963 | 0.821 / 0.179 | 0.0689 | 0.925 | 0.478 / 0.522 | 0.1586 | 0.0736 |
| `naive_obs` (`\|ΔW_obs\|>15`) | 0.961 | 0.715 / 0.285 | 0.0733 | 0.906 | 0.367 / 0.633 | 0.1902 | **0.0710** *(hides shift!)* |
| `gb_definitive_only` (dropped indet.) | 0.940 | 0.558 / 0.442 | 0.0992 | 0.925 | 0.226 / 0.774 | 0.2242 | 0.0889 |
| **`gb_conservative`** (indet. → clean!) | 0.959 | **0.994 / 0.006** | 0.1436 | 0.897 | **0.814 / 0.186** | 0.1283 | 0.1662 |
| `eb_denoised` (`p_eb ≥ 0.5`, `τ̂=13.1`) | 0.955 | 0.622 / 0.378 | 0.0858 | 0.909 | 0.292 / 0.708 | 0.2159 | 0.0767 |

*(Exact `L2 LogReg` rows are in `results/e13_cleaning_rule.json`.)* Training on `naive_obs` silently drops sensitivity by **`−10.6 pp` in-domain (`0.821 → 0.715`)** and **`−11.1 pp` under shift (`0.478 → 0.367`)** while looking *slightly better* when scored on noisy naive labels (`0.0710` vs `0.0736`). Treating indeterminate guard-band cases conservatively (`gb_conservative`) cuts FNR dramatically (`0.006` in-domain, `0.186` shifted) at higher cleaning burden.

---

## 4. Risk–Coverage Curves & 5-State Safe Operational Wrapper Audit

**Risk–Coverage (`Calibrated HGB`, `base_thr = 0.20`, State-3 abstentions routed to cleaning):**
- **In-domain:** zero abstention (`cov=1.000`) leaves `effective_FNR = 4.49%` (`burden=36.9%`, `cost_10=0.238`); widening margin to `m=0.16` (`[0.04, 0.36]`, `abstain=15.5%`, `cov=0.845`) achieves **`effective_FNR = 0.00%`** at **`47.2%` cleaning burden** (`cost_10=0.212`).
- **Shifted OOD:** zero abstention suffers **`effective_FNR = 31.86%`** (`cost_10=1.252`!); even `m=0.16` (`cov=0.768`) still leaks **`effective_FNR = 8.41%`** unless `m ≥ 0.20` (`skip_rate = 0%`, `burden = 100%`).

**5-State Safe Wrapper (`SafeCleaningRuleWrapper`, `v3/design/blocker_D_safe_rule.md`):**
- **Default exploratory mode (`model_validated = False`) on `1,200` in-domain corners:** `uncertain_or_unreadable = 1,196`, `out_of_distribution = 4`, **`cleaning_not_indicated_validated = 0` (`0.0%` skip calls)**.
- **Hypothetical validated mode (illustration ONLY — NOT validated!):**
  - *In-domain (`1,200`):* `cleaning_indicated = 754`, `cleaning_not_indicated_validated = 272`, `uncertain_or_unreadable = 170`, `out_of_distribution = 4`, `technical_failure = 0` → **`0` false negatives in skip (`effective_system_fnr = 0.0`)**.
  - *Shifted OOD (`600`):* **`out_of_distribution = 600` (`100%`)**, **`cleaning_not_indicated_validated = 0`**, `effective_system_fnr = 0.0` — OOD gating completely blocks the shifted-regime failure observed in §2.2!
- **Adversarial probes (`16/16` safe — zero unsafe State-2 emissions):** `nan_feature`, `inf_feature`, `missing_feature`, `manifest_fail`, `calibration_fail`, `focus_fail`, `datum_fail`, `model_exception` → `technical_failure`; `ood_alloy`, `ood_grade`, `ood_chipping`, `ood_wear_high` → `out_of_distribution`; `unreadable_stations`, `grader_disagree` → `uncertain_or_unreadable`; `contact_guardband`, `near_300um_limit` → `cleaning_indicated`.

---

## 5. Figures

- [e13_roc_calibration_cost.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule/figures/e13_roc_calibration_cost.png) ([SVG](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule/figures/e13_roc_calibration_cost.svg)) — ROC (in-domain vs shifted), calibration curves & Brier score, and Bayes-optimal asymmetric cost curves (`5:1`, `10:1`, `20:1` vs Always-Clean).
- [e13_risk_coverage.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule/figures/e13_risk_coverage.png) ([SVG](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule/figures/e13_risk_coverage.svg)) — Effective system FNR vs. Coverage and Safety–Workload Pareto front with State-3 abstention.
- [e13_decision_boundary_shift.png](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule/figures/e13_decision_boundary_shift.png) ([SVG](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule/figures/e13_decision_boundary_shift.svg)) — Area-only vs. contact-only vs. multi-feature L2 slice showing shifted narrow-tall spikes falling below the `p = 0.5` and `p = 0.1` boundaries.

---

## 6. Synthetic-to-Real Validation Gap, Sizing Constraint & Retention Recommendation

1. **Synthetic-to-real gap:** All corners are 2D geometric/optical simulations with idealized deposit masks. Real carbide coatings, BUE adhesion, oxidation tints, shadows, glare, and 3D overhangs differ fundamentally — and severe sensitivity/calibration collapse already occurs under synthetic shift alone.
2. **Riley et al. (2020) sizing constraint (`v3/stats/REPORT.md`):** Developing a confirmatory `p = 3–5` model at `φ = 0.35, C = 0.80` requires **`350` independent (`560` clustered, `DEFF=1.6`)** corners (vs. naive `10 EPV = 86–143`). Independent validation for `95%` sensitivity with lower 95% CI `≥ 90%` requires **`127` events / `363` indep. (`581` clustered)** corners. A `24–90` corner BTP cohort cannot support confirmatory ML.
3. **Retention recommendation:** **Retain `E13` strictly as an exploratory methodological demonstration (`RQ3` exploratory).** Do **NOT** deploy a cleaning-skip rule. Keep `SafeCleaningRuleWrapper(model_validated=False)` as the V3 operational policy: retain existing approved inspection practice until an independently powered, multi-insert physical validation study passes all 5-state and Clopper-Pearson gates.

---

## 7. Reproduction & Artifacts

```bash
cd /Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule
../../../../.venv/bin/python cleaning_rule_e13.py
../../../../.venv/bin/pytest -v test_e13.py
```

Outputs: [cleaning_rule_e13.py](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule/cleaning_rule_e13.py) · [test_e13.py](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule/test_e13.py) · [e13_cleaning_rule.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule/results/e13_cleaning_rule.json) · [manifest.json](file:///Users/ashish/.t3/scratch/2026-12-27-can-you-pull-this-https-ed6047d7/btp-auto-research/v3/experiments/e13_cleaning_rule/results/manifest.json)
