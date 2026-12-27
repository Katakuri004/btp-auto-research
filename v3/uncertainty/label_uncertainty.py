"""Blocker C / E12: Label Uncertainty & 3-State Guard-Band Framework (JCGM 106:2012).

Replaces naive binary thresholding (|DeltaW_obs| > 15 um) with an uncertainty-aware
3-state guard-band classification framework:
  1. SIGNIFICANT      : |DeltaW_adj| - g > delta   (practically significant interference)
  2. WITHIN_TOLERANCE : |DeltaW_adj| + g <= delta  (demonstrated within tolerance)
  3. INDETERMINATE    : otherwise                  (cannot resolve; NEVER drop silently!)

Formal quantities:
  theta_i     : latent true deposit-induced wear-width shift (W0_true - W1_true)
  DeltaW_obs  : observed paired difference = theta_i + mu_treat + eps_i
  mu_treat    : non-deposit width reduction/shift caused by treatment (estimated on clean controls)
  DeltaW_adj  : DeltaW_obs - mu_clr_hat (treatment-adjusted estimate)
  u_obs       : combined std uncertainty sqrt(sigma_m^2 / k + u_clr^2)
  g = k_cov * u_obs : guard band (k_cov=1.96 for 95% two-sided, 1.645 for 90%/one-sided 95%)
  delta       : practical tolerance threshold (default 15.0 um)

Evaluates noise SD in {2, 5, 7.5, 10.2, 12.5, 15, 20} um across 4 latent distributions:
  zero_centered, bimodal, heavy_tailed, skewed.
Compares: naive binary, 3-state guard-band (k=1.96 & 1.645), repeated measurements (k=1..5),
empirical-Bayes shrinkage posterior probability P(|theta|>delta | DeltaW_obs), and
treatment-adjusted vs unadjusted labels (mu_treat = +4 um).
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats


SEED = 20261228
N_SIM = 100_000
DELTA_UM = 15.0
NOISE_SDS_UM = (2.0, 5.0, 7.5, 10.2, 12.5, 15.0, 20.0)
STATE_WITHIN = 0
STATE_INDETERMINATE = 1
STATE_SIGNIFICANT = 2
STATE_NAMES = {
    STATE_WITHIN: "WITHIN_TOLERANCE",
    STATE_INDETERMINATE: "INDETERMINATE",
    STATE_SIGNIFICANT: "SIGNIFICANT",
}


def sample_latent_theta(dist_name: str, n: int, rng: np.random.Generator) -> np.ndarray:
    """Generate latent true deposit shift theta (um) under four distinct scenarios."""
    if dist_name == "zero_centered":
        return rng.normal(0.0, 8.0, size=n)
    if dist_name == "bimodal":
        comp = rng.random(n) < 0.5
        return np.where(comp, rng.normal(0.0, 4.0, size=n), rng.normal(22.0, 6.0, size=n))
    if dist_name == "heavy_tailed":
        # Scaled Student-t(df=3) produces realistic BUE spike outliers
        return 10.0 * rng.standard_t(df=3.0, size=n)
    if dist_name == "skewed":
        # Predominantly positive protruding deposits with a few negative masking tails
        return rng.gamma(shape=2.0, scale=7.0, size=n) - 2.0
    raise ValueError(f"Unknown latent distribution: {dist_name}")


def classify_guard_band(
    delta_w_obs: np.ndarray,
    u_obs: float,
    delta_um: float = DELTA_UM,
    k_cov: float = 1.96,
) -> np.ndarray:
    """3-state guard-band classification (JCGM 106:2012-style).

    Returns integer array:
      0 = WITHIN_TOLERANCE  (|x| + g <= delta)
      1 = INDETERMINATE     (overlaps +/- delta)
      2 = SIGNIFICANT       (|x| - g >  delta)
    """
    if u_obs < 0.0 or delta_um <= 0.0 or k_cov < 0.0:
        raise ValueError("Require u_obs >= 0, delta_um > 0, k_cov >= 0")
    g = k_cov * u_obs
    ax = np.abs(delta_w_obs)
    out = np.full(ax.shape, STATE_INDETERMINATE, dtype=np.int8)
    out[ax + g <= delta_um] = STATE_WITHIN
    out[ax - g > delta_um] = STATE_SIGNIFICANT
    return out


def eb_posterior_prob_significant(
    x: np.ndarray,
    sigma_obs: float,
    delta_um: float = DELTA_UM,
    mu0: float | None = None,
    tau: float | None = None,
) -> tuple[np.ndarray, float, float]:
    """Empirical-Bayes normal-normal shrinkage posterior P(|theta| > delta | x).

    If mu0 or tau is None, estimates them by method of moments from x alone:
      mu0_hat = mean(x), tau_hat^2 = max(0, var(x) - sigma_obs^2).
    """
    if mu0 is None:
        mu0 = float(np.mean(x))
    if tau is None:
        tau2 = max(1e-6, float(np.var(x, ddof=1)) - sigma_obs ** 2)
        tau = math.sqrt(tau2)
    tau2 = tau * tau
    sig2 = sigma_obs * sigma_obs
    if sig2 == 0.0:
        return (np.abs(x) > delta_um).astype(np.float64), mu0, tau
    if tau2 <= 1e-12:
        p = 1.0 if abs(mu0) > delta_um else 0.0
        return np.full_like(x, p, dtype=np.float64), mu0, 0.0

    shrink = tau2 / (tau2 + sig2)
    post_mean = mu0 + shrink * (x - mu0)
    post_sd = math.sqrt(shrink * sig2)
    p_within = stats.norm.cdf((delta_um - post_mean) / post_sd) - stats.norm.cdf((-delta_um - post_mean) / post_sd)
    p_sig = np.clip(1.0 - p_within, 0.0, 1.0)
    return p_sig, mu0, tau


def expected_calibration_error(y_true: np.ndarray, p_pred: np.ndarray, n_bins: int = 10) -> float:
    """Compute binned Expected Calibration Error (ECE)."""
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(y_true)
    for b in range(n_bins):
        lo, hi = edges[b], edges[b + 1]
        if b == n_bins - 1:
            mask = (p_pred >= lo) & (p_pred <= hi)
        else:
            mask = (p_pred >= lo) & (p_pred < hi)
        cnt = int(np.sum(mask))
        if cnt > 0:
            ece += (cnt / n) * abs(float(np.mean(y_true[mask])) - float(np.mean(p_pred[mask])))
    return float(ece)


def evaluate_naive(theta: np.ndarray, x: np.ndarray, delta_um: float = DELTA_UM) -> dict:
    y_true = np.abs(theta) > delta_um
    y_pred = np.abs(x) > delta_um
    n_pos = int(np.sum(y_true))
    n_neg = int(len(y_true) - n_pos)
    fp = int(np.sum(y_pred & ~y_true))
    fn = int(np.sum(~y_pred & y_true))
    true_prev = float(np.mean(y_true))
    app_prev = float(np.mean(y_pred))
    brier = float(np.mean((y_pred.astype(float) - y_true.astype(float)) ** 2))
    return {
        "true_prev": round(true_prev, 4),
        "apparent_prev": round(app_prev, 4),
        "prevalence_bias_pp": round(100.0 * (app_prev - true_prev), 2),
        "fp_rate": round(fp / n_neg, 4) if n_neg > 0 else 0.0,
        "fn_rate": round(fn / n_pos, 4) if n_pos > 0 else 0.0,
        "indeterminate_rate": 0.0,
        "brier": round(brier, 4),
        "ece": round(abs(app_prev - true_prev), 4),
    }


def evaluate_guard_band(
    theta: np.ndarray,
    x: np.ndarray,
    u_obs: float,
    delta_um: float = DELTA_UM,
    k_cov: float = 1.96,
) -> dict:
    y_true = np.abs(theta) > delta_um
    states = classify_guard_band(x, u_obs, delta_um=delta_um, k_cov=k_cov)
    resolved = states != STATE_INDETERMINATE
    indet_rate = float(np.mean(~resolved))
    n_pos_all = int(np.sum(y_true))
    n_neg_all = int(len(y_true) - n_pos_all)

    # Unconditional error rates (definite wrong calls over all truly neg/pos)
    fp_uncond = float(np.sum((states == STATE_SIGNIFICANT) & ~y_true) / n_neg_all) if n_neg_all > 0 else 0.0
    fn_uncond = float(np.sum((states == STATE_WITHIN) & y_true) / n_pos_all) if n_pos_all > 0 else 0.0

    # Conditional error rates & selection bias if indeterminates are dropped
    if int(np.sum(resolved)) > 0:
        yt_r = y_true[resolved]
        st_r = states[resolved]
        n_pos_r = int(np.sum(yt_r))
        n_neg_r = int(len(yt_r) - n_pos_r)
        fp_cond = float(np.sum((st_r == STATE_SIGNIFICANT) & ~yt_r) / n_neg_r) if n_neg_r > 0 else 0.0
        fn_cond = float(np.sum((st_r == STATE_WITHIN) & yt_r) / n_pos_r) if n_pos_r > 0 else 0.0
        sel_prev_bias_pp = round(100.0 * (float(np.mean(yt_r)) - float(np.mean(y_true))), 2)
        sel_abs_theta_bias_um = round(float(np.mean(np.abs(theta[resolved]))) - float(np.mean(np.abs(theta))), 3)
        app_prev_resolved = float(np.mean(st_r == STATE_SIGNIFICANT))
    else:
        fp_cond = fn_cond = sel_prev_bias_pp = sel_abs_theta_bias_um = app_prev_resolved = None

    return {
        "k_cov": k_cov,
        "guard_band_um": round(k_cov * u_obs, 3),
        "within_impossible": bool(k_cov * u_obs >= delta_um),
        "true_prev": round(float(np.mean(y_true)), 4),
        "pct_significant": round(100.0 * float(np.mean(states == STATE_SIGNIFICANT)), 2),
        "pct_within": round(100.0 * float(np.mean(states == STATE_WITHIN)), 2),
        "indeterminate_rate": round(indet_rate, 4),
        "fp_rate_uncond": round(fp_uncond, 4),
        "fn_rate_uncond": round(fn_uncond, 4),
        "fp_rate_resolved_only": round(fp_cond, 4) if fp_cond is not None else None,
        "fn_rate_resolved_only": round(fn_cond, 4) if fn_cond is not None else None,
        "selection_bias_prev_pp": sel_prev_bias_pp,
        "selection_bias_mean_abs_theta_um": sel_abs_theta_bias_um,
        "apparent_prev_resolved_only": round(app_prev_resolved, 4) if app_prev_resolved is not None else None,
    }


def evaluate_eb_shrinkage(
    theta: np.ndarray,
    x: np.ndarray,
    sigma_obs: float,
    delta_um: float = DELTA_UM,
    mu0: float | None = None,
    tau: float | None = None,
) -> dict:
    y_true = (np.abs(theta) > delta_um).astype(float)
    p_sig, mu0_used, tau_used = eb_posterior_prob_significant(x, sigma_obs, delta_um, mu0=mu0, tau=tau)
    brier = float(np.mean((p_sig - y_true) ** 2))
    ece = expected_calibration_error(y_true, p_sig, n_bins=10)
    y_hat = p_sig > 0.5
    yt_b = y_true > 0.5
    fp = float(np.sum(y_hat & ~yt_b) / np.sum(~yt_b)) if np.sum(~yt_b) > 0 else 0.0
    fn = float(np.sum(~y_hat & yt_b) / np.sum(yt_b)) if np.sum(yt_b) > 0 else 0.0
    est_prev = float(np.mean(p_sig))
    true_prev = float(np.mean(y_true))
    return {
        "mu0_used_um": round(mu0_used, 3),
        "tau_used_um": round(tau_used, 3),
        "true_prev": round(true_prev, 4),
        "expected_prev_mean_p": round(est_prev, 4),
        "prevalence_bias_pp": round(100.0 * (est_prev - true_prev), 2),
        "fp_rate_at_0p5": round(fp, 4),
        "fn_rate_at_0p5": round(fn, 4),
        "brier": round(brier, 4),
        "ece": round(ece, 4),
    }


def make_figures(fig_dir: Path, sweep_rows: list[dict], repeat_rows: list[dict], treat_rows: list[dict]) -> list[str]:
    fig_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    plt.rcParams.update({
        "font.size": 9.2,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
    })

    dists = ["zero_centered", "bimodal", "heavy_tailed", "skewed"]
    titles = {
        "zero_centered": "Zero-centered N(0, 8²)",
        "bimodal": "Bimodal 50% N(0,4²)+50% N(22,6²)",
        "heavy_tailed": "Heavy-tailed 10·t(df=3)",
        "skewed": "Skewed Gamma(2,7)−2",
    }

    # --- Figure 1: Naive FP/FN/prevalence bias vs Guard-band indeterminate rate ---
    fig, axes = plt.subplots(2, 2, figsize=(11.2, 8.2), sharex=True)
    for ax, dname in zip(axes.flat, dists):
        sub = [r for r in sweep_rows if r["dist"] == dname]
        sds = [r["noise_sd_um"] for r in sub]
        ax.plot(sds, [100 * r["naive"]["fp_rate"] for r in sub], "o-", color="#d95f02", label="Naive FP rate (%)")
        ax.plot(sds, [100 * r["naive"]["fn_rate"] for r in sub], "s-", color="#2b5c8f", label="Naive FN rate (%)")
        ax.plot(sds, [100 * r["guard_band_95"]["indeterminate_rate"] for r in sub], "^--", color="#7570b3", label="3-state indeterm. (k=1.96, %)")
        ax.plot(sds, [100 * r["guard_band_95"]["fp_rate_uncond"] for r in sub], "x:", color="#1b9e77", label="Guard-band FP uncond. (%)")
        ax.axvline(DELTA_UM / 1.96, color="#7570b3", linestyle=":", linewidth=1.0, alpha=0.8)
        ax.set_title(f"{titles[dname]}  (true prev={100*sub[0]['naive']['true_prev']:.1f}%)")
        ax.set_ylabel("Rate / Share  [%]")
        ax.set_ylim(-2, 102)
        if dname == "zero_centered":
            ax.legend(fontsize=7.6, loc="upper left")
    for ax in axes[1]:
        ax.set_xlabel("Paired measurement noise SD σ_m  [µm]")
    fig.suptitle("E12: Naive Binary Thresholding (|ΔW| > 15 µm) vs 3-State Guard-Band Framework", y=0.995, fontsize=11.5)
    plt.tight_layout()
    for ext in ("png", "svg"):
        p = fig_dir / f"e12_naive_vs_guardband.{ext}"
        fig.savefig(p, dpi=180)
        saved.append(str(p))
    plt.close(fig)

    # --- Figure 2: Repeated measurements & EB shrinkage Brier/Calibration ---
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6))
    ks = [r["k_repeats"] for r in repeat_rows]
    axes[0].plot(ks, [100 * r["naive"]["fp_rate"] for r in repeat_rows], "o-", color="#d95f02", label="Naive FP (%)")
    axes[0].plot(ks, [100 * r["naive"]["fn_rate"] for r in repeat_rows], "s-", color="#2b5c8f", label="Naive FN (%)")
    axes[0].plot(ks, [100 * r["guard_band_95"]["indeterminate_rate"] for r in repeat_rows], "^--", color="#7570b3", label="Guard-band indet. (%)")
    axes[0].set_xticks(ks)
    axes[0].set_xlabel("Repeated paired measurements k  (base σ_m = 10.2 µm)")
    axes[0].set_ylabel("Rate / Share  [%]")
    axes[0].set_title("Effect of Repeat Averaging (bimodal latent shift)")
    axes[0].legend(fontsize=8.0)

    sub_bm = [r for r in sweep_rows if r["dist"] == "bimodal"]
    sds = [r["noise_sd_um"] for r in sub_bm]
    axes[1].plot(sds, [r["naive"]["brier"] for r in sub_bm], "o-", color="#d95f02", label="Naive binary 0/1")
    axes[1].plot(sds, [r["eb_shrinkage_mom"]["brier"] for r in sub_bm], "s-", color="#1b9e77", label="EB shrinkage prob. (MOM)")
    axes[1].plot(sds, [r["eb_shrinkage_mom"]["ece"] for r in sub_bm], "^--", color="#2b5c8f", label="EB shrinkage ECE")
    axes[1].set_xlabel("Paired measurement noise SD σ_m  [µm]")
    axes[1].set_ylabel("Score  (lower is better)")
    axes[1].set_title("Brier Score & Calibration: Naive vs EB Shrinkage (bimodal)")
    axes[1].legend(fontsize=8.0)
    plt.tight_layout()
    for ext in ("png", "svg"):
        p = fig_dir / f"e12_method_comparison.{ext}"
        fig.savefig(p, dpi=180)
        saved.append(str(p))
    plt.close(fig)

    # --- Figure 3: Selection bias from dropping indeterminates + treatment adjustment ---
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6))
    for dname, col in zip(dists, ["#2b5c8f", "#d95f02", "#1b9e77", "#7570b3"]):
        sub = [r for r in sweep_rows if r["dist"] == dname and r["guard_band_95"]["selection_bias_prev_pp"] is not None]
        axes[0].plot([r["noise_sd_um"] for r in sub], [r["guard_band_95"]["selection_bias_prev_pp"] for r in sub],
                     "o-", color=col, label=dname)
    axes[0].axhline(0.0, color="black", linestyle="--", linewidth=1.0)
    axes[0].set_xlabel("Paired measurement noise SD σ_m  [µm]  (stopped where 100% indet.)")
    axes[0].set_ylabel("Prevalence distortion if indeterminates dropped  [pp]")
    axes[0].set_title("Selection Bias from Dropping Indeterminate Cases (k=1.96)")
    axes[0].legend(fontsize=8.0)

    labels = [r["method"] for r in treat_rows]
    x = np.arange(len(labels))
    w = 0.27
    axes[1].bar(x - w, [100 * r.get("fp_rate", r.get("fp_rate_at_0p5")) for r in treat_rows], width=w, color="#d95f02", label="FP rate (%)")
    axes[1].bar(x, [100 * r.get("fn_rate", r.get("fn_rate_at_0p5")) for r in treat_rows], width=w, color="#2b5c8f", label="FN rate (%)")
    axes[1].bar(x + w, [r["prevalence_bias_pp"] for r in treat_rows], width=w, color="#1b9e77", label="Prev. bias (pp)")
    axes[1].axhline(0.0, color="black", linewidth=0.8)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(labels, rotation=15, ha="right", fontsize=8.0)
    axes[1].set_ylabel("Percent / percentage points")
    axes[1].set_title("Unadjusted vs Control-Adjusted Labels (μ_treat=+4 µm, σ_m=10.2 µm)")
    axes[1].legend(fontsize=7.8)
    plt.tight_layout()
    for ext in ("png", "svg"):
        p = fig_dir / f"e12_selection_bias_and_treatment.{ext}"
        fig.savefig(p, dpi=180)
        saved.append(str(p))
    plt.close(fig)
    return saved


def run_e12(out_dir: Path | None = None) -> dict:
    t0 = time.perf_counter()
    base_dir = out_dir or Path(__file__).resolve().parent
    res_dir = base_dir / "results"
    fig_dir = base_dir / "figures"
    res_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(SEED)
    dists = ("zero_centered", "bimodal", "heavy_tailed", "skewed")

    # 1. Main sweep over distributions x noise SDs
    sweep_rows = []
    for dname in dists:
        theta = sample_latent_theta(dname, N_SIM, rng)
        eps_unit = rng.standard_normal(N_SIM)
        for sd in NOISE_SDS_UM:
            x = theta + sd * eps_unit
            naive = evaluate_naive(theta, x, DELTA_UM)
            gb95 = evaluate_guard_band(theta, x, sd, DELTA_UM, k_cov=1.96)
            gb90 = evaluate_guard_band(theta, x, sd, DELTA_UM, k_cov=1.645)
            eb_mom = evaluate_eb_shrinkage(theta, x, sd, DELTA_UM)
            sweep_rows.append({
                "dist": dname,
                "noise_sd_um": sd,
                "naive": naive,
                "guard_band_95": gb95,
                "guard_band_90": gb90,
                "eb_shrinkage_mom": eb_mom,
            })

    # 2. Repeated measurements k=1..5 (bimodal, single-shot sigma_m = 10.2 um)
    theta_rep = sample_latent_theta("bimodal", N_SIM, rng)
    base_sd = 10.2
    repeat_rows = []
    for k in (1, 2, 3, 4, 5):
        sd_eff = base_sd / math.sqrt(k)
        x = theta_rep + rng.normal(0.0, sd_eff, size=N_SIM)
        repeat_rows.append({
            "k_repeats": k,
            "effective_sd_um": round(sd_eff, 3),
            "naive": evaluate_naive(theta_rep, x, DELTA_UM),
            "guard_band_95": evaluate_guard_band(theta_rep, x, sd_eff, DELTA_UM, k_cov=1.96),
            "eb_shrinkage_mom": evaluate_eb_shrinkage(theta_rep, x, sd_eff, DELTA_UM),
        })

    # 3. Treatment-effect adjustment check (mu_treat = +4 um, n_clr = 24 controls, sigma_m = 10.2 um)
    theta_tr = sample_latent_theta("bimodal", N_SIM, rng)
    mu_treat = 4.0
    sd_m = 10.2
    n_clr = 24
    # Control-arm sample mean carries estimation uncertainty sd_m / sqrt(n_clr)
    u_clr = sd_m / math.sqrt(n_clr)
    mu_clr_hat = mu_treat + rng.normal(0.0, u_clr, size=N_SIM)
    x_raw = theta_tr + mu_treat + rng.normal(0.0, sd_m, size=N_SIM)
    x_adj = x_raw - mu_clr_hat
    u_adj = math.sqrt(sd_m ** 2 + u_clr ** 2)
    treat_rows = [
        {"method": "Naive unadjusted", **evaluate_naive(theta_tr, x_raw, DELTA_UM)},
        {"method": "Naive ctrl-adjusted", **evaluate_naive(theta_tr, x_adj, DELTA_UM)},
        {"method": "EB unadjusted", **evaluate_eb_shrinkage(theta_tr, x_raw, sd_m, DELTA_UM)},
        {"method": "EB ctrl-adjusted", **evaluate_eb_shrinkage(theta_tr, x_adj, u_adj, DELTA_UM)},
    ]
    # Also record guard-band comparison for treatment adjustment
    treat_guard_band = {
        "unadjusted": evaluate_guard_band(theta_tr, x_raw, sd_m, DELTA_UM, k_cov=1.96),
        "control_adjusted": evaluate_guard_band(theta_tr, x_adj, u_adj, DELTA_UM, k_cov=1.96),
        "u_clr_um": round(u_clr, 3),
        "u_adj_um": round(u_adj, 3),
        "mu_treat_um": mu_treat,
        "n_clr": n_clr,
    }

    # Exact threshold where WITHIN_TOLERANCE becomes mathematically impossible
    critical_sd_95 = round(DELTA_UM / 1.96, 3)
    critical_sd_90 = round(DELTA_UM / 1.645, 3)

    fig_paths = make_figures(fig_dir, sweep_rows, repeat_rows, treat_rows)
    runtime_s = round(time.perf_counter() - t0, 3)

    result = {
        "experiment": "E12_Label_Uncertainty_Guard_Band",
        "seed": SEED,
        "n_sim": N_SIM,
        "delta_um": DELTA_UM,
        "critical_sigma_within_impossible_k1p96_um": critical_sd_95,
        "critical_sigma_within_impossible_k1p645_um": critical_sd_90,
        "runtime_s": runtime_s,
        "formal_framework": {
            "latent_quantity": "theta_i = W0_true_i - W1_true_i (true deposit-induced width shift, um)",
            "observed_quantity": "DeltaW_obs_i = theta_i + mu_treat + eps_i",
            "treatment_adjustment": "DeltaW_adj_i = DeltaW_obs_i - mu_clr_hat, u_obs = sqrt(sigma_m^2/k + u_clr^2)",
            "guard_band": "g = k_cov * u_obs",
            "state_1_significant": "|DeltaW_adj| - g > delta",
            "state_2_within_tolerance": "|DeltaW_adj| + g <= delta",
            "state_3_indeterminate": "otherwise (must be reported; NEVER silently dropped)",
        },
        "sweep_results": sweep_rows,
        "repeat_measurements_bimodal": repeat_rows,
        "treatment_adjustment_comparison": treat_rows,
        "treatment_guard_band": treat_guard_band,
        "figures": fig_paths,
    }
    out_json = res_dir / "e12_label_uncertainty.json"
    out_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    res = run_e12()
    print(f"E12 complete in {res['runtime_s']}s | critical sigma (k=1.96) = {res['critical_sigma_within_impossible_k1p96_um']} um")
    for r in res["sweep_results"]:
        if r["dist"] == "bimodal" and r["noise_sd_um"] in (5.0, 10.2, 15.0):
            print(f"  bimodal sd={r['noise_sd_um']}: naive FP={r['naive']['fp_rate']:.3f} FN={r['naive']['fn_rate']:.3f} | "
                  f"GB95 indet={r['guard_band_95']['indeterminate_rate']:.3f} sel_bias={r['guard_band_95']['selection_bias_prev_pp']} pp | "
                  f"EB Brier={r['eb_shrinkage_mom']['brier']:.4f}")
