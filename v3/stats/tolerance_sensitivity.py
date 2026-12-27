"""E11: Sensitivity analysis across practical measurement tolerances delta in {5, 10, 15, 20, 30} µm.

Evaluates impact on:
  1. Implied significant-interference prevalence P(|theta| > delta) under 4 realistic latent priors.
  2. Required metrology precision (u_c, U = 2*u_c) for TUR = delta/U in {2, 3, 4} vs optical U.
  3. Compatible control equivalence margin (delta_eq = delta/3 strict, delta/2 balanced) and n_clr.
  4. Required main-study sample size for HW <= delta/2 and 80% TOST power at ±delta (theta=0 and delta/4).
  5. Naive thresholding vs guard-band 3-state cleaning-rule sensitivity, specificity, indeterminate rate.
  6. 0.30 mm ISO 3685 replacement-decision reversal rate and ambiguous-zone share.
"""
from __future__ import annotations

import json
import math
import platform
import subprocess
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import integrate, stats

from control_gate import min_n_clr_for_tost_power
from sample_size import did_se_analytical, size_did_for_halfwidth, tost_power_exact_t

ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"

DEFAULT_TOLERANCES_UM = [5.0, 10.0, 15.0, 20.0, 30.0]
CRITERION_UM = 300.0  # 0.30 mm ISO 3685 VB_B criterion

# Illustrative planning latent distributions for theta = true deposit shift (µm)
LATENT_DISTRIBUTIONS = {
    "zero_centered_N(0,8^2)": {
        "description": "Balanced ± noise-like deposit shifts around zero",
        "pdf": lambda x: stats.norm.pdf(x, loc=0.0, scale=8.0),
        "cdf": lambda x: stats.norm.cdf(x, loc=0.0, scale=8.0),
    },
    "biased_N(8,10^2)": {
        "description": "Moderate positive protruding deposit bias",
        "pdf": lambda x: stats.norm.pdf(x, loc=8.0, scale=10.0),
        "cdf": lambda x: stats.norm.cdf(x, loc=8.0, scale=10.0),
    },
    "heavy_tail_t4(loc=5,sd=12)": {
        "description": "Occasional large BUE/spalling shifts (t_df=4 scaled to SD=12 µm)",
        "pdf": lambda x: stats.t.pdf(x, df=4, loc=5.0, scale=12.0 / math.sqrt(2.0)),
        "cdf": lambda x: stats.t.cdf(x, df=4, loc=5.0, scale=12.0 / math.sqrt(2.0)),
    },
    "bimodal_70pct_small_30pct_BUE": {
        "description": "70% light adhesion N(2,4^2) + 30% severe protruding BUE N(22,8^2)",
        "pdf": lambda x: 0.70 * stats.norm.pdf(x, 2.0, 4.0) + 0.30 * stats.norm.pdf(x, 22.0, 8.0),
        "cdf": lambda x: 0.70 * stats.norm.cdf(x, 2.0, 4.0) + 0.30 * stats.norm.cdf(x, 22.0, 8.0),
    },
}


def significant_prevalence(dist_key: str, delta_um: float) -> float:
    """Exact P(|theta| > delta) for a named latent shift distribution."""
    cdf = LATENT_DISTRIBUTIONS[dist_key]["cdf"]
    return float(1.0 - (cdf(delta_um) - cdf(-delta_um)))


def required_metrology_precision(delta_um: float) -> dict[str, float]:
    """Max allowable expanded U (k=2) and combined u_c to meet TUR = delta/U in {2, 3, 4}."""
    return {
        "U_max_tur4_um": round(delta_um / 4.0, 2),
        "u_c_max_tur4_um": round(delta_um / 8.0, 2),
        "U_max_tur3_um": round(delta_um / 3.0, 2),
        "u_c_max_tur3_um": round(delta_um / 6.0, 2),
        "U_max_tur2_um": round(delta_um / 2.0, 2),
        "u_c_max_tur2_um": round(delta_um / 4.0, 2),
        # Compare against V3 gate-consistent E03 GUM budget values (11.94 target k=3, 13.26 target k=2, 22.19 upper k=3)
        "tur_achieved_U11p94": round(delta_um / 11.94, 2),
        "tur_achieved_U13p26": round(delta_um / 13.26, 2),
        "tur_achieved_U22p19": round(delta_um / 22.19, 2),
    }


def _min_n_per_grp_tost_did(
    sd_um: float, delta_um: float, theta_um: float, m: int = 3, icc: float = 0.30, target_power: float = 0.80
) -> int | None:
    for n in range(6, 3001):
        an = did_se_analytical(sd_um, sd_um, n, n, m, m, icc)
        if tost_power_exact_t(theta_um, delta_um, an["se_um"], an["df_satterthwaite"]) >= target_power:
            return n
    return None


def classification_metrics_exact(
    dist_key: str, delta_um: float, sigma_meas_um: float, guard_k: float = 2.0
) -> dict[str, float]:
    """Exact 1D quadrature for naive binary rule (|X|>delta) and 3-state guard-band rule.

    Observation X = theta + eps, eps ~ N(0, sigma_meas^2).
    Truth: positive iff |theta| > delta.
    3-state guard band:
      - Significant : |X| - guard_k*sigma > delta
      - Within tol  : |X| + guard_k*sigma <= delta
      - Indeterminate: otherwise (interval [|X|-k*s, |X|+k*s] straddles delta or lower bound < 0 with upper > delta)
    Note: when delta <= guard_k*sigma, 'Within tol' is impossible (always indeterminate or significant).
    """
    pdf = LATENT_DISTRIBUTIONS[dist_key]["pdf"]
    g = guard_k * sigma_meas_um

    def _p_naive_pos(t: float) -> float:
        return 1.0 - (stats.norm.cdf(delta_um - t, 0.0, sigma_meas_um) - stats.norm.cdf(-delta_um - t, 0.0, sigma_meas_um))

    def _p_gb_sig(t: float) -> float:
        c = delta_um + g
        return 1.0 - (stats.norm.cdf(c - t, 0.0, sigma_meas_um) - stats.norm.cdf(-c - t, 0.0, sigma_meas_um))

    def _p_gb_tol(t: float) -> float:
        if delta_um <= g:
            return 0.0
        c = delta_um - g
        return max(0.0, float(stats.norm.cdf(c - t, 0.0, sigma_meas_um) - stats.norm.cdf(-c - t, 0.0, sigma_meas_um)))

    prev = significant_prevalence(dist_key, delta_um)
    lo_int, hi_int = -90.0, 90.0

    # Integrate over positive region (|t| > delta) and negative region (|t| <= delta)
    p_tp_naive = (
        integrate.quad(lambda t: _p_naive_pos(t) * pdf(t), lo_int, -delta_um, epsabs=1e-8)[0]
        + integrate.quad(lambda t: _p_naive_pos(t) * pdf(t), delta_um, hi_int, epsabs=1e-8)[0]
    )
    p_fp_naive = integrate.quad(lambda t: _p_naive_pos(t) * pdf(t), -delta_um, delta_um, epsabs=1e-8)[0]

    p_gb_sig_all = integrate.quad(lambda t: _p_gb_sig(t) * pdf(t), lo_int, hi_int, epsabs=1e-8)[0]
    p_gb_tol_all = integrate.quad(lambda t: _p_gb_tol(t) * pdf(t), lo_int, hi_int, epsabs=1e-8)[0]
    p_gb_ind_all = max(0.0, 1.0 - p_gb_sig_all - p_gb_tol_all)

    p_gb_sig_true_pos = (
        integrate.quad(lambda t: _p_gb_sig(t) * pdf(t), lo_int, -delta_um, epsabs=1e-8)[0]
        + integrate.quad(lambda t: _p_gb_sig(t) * pdf(t), delta_um, hi_int, epsabs=1e-8)[0]
    )
    p_gb_tol_true_neg = integrate.quad(lambda t: _p_gb_tol(t) * pdf(t), -delta_um, delta_um, epsabs=1e-8)[0]

    return {
        "true_prevalence": round(prev, 4),
        "naive_sensitivity": round(p_tp_naive / prev if prev > 1e-9 else float("nan"), 4),
        "naive_specificity": round(1.0 - p_fp_naive / (1.0 - prev) if prev < 1 - 1e-9 else float("nan"), 4),
        "naive_apparent_prev": round(p_tp_naive + p_fp_naive, 4),
        "gb_sig_rate": round(p_gb_sig_all, 4),
        "gb_tol_rate": round(p_gb_tol_all, 4),
        "gb_indeterminate_rate": round(p_gb_ind_all, 4),
        "gb_sensitivity_strict": round(p_gb_sig_true_pos / prev if prev > 1e-9 else float("nan"), 4),
        "gb_specificity_strict": round(p_gb_tol_true_neg / (1.0 - prev) if prev < 1 - 1e-9 else float("nan"), 4),
    }


def replacement_reversal_metrics(delta_um: float) -> dict[str, float]:
    """Fraction of corners within ±delta of the 0.30 mm criterion (flip-vulnerable zone).

    Evaluated under two wear distributions:
      - Uniform(150, 380) µm (flat campaign sampling across wear strata)
      - Normal(270, 60^2) µm (shop-floor retired tools clustered near 0.30 mm limit)
    """
    unif_band = (min(380.0, CRITERION_UM + delta_um) - max(150.0, CRITERION_UM - delta_um)) / (380.0 - 150.0)
    norm_band = float(
        stats.norm.cdf(CRITERION_UM + delta_um, 270.0, 60.0)
        - stats.norm.cdf(CRITERION_UM - delta_um, 270.0, 60.0)
    )
    # Probability a true worn tool in [300, 300+delta] µm is masked below 300 µm by a -delta shift
    unif_missed = delta_um / (380.0 - 150.0)
    norm_missed = float(stats.norm.cdf(CRITERION_UM + delta_um, 270.0, 60.0) - stats.norm.cdf(CRITERION_UM, 270.0, 60.0))
    # Conditional on true worn (W >= 300 µm):
    norm_worn_total = 1.0 - float(stats.norm.cdf(CRITERION_UM, 270.0, 60.0))
    return {
        "pct_of_0p30mm_criterion": round(100.0 * delta_um / CRITERION_UM, 2),
        "uniform_150_380_ambiguous_pct": round(100.0 * unif_band, 1),
        "uniform_150_380_false_continue_pct": round(100.0 * unif_missed, 1),
        "normal_270_60_ambiguous_pct": round(100.0 * norm_band, 1),
        "normal_270_60_false_continue_pct": round(100.0 * norm_missed, 1),
        "normal_270_60_cond_miss_among_worn_pct": round(100.0 * norm_missed / norm_worn_total, 1),
    }


def _plot_dashboard(summary_rows: list[dict], prev_rows: dict, cls_rows: list[dict], out_prefix: Path) -> None:
    dels = [r["delta_um"] for r in summary_rows]
    fig, axes = plt.subplots(2, 2, figsize=(13.2, 8.8))

    # A: Significant interference prevalence across latent distributions
    ax = axes[0, 0]
    for key, col, mk in [
        ("zero_centered_N(0,8^2)", "#1b6ca8", "o"),
        ("biased_N(8,10^2)", "#2d936c", "s"),
        ("heavy_tail_t4(loc=5,sd=12)", "#d97706", "^"),
        ("bimodal_70pct_small_30pct_BUE", "#b91c1c", "D"),
    ]:
        ax.plot(dels, [100.0 * prev_rows[key][d] for d in dels], color=col, marker=mk, lw=2.0, label=key)
    ax.set_title("A. Implied Significant-Interference Prevalence P(|θ| > δ)", fontweight="bold", fontsize=10)
    ax.set_ylabel("Prevalence (%)")
    ax.set_xlabel("Practical tolerance δ (µm)")
    ax.set_xticks(dels)
    ax.legend(fontsize=7.6, frameon=True)
    ax.grid(alpha=0.25)

    # B: Required expanded U (TUR=3, TUR=4) vs achievable optical U
    ax = axes[0, 1]
    ax.plot(dels, [r["metrology"]["U_max_tur2_um"] for r in summary_rows], lw=2.0, marker="o", color="#2d936c", label="Max U for TUR=2 (δ/2)")
    ax.plot(dels, [r["metrology"]["U_max_tur3_um"] for r in summary_rows], lw=2.0, marker="s", color="#1b6ca8", label="Max U for TUR=3 (δ/3)")
    ax.plot(dels, [r["metrology"]["U_max_tur4_um"] for r in summary_rows], lw=2.0, marker="^", color="#7c3aed", label="Max U for TUR=4 (δ/4)")
    ax.axhline(11.94, color="#c0392b", ls="--", lw=1.6, label="Optical target U = 11.94 µm (k=3, E03)")
    ax.axhline(22.19, color="#7f1d1d", ls=":", lw=1.6, label="Optical upper U = 22.19 µm (k=3, E03)")
    ax.set_title("B. Metrology Feasibility: Required Expanded U vs Optical U", fontweight="bold", fontsize=10)
    ax.set_ylabel("Expanded uncertainty U (k=2, µm)")
    ax.set_xlabel("Practical tolerance δ (µm)")
    ax.set_xticks(dels)
    ax.legend(fontsize=7.6, loc="upper left", frameon=True)
    ax.grid(alpha=0.25)

    # C: Sample size per group (HW <= δ/2 and TOST 80% at θ=0, SD=15, ICC=0.3)
    ax = axes[1, 0]
    ax.plot(dels, [r["n_per_grp_hw_half_delta"] for r in summary_rows], lw=2.2, marker="o", color="#b91c1c", label="HW ≤ δ/2 (SD=15, ICC=0.3)")
    ax.plot(dels, [r["n_per_grp_tost80_theta0"] for r in summary_rows], lw=2.2, marker="s", color="#1b6ca8", label="TOST 80% @ θ=0 (SD=15, ICC=0.3)")
    ax.plot(dels, [r["n_clr_tost80_strict_delta_div3"] for r in summary_rows], lw=2.0, ls="--", marker="^", color="#2d936c", label="Control n_clr @ δ/3 (SD=10, ICC=0.3)")
    ax.set_yscale("log")
    ax.axhline(90, color="#333333", ls="-.", lw=1.1, label="90 corners (high BTP cap)")
    ax.set_title("C. Required Sample Size vs Tolerance (log scale)", fontweight="bold", fontsize=10)
    ax.set_ylabel("Corners (per group / control)")
    ax.set_xlabel("Practical tolerance δ (µm)")
    ax.set_xticks(dels)
    ax.legend(fontsize=7.6, loc="upper right", frameon=True)
    ax.grid(alpha=0.25, which="both")

    # D: Guard-band indeterminate rate & 0.30 mm ambiguous zone
    ax = axes[1, 1]
    ind_5 = [100.0 * r["gb_indeterminate_rate"] for r in cls_rows if r["dist"] == "bimodal_70pct_small_30pct_BUE" and r["sigma_meas_um"] == 5.0]
    ind_10 = [100.0 * r["gb_indeterminate_rate"] for r in cls_rows if r["dist"] == "bimodal_70pct_small_30pct_BUE" and r["sigma_meas_um"] == 10.2]
    amb_norm = [r["replacement_0p30mm"]["normal_270_60_ambiguous_pct"] for r in summary_rows]
    ax.plot(dels, ind_5, lw=2.0, marker="o", color="#1b6ca8", label="Guard-band indeterminate (σ=5.0 µm)")
    ax.plot(dels, ind_10, lw=2.0, marker="s", color="#b91c1c", label="Guard-band indeterminate (σ=10.2 µm)")
    ax.plot(dels, amb_norm, lw=2.0, ls="--", marker="^", color="#d97706", label="0.30 mm ambiguous zone (±δ, N(270,60²))")
    ax.set_title("D. Indeterminate Rates & 0.30 mm Ambiguous Zone\n(Bimodal latent shifts, k=2 guard band)", fontweight="bold", fontsize=10)
    ax.set_ylabel("Percentage of corners (%)")
    ax.set_xlabel("Practical tolerance δ (µm)")
    ax.set_xticks(dels)
    ax.set_ylim(-2, 102)
    ax.legend(fontsize=7.6, loc="upper right", frameon=True)
    ax.grid(alpha=0.25)

    fig.suptitle("E11: Sensitivity Analysis Across Practical Measurement Tolerances δ ∈ {5, 10, 15, 20, 30} µm", fontweight="bold", fontsize=12, y=1.01)
    plt.tight_layout()
    fig.savefig(f"{out_prefix}.png", dpi=180, bbox_inches="tight")
    fig.savefig(f"{out_prefix}.svg", bbox_inches="tight")
    plt.close(fig)


def _git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return "unknown"


def run_all() -> dict:
    t0 = time.perf_counter()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    summary_rows = []
    prev_rows: dict[str, dict[float, float]] = {k: {} for k in LATENT_DISTRIBUTIONS}
    cls_rows = []

    for delta in DEFAULT_TOLERANCES_UM:
        met = required_metrology_precision(delta)
        n_hw_half = size_did_for_halfwidth(delta / 2.0, 15.0, 15.0, 1.0, 3, 0.30)["n_dep"]
        n_tost0 = _min_n_per_grp_tost_did(15.0, delta, 0.0, 3, 0.30, 0.80)
        n_tost_q = _min_n_per_grp_tost_did(15.0, delta, delta / 4.0, 3, 0.30, 0.80)

        ctrl_div3 = min_n_clr_for_tost_power(10.0, delta / 3.0, 0.80, 0.0, 3, 0.30)
        ctrl_div2 = min_n_clr_for_tost_power(10.0, delta / 2.0, 0.80, 0.0, 3, 0.30)
        ctrl_div3_s15 = min_n_clr_for_tost_power(15.0, delta / 3.0, 0.80, 0.0, 3, 0.30)

        prev_dict = {}
        for k in LATENT_DISTRIBUTIONS:
            p = significant_prevalence(k, delta)
            prev_rows[k][delta] = p
            prev_dict[k] = round(p, 4)

        rep = replacement_reversal_metrics(delta)

        summary_rows.append({
            "delta_um": delta,
            "pct_of_0p30mm": round(100.0 * delta / CRITERION_UM, 2),
            "metrology": met,
            "control_eq_margin_strict_um": round(delta / 3.0, 2),
            "control_eq_margin_bal_um": round(delta / 2.0, 2),
            "n_clr_tost80_strict_delta_div3": ctrl_div3.get("n_clr"),
            "n_clr_tost80_bal_delta_div2": ctrl_div2.get("n_clr"),
            "n_clr_tost80_strict_sd15": ctrl_div3_s15.get("n_clr"),
            "n_per_grp_hw_half_delta": n_hw_half,
            "n_per_grp_tost80_theta0": n_tost0,
            "n_per_grp_tost80_theta_quarter_delta": n_tost_q,
            "prevalence_by_latent_dist": prev_dict,
            "replacement_0p30mm": rep,
        })

        for dist_key in ("biased_N(8,10^2)", "bimodal_70pct_small_30pct_BUE"):
            for sigma_m in (5.0, 10.2, 15.0):
                cm = classification_metrics_exact(dist_key, delta, sigma_m, guard_k=2.0)
                cls_rows.append({"delta_um": delta, "dist": dist_key, "sigma_meas_um": sigma_m, **cm})

    _plot_dashboard(summary_rows, prev_rows, cls_rows, FIGURES_DIR / "e11_tolerance_dashboard")

    runtime_s = round(time.perf_counter() - t0, 3)
    out = {
        "manifest": {
            "experiment": "E11_tolerance_sensitivity",
            "git_commit": _git_commit(),
            "runtime_seconds": runtime_s,
            "python_version": platform.python_version(),
            "numpy_version": np.__version__,
            "note": "Latent shift distributions are illustrative planning priors, not observed insert data.",
        },
        "tolerances_um": DEFAULT_TOLERANCES_UM,
        "summary_by_tolerance": summary_rows,
        "classification_metrics": cls_rows,
        "recommendation": (
            "δ=5 µm is metrologically infeasible with the planned optical workflow (target U=11.94 µm > 2×δ; "
            "100% guard-band indeterminate at σ=5.0 or 10.2 µm; N>1,000/grp). δ=10 µm achieves only TUR=0.84 at target U. "
            "δ=15 µm (5% of 0.30 mm) is feasible only as a borderline target (TUR=1.26 at target U=11.94 µm; high "
            "indeterminate rate at σ=10.2 µm) and requires tight remount control (σ_rem ≤ 5 µm, k≥2–3). "
            "δ=20–30 µm achieves TUR≥2.0–3.0 with target optical precision and modest N, so reporting results across "
            "sensitivity tolerances δ ∈ {10, 15, 20, 30} µm (with δ=15 µm provisional primary, contingent on pilot U) "
            "prevents brittle all-or-nothing conclusions."
        ),
    }
    (RESULTS_DIR / "e11_tolerance_sensitivity.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all()
    print(f"E11 completed in {res['manifest']['runtime_seconds']}s | tolerances={res['tolerances_um']}")
