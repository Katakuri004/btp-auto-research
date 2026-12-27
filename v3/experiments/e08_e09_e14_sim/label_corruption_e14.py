"""E14: Downstream Sensor-Based Wear-Label Corruption Study (Vicomtech Turning Dataset).

Uses Vicomtech Machine-Tool Wear CSV (2,054 rows, 13 tools, 152 numeric features).
IMPORTANT:
  - Native `Vb` export unit is UNCONFIRMED (0.0 to 792.346). NO SI/um conversion
    is applied; all errors and thresholds remain strictly in native units!
  - Decision-reversal thresholds (75th and 90th percentiles of native Vb) are
    explicitly labelled as RELATIVE NATIVE-UNIT SENSITIVITY PROXIES, NOT ISO 0.30 mm.
  - Strict Leave-One-Tool-Out CV (13 folds) guarantees ZERO tool leakage across
    train/test splits; median imputation & feature scaling are fit strictly inside
    each training fold.
  - Label corruptions are applied to TRAINING labels only when evaluating against
    CLEAN held-out test labels, and separately scored against CORRUPTED test labels
    to expose the illusion of apparent accuracy under shared label bias.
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
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
VICOMTECH_CSV = REPO_ROOT / "data" / "public" / "vicomtech-wear" / "Dataset_Machine_tool_wear.csv"
RESULTS_DIR = HERE / "results"
FIGURES_DIR = HERE / "figures"

DEFAULT_SEED = 20261227

REGIMES = (
    "clean",
    "random_gaussian",
    "sys_positive",
    "sys_negative",
    "wear_dependent",
    "morphology_bue_bul",
)

REGIME_LABELS = {
    "clean": "(a) Original labels",
    "random_gaussian": "(b) Random Gaussian",
    "sys_positive": "(c) Systematic + bias",
    "sys_negative": "(d) Systematic − bias",
    "wear_dependent": "(e) Wear-dependent",
    "morphology_bue_bul": "(f) BUE/BUL signed mix",
}


def load_vicomtech_dataset(csv_path: Path = VICOMTECH_CSV) -> Tuple[pd.DataFrame, List[str]]:
    df = pd.read_csv(csv_path)
    feature_cols = [c for c in df.columns if c not in ("tool", "Vb")]
    return df, feature_cols


def apply_label_corruption(
    y: np.ndarray,
    regime: str,
    speed: np.ndarray,
    vb_sd_ref: float,
    vb_median_ref: float,
    speed_median_ref: float,
    rng: np.random.Generator,
    severity: float = 1.0,
) -> np.ndarray:
    """Apply a named label-corruption regime in native Vb units (severity=1.0 nominal)."""
    y = np.asarray(y, dtype=float)
    if regime == "clean" or severity == 0.0:
        return y.copy()

    if regime == "random_gaussian":
        sigma = severity * 0.25 * vb_sd_ref
        return np.maximum(0.0, y + rng.normal(0.0, sigma, size=len(y)))

    if regime == "sys_positive":
        bias = severity * 0.28 * vb_sd_ref
        return y + bias

    if regime == "sys_negative":
        bias = severity * 0.28 * vb_sd_ref
        return np.maximum(0.0, y - bias)

    if regime == "wear_dependent":
        # Proportional positive drift + heteroscedastic noise growing with wear
        alpha = severity * 0.18
        beta = severity * 0.15
        noise = rng.normal(0.0, beta * np.maximum(y, 1.0))
        return np.maximum(0.0, y * (1.0 + alpha) + noise)

    if regime == "morphology_bue_bul":
        # Speed/wear-linked signed mixture simulating protruding BUE (+) at lower speed/wear
        # and boundary-masking BUL/smear (-) at higher speed/wear, with near-zero net mean bias!
        low_speed = speed <= speed_median_ref
        p_protrude = np.where(low_speed, 0.72, 0.28)
        sign = np.where(rng.random(len(y)) < p_protrude, 1.0, -1.0)
        # Magnitude scales mildly with contact likelihood (mid-to-high wear)
        wear_factor = np.clip(0.5 + 0.5 * (y / max(vb_median_ref, 1.0)), 0.5, 1.8)
        mag = severity * 0.26 * vb_sd_ref * wear_factor * rng.uniform(0.6, 1.4, size=len(y))
        return np.maximum(0.0, y + sign * mag)

    raise ValueError(f"Unknown corruption regime: {regime}")


def build_model(model_name: str, seed: int = DEFAULT_SEED) -> Pipeline:
    if model_name == "ridge":
        return Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("reg", Ridge(alpha=100.0)),
        ])
    if model_name == "hgb":
        return Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("reg", HistGradientBoostingRegressor(
                max_depth=4, max_leaf_nodes=15, max_iter=80, learning_rate=0.08,
                min_samples_leaf=25, l2_regularization=2.0, random_state=seed,
            )),
        ])
    raise ValueError(f"Unknown model_name: {model_name}")


def compute_metrics(
    y_ref: np.ndarray, y_pred: np.ndarray, thr_p75: float, thr_p90: float
) -> Dict[str, Any]:
    rmse = float(root_mean_squared_error(y_ref, y_pred))
    mae = float(mean_absolute_error(y_ref, y_pred))
    r2 = float(r2_score(y_ref, y_pred))
    # Calibration line: y_ref = intercept + slope * y_pred
    if np.std(y_pred) > 1e-12:
        slope, intercept = np.polyfit(y_pred, y_ref, 1)
    else:
        slope, intercept = 0.0, float(np.mean(y_ref))
    flip_p75 = float(np.mean((y_pred >= thr_p75) != (y_ref >= thr_p75)))
    flip_p90 = float(np.mean((y_pred >= thr_p90) != (y_ref >= thr_p90)))
    return {
        "rmse_native": round(rmse, 3),
        "mae_native": round(mae, 3),
        "r2": round(r2, 4),
        "calibration_slope": round(float(slope), 4),
        "calibration_intercept_native": round(float(intercept), 3),
        "decision_flip_p75_rate": round(flip_p75, 4),
        "decision_flip_p90_rate": round(flip_p90, 4),
        "mean_bias_pred_minus_ref": round(float(np.mean(y_pred - y_ref)), 3),
    }


def make_loto_splits(tools: np.ndarray) -> List[Tuple[int, np.ndarray, np.ndarray]]:
    """Strict Leave-One-Tool-Out splits with explicit zero-leakage assertions."""
    unique_tools = sorted(int(t) for t in np.unique(tools))
    splits = []
    for t in unique_tools:
        te_idx = np.where(tools == t)[0]
        tr_idx = np.where(tools != t)[0]
        tr_tools = set(np.unique(tools[tr_idx]).tolist())
        te_tools = set(np.unique(tools[te_idx]).tolist())
        assert tr_tools.isdisjoint(te_tools), f"Tool leakage detected for held-out tool {t}!"
        assert len(tr_idx) + len(te_idx) == len(tools)
        splits.append((t, tr_idx, te_idx))
    return splits


def evaluate_regime(
    X: np.ndarray,
    y_clean: np.ndarray,
    tools: np.ndarray,
    speed: np.ndarray,
    regime: str,
    model_name: str,
    severity: float = 1.0,
    seed: int = DEFAULT_SEED,
) -> Dict[str, Any]:
    """Run full 13-fold LOTO CV for one model + one label-corruption regime."""
    rng = np.random.default_rng(seed)
    splits = make_loto_splits(tools)
    thr_p75 = float(np.percentile(y_clean, 75))
    thr_p90 = float(np.percentile(y_clean, 90))
    vb_sd_global = float(np.std(y_clean, ddof=1))
    vb_med_global = float(np.median(y_clean))
    sp_med_global = float(np.median(speed))

    # Generate deterministic row-level corrupted labels using global training-proxy scales
    # (independent of test fold label usage — inside fold we re-draw using train-only stats!)
    preds = np.zeros_like(y_clean, dtype=float)
    y_test_corrupt_all = np.zeros_like(y_clean, dtype=float)
    train_deltas = []

    for fold_i, (tool_id, tr_idx, te_idx) in enumerate(splits):
        fold_rng = np.random.default_rng(seed + 1000 * fold_i + REGIMES.index(regime) * 37)
        vb_sd_tr = float(np.std(y_clean[tr_idx], ddof=1))
        vb_med_tr = float(np.median(y_clean[tr_idx]))
        sp_med_tr = float(np.median(speed[tr_idx]))

        # Corrupt TRAINING labels only
        y_tr_corr = apply_label_corruption(
            y_clean[tr_idx], regime, speed[tr_idx], vb_sd_tr, vb_med_tr, sp_med_tr, fold_rng, severity=severity
        )
        train_deltas.append(y_tr_corr - y_clean[tr_idx])

        # Separately generate corrupted held-out test labels ONLY for the illusion-of-accuracy audit
        y_te_corr = apply_label_corruption(
            y_clean[te_idx], regime, speed[te_idx], vb_sd_tr, vb_med_tr, sp_med_tr, fold_rng, severity=severity
        )
        y_test_corrupt_all[te_idx] = y_te_corr

        pipe = build_model(model_name, seed=seed + fold_i)
        pipe.fit(X[tr_idx], y_tr_corr)
        preds[te_idx] = pipe.predict(X[te_idx])

    all_d = np.concatenate(train_deltas)
    m_clean = compute_metrics(y_clean, preds, thr_p75, thr_p90)
    m_corrupt = compute_metrics(y_test_corrupt_all, preds, thr_p75, thr_p90)
    return {
        "model": model_name,
        "regime": regime,
        "severity": round(float(severity), 3),
        "train_label_delta_mean_native": round(float(np.mean(all_d)), 3),
        "train_label_delta_mae_native": round(float(np.mean(np.abs(all_d))), 3),
        "eval_vs_clean_test": m_clean,
        "eval_vs_corrupt_test": m_corrupt,
    }


def plot_e14_curves(nominal_results: List[Dict[str, Any]], sweep_df: pd.DataFrame) -> None:
    """Create 1x3 E14 degradation & illusion-of-accuracy figure."""
    fig, axes = plt.subplots(1, 3, figsize=(15.4, 5.0), dpi=180)
    colors = {
        "random_gaussian": "#2563eb",
        "sys_positive": "#dc2626",
        "sys_negative": "#0891b2",
        "wear_dependent": "#d97706",
        "morphology_bue_bul": "#7c3aed",
    }

    # Panel A: RMSE vs corruption severity (HGB, clean vs corrupt test labels for key regimes)
    hgb_sw = sweep_df[sweep_df["model"] == "hgb"]
    for reg in ("random_gaussian", "sys_positive", "sys_negative", "wear_dependent", "morphology_bue_bul"):
        sub = hgb_sw[hgb_sw["regime"] == reg]
        axes[0].plot(sub["severity"], sub["rmse_clean"], "o-", color=colors[reg], lw=2.0,
                     label=REGIME_LABELS[reg])
    # Overlay dashed line for sys_positive evaluated against CORRUPTED test labels (illusion!)
    sp = hgb_sw[hgb_sw["regime"] == "sys_positive"]
    axes[0].plot(sp["severity"], sp["rmse_corrupt"], "s--", color="#dc2626", lw=1.3, alpha=0.65,
                 label="(c) scored vs CORRUPT test")
    axes[0].set_xlabel("Corruption severity multiplier (synthetic)", fontsize=9.5)
    axes[0].set_ylabel("LOTO RMSE (native Vb units, unconfirmed)", fontsize=9.3)
    axes[0].set_title("A. RMSE degradation vs severity (HGB)\nSolid = clean test; dashed = corrupt test illusion", fontsize=9.5, fontweight="bold")
    axes[0].legend(fontsize=7.3, frameon=True, loc="upper left")
    axes[0].grid(alpha=0.25, ls=":")

    # Panel B: Calibration slope across nominal regimes (Ridge vs HGB)
    x = np.arange(len(REGIMES))
    w = 0.36
    slopes_r = [next(r["eval_vs_clean_test"]["calibration_slope"] for r in nominal_results if r["model"] == "ridge" and r["regime"] == reg) for reg in REGIMES]
    slopes_h = [next(r["eval_vs_clean_test"]["calibration_slope"] for r in nominal_results if r["model"] == "hgb" and r["regime"] == reg) for reg in REGIMES]
    axes[1].bar(x - w / 2, slopes_r, width=w, color="#64748b", edgecolor="#1e293b", lw=0.5, label="Ridge (α=100)")
    axes[1].bar(x + w / 2, slopes_h, width=w, color="#2563eb", edgecolor="#1e293b", lw=0.5, label="HistGBM")
    axes[1].axhline(1.0, color="#0f172a", lw=1.2, ls="--", label="Ideal slope = 1.0")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(["Clean", "Gauss", "Sys+", "Sys−", "Wear-\ndep", "BUE/\nBUL"], fontsize=8.2)
    axes[1].set_ylabel("Calibration slope (clean $y$ ~ $a + b\\hat{y}$)", fontsize=9.3)
    axes[1].set_title("B. Calibration slope (nominal severity = 1.0)\nScored vs clean held-out tool labels", fontsize=9.5, fontweight="bold")
    axes[1].legend(fontsize=7.8, frameon=True, loc="lower left")
    axes[1].grid(axis="y", alpha=0.25, ls=":")

    # Panel C: Decision reversal rate at native 75th percentile proxy (HGB)
    flips_h = [next(r["eval_vs_clean_test"]["decision_flip_p75_rate"] * 100 for r in nominal_results if r["model"] == "hgb" and r["regime"] == reg) for reg in REGIMES]
    flips_r = [next(r["eval_vs_clean_test"]["decision_flip_p75_rate"] * 100 for r in nominal_results if r["model"] == "ridge" and r["regime"] == reg) for reg in REGIMES]
    axes[2].bar(x - w / 2, flips_r, width=w, color="#94a3b8", edgecolor="#1e293b", lw=0.5, label="Ridge (α=100)")
    axes[2].bar(x + w / 2, flips_h, width=w, color="#dc2626", edgecolor="#1e293b", lw=0.5, label="HistGBM")
    axes[2].set_xticks(x)
    axes[2].set_xticklabels(["Clean", "Gauss", "Sys+", "Sys−", "Wear-\ndep", "BUE/\nBUL"], fontsize=8.2)
    axes[2].set_ylabel("Decision reversal rate at $P_{75}$ proxy (%)", fontsize=9.3)
    axes[2].set_title("C. Replacement-decision flips ($P_{75}$ native proxy)\nNOT ISO 0.30 mm (native Vb unit unconfirmed)", fontsize=9.5, fontweight="bold")
    for i, v in enumerate(flips_h):
        axes[2].text(i + w / 2, v + 0.6, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.0)
    axes[2].legend(fontsize=7.8, frameon=True, loc="upper left")
    axes[2].grid(axis="y", alpha=0.25, ls=":")

    fig.suptitle(
        "E14 Vicomtech Downstream Label-Corruption Study (13-Tool Leave-One-Tool-Out CV, n=2,054)\n"
        "Native Vb units unconfirmed — all errors & P75 threshold proxies remain strictly in native units",
        fontsize=11.3, fontweight="bold", y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(FIGURES_DIR / "e14_label_corruption_curves.png", dpi=180)
    fig.savefig(FIGURES_DIR / "e14_label_corruption_curves.svg")
    plt.close(fig)


def run_e14(seed: int = DEFAULT_SEED) -> Dict[str, Any]:
    t0 = time.perf_counter()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    df, feat_cols = load_vicomtech_dataset()
    X = df[feat_cols].values.astype(float)
    y_clean = df["Vb"].values.astype(float)
    tools = df["tool"].values.astype(int)
    speed = df["CON.A.SREAL.S"].values.astype(float)
    # Verify splits upfront
    splits = make_loto_splits(tools)

    nominal_results = []
    for model_name in ("ridge", "hgb"):
        for reg in REGIMES:
            nominal_results.append(
                evaluate_regime(X, y_clean, tools, speed, reg, model_name, severity=1.0, seed=seed)
            )

    # Lightweight severity sweep for degradation curves (HGB; reuse clean & nominal severity=1.0)
    hgb_by_reg = {r["regime"]: r for r in nominal_results if r["model"] == "hgb"}
    hgb_clean = hgb_by_reg["clean"]
    sweep_rows = []
    for reg in ("random_gaussian", "sys_positive", "sys_negative", "wear_dependent", "morphology_bue_bul"):
        for sev in (0.0, 0.5, 1.0, 1.5, 2.0):
            if sev == 0.0:
                r = hgb_clean
            elif sev == 1.0:
                r = hgb_by_reg[reg]
            else:
                r = evaluate_regime(X, y_clean, tools, speed, reg, "hgb", severity=sev, seed=seed)
            sweep_rows.append({
                "model": "hgb",
                "regime": reg,
                "severity": sev,
                "rmse_clean": r["eval_vs_clean_test"]["rmse_native"],
                "rmse_corrupt": r["eval_vs_corrupt_test"]["rmse_native"],
                "r2_clean": r["eval_vs_clean_test"]["r2"],
                "slope_clean": r["eval_vs_clean_test"]["calibration_slope"],
                "flip_p75_clean": r["eval_vs_clean_test"]["decision_flip_p75_rate"],
            })
    sweep_df = pd.DataFrame(sweep_rows)
    sweep_df.to_csv(RESULTS_DIR / "e14_severity_sweep.csv", index=False)
    plot_e14_curves(nominal_results, sweep_df)

    elapsed = time.perf_counter() - t0
    out = {
        "experiment": "E14_vicomtech_label_corruption",
        "seed": seed,
        "runtime_s": round(elapsed, 3),
        "dataset": {
            "path": str(VICOMTECH_CSV.relative_to(REPO_ROOT)),
            "n_rows": int(len(df)),
            "n_features": len(feat_cols),
            "n_tools": int(len(splits)),
            "tool_ids": sorted(int(t) for t in np.unique(tools)),
            "n_raw_nans": int(df[feat_cols].isna().sum().sum()),
            "nan_columns": {k: int(v) for k, v in df[feat_cols].isna().sum().items() if v > 0},
            "vb_unit_confirmed": False,
            "si_conversion_applied": False,
            "vb_native_summary": {
                "min": round(float(y_clean.min()), 3),
                "p25": round(float(np.percentile(y_clean, 25)), 3),
                "median": round(float(np.median(y_clean)), 3),
                "p75_decision_proxy": round(float(np.percentile(y_clean, 75)), 3),
                "p90_decision_proxy": round(float(np.percentile(y_clean, 90)), 3),
                "max": round(float(y_clean.max()), 3),
                "mean": round(float(y_clean.mean()), 3),
                "std": round(float(y_clean.std(ddof=1)), 3),
            },
        },
        "cv_scheme": "Leave-One-Tool-Out (13 folds); zero tool leakage asserted; median imputer & scaler fit inside train fold only.",
        "threshold_disclaimer": (
            "p75_decision_proxy and p90_decision_proxy are RELATIVE NATIVE-UNIT SENSITIVITY PROXIES, "
            "NOT ISO 3685 0.30 mm, because the physical export unit of Vicomtech `Vb` is unconfirmed."
        ),
        "nominal_results": nominal_results,
        "severity_sweep": sweep_rows,
    }
    (RESULTS_DIR / "e14_label_corruption.json").write_text(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    res = run_e14()
    for r in res["nominal_results"]:
        if r["model"] == "hgb":
            mc = r["eval_vs_clean_test"]
            mx = r["eval_vs_corrupt_test"]
            print(f"HGB {r['regime']:20s} | d_mean={r['train_label_delta_mean_native']:+6.2f} | "
                  f"clean RMSE={mc['rmse_native']:6.2f} R2={mc['r2']:+.3f} slope={mc['calibration_slope']:.3f} flip75={mc['decision_flip_p75_rate']*100:5.1f}% | "
                  f"corrupt RMSE={mx['rmse_native']:6.2f}")
    print("Runtime (s):", res["runtime_s"])
