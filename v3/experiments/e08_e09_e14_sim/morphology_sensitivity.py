"""E09: Mechanical Morphology Sensitivity & Signed-Effect Cancellation.

Three controlled simulation experiments built on E08's forward geometric model:
  A. Equal-area location experiment (holding exact deposit area constant while
     varying placement, contact length, and aspect ratio).
  B. Full 10-feature multivariate sensitivity analysis (R^2, partial correlations,
     standardized OLS beta, and held-out permutation importance) comparing
     boundary-intersection length / contact vs total deposit area.
  C. Signed-effect cancellation population study demonstrating how mixed
     protruding (+) and masking (-) populations can yield mean Delta_W ~ 0 um
     while >30-50% of individual corners exceed |Delta_W| > 15 um or flip the
     0.30 mm replacement decision.

DISTINCTION: All findings below are GEOMETRIC / MATHEMATICAL SIMULATION RESULTS
pending experimental verification on physical paired turning inserts.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from interference_sim import (
    DEFAULT_SEED,
    FIGURES_DIR,
    RESULTS_DIR,
    ZONE_B_LENGTH_UM,
    DepositLobe,
    DepositScene,
    OpticalParams,
    WearLand,
    apply_optical_metrology,
    evaluate_geometry,
    make_morphology_scene,
)


def _make_exact_rect_scene(
    land: WearLand,
    target_area_um2: float,
    width_um: float,
    mode: str,
    center_frac: float = 0.5,
    opacity: float = 1.0,
) -> DepositScene:
    """Construct an exact rectangular deposit with area == target_area_um2."""
    x = land.grid()
    q = land.q_true(x)
    p = land.p_true(x)
    height_um = target_area_um2 / width_um
    xc = center_frac * land.zone_b_um
    x0 = float(np.clip(xc - 0.5 * width_um, 0.0, land.zone_b_um - width_um))
    x1 = x0 + width_um
    active = (x >= x0) & (x <= x1)

    if mode == "interior":
        yc = 0.48 * q
        y_lo = yc - 0.5 * height_um
        y_hi = yc + 0.5 * height_um
        role, sgn, pj = "interior", 0.0, None
    elif mode == "near_qj_no_touch":
        gap = 8.0
        y_hi = q - gap
        y_lo = y_hi - height_um
        role, sgn, pj = "interior", 0.0, None
    elif mode == "qj_protruding":
        # Full rectangular area protrudes past q_j
        y_lo = q.copy()
        y_hi = q + height_um
        role, sgn, pj = "qj_protrude", 1.0, None
    elif mode == "qj_masking":
        # Full rectangular area masks inward from q_j
        y_hi = q.copy()
        y_lo = q - height_um
        role, sgn, pj = "qj_mask", -1.0, None
    elif mode == "pj_occlude_outward":
        # Overhangs outward past p_j (apparent edge shifts to -height => +Delta_W)
        y_hi = p.copy()
        y_lo = p - height_um
        role, sgn, pj = "pj_occlude", 1.0, -height_um * np.ones_like(x)
    elif mode == "pj_occlude_inward":
        # Masks cutting edge inward onto wear land (apparent edge shifts to +height => -Delta_W)
        y_lo = p.copy()
        y_hi = p + height_um
        role, sgn, pj = "pj_occlude", -1.0, +height_um * np.ones_like(x)
    elif mode == "qj_straddle_half":
        # Straddles q_j symmetrically: half inside, half protruding outward
        y_lo = q - 0.5 * height_um
        y_hi = q + 0.5 * height_um
        role, sgn, pj = "qj_straddle", 1.0, None
    else:
        raise ValueError(f"Unknown equal-area mode: {mode}")

    lobe = DepositLobe(
        x0_um=x0, x1_um=x1, y_lo_offset=y_lo, y_hi_offset=y_hi,
        active=active, opacity=opacity, role=role, shift_sign=sgn, pj_shift_um=pj,
    )
    return DepositScene(kind=mode, lobes=[lobe], opacity=opacity)


def run_equal_area_experiment(target_area_um2: float = 24000.0, w_true_um: float = 250.0) -> pd.DataFrame:
    """Exp A: Hold exact deposit area constant while varying location, contact, and aspect ratio."""
    land = WearLand(w_true_um=w_true_um, zone_b_um=ZONE_B_LENGTH_UM, geom_type="uniform", n_grid=2001)
    configs = [
        ("Interior\n(no contact)", "interior", 300.0),
        ("Near $q_j$\n(8 $\\mu m$ gap)", "near_qj_no_touch", 300.0),
        ("Tall narrow\n($q_j$ protrude)", "qj_protruding", 200.0),
        ("Wide thin\n($q_j$ protrude)", "qj_protruding", 600.0),
        ("Mid width\n($q_j$ straddle)", "qj_straddle_half", 300.0),
        ("Mid width\n($q_j$ masking)", "qj_masking", 300.0),
        ("Edge $p_j$\n(outward overhang)", "pj_occlude_outward", 300.0),
        ("Edge $p_j$\n(inward masking)", "pj_occlude_inward", 300.0),
    ]
    rows = []
    for label, mode, width_um in configs:
        sc = _make_exact_rect_scene(land, target_area_um2=target_area_um2, width_um=width_um, mode=mode, opacity=1.0)
        g = evaluate_geometry(land, sc)
        # Verify equal-area condition tightly
        rel_err = abs(g.total_deposit_area_um2 - target_area_um2) / target_area_um2
        rows.append({
            "label": label.replace("\n", " "),
            "plot_label": label,
            "mode": mode,
            "width_um": width_um,
            "height_um": round(target_area_um2 / width_um, 2),
            "area_um2": round(g.total_deposit_area_um2, 1),
            "area_rel_err": round(rel_err, 6),
            "area_fraction": round(g.deposit_area_fraction, 4),
            "boundary_contact_len_um": round(g.boundary_intersection_length_um, 1),
            "aspect_ratio": round(g.deposit_aspect_ratio, 2),
            "n_obscured_stations": g.n_obscured_stations,
            "delta_w_geom_cont_um": round(g.delta_w_geom_continuous_um, 3),
            "delta_w_geom_st11_um": round(g.delta_w_geom_station_um, 3),
            "abs_delta_w_cont_um": round(abs(g.delta_w_geom_continuous_um), 3),
            "location_class": g.location_class,
        })
    return pd.DataFrame(rows)


def _partial_corr(x: np.ndarray, y: np.ndarray, z: np.ndarray, method: str = "pearson") -> float:
    """Partial correlation between x and y controlling for covariates z (1D or 2D)."""
    if z.ndim == 1:
        z = z[:, None]
    if method == "spearman":
        x = stats.rankdata(x)
        y = stats.rankdata(y)
        z = np.column_stack([stats.rankdata(z[:, j]) for j in range(z.shape[1])])
    lr_x = LinearRegression().fit(z, x)
    lr_y = LinearRegression().fit(z, y)
    rx = x - lr_x.predict(z)
    ry = y - lr_y.predict(z)
    if np.std(rx) < 1e-12 or np.std(ry) < 1e-12:
        return 0.0
    return float(np.corrcoef(rx, ry)[0, 1])


def generate_morphology_dataset(n_samples: int = 2000, seed: int = DEFAULT_SEED) -> pd.DataFrame:
    """Exp B: Generate diverse synthetic corners spanning all 10 morphology features."""
    rng = np.random.default_rng(seed)
    geoms = ["uniform", "sloped", "scalloped", "notched"]
    morphs = [
        "interior", "boundary_intersecting", "protruding_bue",
        "boundary_masking_bul", "thin_transfer", "irregular_multipatch", "edge_localised_pj",
    ]
    morph_probs = [0.22, 0.14, 0.18, 0.18, 0.10, 0.10, 0.08]

    rows = []
    for _ in range(n_samples):
        w_true = float(rng.uniform(80.0, 440.0))
        geom_type = str(rng.choice(geoms))
        land = WearLand(
            w_true_um=w_true,
            zone_b_um=ZONE_B_LENGTH_UM,
            geom_type=geom_type,
            slope_um=float(rng.uniform(-45.0, 45.0)) if geom_type == "sloped" else 0.0,
            roughness_amp_um=float(rng.uniform(8.0, 28.0)) if geom_type == "scalloped" else 0.0,
            notch_amp_um=float(rng.uniform(30.0, 100.0)) if geom_type == "notched" else 0.0,
        )
        kind = str(rng.choice(morphs, p=morph_probs))
        width_um = float(rng.uniform(80.0, 620.0))
        height_um = float(rng.uniform(12.0, 100.0))
        center_frac = float(rng.uniform(0.18, 0.82))
        opacity = float(rng.uniform(0.35, 0.65)) if kind == "thin_transfer" else float(rng.uniform(0.80, 1.0))
        sgn = float(rng.choice([-1.0, 1.0]))
        sc = make_morphology_scene(
            land, kind, width_um=width_um, height_um=height_um,
            center_frac=center_frac, opacity=opacity, rng=rng,
            signed_shift=sgn * height_um if kind in ("boundary_intersecting", "thin_transfer", "edge_localised_pj") else None,
            shape="organic",
        )
        g = evaluate_geometry(land, sc)
        # Also simulate moderate optical/metrological observation (realistic noise)
        opt = OpticalParams(
            reg_err_um=float(rng.uniform(0.0, 8.0)),
            scale_err_frac=float(rng.uniform(-0.008, 0.008)),
            noise_sd_um=float(rng.uniform(2.0, 8.0)),
            blur_sigma_um=float(rng.uniform(0.0, 4.0)),
            glare_frac=float(rng.uniform(0.0, 0.12)),
            contrast_loss_frac=float(rng.uniform(0.0, 0.25)),
            allow_deposit_missing=False,
        )
        obs = apply_optical_metrology(land, g, opt, rng)
        loc_code = {
            "interior": 0, "qj_boundary": 1, "pj_cutting_edge": 2, "both_boundaries": 3, "none": -1
        }.get(g.location_class, 0)
        geom_code = geoms.index(geom_type)

        rows.append({
            "morphology": kind,
            "location_class": g.location_class,
            "location_code": loc_code,
            "wear_land_geom": geom_type,
            "wear_land_geom_code": geom_code,
            "w_true_um": w_true,
            # 10 required features
            "total_deposit_area_um2": g.total_deposit_area_um2,
            "deposit_area_fraction": g.deposit_area_fraction,
            "boundary_intersection_length_um": g.boundary_intersection_length_um,
            "dist_from_cutting_edge_um": g.dist_from_cutting_edge_um,
            "local_protrusion_amp_signed_um": g.local_protrusion_amp_signed_um,
            "local_protrusion_amp_abs_um": g.local_protrusion_amp_abs_um,
            "deposit_aspect_ratio": g.deposit_aspect_ratio,
            "boundary_curvature_inv_um": g.boundary_curvature_inv_um,
            "n_obscured_stations": float(g.n_obscured_stations),
            "touches_boundary": float(g.boundary_intersection_length_um > 0),
            "opacity": g.mean_opacity,
            # Targets
            "delta_w_geom_um": g.delta_w_geom_continuous_um,
            "abs_delta_w_geom_um": abs(g.delta_w_geom_continuous_um),
            "delta_w_obs_um": obs["delta_w_obs_um"],
            "abs_delta_w_obs_um": abs(obs["delta_w_obs_um"]),
        })
    return pd.DataFrame(rows)


def analyze_feature_sensitivity(df: pd.DataFrame, seed: int = DEFAULT_SEED) -> Dict[str, Any]:
    """Compute univariate R^2, partial correlations, standardized OLS beta, and permutation importance."""
    features_abs = [
        "total_deposit_area_um2",
        "deposit_area_fraction",
        "boundary_intersection_length_um",
        "location_code",
        "dist_from_cutting_edge_um",
        "local_protrusion_amp_abs_um",
        "deposit_aspect_ratio",
        "boundary_curvature_inv_um",
        "wear_land_geom_code",
        "n_obscured_stations",
    ]
    pretty = {
        "total_deposit_area_um2": "Total deposit area",
        "deposit_area_fraction": "Deposit area fraction",
        "boundary_intersection_length_um": "Boundary contact length",
        "location_code": "Location (int/$q_j$/$p_j$)",
        "dist_from_cutting_edge_um": "Dist. from cutting edge",
        "local_protrusion_amp_abs_um": "Local protrusion amp. |a|",
        "deposit_aspect_ratio": "Deposit aspect ratio",
        "boundary_curvature_inv_um": "Boundary curvature",
        "wear_land_geom_code": "Wear-land geometry",
        "n_obscured_stations": "Obscured stations count",
    }

    def _run_for_target(target_col: str) -> Dict[str, Any]:
        y = df[target_col].values
        X = df[features_abs].values
        scaler = StandardScaler()
        Xs = scaler.fit_transform(X)
        ys = (y - y.mean()) / max(y.std(), 1e-12)

        ols = LinearRegression().fit(Xs, ys)
        r2_full_ols = float(ols.score(Xs, ys))

        X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.30, random_state=seed)
        hgb = HistGradientBoostingRegressor(max_depth=5, max_iter=150, learning_rate=0.06, random_state=seed)
        hgb.fit(X_tr, y_tr)
        r2_full_hgb = float(hgb.score(X_te, y_te))
        perm = permutation_importance(hgb, X_te, y_te, n_repeats=15, random_state=seed, scoring="r2")

        rows = []
        for idx, col in enumerate(features_abs):
            fv = df[col].values
            r_p = float(np.corrcoef(fv, y)[0, 1]) if np.std(fv) > 1e-12 else 0.0
            rho_s = float(stats.spearmanr(fv, y).statistic) if np.std(fv) > 1e-12 else 0.0
            rows.append({
                "feature": col,
                "label": pretty[col],
                "univariate_r2": round(r_p ** 2, 4),
                "pearson_r": round(r_p, 4),
                "spearman_rho": round(rho_s, 4),
                "ols_std_beta": round(float(ols.coef_[idx]), 4),
                "perm_imp_r2_mean": round(float(perm.importances_mean[idx]), 4),
                "perm_imp_r2_sd": round(float(perm.importances_std[idx]), 4),
            })
        rows.sort(key=lambda d: d["perm_imp_r2_mean"], reverse=True)

        # Direct head-to-head: boundary_intersection_length vs total_deposit_area
        area = df["total_deposit_area_um2"].values
        clen = df["boundary_intersection_length_um"].values
        h2h = {
            "r2_area_only": round(float(np.corrcoef(area, y)[0, 1] ** 2), 4),
            "r2_area_frac_only": round(float(np.corrcoef(df["deposit_area_fraction"].values, y)[0, 1] ** 2), 4),
            "r2_contact_len_only": round(float(np.corrcoef(clen, y)[0, 1] ** 2), 4),
            "r2_protrusion_amp_only": round(float(np.corrcoef(df["local_protrusion_amp_abs_um"].values, y)[0, 1] ** 2), 4),
            "r2_obscured_stations_only": round(float(np.corrcoef(df["n_obscured_stations"].values, y)[0, 1] ** 2), 4),
            "partial_pearson_contact_given_area": round(_partial_corr(clen, y, area, "pearson"), 4),
            "partial_pearson_area_given_contact": round(_partial_corr(area, y, clen, "pearson"), 4),
            "partial_spearman_contact_given_area": round(_partial_corr(clen, y, area, "spearman"), 4),
            "partial_spearman_area_given_contact": round(_partial_corr(area, y, clen, "spearman"), 4),
        }
        return {
            "target": target_col,
            "r2_full_ols": round(r2_full_ols, 4),
            "r2_full_hgb_test": round(r2_full_hgb, 4),
            "head_to_head_contact_vs_area": h2h,
            "features": rows,
        }

    # Also evaluate OLS on signed Delta_W using signed protrusion amplitude
    signed_feats = [
        "total_deposit_area_um2",
        "boundary_intersection_length_um",
        "local_protrusion_amp_signed_um",
        "n_obscured_stations",
        "dist_from_cutting_edge_um",
        "deposit_aspect_ratio",
    ]
    ys_s = df["delta_w_geom_um"].values
    Xs_s = StandardScaler().fit_transform(df[signed_feats].values)
    ols_s = LinearRegression().fit(Xs_s, (ys_s - ys_s.mean()) / max(ys_s.std(), 1e-12))

    # Subgroup check: among boundary-contacting deposits only vs all deposits
    df_touch = df[df["boundary_intersection_length_um"] > 0]
    r2_area_all = float(np.corrcoef(df["total_deposit_area_um2"], df["abs_delta_w_geom_um"])[0, 1] ** 2)
    r2_area_touch = float(np.corrcoef(df_touch["total_deposit_area_um2"], df_touch["abs_delta_w_geom_um"])[0, 1] ** 2)
    r2_clen_touch = float(np.corrcoef(df_touch["boundary_intersection_length_um"], df_touch["abs_delta_w_geom_um"])[0, 1] ** 2)

    return {
        "n_samples": int(len(df)),
        "abs_delta_w_geom": _run_for_target("abs_delta_w_geom_um"),
        "abs_delta_w_obs": _run_for_target("abs_delta_w_obs_um"),
        "signed_delta_w_geom_ols": {
            "r2": round(float(ols_s.score(Xs_s, (ys_s - ys_s.mean()) / max(ys_s.std(), 1e-12))), 4),
            "std_betas": {k: round(float(v), 4) for k, v in zip(signed_feats, ols_s.coef_)},
        },
        "contact_only_subgroup": {
            "n_contacting": int(len(df_touch)),
            "frac_contacting": round(len(df_touch) / len(df), 4),
            "r2_area_all": round(r2_area_all, 4),
            "r2_area_contacting_only": round(r2_area_touch, 4),
            "r2_contact_len_contacting_only": round(r2_clen_touch, 4),
        },
    }


def run_signed_cancellation_study(n_corners: int = 3000, seed: int = DEFAULT_SEED) -> Tuple[pd.DataFrame, Dict[str, Any], pd.DataFrame]:
    """Exp C: Mixed protruding (+) and masking (-) populations with mean Delta_W ~ 0 um."""
    rng = np.random.default_rng(seed + 100)
    rows = []
    # Exact symmetric 50/50 mixture of protruding BUE (+Delta_W) & masking BUL (-Delta_W)
    for i in range(n_corners):
        is_protrude = (i % 2 == 0)
        # Span realistic wear range including the 300 um (0.30 mm) decision zone
        w_true = float(rng.uniform(160.0, 380.0))
        land = WearLand(w_true_um=w_true, zone_b_um=ZONE_B_LENGTH_UM, geom_type="uniform")
        width_um = float(rng.uniform(220.0, 580.0))
        height_um = float(rng.uniform(35.0, 95.0))
        # Exact paired matched magnitude so population mean cancels sharply while individuals vary widely!
        # Use same draw width/height/center for paired (+, -) draws, adding slight realistic jitter
        if is_protrude:
            cached = (width_um, height_um, float(rng.uniform(0.30, 0.70)))
            sc = make_morphology_scene(land, "protruding_bue", width_um=cached[0], height_um=cached[1],
                                       center_frac=cached[2], opacity=0.96, shape="rect")
        else:
            w_m = float(np.clip(width_um * rng.uniform(0.95, 1.05), 200.0, 620.0))
            h_m = float(np.clip(height_um * rng.uniform(0.95, 1.05), 30.0, 100.0))
            sc = make_morphology_scene(land, "boundary_masking_bul", width_um=w_m, height_um=h_m,
                                       center_frac=float(rng.uniform(0.30, 0.70)), opacity=0.96, shape="rect")
        g = evaluate_geometry(land, sc)
        # Light measurement noise (5 um SD, 3 um reg error)
        opt = OpticalParams(reg_err_um=3.0, scale_err_frac=0.0, noise_sd_um=5.0, allow_deposit_missing=False)
        obs = apply_optical_metrology(land, g, opt, rng)
        dw = obs["delta_w_obs_um"]
        flip_300 = bool((w_true >= 300.0) != ((w_true + dw) >= 300.0))
        rows.append({
            "corner_id": i,
            "deposit_type": "protruding_bue" if is_protrude else "boundary_masking_bul",
            "w_true_um": w_true,
            "w_obs_um": obs["w_obs_um"],
            "delta_w_geom_um": g.delta_w_geom_continuous_um,
            "delta_w_obs_um": dw,
            "abs_delta_w_obs_um": abs(dw),
            "in_critical_band_250_350": bool(250.0 <= w_true <= 350.0),
            "flip_300": flip_300,
        })
    df = pd.DataFrame(rows)

    dw_arr = df["delta_w_obs_um"].values
    mean_dw = float(np.mean(dw_arr))
    sd_dw = float(np.std(dw_arr, ddof=1))
    n = len(dw_arr)
    # 90% CI for mean (TOST equivalence check!)
    t90 = float(stats.t.ppf(0.95, df=n - 1))
    se = sd_dw / np.sqrt(n)
    ci90_lo, ci90_hi = mean_dw - t90 * se, mean_dw + t90 * se

    # Also compute realistic small-sample (n=30 corners) naive mean-shift pass rate
    n_sub = 1000
    sub_pass_15 = 0
    sub_mean_abs_ok = 0
    for _ in range(n_sub):
        sample = rng.choice(dw_arr, size=30, replace=True)
        m = float(np.mean(sample))
        s = float(np.std(sample, ddof=1))
        hw90 = float(stats.t.ppf(0.95, df=29)) * s / np.sqrt(30)
        if abs(m) < 5.0:
            sub_mean_abs_ok += 1
        if (m - hw90 > -15.0) and (m + hw90 < 15.0):
            sub_pass_15 += 1

    crit = df[df["in_critical_band_250_350"]]
    summary = {
        "n_corners": n,
        "mean_delta_w_geom_um": round(float(df["delta_w_geom_um"].mean()), 3),
        "mean_delta_w_obs_um": round(mean_dw, 3),
        "median_delta_w_obs_um": round(float(np.median(dw_arr)), 3),
        "sd_delta_w_obs_um": round(sd_dw, 3),
        "mae_delta_w_obs_um": round(float(np.mean(np.abs(dw_arr))), 3),
        "p90_abs_delta_w_um": round(float(np.percentile(np.abs(dw_arr), 90)), 3),
        "p95_abs_delta_w_um": round(float(np.percentile(np.abs(dw_arr), 95)), 3),
        "ci90_mean_um": [round(ci90_lo, 3), round(ci90_hi, 3)],
        "passes_naive_tost_15um": bool(ci90_lo > -15.0 and ci90_hi < 15.0),
        "passes_naive_tost_5um": bool(ci90_lo > -5.0 and ci90_hi < 5.0),
        "frac_abs_gt_15um": round(float(np.mean(np.abs(dw_arr) > 15.0)), 4),
        "frac_abs_gt_20um": round(float(np.mean(np.abs(dw_arr) > 20.0)), 4),
        "frac_abs_gt_30um": round(float(np.mean(np.abs(dw_arr) > 30.0)), 4),
        "overall_flip_300_rate": round(float(df["flip_300"].mean()), 4),
        "critical_band_250_350_n": int(len(crit)),
        "critical_band_250_350_flip_300_rate": round(float(crit["flip_300"].mean()), 4),
        "n30_naive_abs_mean_lt_5um_rate": round(sub_mean_abs_ok / n_sub, 4),
        "n30_naive_tost_15um_pass_rate": round(sub_pass_15 / n_sub, 4),
    }

    # Mixture sweep: p_protrude from 0.0 to 1.0
    pos_pool = df.loc[df["deposit_type"] == "protruding_bue", "delta_w_obs_um"].values
    neg_pool = df.loc[df["deposit_type"] == "boundary_masking_bul", "delta_w_obs_um"].values
    sweep_rows = []
    for p_prot in np.linspace(0.0, 1.0, 11):
        n_pos = int(round(p_prot * 1000))
        mix = np.concatenate([
            rng.choice(pos_pool, size=n_pos, replace=True),
            rng.choice(neg_pool, size=1000 - n_pos, replace=True),
        ])
        sweep_rows.append({
            "p_protrude": round(float(p_prot), 2),
            "mean_dw_um": round(float(np.mean(mix)), 3),
            "mae_dw_um": round(float(np.mean(np.abs(mix))), 3),
            "frac_gt_15um": round(float(np.mean(np.abs(mix) > 15.0)), 4),
            "frac_gt_30um": round(float(np.mean(np.abs(mix) > 30.0)), 4),
        })
    return df, summary, pd.DataFrame(sweep_rows)


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
def plot_equal_area_and_importance(eq_df: pd.DataFrame, sens: Dict[str, Any]) -> None:
    """Two-panel figure: (A) equal-area location experiment, (B) 10-feature importance."""
    fig, axes = plt.subplots(1, 2, figsize=(14.4, 5.8), dpi=180)

    # Panel A: Equal-area horizontal bar chart of signed Delta_W
    y_pos = np.arange(len(eq_df))
    vals = eq_df["delta_w_geom_cont_um"].values
    colors = ["#64748b" if abs(v) < 0.5 else ("#dc2626" if v > 0 else "#2563eb") for v in vals]
    axes[0].barh(y_pos, vals, color=colors, height=0.66, edgecolor="#1e293b", linewidth=0.5)
    axes[0].axvline(0, color="#0f172a", lw=1.0)
    axes[0].axvspan(-15, 15, color="#fef3c7", alpha=0.45, zorder=0, label="$\\pm 15\\,\\mu m$ tolerance")
    axes[0].set_yticks(y_pos)
    axes[0].set_yticklabels(eq_df["plot_label"].tolist(), fontsize=8.3)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Geometric apparent wear bias $\\Delta W_{\\mathrm{geom}}$ ($\\mu m$)", fontsize=9.5)
    axes[0].set_title(
        "A. Equal-area deposit experiment (all $A = 24{,}000\\,\\mu m^2$)\nSame area yields $0$ to $\\pm 24\\,\\mu m$ depending on contact & edge",
        fontsize=9.8, fontweight="bold",
    )
    for i, v in enumerate(vals):
        ha = "left" if v >= 0 else "right"
        off = 0.6 if v >= 0 else -0.6
        axes[0].text(v + off, i, f"{v:+.1f} $\\mu m$", va="center", ha=ha, fontsize=7.8, fontweight="bold")
    axes[0].set_xlim(-33, 33)
    axes[0].legend(loc="lower right", fontsize=8.0, frameon=True)
    axes[0].grid(axis="x", alpha=0.25, ls=":")

    # Panel B: Permutation importance (R^2 drop) for |Delta_W_geom| across all 10 features
    feat_rows = sens["abs_delta_w_geom"]["features"]
    labels = [r["label"] for r in feat_rows]
    imps = [r["perm_imp_r2_mean"] for r in feat_rows]
    sds = [r["perm_imp_r2_sd"] for r in feat_rows]
    fcols = []
    for r in feat_rows:
        if r["feature"] in ("boundary_intersection_length_um", "local_protrusion_amp_abs_um", "n_obscured_stations"):
            fcols.append("#dc2626")
        elif r["feature"] in ("total_deposit_area_um2", "deposit_area_fraction"):
            fcols.append("#94a3b8")
        else:
            fcols.append("#3b82f6")
    yp = np.arange(len(labels))
    axes[1].barh(yp, imps, xerr=sds, color=fcols, height=0.66, capsize=2.5, edgecolor="#1e293b", linewidth=0.5)
    axes[1].set_yticks(yp)
    axes[1].set_yticklabels(labels, fontsize=8.4)
    axes[1].invert_yaxis()
    axes[1].set_xlabel("Permutation importance ($\\Delta R^2$ on held-out 30%)", fontsize=9.5)
    h2h = sens["abs_delta_w_geom"]["head_to_head_contact_vs_area"]
    axes[1].set_title(
        f"B. Feature importance for $|\\Delta W_{{\\mathrm{{geom}}}}|$ (full $R^2={sens['abs_delta_w_geom']['r2_full_hgb_test']:.3f}$)\n"
        f"Partial $r$: contact|area = {h2h['partial_pearson_contact_given_area']:+.3f} vs area|contact = {h2h['partial_pearson_area_given_contact']:+.3f}",
        fontsize=9.5, fontweight="bold",
    )
    for i, (v, s) in enumerate(zip(imps, sds)):
        axes[1].text(max(v, 0) + s + 0.02, i, f"{v:.3f}", va="center", ha="left", fontsize=7.6)
    axes[1].grid(axis="x", alpha=0.25, ls=":")
    axes[1].set_xlim(0, max(imps) * 1.28)

    fig.suptitle(
        "E09 Mechanical Morphology Sensitivity — Geometric Simulation Findings\n"
        "(Pure mathematical/geometric model; pending experimental validation on paired turning inserts)",
        fontsize=11.4, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(FIGURES_DIR / "e09_equal_area_and_importance.png", dpi=180)
    fig.savefig(FIGURES_DIR / "e09_equal_area_and_importance.svg")
    plt.close(fig)


def plot_signed_cancellation(df: pd.DataFrame, summary: Dict[str, Any], sweep: pd.DataFrame) -> None:
    """Two-panel figure illustrating signed-effect cancellation."""
    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.4), dpi=180)

    # Panel A: Bimodal distribution of individual Delta_W vs mean ~ 0
    pos = df.loc[df["deposit_type"] == "protruding_bue", "delta_w_obs_um"].values
    neg = df.loc[df["deposit_type"] == "boundary_masking_bul", "delta_w_obs_um"].values
    bins = np.linspace(-75, 75, 50)
    axes[0].hist(neg, bins=bins, color="#2563eb", alpha=0.65, label="Masking BUL ($-$)")
    axes[0].hist(pos, bins=bins, color="#dc2626", alpha=0.65, label="Protruding BUE ($+$)")
    axes[0].axvspan(-15, 15, color="#fef3c7", alpha=0.55, zorder=0, label="$\\pm 15\\,\\mu m$ tolerance")
    axes[0].axvline(summary["mean_delta_w_obs_um"], color="#0f172a", lw=2.2, ls="-",
                    label=f"Mean $\\Delta W = {summary['mean_delta_w_obs_um']:+.2f}\\,\\mu m$")
    axes[0].set_xlabel("Individual corner bias $\\Delta W_{\\mathrm{obs}}$ ($\\mu m$)", fontsize=9.5)
    axes[0].set_ylabel("Corner count (n = 3,000)", fontsize=9.5)
    axes[0].set_title(
        f"A. Signed cancellation: mean $\\approx 0$, yet "
        f"{summary['frac_abs_gt_15um']*100:.1f}% have $|\\Delta W| > 15\\,\\mu m$",
        fontsize=9.8, fontweight="bold",
    )
    axes[0].text(
        0.02, 0.72,
        f"MAE = {summary['mae_delta_w_obs_um']:.1f} $\\mu m$\n"
        f"P95(|$\\Delta W$|) = {summary['p95_abs_delta_w_um']:.1f} $\\mu m$\n"
        f"0.30 mm flips (all): {summary['overall_flip_300_rate']*100:.1f}%\n"
        f"Flips (250–350 $\\mu m$): {summary['critical_band_250_350_flip_300_rate']*100:.1f}%\n"
        f"Naive TOST ±15 pass: {'YES' if summary['passes_naive_tost_15um'] else 'NO'}",
        transform=axes[0].transAxes, fontsize=7.9,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#94a3b8", alpha=0.92),
    )
    axes[0].legend(loc="upper right", fontsize=7.8, frameon=True)
    axes[0].grid(axis="y", alpha=0.25, ls=":")

    # Panel B: Mixture balance sweep showing mean collapses to 0 while MAE & exceedance stay high
    axes[1].plot(sweep["p_protrude"] * 100, sweep["mean_dw_um"], "o-", color="#0f172a", lw=2.0, label="Mean $\\Delta W$ ($\\mu m$)")
    axes[1].plot(sweep["p_protrude"] * 100, sweep["mae_dw_um"], "s-", color="#d97706", lw=2.0, label="Mean $|\\Delta W|$ / MAE ($\\mu m$)")
    axes[1].axhline(0, color="#64748b", lw=0.9, ls="--")
    axes[1].axhspan(-15, 15, color="#fef3c7", alpha=0.35, zorder=0)
    ax2 = axes[1].twinx()
    ax2.plot(sweep["p_protrude"] * 100, sweep["frac_gt_15um"] * 100, "^--", color="#dc2626", lw=1.7, label="% corners $|\\Delta W| > 15\\,\\mu m$")
    ax2.set_ylabel("Corners exceeding $|\\Delta W| > 15\\,\\mu m$ (%)", color="#dc2626", fontsize=9.5)
    ax2.tick_params(axis="y", labelcolor="#dc2626")
    ax2.set_ylim(0, 105)
    axes[1].set_xlabel("Share of protruding BUE deposits in mixture (%)", fontsize=9.5)
    axes[1].set_ylabel("Wear bias ($\\mu m$)", fontsize=9.5)
    axes[1].set_title(
        "B. Why mean-only checks fail under mixed BUE/BUL\nMean passes through 0 at 50/50 while risk stays flat & high",
        fontsize=9.8, fontweight="bold",
    )
    h1, l1 = axes[1].get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    axes[1].legend(h1 + h2, l1 + l2, loc="lower right", fontsize=7.8, frameon=True)
    axes[1].grid(alpha=0.25, ls=":")

    fig.suptitle(
        "E09 Signed-Effect Cancellation Analysis (Protruding + vs Masking - Mixtures)\n"
        "A near-zero mean ΔW does NOT certify absence of severe corner-level measurement bias",
        fontsize=11.4, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(FIGURES_DIR / "e09_signed_cancellation.png", dpi=180)
    fig.savefig(FIGURES_DIR / "e09_signed_cancellation.svg")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def run_e09(seed: int = DEFAULT_SEED) -> Dict[str, Any]:
    t0 = time.perf_counter()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    eq_df = run_equal_area_experiment(target_area_um2=24000.0, w_true_um=250.0)
    morph_df = generate_morphology_dataset(n_samples=2000, seed=seed)
    sens = analyze_feature_sensitivity(morph_df, seed=seed)
    cancel_df, cancel_summary, sweep_df = run_signed_cancellation_study(n_corners=3000, seed=seed)

    plot_equal_area_and_importance(eq_df, sens)
    plot_signed_cancellation(cancel_df, cancel_summary, sweep_df)

    # Save summary & tables
    eq_df.drop(columns=["plot_label"]).to_csv(RESULTS_DIR / "e09_equal_area.csv", index=False)
    sweep_df.to_csv(RESULTS_DIR / "e09_cancellation_sweep.csv", index=False)

    elapsed = time.perf_counter() - t0
    out = {
        "experiment": "E09_mechanical_morphology_sensitivity",
        "seed": seed,
        "runtime_s": round(elapsed, 3),
        "epistemic_status": (
            "GEOMETRIC_SIMULATION_ONLY -- findings establish mathematical properties of "
            "the boundary-occlusion measurement model, NOT experimentally verified physical "
            "adhesion prevalence or effect sizes."
        ),
        "equal_area_experiment": {
            "target_area_um2": 24000.0,
            "w_true_um": 250.0,
            "max_area_rel_err": round(float(eq_df["area_rel_err"].max()), 6),
            "cases": eq_df.drop(columns=["plot_label"]).to_dict(orient="records"),
        },
        "feature_sensitivity": sens,
        "signed_cancellation": cancel_summary,
        "cancellation_mixture_sweep": sweep_df.to_dict(orient="records"),
    }
    (RESULTS_DIR / "e09_morphology_sensitivity.json").write_text(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    res = run_e09()
    print("Head-to-head (abs geom):", json.dumps(res["feature_sensitivity"]["abs_delta_w_geom"]["head_to_head_contact_vs_area"], indent=2))
    print("Signed cancellation:", json.dumps(res["signed_cancellation"], indent=2))
    print("Runtime (s):", res["runtime_s"])
