"""E13 (EXPLORATORY, P2): Exploratory Cleaning-Rule Benchmark & 5-State Safe Wrapper.

EPISTEMIC STATUS — STRICTLY EXPLORATORY:
  * NOT an industrially validated cleaning rule (`industrially_validated = False`).
  * Trained and evaluated solely on physics-informed synthetic data generated via
    `v3/experiments/e08_e09_e14_sim/interference_sim.py` (with provenance link to
    `e08_synthetic_draws.csv`). NO real paired before/after turning inserts exist.
  * Per Riley et al. (2020) sizing in `v3/stats/REPORT.md` (350 indep. / 560 clustered
    development corners for p=3-5, plus 132-581 validation corners for Clopper-Pearson
    sensitivity LB), a BTP-scale physical cohort (24-90 corners) CANNOT support
    confirmatory ML development or validation.

Strict experimental controls:
  1. Independent parent base-insert grouping (`GroupKFold`, zero base-group overlap).
  2. Dedicated shifted/OOD morphology + noise + treatment-bias evaluation cohort.
  3. Explicit comparison of labels:
       - `latent_true`: |DeltaW_geom| > 15 um (ground-truth evaluation target)
       - `naive_obs`  : |DeltaW_obs| > 15 um (noisy label training + illusion check)
       - `guard_band` : 3-state guard-band (`label_uncertainty.classify_guard_band`)
       - `eb_soft`    : Empirical-Bayes shrinkage posterior probability
  4. Observable-only feature discipline (NO oracle hidden protrusion amplitude!).
  5. Baselines FIRST (always-clean, conservative existing practice, area-fraction sweep,
     boundary-contact sweep, single-predictor logistic regression), then lightweight
     CPU models (L2 LogReg, DecisionTree d<=3, shallow RF, HistGBM, CalibratedClassifierCV).
  6. Exact two-sided 95% Clopper-Pearson CI on sensitivity, calibration slope/intercept,
     Brier score, ECE, asymmetric FN:FP cost curves (5:1, 10:1, 20:1), and
     Risk-Coverage abstention curves routing uncertain cases to cleaning.
  7. 5-state safe operational wrapper implementing `v3/design/blocker_D_safe_rule.md`.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.base import clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score, roc_curve
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

# ---------------------------------------------------------------------------
# Paths & read-only imports from sibling v3 modules
# ---------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"
FIGURES_DIR = HERE / "figures"
V3_ROOT = HERE.parent.parent
REPO_ROOT = V3_ROOT.parent

E08_DIR = V3_ROOT / "experiments" / "e08_e09_e14_sim"
UNCERT_DIR = V3_ROOT / "uncertainty"
E08_DRAWS_CSV = E08_DIR / "results" / "e08_synthetic_draws.csv"

for _p in (str(E08_DIR), str(UNCERT_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from interference_sim import (  # noqa: E402
    OpticalParams,
    WearLand,
    ZONE_B_LENGTH_UM,
    apply_optical_metrology,
    evaluate_geometry,
    make_morphology_scene,
)
from label_uncertainty import (  # noqa: E402
    STATE_INDETERMINATE,
    STATE_SIGNIFICANT,
    STATE_WITHIN,
    classify_guard_band,
    eb_posterior_prob_significant,
    expected_calibration_error,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DEFAULT_SEED = 20261301
DELTA_UM = 15.0
REPLACEMENT_LIMIT_UM = 300.0
COST_RATIOS = (5.0, 10.0, 20.0)
N_FOLDS = 5

# Strictly uncleaned-image-observable features (excludes oracle hidden protrusion |a|!)
OBSERVABLE_FEATURES: Tuple[str, ...] = (
    "deposit_area_fraction",
    "boundary_intersection_length_um",
    "n_obscured_stations",
    "dist_from_cutting_edge_clipped_um",
    "min_dist_to_qj_clipped_um",
    "log_deposit_aspect_ratio",
    "touches_boundary",
    "mean_opacity",
    "w_obs_uncleaned_um",
)

# Five operational rule states from v3/design/blocker_D_safe_rule.md
RULE_STATE_CLEAN = "cleaning_indicated"
RULE_STATE_NO_CLEAN = "cleaning_not_indicated_validated"
RULE_STATE_UNCERTAIN = "uncertain_or_unreadable"
RULE_STATE_OOD = "out_of_distribution"
RULE_STATE_TECH_FAIL = "technical_failure"

ALL_RULE_STATES = (
    RULE_STATE_CLEAN,
    RULE_STATE_NO_CLEAN,
    RULE_STATE_UNCERTAIN,
    RULE_STATE_OOD,
    RULE_STATE_TECH_FAIL,
)

SAFE_ACTION_BY_STATE = {
    RULE_STATE_CLEAN: "clean_before_vb_measurement",
    RULE_STATE_NO_CLEAN: "direct_optical_vb_measurement",
    RULE_STATE_UNCERTAIN: "conservative_clean_or_retain_sop",
    RULE_STATE_OOD: "retain_approved_inspection_practice",
    RULE_STATE_TECH_FAIL: "quarantine_and_retain_approved_sop",
}

# Okabe-Ito-inspired colorblind-safe palette
PALETTE = {
    "always_clean": "#6b7280",
    "area_thresh": "#d97706",
    "contact_thresh": "#0284c7",
    "logreg_area": "#f59e0b",
    "logreg_contact": "#0ea5e9",
    "l2_logreg": "#0f766e",
    "tree_d3": "#7c3aed",
    "rf_shallow": "#15803d",
    "hist_gbm": "#dc2626",
    "calibrated": "#111827",
}


# ---------------------------------------------------------------------------
# Provenance & git helper
# ---------------------------------------------------------------------------
def get_git_commit() -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=str(REPO_ROOT), text=True
        ).strip()
        return out
    except Exception:
        return "unknown"


def summarize_e08_draws(csv_path: Path = E08_DRAWS_CSV) -> Dict[str, Any]:
    """Read-only provenance summary of existing E08 synthetic draw archive."""
    if not csv_path.exists():
        return {"present": False, "path": str(csv_path)}
    df = pd.read_csv(csv_path)
    return {
        "present": True,
        "path": str(csv_path.relative_to(REPO_ROOT)),
        "n_rows": int(len(df)),
        "columns": list(df.columns),
        "slices": {str(k): int(v) for k, v in df["slice"].value_counts().items()},
        "p_abs_geom_gt_15": round(float(np.mean(np.abs(df["delta_w_geom_um"]) > DELTA_UM)), 4),
        "p_abs_obs_gt_15": round(float(np.mean(np.abs(df["delta_w_obs_um"]) > DELTA_UM)), 4),
        "flip_300_rate": round(float(np.mean(df["decision_flip_300"].astype(bool))), 4),
        "note": (
            "e08_synthetic_draws.csv lacks explicit deposit_area_fraction and "
            "boundary_intersection_length_um columns; E13 therefore invokes "
            "interference_sim.py directly with strict base-insert grouping."
        ),
    }


# ---------------------------------------------------------------------------
# Synthetic dataset generator with strict parent-base isolation & shift regime
# ---------------------------------------------------------------------------
def _generate_insert_cohort(
    *,
    regime: str,
    n_inserts: int,
    corners_per_insert: int,
    seed: int,
    group_prefix: str,
) -> pd.DataFrame:
    """Generate clustered synthetic corners grouped by independent base insert.

    Each `base_group` represents an independent physical insert with its own:
      - latent wear-land geometry & baseline wear mean
      - deposit propensity random effect
      - optical/remount noise random effect
    so `GroupKFold(groups=base_group)` rigorously tests out-of-insert generalization.
    """
    rng = np.random.default_rng(seed)
    rows: List[Dict[str, Any]] = []

    if regime == "in_domain":
        geoms = ["uniform", "sloped", "scalloped"]
        geom_probs = [0.45, 0.30, 0.25]
        morphs = [
            "interior",
            "boundary_intersecting",
            "protruding_bue",
            "boundary_masking_bul",
            "thin_transfer",
            "irregular_multipatch",
            "edge_localised_pj",
        ]
        morph_probs = [0.26, 0.14, 0.17, 0.16, 0.11, 0.09, 0.07]
        mu_treat_um = 0.0
    elif regime == "shifted_ood":
        # Morphology + optical noise + treatment bias shift:
        # More edge-localized p_j, thin transfer, notched lands, narrow tall spikes
        # (small area yet large |DeltaW|!), higher optical noise & +4 um treatment shift.
        geoms = ["uniform", "sloped", "scalloped", "notched"]
        geom_probs = [0.15, 0.20, 0.25, 0.40]
        morphs = [
            "interior",
            "boundary_intersecting",
            "protruding_bue",
            "boundary_masking_bul",
            "thin_transfer",
            "irregular_multipatch",
            "edge_localised_pj",
        ]
        morph_probs = [0.14, 0.10, 0.20, 0.14, 0.14, 0.08, 0.20]
        mu_treat_um = 4.0
    else:
        raise ValueError(f"Unknown regime: {regime}")

    for ins_idx in range(n_inserts):
        base_group = f"{group_prefix}_ins_{ins_idx:03d}"
        geom_type = str(rng.choice(geoms, p=geom_probs))
        if regime == "in_domain":
            w_insert_mu = float(rng.uniform(140.0, 400.0))
            ins_noise_base = float(rng.uniform(2.8, 5.5))
            ins_reg_base = float(rng.uniform(0.5, 4.0))
        else:
            w_insert_mu = float(rng.uniform(160.0, 430.0))
            ins_noise_base = float(rng.uniform(7.5, 13.5))
            ins_reg_base = float(rng.uniform(4.5, 11.0))

        # Insert-level random propensity shifts deposit severity / interior rate
        ins_severity_mult = float(rng.uniform(0.75, 1.30))

        for c_idx in range(corners_per_insert):
            w_true = float(np.clip(w_insert_mu + rng.normal(0.0, 22.0), 80.0, 490.0))
            land = WearLand(
                w_true_um=w_true,
                zone_b_um=ZONE_B_LENGTH_UM,
                geom_type=geom_type,
                slope_um=float(rng.uniform(-40.0, 40.0)) if geom_type == "sloped" else 0.0,
                roughness_amp_um=float(rng.uniform(8.0, 24.0)) if geom_type == "scalloped" else 0.0,
                notch_amp_um=float(rng.uniform(35.0, 95.0)) if geom_type == "notched" else 0.0,
            )

            kind = str(rng.choice(morphs, p=morph_probs))
            if regime == "in_domain":
                width_um = float(np.clip(rng.uniform(180.0, 760.0) * ins_severity_mult, 110.0, 920.0))
                height_um = float(np.clip(rng.uniform(22.0, 108.0) * ins_severity_mult, 14.0, 135.0))
                noise_sd = float(np.clip(ins_noise_base + rng.normal(0.0, 0.7), 2.0, 6.8))
                reg_err = float(np.clip(ins_reg_base + rng.normal(0.0, 0.6), 0.0, 5.0))
                scale_err = float(rng.uniform(-0.005, 0.005))
                opacity = float(rng.uniform(0.35, 0.62)) if kind == "thin_transfer" else float(rng.uniform(0.80, 1.0))
                blur_sigma = float(rng.uniform(0.0, 3.5))
                glare_frac = float(rng.uniform(0.0, 0.10))
                contrast_loss = float(rng.uniform(0.0, 0.22))
            else:
                # Shifted: narrower, much taller protruding/edge spikes (small area yet |DeltaW| > 15 um!)
                # + harsher optics & +4 um treatment shift
                if kind in ("protruding_bue", "boundary_masking_bul", "edge_localised_pj"):
                    width_um = float(np.clip(rng.uniform(140.0, 380.0) * ins_severity_mult, 100.0, 460.0))
                    height_um = float(np.clip(rng.uniform(68.0, 155.0) * ins_severity_mult, 45.0, 175.0))
                else:
                    width_um = float(np.clip(rng.uniform(150.0, 520.0) * ins_severity_mult, 100.0, 660.0))
                    height_um = float(np.clip(rng.uniform(25.0, 105.0) * ins_severity_mult, 16.0, 135.0))
                noise_sd = float(np.clip(ins_noise_base + rng.normal(0.0, 1.5), 6.0, 16.5))
                reg_err = float(np.clip(ins_reg_base + rng.normal(0.0, 1.5), 3.0, 14.0))
                scale_err = float(rng.uniform(-0.015, 0.015))
                opacity = float(rng.uniform(0.30, 0.58)) if kind == "thin_transfer" else float(rng.uniform(0.75, 1.0))
                blur_sigma = float(rng.uniform(2.0, 7.5))
                glare_frac = float(rng.uniform(0.05, 0.22))
                contrast_loss = float(rng.uniform(0.10, 0.40))

            sgn = float(rng.choice([-1.0, 1.0]))
            center_frac = float(rng.uniform(0.18, 0.82))
            sc = make_morphology_scene(
                land,
                kind,
                width_um=width_um,
                height_um=height_um,
                center_frac=center_frac,
                opacity=opacity,
                rng=rng,
                signed_shift=(
                    sgn * height_um
                    if kind in ("boundary_intersecting", "thin_transfer", "edge_localised_pj")
                    else None
                ),
                shape="organic",
            )
            g = evaluate_geometry(land, sc)
            opt = OpticalParams(
                reg_err_um=reg_err,
                scale_err_frac=scale_err,
                noise_sd_um=noise_sd,
                blur_sigma_um=blur_sigma,
                glare_frac=glare_frac,
                contrast_loss_frac=contrast_loss,
                allow_deposit_missing=True,
            )
            obs = apply_optical_metrology(land, g, opt, rng)

            # Combined single-pair observation uncertainty estimate for guard-band labeling
            # (registration uniform half-width / sqrt(3) combined with measurement noise SD)
            u_reg = reg_err / math.sqrt(3.0)
            u_obs = math.sqrt(noise_sd ** 2 + u_reg ** 2)

            delta_w_geom = float(g.delta_w_geom_continuous_um)
            # Apply treatment shift directly to observed difference (cf. E12 mu_treat = +4 um)
            delta_w_obs = float(obs["delta_w_obs_um"]) + mu_treat_um
            w_obs_uncleaned = float(obs["w_obs_um"])
            n_missing = int(obs["n_missing_stations"])
            n_readable = 11 - n_missing

            flip_300_geom = bool(
                (w_true >= REPLACEMENT_LIMIT_UM) != ((w_true + delta_w_geom) >= REPLACEMENT_LIMIT_UM)
            )
            flip_300_obs = bool(
                (w_true >= REPLACEMENT_LIMIT_UM) != (w_obs_uncleaned >= REPLACEMENT_LIMIT_UM)
            )

            # Clip infinite distances for interior/edge-free deposits cleanly
            dist_pj = float(g.dist_from_cutting_edge_um)
            dist_qj = float(g.min_dist_to_qj_um)
            dist_pj_clip = min(dist_pj, 500.0) if math.isfinite(dist_pj) else 500.0
            dist_qj_clip = min(dist_qj, 300.0) if math.isfinite(dist_qj) else 300.0

            rows.append(
                {
                    "base_group": base_group,
                    "corner_id": f"{base_group}_c{c_idx:02d}",
                    "regime": regime,
                    "morphology": kind,
                    "location_class": g.location_class,
                    "wear_land_geom": geom_type,
                    "alloy_family": "Ti6Al4V_ref" if regime == "in_domain" else "Inconel718_shifted",
                    "wear_mode": "regular_flank" if geom_type != "notched" else "notch_wear",
                    "w_true_um": w_true,
                    "w_obs_uncleaned_um": w_obs_uncleaned,
                    "delta_w_geom_um": delta_w_geom,
                    "delta_w_obs_um": delta_w_obs,
                    "mu_treat_um": mu_treat_um,
                    "noise_sd_um": noise_sd,
                    "reg_err_um": reg_err,
                    "u_obs_um": u_obs,
                    "n_missing_stations": n_missing,
                    "n_readable_stations": n_readable,
                    "flip_300_geom": int(flip_300_geom),
                    "flip_300_obs": int(flip_300_obs),
                    # Observable features
                    "deposit_area_fraction": float(g.deposit_area_fraction),
                    "total_deposit_area_um2": float(g.total_deposit_area_um2),
                    "boundary_intersection_length_um": float(g.boundary_intersection_length_um),
                    "n_obscured_stations": float(g.n_obscured_stations),
                    "dist_from_cutting_edge_clipped_um": dist_pj_clip,
                    "min_dist_to_qj_clipped_um": dist_qj_clip,
                    "log_deposit_aspect_ratio": float(math.log1p(max(0.0, g.deposit_aspect_ratio))),
                    "touches_boundary": float(g.boundary_intersection_length_um > 0.0),
                    "mean_opacity": float(g.mean_opacity),
                    # Oracle reference ONLY for documentation (NEVER passed to models!)
                    "oracle_protrusion_abs_um": float(g.local_protrusion_amp_abs_um),
                    # Binary labels
                    "y_latent": int(abs(delta_w_geom) > DELTA_UM),
                    "y_naive_obs": int(abs(delta_w_obs) > DELTA_UM),
                }
            )

    df = pd.DataFrame(rows)
    # 3-state guard-band labels using sibling v3/uncertainty/label_uncertainty.py
    gb_states = np.array(
        [
            int(classify_guard_band(np.array([dx]), u_i, delta_um=DELTA_UM, k_cov=1.96)[0])
            for dx, u_i in zip(df["delta_w_obs_um"].to_numpy(), df["u_obs_um"].to_numpy())
        ],
        dtype=np.int8,
    )
    df["y_gb_state"] = gb_states
    df["y_gb_is_indeterminate"] = (gb_states == STATE_INDETERMINATE).astype(int)
    # Conservative guard-band target: treat INDETERMINATE as positive (clean indicated!)
    df["y_gb_conservative"] = (gb_states != STATE_WITHIN).astype(int)
    return df


def generate_datasets(
    n_indomain_inserts: int = 60,
    n_shifted_inserts: int = 30,
    corners_per_insert: int = 20,
    seed: int = DEFAULT_SEED,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Create strictly disjoint in-domain and shifted-OOD cohorts."""
    df_in = _generate_insert_cohort(
        regime="in_domain",
        n_inserts=n_indomain_inserts,
        corners_per_insert=corners_per_insert,
        seed=seed,
        group_prefix="INDOM",
    )
    df_sh = _generate_insert_cohort(
        regime="shifted_ood",
        n_inserts=n_shifted_inserts,
        corners_per_insert=corners_per_insert,
        seed=seed + 10_000,
        group_prefix="SHIFT",
    )
    # Hard leakage assertion: disjoint base groups and corner IDs
    assert set(df_in["base_group"]).isdisjoint(set(df_sh["base_group"]))
    assert set(df_in["corner_id"]).isdisjoint(set(df_sh["corner_id"]))
    return df_in, df_sh


# ---------------------------------------------------------------------------
# Statistical & evaluation metrics
# ---------------------------------------------------------------------------
def clopper_pearson_ci(k: int, n: int, alpha: float = 0.05) -> Tuple[float, float]:
    """Exact two-sided (1 - alpha) Clopper-Pearson binomial CI for k / n."""
    if n <= 0:
        return (float("nan"), float("nan"))
    if k < 0 or k > n:
        raise ValueError(f"Require 0 <= k <= n, got k={k}, n={n}")
    lo = 0.0 if k == 0 else float(stats.beta.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return (lo, hi)


def calibration_slope_intercept(
    y_true: np.ndarray, p_pred: np.ndarray
) -> Tuple[Optional[float], Optional[float]]:
    """Logistic recalibration: logit(P(y=1)) = intercept + slope * logit(p_pred)."""
    y = np.asarray(y_true, dtype=int)
    p = np.clip(np.asarray(p_pred, dtype=float), 1e-6, 1.0 - 1e-6)
    if np.unique(y).size < 2 or np.std(p) < 1e-8:
        return (None, None)
    logits = np.log(p / (1.0 - p)).reshape(-1, 1)
    lr = LogisticRegression(alpha=1e-6, solver="lbfgs", max_iter=500)
    lr.fit(logits, y)
    return (float(lr.coef_[0, 0]), float(lr.intercept_[0]))


def decision_cost(y_true: np.ndarray, y_pred: np.ndarray, fn_fp_ratio: float) -> float:
    """Normalized expected decision cost per corner in FP-cost units: (FP + r*FN) / N."""
    y = np.asarray(y_true, dtype=int)
    yh = np.asarray(y_pred, dtype=int)
    fp = float(np.sum((yh == 1) & (y == 0)))
    fn = float(np.sum((yh == 0) & (y == 1)))
    return (fp + fn_fp_ratio * fn) / max(len(y), 1)


def compute_binary_metrics(
    y_true: np.ndarray,
    p_pred: np.ndarray,
    threshold: float = 0.5,
    y_pred_override: Optional[np.ndarray] = None,
) -> Dict[str, Any]:
    """Compute complete classification, uncertainty, calibration, and cost metrics."""
    y = np.asarray(y_true, dtype=int)
    p = np.clip(np.asarray(p_pred, dtype=float), 0.0, 1.0)
    if y_pred_override is not None:
        yh = np.asarray(y_pred_override, dtype=int)
    else:
        yh = (p >= threshold).astype(int)

    tp = int(np.sum((yh == 1) & (y == 1)))
    fn = int(np.sum((yh == 0) & (y == 1)))
    fp = int(np.sum((yh == 1) & (y == 0)))
    tn = int(np.sum((yh == 0) & (y == 0)))
    n_pos = tp + fn
    n_neg = fp + tn

    sens = tp / n_pos if n_pos > 0 else float("nan")
    spec = tn / n_neg if n_neg > 0 else float("nan")
    prec = tp / (tp + fp) if (tp + fp) > 0 else float("nan")
    npv = tn / (tn + fn) if (tn + fn) > 0 else float("nan")
    fnr = fn / n_pos if n_pos > 0 else float("nan")
    cp_lo, cp_hi = clopper_pearson_ci(tp, n_pos, alpha=0.05)

    if np.unique(y).size >= 2 and np.std(p) >= 1e-12:
        auc = float(roc_auc_score(y, p))
    else:
        auc = 0.5

    brier = float(brier_score_loss(y, p))
    ece = float(expected_calibration_error(y, p, n_bins=10))
    cal_slope, cal_int = calibration_slope_intercept(y, p)

    # Decision cost at given threshold AND at Bayes-optimal threshold 1/(1+r)
    costs_at_thr = {f"{int(r)}:1": round(decision_cost(y, yh, r), 4) for r in COST_RATIOS}
    costs_bayes = {
        f"{int(r)}:1": round(decision_cost(y, (p >= (1.0 / (1.0 + r))).astype(int), r), 4)
        for r in COST_RATIOS
    }

    def _r(val: Optional[float]) -> Optional[float]:
        if val is None or (isinstance(val, float) and math.isnan(val)):
            return None
        return round(float(val), 4)

    return {
        "n": int(len(y)),
        "n_pos": n_pos,
        "n_neg": n_neg,
        "tp": tp,
        "fn": fn,
        "fp": fp,
        "tn": tn,
        "threshold": round(float(threshold), 4),
        "clean_rate": _r(float(np.mean(yh))),
        "roc_auc": _r(auc),
        "sensitivity": _r(sens),
        "sens_cp95_lo": _r(cp_lo),
        "sens_cp95_hi": _r(cp_hi),
        "specificity": _r(spec),
        "precision": _r(prec),
        "npv": _r(npv),
        "fnr": _r(fnr),
        "brier": _r(brier),
        "ece": _r(ece),
        "cal_slope": _r(cal_slope),
        "cal_intercept": _r(cal_int),
        "cost_at_thr": costs_at_thr,
        "cost_bayes_opt": costs_bayes,
    }


def compute_risk_coverage_curve(
    y_true: np.ndarray,
    p_pred: np.ndarray,
    base_thr: float = 0.2,
    margins: Optional[Sequence[float]] = None,
) -> List[Dict[str, float]]:
    """Risk-coverage curve with State 3 abstention routing uncertain cases to cleaning.

    For margin m >= 0:
      - p >= base_thr + m  => State 1 (clean)
      - p <= base_thr - m  => State 2 (no-clean)
      - otherwise          => State 3 (abstain -> routed to conservative clean!)
    """
    y = np.asarray(y_true, dtype=int)
    p = np.asarray(p_pred, dtype=float)
    n = len(y)
    n_pos = int(np.sum(y == 1))
    if margins is None:
        margins = np.linspace(0.0, 0.50, 26)
    rows: List[Dict[str, float]] = []
    for m in margins:
        lo = base_thr - float(m)
        hi = base_thr + float(m)
        call_clean = p >= hi
        call_skip = p <= lo
        abstain = ~(call_clean | call_skip)

        decided = ~abstain
        coverage = float(np.mean(decided))
        abstain_rate = float(np.mean(abstain))
        skip_rate = float(np.mean(call_skip))
        clean_burden = float(np.mean(call_clean | abstain))

        fn_total = int(np.sum(call_skip & (y == 1)))
        pos_decided = int(np.sum(decided & (y == 1)))
        effective_fnr = fn_total / n_pos if n_pos > 0 else 0.0
        selective_fnr = fn_total / pos_decided if pos_decided > 0 else 0.0
        cost_10 = decision_cost(y, (call_clean | abstain).astype(int), 10.0)

        rows.append(
            {
                "margin": round(float(m), 4),
                "lo": round(max(0.0, lo), 4),
                "hi": round(min(1.0, hi), 4),
                "coverage": round(coverage, 4),
                "abstain_rate": round(abstain_rate, 4),
                "skip_rate": round(skip_rate, 4),
                "clean_burden": round(clean_burden, 4),
                "selective_fnr": round(selective_fnr, 4),
                "effective_fnr": round(effective_fnr, 4),
                "cost_10_to_1": round(cost_10, 4),
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Baseline threshold sweep & model zoo
# ---------------------------------------------------------------------------
def _fit_1d_cost_threshold(
    values: np.ndarray, y: np.ndarray, fn_fp_ratio: float = 10.0
) -> float:
    """Find threshold t on a 1D risk score minimizing asymmetric cost (FP + r*FN)/N."""
    qs = np.unique(np.quantile(values, np.linspace(0.0, 1.0, 81)))
    best_t = float(qs[0])
    best_c = float("inf")
    for t in qs:
        yh = (values >= t).astype(int)
        c = decision_cost(y, yh, fn_fp_ratio)
        if c < best_c:
            best_c = c
            best_t = float(t)
    return best_t


class AlwaysCleanModel:
    """Baselines (a) and (b): always clean / retain conservative inspection protocol."""

    def fit(self, X: np.ndarray, y: np.ndarray, groups: Optional[np.ndarray] = None) -> "AlwaysCleanModel":
        self.base_rate_ = float(np.mean(y))
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        n = len(X)
        # Emit calibrated-free degenerate 1.0 probability (always trigger cleaning)
        p1 = np.ones(n, dtype=float)
        return np.column_stack([1.0 - p1, p1])


class Threshold1DModel:
    """1D threshold baseline mapping score relative to training cost-optimal threshold."""

    def __init__(self, col_idx: int, fn_fp_ratio: float = 10.0) -> None:
        self.col_idx = col_idx
        self.fn_fp_ratio = fn_fp_ratio
        self.threshold_ = 0.0
        self.scale_ = 1.0

    def fit(self, X: np.ndarray, y: np.ndarray, groups: Optional[np.ndarray] = None) -> "Threshold1DModel":
        vals = X[:, self.col_idx]
        self.threshold_ = _fit_1d_cost_threshold(vals, y, self.fn_fp_ratio)
        # Fit monotonic logistic score strictly for ROC/Brier comparability (no label leakage)
        if np.unique(y).size < 2:
            self.const_prob_ = float(np.mean(y))
            self.lr_ = None
        else:
            self.const_prob_ = None
            self.lr_ = Pipeline([("sc", StandardScaler()), ("lr", LogisticRegression(alpha=1.0))])
            self.lr_.fit(vals.reshape(-1, 1), y)
        return self

    def predict_hard(self, X: np.ndarray) -> np.ndarray:
        return (X[:, self.col_idx] >= self.threshold_).astype(int)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.lr_ is None:
            p1 = np.full(len(X), self.const_prob_, dtype=float)
            return np.column_stack([1.0 - p1, p1])
        return self.lr_.predict_proba(X[:, self.col_idx].reshape(-1, 1))


class SingleFeatureLogReg:
    """Baseline (e): single-predictor regularized logistic regression."""

    def __init__(self, col_idx: int, alpha: float = 1.0) -> None:
        self.col_idx = col_idx
        self.alpha = alpha

    def fit(self, X: np.ndarray, y: np.ndarray, groups: Optional[np.ndarray] = None) -> "SingleFeatureLogReg":
        if np.unique(y).size < 2:
            self.const_prob_ = float(np.mean(y))
            self.pipe_ = None
        else:
            self.const_prob_ = None
            self.pipe_ = Pipeline(
                [("sc", StandardScaler()), ("lr", LogisticRegression(alpha=self.alpha, max_iter=500))]
            )
            self.pipe_.fit(X[:, self.col_idx].reshape(-1, 1), y)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.pipe_ is None:
            p1 = np.full(len(X), self.const_prob_, dtype=float)
            return np.column_stack([1.0 - p1, p1])
        return self.pipe_.predict_proba(X[:, self.col_idx].reshape(-1, 1))


class GroupCalibratedClassifier:
    """CalibratedClassifierCV wrapper using strictly group-aware inner CV folds."""

    def __init__(self, base_estimator: Any, n_splits: int = 3, method: str = "sigmoid") -> None:
        self.base_estimator = base_estimator
        self.n_splits = n_splits
        self.method = method

    def fit(self, X: np.ndarray, y: np.ndarray, groups: np.ndarray) -> "GroupCalibratedClassifier":
        if np.unique(y).size < 2 or len(np.unique(groups)) < self.n_splits:
            self.const_prob_ = float(np.mean(y))
            self.cal_ = None
            return self
        gkf = GroupKFold(n_splits=self.n_splits)
        cv_splits = list(gkf.split(X, y, groups=groups))
        # Verify zero group overlap inside calibration splits
        for tr, va in cv_splits:
            assert set(groups[tr]).isdisjoint(set(groups[va]))
            if np.unique(y[tr]).size < 2:
                self.const_prob_ = float(np.mean(y))
                self.cal_ = None
                return self
        self.const_prob_ = None
        self.cal_ = CalibratedClassifierCV(
            estimator=clone(self.base_estimator),
            method=self.method,
            cv=cv_splits,
        )
        self.cal_.fit(X, y)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.cal_ is None:
            p1 = np.full(len(X), self.const_prob_, dtype=float)
            return np.column_stack([1.0 - p1, p1])
        return self.cal_.predict_proba(X)


def build_model_specs(seed: int = DEFAULT_SEED) -> List[Tuple[str, str, Callable[[], Any], bool]]:
    """Ordered model list: baselines FIRST, then lightweight CPU models.

    Tuple: (key, display_name, factory, is_baseline)
    """
    area_idx = OBSERVABLE_FEATURES.index("deposit_area_fraction")
    cont_idx = OBSERVABLE_FEATURES.index("boundary_intersection_length_um")

    return [
        # --- Baselines FIRST ---
        ("always_clean", "(a) Always-clean baseline", lambda: AlwaysCleanModel(), True),
        ("conservative_sop", "(b) Conservative existing practice", lambda: AlwaysCleanModel(), True),
        ("area_thresh_10to1", "(c) Area-frac threshold (10:1)", lambda: Threshold1DModel(area_idx, 10.0), True),
        ("contact_thresh_10to1", "(d) Contact-len threshold (10:1)", lambda: Threshold1DModel(cont_idx, 10.0), True),
        ("logreg_area", "(e1) Single-pred LogReg (area)", lambda: SingleFeatureLogReg(area_idx), True),
        ("logreg_contact", "(e2) Single-pred LogReg (contact)", lambda: SingleFeatureLogReg(cont_idx), True),
        # --- Lightweight CPU models ---
        (
            "l2_logreg",
            "(f) Regularized LogReg (L2)",
            lambda: Pipeline(
                [
                    ("sc", StandardScaler()),
                    ("lr", LogisticRegression(alpha=2.0, max_iter=500, random_state=seed)),
                ]
            ),
            False,
        ),
        (
            "tree_d3",
            "(g) Decision Tree (depth<=3)",
            lambda: DecisionTreeClassifier(max_depth=3, min_samples_leaf=20, random_state=seed),
            False,
        ),
        (
            "rf_shallow",
            "(h) Random Forest (shallow, d=4)",
            lambda: RandomForestClassifier(
                n_estimators=150, max_depth=4, min_samples_leaf=12, random_state=seed, n_jobs=1
            ),
            False,
        ),
        (
            "hist_gbm",
            "(i) HistGradientBoosting (d=3)",
            lambda: HistGradientBoostingClassifier(
                max_depth=3,
                max_iter=120,
                learning_rate=0.05,
                min_samples_leaf=20,
                l2_regularization=1.0,
                random_state=seed,
            ),
            False,
        ),
        (
            "calibrated_hgb",
            "(j) Calibrated HGB (GroupCV sigm.)",
            lambda: GroupCalibratedClassifier(
                HistGradientBoostingClassifier(
                    max_depth=3,
                    max_iter=120,
                    learning_rate=0.05,
                    min_samples_leaf=20,
                    l2_regularization=1.0,
                    random_state=seed,
                ),
                n_splits=3,
                method="sigmoid",
            ),
            False,
        ),
    ]


# ---------------------------------------------------------------------------
# 5-State Safe Operational Wrapper (v3/design/blocker_D_safe_rule.md)
# ---------------------------------------------------------------------------
@dataclass
class SpecimenContext:
    """Domain, technical, and readability metadata accompanying one uncleaned corner."""

    features: Dict[str, Any]
    alloy_family: str = "Ti6Al4V_ref"
    carbide_grade: str = "K10_uncoated_ref"
    wear_mode: str = "regular_flank"
    n_readable_stations: int = 11
    manifest_ok: bool = True
    calibration_ok: bool = True
    focus_ok: bool = True
    datum_ok: bool = True
    removal_protocol_ok: bool = True
    dual_grader_agree: bool = True
    contact_within_guard_band: bool = False
    w_obs_um: Optional[float] = None


class SafeCleaningRuleWrapper:
    """Implements the 5 operational rule states from `v3/design/blocker_D_safe_rule.md`.

    CRITICAL SAFETY INVARIANT:
      State 2 (`cleaning_not_indicated_validated`) is returned ONLY when ALL hold:
        1. `model_validated == True` (default is False for E13 exploratory!)
        2. Technical checks pass (manifest, calibration, focus, datum, removal)
        3. In-domain checks pass (alloy, grade, wear mode, wear width <= max_w_um)
        4. Readability checks pass (11/11 stations, dual grader agreement, finite features)
        5. Zero deposit contact with q_j/p_j guard band
        6. Model prediction executes cleanly and lies strictly below `p_skip_max`
        7. Uncleaned wear width is NOT within `+-u_single_um` of 300 um replacement limit.
      EVERY failure, NaN, Inf, exception, OOD flag, or uncertainty routes to a
      conservative state (States 1, 3, 4, or 5) — NEVER to `cleaning_not_indicated_validated`.
    """

    FEATURE_BOUNDS: Dict[str, Tuple[float, float]] = {
        "deposit_area_fraction": (0.0, 1.0),
        "boundary_intersection_length_um": (0.0, 1e5),
        "n_obscured_stations": (0.0, 11.0),
        "dist_from_cutting_edge_clipped_um": (0.0, 1e4),
        "min_dist_to_qj_clipped_um": (0.0, 1e4),
        "log_deposit_aspect_ratio": (0.0, 20.0),
        "touches_boundary": (0.0, 1.0),
        "mean_opacity": (0.0, 1.0),
        "w_obs_uncleaned_um": (0.0, 1e4),
    }

    def __init__(
        self,
        model: Any,
        feature_names: Sequence[str] = OBSERVABLE_FEATURES,
        *,
        model_validated: bool = False,
        allowed_alloys: Sequence[str] = ("Ti6Al4V_ref",),
        allowed_grades: Sequence[str] = ("K10_uncoated_ref",),
        allowed_wear_modes: Sequence[str] = ("regular_flank",),
        min_w_um: float = 50.0,
        max_w_um: float = 450.0,
        u_single_um: float = 12.0,
        p_skip_max: float = 0.08,
        p_clean_min: float = 0.25,
    ) -> None:
        self.model = model
        self.feature_names = tuple(feature_names)
        self.model_validated = model_validated is True
        self.allowed_alloys = set(allowed_alloys)
        self.allowed_grades = set(allowed_grades)
        self.allowed_wear_modes = set(allowed_wear_modes)
        self.min_w_um = float(min_w_um)
        self.max_w_um = float(max_w_um)
        self.u_single_um = float(u_single_um)
        self.p_skip_max = float(p_skip_max)
        self.p_clean_min = float(p_clean_min)
        if not (
            all(
                math.isfinite(x)
                for x in (
                    self.min_w_um,
                    self.max_w_um,
                    self.u_single_um,
                    self.p_skip_max,
                    self.p_clean_min,
                )
            )
            and 0.0 <= self.min_w_um < self.max_w_um
            and self.u_single_um >= 0.0
            and 0.0 <= self.p_skip_max < self.p_clean_min <= 1.0
        ):
            raise ValueError("Invalid SafeCleaningRuleWrapper thresholds")

    @staticmethod
    def _strict_real(val: Any) -> Optional[float]:
        """Accept finite real numbers only; reject bool, complex, str, and None."""
        if val is None or isinstance(val, (bool, np.bool_, complex, np.complexfloating, str)):
            return None
        if not isinstance(val, (int, float, np.integer, np.floating)):
            return None
        fval = float(val)
        return fval if math.isfinite(fval) else None

    def _result(self, state: str, reason: str, prob: Optional[float] = None) -> Dict[str, Any]:
        return {
            "state": state,
            "action": SAFE_ACTION_BY_STATE[state],
            "skip_cleaning_permitted": (state == RULE_STATE_NO_CLEAN),
            "p_interference": (None if prob is None else round(float(prob), 4)),
            "reason": reason,
        }

    def evaluate(self, ctx: SpecimenContext) -> Dict[str, Any]:
        # Gate 0: Technical integrity (State 5) — require exact boolean True
        if not isinstance(ctx.features, dict):
            return self._result(RULE_STATE_TECH_FAIL, "malformed_features_mapping")
        failed = [
            k
            for k, ok in (
                ("manifest", ctx.manifest_ok),
                ("calibration", ctx.calibration_ok),
                ("focus", ctx.focus_ok),
                ("datum", ctx.datum_ok),
                ("removal_protocol", ctx.removal_protocol_ok),
            )
            if ok is not True
        ]
        if failed:
            return self._result(RULE_STATE_TECH_FAIL, f"technical_gate_failed:{','.join(failed)}")

        # Parse & strictly validate observable features (invalid/NaN/Inf/OOB -> State 5)
        vec: List[float] = []
        parsed: Dict[str, float] = {}
        for fn in self.feature_names:
            if fn not in ctx.features:
                return self._result(RULE_STATE_TECH_FAIL, f"missing_feature:{fn}")
            fval = self._strict_real(ctx.features.get(fn))
            if fval is None:
                return self._result(RULE_STATE_TECH_FAIL, f"invalid_feature:{fn}")
            lo, hi = self.FEATURE_BOUNDS.get(fn, (-math.inf, math.inf))
            if not (lo <= fval <= hi):
                return self._result(RULE_STATE_TECH_FAIL, f"out_of_range_feature:{fn}")
            parsed[fn] = fval
            vec.append(fval)

        # Validate w_obs and reject conflicts with features['w_obs_uncleaned_um']
        w_feat_raw = ctx.features.get("w_obs_uncleaned_um", None)
        w_feat = self._strict_real(w_feat_raw) if w_feat_raw is not None else None
        if w_feat_raw is not None and w_feat is None:
            return self._result(RULE_STATE_TECH_FAIL, "invalid_w_obs_feature")
        if ctx.w_obs_um is not None:
            w_obs_f = self._strict_real(ctx.w_obs_um)
            if w_obs_f is None:
                return self._result(RULE_STATE_TECH_FAIL, "missing_or_invalid_w_obs")
            if w_feat is not None and abs(w_obs_f - w_feat) > 1e-6:
                return self._result(RULE_STATE_TECH_FAIL, "conflicting_w_obs_fields")
        elif w_feat is not None:
            w_obs_f = w_feat
        else:
            return self._result(RULE_STATE_TECH_FAIL, "missing_or_invalid_w_obs")

        # Gate 0b: Domain / OOD check (State 4)
        ood_reasons: List[str] = []
        if ctx.alloy_family not in self.allowed_alloys:
            ood_reasons.append(f"alloy:{ctx.alloy_family}")
        if ctx.carbide_grade not in self.allowed_grades:
            ood_reasons.append(f"grade:{ctx.carbide_grade}")
        if ctx.wear_mode not in self.allowed_wear_modes:
            ood_reasons.append(f"wear_mode:{ctx.wear_mode}")
        if w_obs_f < self.min_w_um or w_obs_f > self.max_w_um:
            ood_reasons.append(f"w_obs_out_of_range:{w_obs_f:.1f}")
        if ood_reasons:
            return self._result(RULE_STATE_OOD, f"ood:{','.join(ood_reasons)}")

        # Gate 1: Readability & exact boolean grader agreement (State 3)
        if (
            isinstance(ctx.n_readable_stations, (bool, np.bool_))
            or not isinstance(ctx.n_readable_stations, (int, np.integer))
            or int(ctx.n_readable_stations) != 11
        ):
            return self._result(
                RULE_STATE_UNCERTAIN, f"unreadable_stations:{ctx.n_readable_stations}/11"
            )
        if ctx.dual_grader_agree is not True:
            return self._result(RULE_STATE_UNCERTAIN, "dual_grader_disagreement")

        # Validate auxiliary contact keys even if omitted from custom feature_names
        for aux_key in ("boundary_intersection_length_um", "touches_boundary", "n_obscured_stations", "min_dist_to_qj_clipped_um"):
            if aux_key in ctx.features and aux_key not in parsed:
                aux_val = self._strict_real(ctx.features.get(aux_key))
                if aux_val is None:
                    return self._result(RULE_STATE_TECH_FAIL, f"invalid_feature:{aux_key}")
                lo, hi = self.FEATURE_BOUNDS.get(aux_key, (-math.inf, math.inf))
                if not (lo <= aux_val <= hi):
                    return self._result(RULE_STATE_TECH_FAIL, f"out_of_range_feature:{aux_key}")
                parsed[aux_key] = aux_val

        # Hard physical safety check: if model is NOT independently validated,
        # NEVER permit skipping cleaning!
        if self.model_validated is not True:
            return self._result(RULE_STATE_UNCERTAIN, "no_independently_validated_rule")

        # Gate 2: Run probabilistic model inside fault-isolation try/except
        try:
            X = np.asarray([vec], dtype=float)
            proba = float(self.model.predict_proba(X)[0, 1])
        except Exception as exc:
            return self._result(RULE_STATE_TECH_FAIL, f"model_exception:{type(exc).__name__}")

        if not math.isfinite(proba) or proba < 0.0 or proba > 1.0:
            return self._result(RULE_STATE_TECH_FAIL, "invalid_model_probability")

        # Gate 3: Require ALL boundary-contact cues to be clean + guard-band (State 1)
        contact_len = parsed.get("boundary_intersection_length_um", 0.0)
        touches = parsed.get("touches_boundary", 0.0)
        obscured = parsed.get("n_obscured_stations", 0.0)
        min_dist_qj = parsed.get("min_dist_to_qj_clipped_um", 1.0)
        if (
            contact_len > 0.0
            or touches > 0.0
            or obscured > 0.0
            or min_dist_qj <= 0.0
            or (ctx.contact_within_guard_band is not False)
        ):
            return self._result(RULE_STATE_CLEAN, "deposit_contacts_boundary_or_guardband", proba)

        if abs(w_obs_f - REPLACEMENT_LIMIT_UM) <= self.u_single_um:
            return self._result(RULE_STATE_CLEAN, "near_300um_replacement_limit", proba)

        # Gate 4: Guard-band decision on probability
        if proba >= self.p_clean_min:
            return self._result(RULE_STATE_CLEAN, "high_predicted_interference_risk", proba)
        if proba > self.p_skip_max:
            return self._result(RULE_STATE_UNCERTAIN, "probability_in_guard_band", proba)

        return self._result(RULE_STATE_NO_CLEAN, "validated_in_domain_low_risk", proba)


# ---------------------------------------------------------------------------
# Experiment runners
# ---------------------------------------------------------------------------
def _fit_and_predict_oof(
    df_in: pd.DataFrame,
    df_sh: pd.DataFrame,
    target_col: str,
    model_specs: List[Tuple[str, str, Callable[[], Any], bool]],
    sample_weight_col: Optional[str] = None,
    subset_mask_col: Optional[str] = None,
) -> Dict[str, Any]:
    """Run strict GroupKFold OOF evaluation on in-domain + full-fit eval on shifted OOD."""
    X_in = df_in[list(OBSERVABLE_FEATURES)].to_numpy(dtype=float)
    X_sh = df_sh[list(OBSERVABLE_FEATURES)].to_numpy(dtype=float)
    y_train_all = df_in[target_col].to_numpy(dtype=int)
    y_true_in = df_in["y_latent"].to_numpy(dtype=int)
    y_true_sh = df_sh["y_latent"].to_numpy(dtype=int)
    y_naive_in = df_in["y_naive_obs"].to_numpy(dtype=int)
    y_naive_sh = df_sh["y_naive_obs"].to_numpy(dtype=int)
    groups = df_in["base_group"].to_numpy()

    gkf = GroupKFold(n_splits=N_FOLDS)
    splits = list(gkf.split(X_in, y_true_in, groups=groups))
    # Explicit leakage guard on every fold
    for fold_idx, (tr, va) in enumerate(splits):
        overlap = set(groups[tr]).intersection(set(groups[va]))
        assert len(overlap) == 0, f"Leakage in fold {fold_idx}: {overlap}"

    results: Dict[str, Any] = {}
    oof_probs: Dict[str, np.ndarray] = {}
    sh_probs: Dict[str, np.ndarray] = {}
    fitted_full_models: Dict[str, Any] = {}

    for key, label, factory, is_baseline in model_specs:
        oof_p = np.zeros(len(df_in), dtype=float)
        oof_hard = np.zeros(len(df_in), dtype=int)
        use_hard = False

        for tr, va in splits:
            if subset_mask_col is not None:
                tr_keep = df_in.iloc[tr][subset_mask_col].to_numpy(dtype=bool)
                tr_eff = tr[tr_keep]
            else:
                tr_eff = tr
            model = factory()
            if isinstance(model, GroupCalibratedClassifier):
                model.fit(X_in[tr_eff], y_train_all[tr_eff], groups=groups[tr_eff])
            elif np.unique(y_train_all[tr_eff]).size < 2:
                # Tiny/degenerate subset fallback (never crashes; predicts constant class prior)
                model = AlwaysCleanModel()
                model.base_rate_ = float(np.mean(y_train_all[tr_eff])) if len(tr_eff) else 0.5
                p_const = model.base_rate_
                oof_p[va] = p_const
                if use_hard:
                    oof_hard[va] = int(p_const >= 0.5)
                continue
            elif sample_weight_col is not None and not isinstance(model, (AlwaysCleanModel, Threshold1DModel)):
                # Support soft-label weighting only if estimator accepts sample_weight
                try:
                    sw = df_in.iloc[tr_eff][sample_weight_col].to_numpy(dtype=float)
                    if isinstance(model, Pipeline):
                        last_name = model.steps[-1][0]
                        model.fit(X_in[tr_eff], y_train_all[tr_eff], **{f"{last_name}__sample_weight": sw})
                    else:
                        model.fit(X_in[tr_eff], y_train_all[tr_eff], sample_weight=sw)
                except TypeError:
                    model.fit(X_in[tr_eff], y_train_all[tr_eff])
            else:
                model.fit(X_in[tr_eff], y_train_all[tr_eff])

            oof_p[va] = model.predict_proba(X_in[va])[:, 1]
            if isinstance(model, Threshold1DModel):
                oof_hard[va] = model.predict_hard(X_in[va])
                use_hard = True

        # Fit on all in-domain data to evaluate out-of-distribution shifted cohort
        full_mask = (
            df_in[subset_mask_col].to_numpy(dtype=bool)
            if subset_mask_col is not None
            else np.ones(len(df_in), dtype=bool)
        )
        full_model = factory()
        if isinstance(full_model, GroupCalibratedClassifier):
            full_model.fit(X_in[full_mask], y_train_all[full_mask], groups=groups[full_mask])
        elif np.unique(y_train_all[full_mask]).size < 2:
            full_model = AlwaysCleanModel()
            full_model.base_rate_ = float(np.mean(y_train_all[full_mask])) if full_mask.any() else 0.5
            sh_p = np.full(len(df_sh), full_model.base_rate_, dtype=float)
            sh_hard = None
        else:
            full_model.fit(X_in[full_mask], y_train_all[full_mask])

        if np.unique(y_train_all[full_mask]).size >= 2 or isinstance(full_model, GroupCalibratedClassifier):
            sh_p = full_model.predict_proba(X_sh)[:, 1]
            sh_hard = full_model.predict_hard(X_sh) if isinstance(full_model, Threshold1DModel) else None

        # Choose operating threshold: always-clean uses 0.5 (all 1.0); 1D uses fitted threshold; others use 0.5 & report Bayes-opt
        in_metrics = compute_binary_metrics(
            y_true_in, oof_p, threshold=0.5, y_pred_override=(oof_hard if use_hard else None)
        )
        sh_metrics = compute_binary_metrics(
            y_true_sh, sh_p, threshold=0.5, y_pred_override=sh_hard
        )
        # Also evaluate illusion metric (scored against naive noisy labels!)
        in_vs_naive = compute_binary_metrics(
            y_naive_in, oof_p, threshold=0.5, y_pred_override=(oof_hard if use_hard else None)
        )
        sh_vs_naive = compute_binary_metrics(
            y_naive_sh, sh_p, threshold=0.5, y_pred_override=sh_hard
        )

        # Bayes-optimal threshold metrics at 10:1 FN:FP ratio (thr = 1/11 = 0.0909)
        thr_10 = 1.0 / 11.0
        in_10 = compute_binary_metrics(
            y_true_in, oof_p, threshold=thr_10, y_pred_override=(oof_hard if use_hard else None)
        )
        sh_10 = compute_binary_metrics(
            y_true_sh, sh_p, threshold=thr_10, y_pred_override=sh_hard
        )

        results[key] = {
            "label": label,
            "is_baseline": is_baseline,
            "in_domain_true": in_metrics,
            "shifted_true": sh_metrics,
            "in_domain_10to1": in_10,
            "shifted_10to1": sh_10,
            "in_domain_vs_naive_illusion": {
                "roc_auc": in_vs_naive["roc_auc"],
                "sensitivity": in_vs_naive["sensitivity"],
                "fnr": in_vs_naive["fnr"],
                "brier": in_vs_naive["brier"],
            },
            "shifted_vs_naive_illusion": {
                "roc_auc": sh_vs_naive["roc_auc"],
                "sensitivity": sh_vs_naive["sensitivity"],
                "fnr": sh_vs_naive["fnr"],
                "brier": sh_vs_naive["brier"],
            },
        }
        oof_probs[key] = oof_p
        sh_probs[key] = sh_p
        fitted_full_models[key] = full_model

    return {
        "metrics": results,
        "oof_probs": oof_probs,
        "sh_probs": sh_probs,
        "full_models": fitted_full_models,
    }


def run_label_regime_comparison(
    df_in: pd.DataFrame, df_sh: pd.DataFrame, seed: int = DEFAULT_SEED
) -> Dict[str, Any]:
    """Compare training on latent_true vs naive_obs vs guard-band definitive-only vs conservative vs EB-soft."""
    # Compute empirical-Bayes posterior probability from observed delta_w_obs_um
    dx_in = df_in["delta_w_obs_um"].to_numpy()
    sig_med = float(np.median(df_in["u_obs_um"]))
    p_eb, mu0_hat, tau_hat = eb_posterior_prob_significant(dx_in, sigma_obs=sig_med, delta_um=DELTA_UM)
    df_in = df_in.copy()
    df_in["eb_p_sig"] = p_eb
    df_in["y_eb_bin"] = (p_eb >= 0.5).astype(int)
    df_in["is_gb_definitive"] = (df_in["y_gb_state"] != STATE_INDETERMINATE).astype(bool)

    # Report label corruption audit on in-domain and shifted cohorts
    def _label_audit(df: pd.DataFrame) -> Dict[str, Any]:
        y_t = df["y_latent"].to_numpy(dtype=int)
        y_n = df["y_naive_obs"].to_numpy(dtype=int)
        gb = df["y_gb_state"].to_numpy(dtype=int)
        def_mask = gb != STATE_INDETERMINATE
        return {
            "n": int(len(df)),
            "true_prev": round(float(np.mean(y_t)), 4),
            "naive_prev": round(float(np.mean(y_n)), 4),
            "naive_fp_rate": round(float(np.sum((y_n == 1) & (y_t == 0)) / max(np.sum(y_t == 0), 1)), 4),
            "naive_fn_rate": round(float(np.sum((y_n == 0) & (y_t == 1)) / max(np.sum(y_t == 1), 1)), 4),
            "gb_within_rate": round(float(np.mean(gb == STATE_WITHIN)), 4),
            "gb_indet_rate": round(float(np.mean(gb == STATE_INDETERMINATE)), 4),
            "gb_sig_rate": round(float(np.mean(gb == STATE_SIGNIFICANT)), 4),
            "gb_definitive_prev": round(float(np.mean(y_t[def_mask])), 4) if def_mask.any() else None,
            "gb_drop_sel_bias_pp": (
                round(100.0 * (float(np.mean(y_t[def_mask])) - float(np.mean(y_t))), 2)
                if def_mask.any()
                else None
            ),
            "gb_definitive_fn_rate": (
                round(float(np.sum((gb == STATE_WITHIN) & (y_t == 1)) / max(np.sum(y_t == 1), 1)), 4)
            ),
            "gb_definitive_fp_rate": (
                round(float(np.sum((gb == STATE_SIGNIFICANT) & (y_t == 0)) / max(np.sum(y_t == 0), 1)), 4)
            ),
        }

    # Test L2 LogReg and Calibrated HGB under 4 training label regimes
    short_specs = [
        s for s in build_model_specs(seed) if s[0] in ("l2_logreg", "calibrated_hgb")
    ]
    regimes = [
        ("latent_true", "y_latent", None),
        ("naive_obs", "y_naive_obs", None),
        ("gb_definitive_only", "y_gb_conservative", "is_gb_definitive"),
        ("gb_conservative", "y_gb_conservative", None),
        ("eb_denoised", "y_eb_bin", None),
    ]
    comparison: Dict[str, Any] = {}
    for rname, tcol, mask_col in regimes:
        out = _fit_and_predict_oof(
            df_in, df_sh, target_col=tcol, model_specs=short_specs, subset_mask_col=mask_col
        )
        comparison[rname] = {
            mk: {
                "in_domain_true": mv["in_domain_true"],
                "shifted_true": mv["shifted_true"],
                "in_domain_vs_naive_illusion": mv["in_domain_vs_naive_illusion"],
            }
            for mk, mv in out["metrics"].items()
        }

    return {
        "eb_prior": {"mu0_hat": round(mu0_hat, 3), "tau_hat": round(tau_hat, 3), "sigma_obs_median": round(sig_med, 3)},
        "label_audit_in_domain": _label_audit(df_in),
        "label_audit_shifted": _label_audit(df_sh),
        "training_regime_comparison": comparison,
    }


def run_wrapper_safety_audit(
    df_in: pd.DataFrame, df_sh: pd.DataFrame, model: Any
) -> Dict[str, Any]:
    """Audit the 5-state safe operational wrapper on real-ish & adversarial failure probes."""
    def _ctx_from_row(row: pd.Series) -> SpecimenContext:
        feats = {k: float(row[k]) for k in OBSERVABLE_FEATURES}
        return SpecimenContext(
            features=feats,
            alloy_family=str(row["alloy_family"]),
            carbide_grade="K10_uncoated_ref",
            wear_mode=str(row["wear_mode"]),
            n_readable_stations=int(row["n_readable_stations"]),
            w_obs_um=float(row["w_obs_uncleaned_um"]),
        )

    # 1. Default exploratory mode (model_validated=False) on in-domain cohort
    w_unval = SafeCleaningRuleWrapper(model, model_validated=False)
    unval_states = [w_unval.evaluate(_ctx_from_row(r))["state"] for _, r in df_in.iterrows()]
    unval_counts = {s: int(unval_states.count(s)) for s in ALL_RULE_STATES}

    # 2. Hypothetical validated mode (illustration ONLY — NOT claimed validated!)
    w_hyp = SafeCleaningRuleWrapper(model, model_validated=True, p_skip_max=0.08, p_clean_min=0.25)
    in_eval = [w_hyp.evaluate(_ctx_from_row(r)) for _, r in df_in.iterrows()]
    sh_eval = [w_hyp.evaluate(_ctx_from_row(r)) for _, r in df_sh.iterrows()]

    def _summarize(evals: List[Dict[str, Any]], df: pd.DataFrame) -> Dict[str, Any]:
        states = [e["state"] for e in evals]
        counts = {s: int(states.count(s)) for s in ALL_RULE_STATES}
        skip_mask = np.array([s == RULE_STATE_NO_CLEAN for s in states], dtype=bool)
        y_t = df["y_latent"].to_numpy(dtype=int)
        n_skip = int(np.sum(skip_mask))
        n_fn_skip = int(np.sum(skip_mask & (y_t == 1)))
        return {
            "n": int(len(df)),
            "state_counts": counts,
            "n_skip_permitted": n_skip,
            "n_false_negatives_in_skip": n_fn_skip,
            "effective_system_fnr": round(float(n_fn_skip / max(int(np.sum(y_t == 1)), 1)), 4),
        }

    # 3. Adversarial failure / OOD probes (must NEVER emit State 2!)
    base_clean_feats = {
        "deposit_area_fraction": 0.01,
        "boundary_intersection_length_um": 0.0,
        "n_obscured_stations": 0.0,
        "dist_from_cutting_edge_clipped_um": 120.0,
        "min_dist_to_qj_clipped_um": 80.0,
        "log_deposit_aspect_ratio": 0.7,
        "touches_boundary": 0.0,
        "mean_opacity": 0.85,
        "w_obs_uncleaned_um": 200.0,
    }
    probes = [
        ("nan_feature", SpecimenContext({**base_clean_feats, "deposit_area_fraction": float("nan")})),
        ("inf_feature", SpecimenContext({**base_clean_feats, "boundary_intersection_length_um": float("inf")})),
        ("missing_feature", SpecimenContext({k: v for k, v in base_clean_feats.items() if k != "mean_opacity"})),
        ("manifest_fail", SpecimenContext(base_clean_feats, manifest_ok=False)),
        ("calibration_fail", SpecimenContext(base_clean_feats, calibration_ok=False)),
        ("focus_fail", SpecimenContext(base_clean_feats, focus_ok=False)),
        ("datum_fail", SpecimenContext(base_clean_feats, datum_ok=False)),
        ("ood_alloy", SpecimenContext(base_clean_feats, alloy_family="AISI4340")),
        ("ood_grade", SpecimenContext(base_clean_feats, carbide_grade="PVD_TiAlN_new")),
        ("ood_chipping", SpecimenContext(base_clean_feats, wear_mode="chipping")),
        ("ood_wear_high", SpecimenContext(base_clean_feats, w_obs_um=490.0)),
        ("unreadable_stations", SpecimenContext(base_clean_feats, n_readable_stations=9)),
        ("grader_disagree", SpecimenContext(base_clean_feats, dual_grader_agree=False)),
        ("contact_guardband", SpecimenContext(base_clean_feats, contact_within_guard_band=True)),
        ("near_300um_limit", SpecimenContext({**base_clean_feats, "w_obs_uncleaned_um": 296.0}, w_obs_um=296.0)),
    ]
    probe_results = {}
    for pname, ctx in probes:
        res = w_hyp.evaluate(ctx)
        assert res["state"] != RULE_STATE_NO_CLEAN, f"Safety violation on probe {pname}: {res}"
        probe_results[pname] = res

    # Exception probe
    class _BrokenModel:
        def predict_proba(self, X: np.ndarray) -> np.ndarray:
            raise RuntimeError("boom")

    exc_res = SafeCleaningRuleWrapper(_BrokenModel(), model_validated=True).evaluate(
        SpecimenContext(base_clean_feats, w_obs_um=200.0)
    )
    assert exc_res["state"] == RULE_STATE_TECH_FAIL
    probe_results["model_exception"] = exc_res

    return {
        "unvalidated_default_in_domain": unval_counts,
        "unvalidated_skip_count": unval_counts[RULE_STATE_NO_CLEAN],
        "hypothetical_validated_in_domain": _summarize(in_eval, df_in),
        "hypothetical_validated_shifted": _summarize(sh_eval, df_sh),
        "adversarial_probes_all_safe": True,
        "adversarial_probe_results": probe_results,
    }


# ---------------------------------------------------------------------------
# Plotting (PNG + SVG, colorblind-safe, explicitly labeled EXPLORATORY)
# ---------------------------------------------------------------------------
def _style_mpl() -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "legend.frameon": True,
            "legend.framealpha": 0.92,
            "legend.edgecolor": "#d1d5db",
            "savefig.dpi": 180,
        }
    )


def plot_roc_calibration_cost(
    df_in: pd.DataFrame,
    df_sh: pd.DataFrame,
    oof_probs: Dict[str, np.ndarray],
    sh_probs: Dict[str, np.ndarray],
    metrics_dict: Dict[str, Any],
) -> None:
    """Figure 1: ROC, Calibration/Reliability, and Asymmetric Cost-Weighted Comparison."""
    _style_mpl()
    y_in = df_in["y_latent"].to_numpy(dtype=int)
    y_sh = df_sh["y_latent"].to_numpy(dtype=int)

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.8))
    fig.suptitle(
        "E13 (EXPLORATORY — SIMULATION ONLY): ROC, Calibration & Asymmetric Decision Cost",
        fontsize=12,
        fontweight="bold",
        y=1.01,
    )

    # Panel A: ROC curves (solid = in-domain GroupKFold, dashed = shifted OOD)
    ax = axes[0]
    plot_keys = [
        ("logreg_area", "Area-only LogReg", PALETTE["logreg_area"]),
        ("logreg_contact", "Contact-only LogReg", PALETTE["logreg_contact"]),
        ("l2_logreg", "L2 LogReg (multi)", PALETTE["l2_logreg"]),
        ("hist_gbm", "HistGBM (d=3)", PALETTE["hist_gbm"]),
        ("calibrated_hgb", "Calibrated HGB", PALETTE["calibrated"]),
    ]
    for k, name, col in plot_keys:
        fpr, tpr, _ = roc_curve(y_in, oof_probs[k])
        auc_in = metrics_dict[k]["in_domain_true"]["roc_auc"]
        ax.plot(fpr, tpr, color=col, lw=1.9, label=f"{name} ({auc_in:.3f} in)")
        fpr_s, tpr_s, _ = roc_curve(y_sh, sh_probs[k])
        auc_sh = metrics_dict[k]["shifted_true"]["roc_auc"]
        ax.plot(fpr_s, tpr_s, color=col, lw=1.3, ls="--", alpha=0.80, label=f"  └ shift ({auc_sh:.3f})")
    ax.plot([0, 1], [0, 1], color="#9ca3af", lw=1.0, ls=":")
    ax.set_xlabel("False Positive Rate (1 − Specificity)")
    ax.set_ylabel("True Positive Rate (Sensitivity)")
    ax.set_title("A. ROC: In-Domain vs. Shifted OOD")
    ax.legend(fontsize=7.2, loc="lower right", ncol=1)
    ax.grid(alpha=0.22)

    # Panel B: Reliability / Calibration curves
    ax = axes[1]
    ax.plot([0, 1], [0, 1], color="#9ca3af", lw=1.2, ls="--", label="Perfect calibration")
    bins = np.linspace(0.0, 1.0, 9)
    cal_keys = [
        ("logreg_area", "Area-only (in)", PALETTE["logreg_area"], "-"),
        ("l2_logreg", "L2 LogReg (in)", PALETTE["l2_logreg"], "-"),
        ("hist_gbm", "HistGBM raw (in)", PALETTE["hist_gbm"], "-"),
        ("calibrated_hgb", "Calib. HGB (in)", PALETTE["calibrated"], "-"),
        ("calibrated_hgb", "Calib. HGB (shift)", PALETTE["calibrated"], "--"),
    ]
    for k, name, col, ls in cal_keys:
        y_use = y_sh if "shift" in name else y_in
        p_use = sh_probs[k] if "shift" in name else oof_probs[k]
        brier = metrics_dict[k]["shifted_true" if "shift" in name else "in_domain_true"]["brier"]
        xs, ys = [], []
        for lo, hi in zip(bins[:-1], bins[1:]):
            m = (p_use >= lo) & (p_use <= hi if hi == 1.0 else p_use < hi)
            if np.sum(m) >= 12:
                xs.append(float(np.mean(p_use[m])))
                ys.append(float(np.mean(y_use[m])))
        ax.plot(xs, ys, marker="o", ms=4.2, lw=1.7, ls=ls, color=col, label=f"{name} (B={brier:.3f})")
    ax.set_xlabel("Mean Predicted Probability")
    ax.set_ylabel("Observed Latent Interference Rate")
    ax.set_title("B. Calibration & Brier Score")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.legend(fontsize=7.6, loc="upper left")
    ax.grid(alpha=0.22)

    # Panel C: Decision cost curve across asymmetric FN:FP ratios (1..25)
    ax = axes[2]
    ratios = np.linspace(1.0, 25.0, 49)
    cost_keys = [
        ("always_clean", "Always clean (SOP)", PALETTE["always_clean"], ":"),
        ("logreg_area", "Area-only LogReg", PALETTE["logreg_area"], "-"),
        ("logreg_contact", "Contact-only LogReg", PALETTE["logreg_contact"], "-"),
        ("l2_logreg", "L2 LogReg (multi)", PALETTE["l2_logreg"], "-"),
        ("calibrated_hgb", "Calib. HGB (in)", PALETTE["calibrated"], "-"),
        ("calibrated_hgb", "Calib. HGB (shift)", PALETTE["calibrated"], "--"),
    ]
    for k, name, col, ls in cost_keys:
        y_use = y_sh if "shift" in name else y_in
        p_use = sh_probs[k] if "shift" in name else oof_probs[k]
        cs = [
            decision_cost(y_use, (p_use >= (1.0 / (1.0 + r))).astype(int), r)
            for r in ratios
        ]
        ax.plot(ratios, cs, color=col, lw=1.8, ls=ls, label=name)
    for r_mark in COST_RATIOS:
        ax.axvline(r_mark, color="#9ca3af", lw=0.8, ls="-.", alpha=0.6)
        ax.text(r_mark, ax.get_ylim()[1] * 0.96, f"{int(r_mark)}:1", ha="center", va="top", fontsize=7.5, color="#4b5563")
    ax.set_xlabel("Asymmetric Cost Ratio  $C_{\\mathrm{FN}} / C_{\\mathrm{FP}}$")
    ax.set_ylabel("Expected Cost per Corner (FP units)")
    ax.set_title("C. Bayes-Opt. Cost (Lower = Better)")
    ax.legend(fontsize=7.5, loc="center right")
    ax.grid(alpha=0.22)

    plt.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(FIGURES_DIR / f"e13_roc_calibration_cost.{ext}", bbox_inches="tight")
    plt.close(fig)


def plot_risk_coverage(
    rc_curves: Dict[str, Dict[str, List[Dict[str, float]]]],
) -> None:
    """Figure 2: Risk-Coverage Curve (Abstention vs Effective FNR & Clean Burden)."""
    _style_mpl()
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.6))
    fig.suptitle(
        "E13 (EXPLORATORY): Risk–Coverage & State-3 Abstention (Uncertain → Conservative Clean)",
        fontsize=11.5,
        fontweight="bold",
        y=1.01,
    )

    series = [
        ("logreg_area", "in_domain", "Area-only (in-domain)", PALETTE["logreg_area"], "-"),
        ("l2_logreg", "in_domain", "L2 LogReg (in-domain)", PALETTE["l2_logreg"], "-"),
        ("calibrated_hgb", "in_domain", "Calib. HGB (in-domain)", PALETTE["calibrated"], "-"),
        ("calibrated_hgb", "shifted", "Calib. HGB (shifted OOD)", PALETTE["hist_gbm"], "--"),
        ("l2_logreg", "shifted", "L2 LogReg (shifted OOD)", PALETTE["l2_logreg"], "--"),
    ]

    ax = axes[0]
    for key, split, label, col, ls in series:
        pts = rc_curves[split][key]
        cov = [p["coverage"] for p in pts]
        efnr = [100.0 * p["effective_fnr"] for p in pts]
        ax.plot(cov, efnr, color=col, ls=ls, lw=1.9, marker="o", ms=3.0, label=label)
    ax.set_xlabel("Coverage (Fraction NOT Abstained to State 3)")
    ax.set_ylabel("Effective System FNR (%)")
    ax.set_title("A. Effective FNR vs. Coverage (base τ = 0.20)")
    ax.set_xlim(-0.02, 1.03)
    ax.set_ylim(-0.5, None)
    ax.legend(fontsize=8.0, loc="upper left")
    ax.grid(alpha=0.22)

    ax = axes[1]
    for key, split, label, col, ls in series:
        pts = rc_curves[split][key]
        burden = [100.0 * p["clean_burden"] for p in pts]
        efnr = [100.0 * p["effective_fnr"] for p in pts]
        ax.plot(burden, efnr, color=col, ls=ls, lw=1.9, marker="o", ms=3.0, label=label)
    ax.axhline(0.0, color="#6b7280", lw=0.9, ls=":")
    ax.axvline(100.0, color="#6b7280", lw=0.9, ls=":", label="Always-clean (100% burden, 0% FNR)")
    ax.set_xlabel("Total Cleaning Burden (State 1 + State 3, %)")
    ax.set_ylabel("Effective System FNR (%)")
    ax.set_title("B. Safety–Workload Pareto Front")
    ax.set_ylim(-0.5, None)
    ax.legend(fontsize=7.6, loc="upper right")
    ax.grid(alpha=0.22)

    plt.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(FIGURES_DIR / f"e13_risk_coverage.{ext}", bbox_inches="tight")
    plt.close(fig)


def plot_decision_boundary_shift(
    df_in: pd.DataFrame,
    df_sh: pd.DataFrame,
    model_l2: Any,
    area_thr: float,
    contact_thr: float,
) -> None:
    """Figure 3: Area-only vs Boundary-Contact vs Multi-Feature under Distribution Shift."""
    _style_mpl()
    fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.7))
    fig.suptitle(
        "E13 (EXPLORATORY): Area-Only vs. Contact vs. Multi-Feature Failure Under Regime Shift",
        fontsize=11.8,
        fontweight="bold",
        y=1.01,
    )

    # Panel A: Area-fraction-only vs |DeltaW_geom| showing small-area high-bias failure
    ax = axes[0]
    ax.scatter(
        100.0 * df_in["deposit_area_fraction"],
        np.abs(df_in["delta_w_geom_um"]),
        s=12, alpha=0.35, color="#0284c7", label="In-domain corners",
    )
    ax.scatter(
        100.0 * df_sh["deposit_area_fraction"],
        np.abs(df_sh["delta_w_geom_um"]),
        s=14, alpha=0.45, color="#dc2626", marker="^", label="Shifted OOD corners",
    )
    ax.axhline(DELTA_UM, color="#111827", lw=1.2, ls="--", label="δ = 15 µm")
    ax.axvline(100.0 * area_thr, color="#d97706", lw=1.8, ls="-.", label=f"Area thr = {100.0*area_thr:.1f}%")
    ax.set_xlabel("Deposit Area Fraction (%)")
    ax.set_ylabel("|ΔW_geom| (µm)")
    ax.set_title("A. Area-Only Rule Misses Narrow Spikes")
    ax.set_ylim(-2, 95)
    ax.legend(fontsize=7.5, loc="upper left")
    ax.grid(alpha=0.22)

    # Panel B: Boundary-contact-length-only vs |DeltaW_geom|
    ax = axes[1]
    ax.scatter(
        df_in["boundary_intersection_length_um"],
        np.abs(df_in["delta_w_geom_um"]),
        s=12, alpha=0.35, color="#0284c7", label="In-domain corners",
    )
    ax.scatter(
        df_sh["boundary_intersection_length_um"],
        np.abs(df_sh["delta_w_geom_um"]),
        s=14, alpha=0.45, color="#dc2626", marker="^", label="Shifted OOD corners",
    )
    ax.axhline(DELTA_UM, color="#111827", lw=1.2, ls="--", label="δ = 15 µm")
    ax.axvline(contact_thr, color="#0284c7", lw=1.8, ls="-.", label=f"Contact thr = {contact_thr:.0f} µm")
    ax.set_xlabel("Boundary Intersection Length (µm)")
    ax.set_ylabel("|ΔW_geom| (µm)")
    ax.set_title("B. Contact Length Gates Zero-Bias Interior")
    ax.set_ylim(-2, 95)
    ax.legend(fontsize=7.5, loc="upper left")
    ax.grid(alpha=0.22)

    # Panel C: 2D (area_frac, contact_len) slice of L2 multi-feature boundary + shifted FN zone
    ax = axes[2]
    af_grid = np.linspace(0.0, 0.36, 120)
    cl_grid = np.linspace(0.0, 880.0, 120)
    AA, CC = np.meshgrid(af_grid, cl_grid)
    meds = df_in[list(OBSERVABLE_FEATURES)].median()
    X_grid = np.tile(meds.to_numpy(dtype=float), (AA.size, 1))
    a_idx = OBSERVABLE_FEATURES.index("deposit_area_fraction")
    c_idx = OBSERVABLE_FEATURES.index("boundary_intersection_length_um")
    t_idx = OBSERVABLE_FEATURES.index("touches_boundary")
    X_grid[:, a_idx] = AA.ravel()
    X_grid[:, c_idx] = CC.ravel()
    X_grid[:, t_idx] = (CC.ravel() > 0.0).astype(float)
    ZZ = model_l2.predict_proba(X_grid)[:, 1].reshape(AA.shape)

    cs = ax.contourf(100.0 * AA, CC, ZZ, levels=[0.0, 0.1, 0.25, 0.5, 0.75, 1.0], cmap="YlOrRd", alpha=0.38)
    ax.contour(100.0 * AA, CC, ZZ, levels=[0.5], colors="#0f766e", linewidths=1.8)
    ax.contour(100.0 * AA, CC, ZZ, levels=[0.1], colors="#111827", linewidths=1.2, linestyles="--")

    sh_pos = df_sh[df_sh["y_latent"] == 1]
    sh_neg = df_sh[df_sh["y_latent"] == 0]
    ax.scatter(
        100.0 * sh_neg["deposit_area_fraction"],
        sh_neg["boundary_intersection_length_um"],
        s=10, alpha=0.45, color="#0284c7", label="Shift |ΔW| ≤ 15 µm",
    )
    ax.scatter(
        100.0 * sh_pos["deposit_area_fraction"],
        sh_pos["boundary_intersection_length_um"],
        s=14, alpha=0.65, color="#dc2626", marker="^", label="Shift |ΔW| > 15 µm",
    )
    ax.set_xlabel("Deposit Area Fraction (%)")
    ax.set_ylabel("Boundary Intersection Length (µm)")
    ax.set_title("C. Multi-Feature L2 Slice (p=0.5, 0.1) vs. Shift")
    ax.set_xlim(0, 36)
    ax.set_ylim(-20, 880)
    cbar = fig.colorbar(cs, ax=ax, pad=0.02)
    cbar.set_label("P(|ΔW| > 15 µm)", fontsize=8)
    ax.legend(fontsize=7.3, loc="lower right")
    ax.grid(alpha=0.22)

    plt.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(FIGURES_DIR / f"e13_decision_boundary_shift.{ext}", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------
def run_e13_pipeline(
    n_indomain_inserts: int = 60,
    n_shifted_inserts: int = 30,
    corners_per_insert: int = 20,
    seed: int = DEFAULT_SEED,
    save_outputs: bool = True,
) -> Dict[str, Any]:
    t0 = time.perf_counter()
    if save_outputs:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    e08_prov = summarize_e08_draws()
    df_in, df_sh = generate_datasets(
        n_indomain_inserts=n_indomain_inserts,
        n_shifted_inserts=n_shifted_inserts,
        corners_per_insert=corners_per_insert,
        seed=seed,
    )

    model_specs = build_model_specs(seed=seed)
    bench = _fit_and_predict_oof(df_in, df_sh, target_col="y_latent", model_specs=model_specs)

    # Risk-coverage curves with abstention (base_thr = 0.20 reflects asymmetric safety bias)
    rc_keys = ("logreg_area", "logreg_contact", "l2_logreg", "calibrated_hgb")
    rc_curves = {
        "in_domain": {
            k: compute_risk_coverage_curve(df_in["y_latent"].to_numpy(), bench["oof_probs"][k], base_thr=0.20)
            for k in rc_keys
        },
        "shifted": {
            k: compute_risk_coverage_curve(df_sh["y_latent"].to_numpy(), bench["sh_probs"][k], base_thr=0.20)
            for k in rc_keys
        },
    }

    # Label regime comparison (latent_true vs naive_obs vs guard-band vs EB)
    label_comp = run_label_regime_comparison(df_in, df_sh, seed=seed)

    # 5-state safe operational wrapper audit
    wrapper_audit = run_wrapper_safety_audit(df_in, df_sh, bench["full_models"]["calibrated_hgb"])

    # Plot figures
    if save_outputs:
        plot_roc_calibration_cost(df_in, df_sh, bench["oof_probs"], bench["sh_probs"], bench["metrics"])
        plot_risk_coverage(rc_curves)
        area_thr = bench["full_models"]["area_thresh_10to1"].threshold_
        contact_thr = bench["full_models"]["contact_thresh_10to1"].threshold_
        plot_decision_boundary_shift(
            df_in, df_sh, bench["full_models"]["l2_logreg"], area_thr, contact_thr
        )

    runtime_s = round(time.perf_counter() - t0, 3)

    # Validation sizing check cross-referenced from v3/stats/REPORT.md & blocker_D_safe_rule.md
    riley_sizing_note = {
        "development_riley_2020": {
            "p_3_prev_035_c_080": {"indep": 350, "clustered_deff_1_6": 560, "naive_10epv": 86},
            "p_5_prev_035_c_080": {"indep": 350, "clustered_deff_1_6": 560, "naive_10epv": 143},
        },
        "validation_clopper_pearson": {
            "sens_95_lb_90_prev_035": {"events": 127, "indep": 363, "clustered_deff_1_6": 581},
            "sens_95_lb_95_0fn_prev_030": {"events": 72, "indep": 240, "clustered_deff_1_6": 384},
        },
        "btp_cohort_range": "24-90 corners (far below confirmatory ML requirement)",
        "verdict": "EXPLORATORY_ONLY — retain approved shop inspection practice.",
    }

    summary = {
        "experiment": "E13_exploratory_cleaning_rule",
        "status": "EXPLORATORY_ONLY",
        "industrially_validated": False,
        "conservative_default_policy": (
            "No reliable cleaning-skip rule is established; retain existing approved inspection practice."
        ),
        "git_commit": get_git_commit(),
        "seed": seed,
        "runtime_s": runtime_s,
        "data_provenance": {
            "e08_archive": e08_prov,
            "fresh_in_domain": {
                "n_inserts": n_indomain_inserts,
                "corners_per_insert": corners_per_insert,
                "n_rows": int(len(df_in)),
                "y_latent_prev": round(float(np.mean(df_in["y_latent"])), 4),
                "y_naive_obs_prev": round(float(np.mean(df_in["y_naive_obs"])), 4),
                "flip_300_geom_rate": round(float(np.mean(df_in["flip_300_geom"])), 4),
                "noise_sd_range_um": [
                    round(float(df_in["noise_sd_um"].min()), 2),
                    round(float(df_in["noise_sd_um"].max()), 2),
                ],
                "mu_treat_um": 0.0,
            },
            "fresh_shifted_ood": {
                "n_inserts": n_shifted_inserts,
                "corners_per_insert": corners_per_insert,
                "n_rows": int(len(df_sh)),
                "y_latent_prev": round(float(np.mean(df_sh["y_latent"])), 4),
                "y_naive_obs_prev": round(float(np.mean(df_sh["y_naive_obs"])), 4),
                "flip_300_geom_rate": round(float(np.mean(df_sh["flip_300_geom"])), 4),
                "noise_sd_range_um": [
                    round(float(df_sh["noise_sd_um"].min()), 2),
                    round(float(df_sh["noise_sd_um"].max()), 2),
                ],
                "mu_treat_um": 4.0,
            },
            "observable_features": list(OBSERVABLE_FEATURES),
            "excluded_oracle_features": ["local_protrusion_amp_abs_um", "delta_w_geom_um"],
            "split_rule": f"GroupKFold(n_splits={N_FOLDS}) strictly on base_group; disjoint shifted OOD cohort.",
        },
        "riley_2020_sizing_constraint": riley_sizing_note,
        "fitted_1d_thresholds": {
            "area_fraction_10to1": round(float(bench["full_models"]["area_thresh_10to1"].threshold_), 4),
            "boundary_contact_len_um_10to1": round(
                float(bench["full_models"]["contact_thresh_10to1"].threshold_), 2
            ),
        },
        "model_benchmark": bench["metrics"],
        "risk_coverage_curves": rc_curves,
        "label_regime_comparison": label_comp,
        "five_state_wrapper_audit": wrapper_audit,
        "synthetic_to_real_gap": [
            "All training/test corners are geometric/optical simulations — no real paired deposit-removal data exist.",
            "Observable segmentation features assume idealized uncleaned deposit masks; real glare/shadows degrade mask extraction.",
            "Real carbide coatings, BUE adhesion, oxidation tints, and 3D overhang geometry differ substantially from 2D occlusion intervals.",
            "Shifted OOD evaluation already exposes sensitivity/calibration degradation under synthetic regime shift alone.",
        ],
    }

    if save_outputs:
        (RESULTS_DIR / "e13_cleaning_rule.json").write_text(json.dumps(summary, indent=2))
        manifest = {
            "experiment": "E13_exploratory_cleaning_rule",
            "status": "EXPLORATORY_ONLY",
            "industrially_validated": False,
            "git_commit": summary["git_commit"],
            "seed": seed,
            "runtime_s": runtime_s,
            "outputs": [
                "results/e13_cleaning_rule.json",
                "results/manifest.json",
                "figures/e13_roc_calibration_cost.png",
                "figures/e13_roc_calibration_cost.svg",
                "figures/e13_risk_coverage.png",
                "figures/e13_risk_coverage.svg",
                "figures/e13_decision_boundary_shift.png",
                "figures/e13_decision_boundary_shift.svg",
            ],
        }
        (RESULTS_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2))

    return summary


if __name__ == "__main__":
    res = run_e13_pipeline()
    print(f"E13 completed in {res['runtime_s']} s (seed={res['seed']}, status={res['status']})")
    print(
        f"In-domain: {res['data_provenance']['fresh_in_domain']['n_rows']} rows "
        f"(prev={res['data_provenance']['fresh_in_domain']['y_latent_prev']:.3f}) | "
        f"Shifted: {res['data_provenance']['fresh_shifted_ood']['n_rows']} rows "
        f"(prev={res['data_provenance']['fresh_shifted_ood']['y_latent_prev']:.3f})"
    )
    print(f"{'Model':<36} {'AUC(in)':>7} {'AUC(sh)':>7} {'Sens(in)':>8} {'Sens(sh)':>8} {'Brier(in)':>9} {'Brier(sh)':>9} {'Cost10(in)':>10}")
    for k, m in res["model_benchmark"].items():
        mi, ms = m["in_domain_true"], m["shifted_true"]
        print(
            f"{m['label']:<36} {mi['roc_auc']:>7.3f} {ms['roc_auc']:>7.3f} "
            f"{mi['sensitivity']:>8.3f} {ms['sensitivity']:>8.3f} "
            f"{mi['brier']:>9.4f} {ms['brier']:>9.4f} "
            f"{mi['cost_bayes_opt']['10:1']:>10.4f}"
        )
