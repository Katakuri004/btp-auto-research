"""Blocker F / E01: Control-gate inversion analysis and 3-state TOST equivalence gate.

Compares:
  1. Naive point gate (V2 baseline text): fail if |mean| > delta_eq.
  2. V2 inverted 95% CI gate: fail ONLY if entire 95% CI lies outside [-delta_eq, +delta_eq].
     Accepts whenever the 95% CI overlaps [-delta_eq, +delta_eq] -> inflates false acceptance
     as noise/SE grows or sample size shrinks!
  3. Proper 3-state TOST equivalence gate (90% CI vs [-delta_eq, +delta_eq], alpha=0.05/side):
       - "equivalent"    : entire 90% CI inside [-delta_eq, +delta_eq] (PASS)
       - "unacceptable"  : entire 90% CI outside [-delta_eq, +delta_eq] (FAIL)
       - "inconclusive"  : 90% CI crosses a margin bound (PAUSE / UNDERPOWERED)
     (Also tracks 95% CI wholly outside [-delta_eq, +delta_eq] for strict two-sided rejection.)

Outputs JSON results to v3/stats/results/e01_control_gate.json and PNG/SVG plots to
v3/stats/figures/.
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

ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"

DEFAULT_SEED = 20261227


# ---------------------------------------------------------------------------
# Analytical formulas
# ---------------------------------------------------------------------------

def deff(m_per_insert: float, icc: float) -> float:
    """Kish-style equal-cluster design effect."""
    if m_per_insert < 1.0 or not (0.0 <= icc < 1.0):
        raise ValueError("Require m_per_insert >= 1 and 0 <= icc < 1")
    return 1.0 + (m_per_insert - 1.0) * icc


def effective_se(sd_um: float, n_clr: int, m_per_insert: float = 1.0, icc: float = 0.0) -> float:
    """Standard error of control mean accounting for equal-cluster DEFF."""
    return sd_um * math.sqrt(deff(m_per_insert, icc) / n_clr)


def analytical_naive_point_gate(
    true_shift_um: float, se_um: float, delta_eq_um: float = 5.0
) -> dict[str, float]:
    """Probabilities for |mean| <= delta_eq (normal approximation)."""
    p_acc = float(
        stats.norm.cdf((delta_eq_um - true_shift_um) / se_um)
        - stats.norm.cdf((-delta_eq_um - true_shift_um) / se_um)
    )
    return {"p_accept": p_acc, "p_reject": 1.0 - p_acc}


def analytical_v2_gate_normal(
    true_shift_um: float, se_um: float, delta_eq_um: float = 5.0, alpha: float = 0.05
) -> dict[str, float]:
    """Exact normal-approx probabilities for V2 gate: fail ONLY if 95% CI wholly outside [-d, +d].

    Accept iff [xbar - z*SE, xbar + z*SE] overlaps [-d, +d], i.e., |xbar| <= d + z*SE.
    """
    z = float(stats.norm.ppf(1.0 - alpha / 2.0))
    thresh = delta_eq_um + z * se_um
    p_acc = float(
        stats.norm.cdf((thresh - true_shift_um) / se_um)
        - stats.norm.cdf((-thresh - true_shift_um) / se_um)
    )
    return {"p_accept": p_acc, "p_reject": 1.0 - p_acc, "accept_half_threshold_um": thresh}


def analytical_v2_gate_t(
    true_shift_um: float, se_um: float, df: int, delta_eq_um: float = 5.0, alpha: float = 0.05
) -> dict[str, float]:
    """Exact Student-t probabilities for V2 gate (non-central t tail integration).

    V2 rejects iff xbar - t_crit*s/sqrt(n) > d  OR  xbar + t_crit*s/sqrt(n) < -d.
    """
    t_crit = float(stats.t.ppf(1.0 - alpha / 2.0, df))

    def _integrand(x: float) -> float:
        v = math.sqrt(x / df)
        hi = (delta_eq_um - true_shift_um) / se_um + t_crit * v
        lo = (-delta_eq_um - true_shift_um) / se_um - t_crit * v
        prob = stats.norm.cdf(hi) - stats.norm.cdf(lo)
        return prob * stats.chi2.pdf(x, df)

    p_acc, _ = integrate.quad(_integrand, 0.0, np.inf, epsabs=1e-10, epsrel=1e-9, limit=200)
    p_acc = max(0.0, min(1.0, float(p_acc)))
    return {"p_accept": p_acc, "p_reject": 1.0 - p_acc}


def classify_tost_3state(
    ci90_low: float, ci90_high: float, delta_eq_um: float
) -> str:
    """Classify a single 90% CI against [-delta_eq, +delta_eq] into 3 mutually exclusive states."""
    if ci90_low > ci90_high:
        raise ValueError("ci90_low must be <= ci90_high")
    if delta_eq_um <= 0.0:
        raise ValueError("delta_eq_um must be > 0")
    if ci90_low >= -delta_eq_um and ci90_high <= delta_eq_um:
        return "equivalent"
    if ci90_low > delta_eq_um or ci90_high < -delta_eq_um:
        return "unacceptable"
    return "inconclusive"


def analytical_tost_3state_t(
    true_shift_um: float,
    se_um: float,
    df: int,
    delta_eq_um: float = 5.0,
    alpha_one_sided: float = 0.05,
) -> dict[str, float]:
    """Exact finite-sample Student-t probabilities for 3-state TOST gate (90% CI at alpha=0.05/side).

    States:
      - equivalent   : [xbar - t*S/sqrt(n), xbar + t*S/sqrt(n)] subseteq [-d, +d]
      - unacceptable : xbar - t*S/sqrt(n) > +d  OR  xbar + t*S/sqrt(n) < -d
      - inconclusive : complement (1 - p_eq - p_unacc)
    """
    t_crit = float(stats.t.ppf(1.0 - alpha_one_sided, df))
    v_max = delta_eq_um / (t_crit * se_um)
    x_max = df * v_max * v_max

    def _eq_integrand(x: float) -> float:
        v = math.sqrt(x / df)
        hi = (delta_eq_um - true_shift_um) / se_um - t_crit * v
        lo = (-delta_eq_um - true_shift_um) / se_um + t_crit * v
        if hi <= lo:
            return 0.0
        return (stats.norm.cdf(hi) - stats.norm.cdf(lo)) * stats.chi2.pdf(x, df)

    def _unacc_integrand(x: float) -> float:
        v = math.sqrt(x / df)
        p_pos = 1.0 - stats.norm.cdf((delta_eq_um - true_shift_um) / se_um + t_crit * v)
        p_neg = stats.norm.cdf((-delta_eq_um - true_shift_um) / se_um - t_crit * v)
        return (p_pos + p_neg) * stats.chi2.pdf(x, df)

    p_eq, _ = integrate.quad(_eq_integrand, 0.0, x_max, epsabs=1e-10, epsrel=1e-9, limit=200)
    p_unacc, _ = integrate.quad(_unacc_integrand, 0.0, np.inf, epsabs=1e-10, epsrel=1e-9, limit=200)
    p_eq = max(0.0, min(1.0, float(p_eq)))
    p_unacc = max(0.0, min(1.0, float(p_unacc)))
    p_inc = max(0.0, 1.0 - p_eq - p_unacc)
    return {
        "p_equivalent": p_eq,
        "p_unacceptable": p_unacc,
        "p_inconclusive": p_inc,
    }


def analytical_tost_3state_normal(
    true_shift_um: float,
    se_um: float,
    delta_eq_um: float = 5.0,
    alpha_one_sided: float = 0.05,
) -> dict[str, float]:
    """Normal-approximation 3-state TOST probabilities (large-df limit)."""
    z = float(stats.norm.ppf(1.0 - alpha_one_sided))
    hi_eq = (delta_eq_um - true_shift_um) / se_um - z
    lo_eq = (-delta_eq_um - true_shift_um) / se_um + z
    p_eq = max(0.0, float(stats.norm.cdf(hi_eq) - stats.norm.cdf(lo_eq))) if hi_eq > lo_eq else 0.0
    p_pos = 1.0 - float(stats.norm.cdf((delta_eq_um - true_shift_um) / se_um + z))
    p_neg = float(stats.norm.cdf((-delta_eq_um - true_shift_um) / se_um - z))
    p_unacc = max(0.0, min(1.0, p_pos + p_neg))
    p_inc = max(0.0, 1.0 - p_eq - p_unacc)
    return {
        "p_equivalent": p_eq,
        "p_unacceptable": p_unacc,
        "p_inconclusive": p_inc,
    }


def v2_inversion_proof_summary() -> dict:
    """Prove analytically why V2's gate fails to protect against harmful treatment shifts."""
    cases = []
    for n_clr, sd in [(10, 10.2), (10, 15.0), (10, 20.0), (20, 15.0), (6, 15.0)]:
        se = sd / math.sqrt(n_clr)
        df = n_clr - 1
        t95 = float(stats.t.ppf(0.975, df))
        hw_expected = t95 * se
        # Threshold |theta| where V2 accepts with 50% probability (approx normal: delta + t95*SE)
        theta_50_approx = 5.0 + hw_expected
        row = {
            "n_clr": n_clr,
            "sd_um": sd,
            "se_um": round(se, 3),
            "df": df,
            "t_crit_95": round(t95, 4),
            "expected_ci95_hw_um": round(hw_expected, 2),
            "approx_shift_for_50pct_accept_um": round(theta_50_approx, 2),
            "v2_accept_at_0um": round(analytical_v2_gate_t(0.0, se, df, 5.0)["p_accept"], 4),
            "v2_accept_at_5um": round(analytical_v2_gate_t(5.0, se, df, 5.0)["p_accept"], 4),
            "v2_accept_at_10um": round(analytical_v2_gate_t(10.0, se, df, 5.0)["p_accept"], 4),
            "v2_accept_at_15um": round(analytical_v2_gate_t(15.0, se, df, 5.0)["p_accept"], 4),
            "tost_eq_at_0um": round(analytical_tost_3state_t(0.0, se, df, 5.0)["p_equivalent"], 4),
            "tost_eq_at_5um": round(analytical_tost_3state_t(5.0, se, df, 5.0)["p_equivalent"], 4),
            "tost_eq_at_10um": round(analytical_tost_3state_t(10.0, se, df, 5.0)["p_equivalent"], 4),
            "tost_unacc_at_10um": round(analytical_tost_3state_t(10.0, se, df, 5.0)["p_unacceptable"], 4),
            "tost_inc_at_0um": round(analytical_tost_3state_t(0.0, se, df, 5.0)["p_inconclusive"], 4),
            "naive_false_fail_at_0um": round(analytical_naive_point_gate(0.0, se, 5.0)["p_reject"], 4),
        }
        cases.append(row)
    return {
        "theorem": (
            "V2 rejects iff |xbar| > delta + t_{df,0.975} * s/sqrt(n). Therefore, as noise SD grows "
            "or n_clr shrinks (increasing SE), the acceptance region widens unboundedly: "
            "P_accept(theta) -> 1 for ANY finite harmful shift theta as SE -> infinity. "
            "At the true boundary |theta| = delta, P_accept >= 0.50 (strictly > 0.50 for all SE > 0). "
            "In contrast, TOST requires |xbar| <= delta - t_{df,0.95} * s/sqrt(n): the acceptance region "
            "shrinks to empty when SE is too large, protecting Type I error at <= 0.05 for all |theta| >= delta "
            "and routing underpowered studies to 'inconclusive'."
        ),
        "cases": cases,
    }


# ---------------------------------------------------------------------------
# Monte Carlo simulations (vectorized)
# ---------------------------------------------------------------------------

def _draw_clustered_data(
    rng: np.random.Generator,
    n_sim: int,
    n_clr: int,
    true_shift_um: float,
    sd_um: float,
    m_per_insert: int = 1,
    icc: float = 0.0,
    distribution: str = "normal",
    outlier_frac: float = 0.0,
    outlier_shift_sd: float = 3.5,
    outlier_mode: str = "symmetric",
    var_het_ratio: float = 1.0,
    missing_frac: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate (n_sim, n_clr) corner observations and (n_sim, n_clr) insert IDs (0..K-1).

    When m_per_insert > 1 and n_clr not divisible by m_per_insert, the last insert gets
    the remainder corners (variable final cluster size).
    """
    insert_ids = np.arange(n_clr) // m_per_insert
    n_inserts = int(insert_ids.max()) + 1

    sd_between = sd_um * math.sqrt(icc)
    sd_within = sd_um * math.sqrt(1.0 - icc)

    if var_het_ratio > 1.0:
        # Half inserts lower variance, half higher variance, mean variance preserved = sd_um^2
        # v_lo + v_hi = 2*v_bar, v_hi/v_lo = var_het_ratio
        v_lo = 2.0 / (1.0 + var_het_ratio)
        v_hi = var_het_ratio * v_lo
        scale_per_insert = np.where(np.arange(n_inserts) % 2 == 0, math.sqrt(v_lo), math.sqrt(v_hi))
    else:
        scale_per_insert = np.ones(n_inserts)

    def _unit_rv(shape: tuple[int, ...]) -> np.ndarray:
        if distribution == "normal":
            return rng.standard_normal(shape)
        if distribution == "t4":
            # Student-t df=4 has variance df/(df-2) = 2.0
            return rng.standard_t(df=4, size=shape) / math.sqrt(2.0)
        if distribution == "skewed":
            # Centered Gamma(shape=1.5, scale=1) scaled to unit variance -> skewness = 2/sqrt(1.5) = 1.63
            k = 1.5
            raw = rng.gamma(shape=k, scale=1.0, size=shape)
            return (raw - k) / math.sqrt(k)
        raise ValueError(f"Unknown distribution: {distribution}")

    u_ins = _unit_rv((n_sim, n_inserts)) * sd_between * scale_per_insert[None, :]
    e_cor = _unit_rv((n_sim, n_clr)) * sd_within * scale_per_insert[insert_ids][None, :]
    y = true_shift_um + u_ins[:, insert_ids] + e_cor

    if outlier_frac > 0.0:
        mask = rng.random((n_sim, n_clr)) < outlier_frac
        if outlier_mode == "symmetric":
            signs = rng.choice([-1.0, 1.0], size=(n_sim, n_clr))
            y = np.where(mask, y + signs * outlier_shift_sd * sd_um, y)
        elif outlier_mode == "positive":
            y = np.where(mask, y + outlier_shift_sd * sd_um, y)
        else:
            raise ValueError(f"Unknown outlier_mode: {outlier_mode}")

    if missing_frac > 0.0:
        miss = rng.random((n_sim, n_clr)) < missing_frac
        y = np.where(miss, np.nan, y)

    return y, insert_ids


def _compute_ci_stats(
    y: np.ndarray, insert_ids: np.ndarray, cluster_level: bool
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (mean, se, df) arrays of shape (n_sim,). Supports NaN missingness."""
    n_sim, _ = y.shape
    if not cluster_level:
        valid = np.isfinite(y)
        n_eff = valid.sum(axis=1)
        mean = np.nanmean(y, axis=1)
        # Sample SD with ddof=1 handling variable n_eff
        centered = np.where(valid, y - mean[:, None], 0.0)
        ss = np.sum(centered * centered, axis=1)
        df = np.maximum(n_eff - 1, 1)
        sd = np.sqrt(ss / df)
        se = sd / np.sqrt(np.maximum(n_eff, 1))
        return mean, se, df.astype(float)

    # Insert-level equal-insert cluster summary (robust for unequal cluster sizes & missingness)
    n_inserts = int(insert_ids.max()) + 1
    ins_means = np.full((n_sim, n_inserts), np.nan)
    for g in range(n_inserts):
        cols = y[:, insert_ids == g]
        with np.errstate(all="ignore"):
            ins_means[:, g] = np.nanmean(cols, axis=1)
    valid_g = np.isfinite(ins_means)
    k_eff = valid_g.sum(axis=1)
    mean = np.nanmean(ins_means, axis=1)
    centered = np.where(valid_g, ins_means - mean[:, None], 0.0)
    df = np.maximum(k_eff - 1, 1)
    sd_g = np.sqrt(np.sum(centered * centered, axis=1) / df)
    se = sd_g / np.sqrt(np.maximum(k_eff, 1))
    return mean, se, df.astype(float)


def simulate_gates(
    rng: np.random.Generator,
    n_sim: int,
    n_clr: int,
    true_shift_um: float,
    sd_um: float,
    delta_eq_um: float = 5.0,
    m_per_insert: int = 1,
    icc: float = 0.0,
    distribution: str = "normal",
    outlier_frac: float = 0.0,
    outlier_shift_sd: float = 3.5,
    outlier_mode: str = "symmetric",
    var_het_ratio: float = 1.0,
    missing_frac: float = 0.0,
    use_cluster_inference: bool = False,
) -> dict[str, float]:
    """Run vectorized MC evaluating Naive, V2 95% CI, and TOST 3-state gates."""
    y, insert_ids = _draw_clustered_data(
        rng=rng,
        n_sim=n_sim,
        n_clr=n_clr,
        true_shift_um=true_shift_um,
        sd_um=sd_um,
        m_per_insert=m_per_insert,
        icc=icc,
        distribution=distribution,
        outlier_frac=outlier_frac,
        outlier_shift_sd=outlier_shift_sd,
        outlier_mode=outlier_mode,
        var_het_ratio=var_het_ratio,
        missing_frac=missing_frac,
    )
    mean, se, df = _compute_ci_stats(y, insert_ids, cluster_level=use_cluster_inference)

    # Guard against degenerate draws where too few observations remain after missingness
    valid_run = np.isfinite(mean) & np.isfinite(se) & (df >= 1)
    if missing_frac > 0.0:
        n_min = 3 if not use_cluster_inference else 2
        if use_cluster_inference:
            n_inserts = int(insert_ids.max()) + 1
            ins_ok = np.zeros((n_sim, n_inserts), dtype=bool)
            for g in range(n_inserts):
                ins_ok[:, g] = np.isfinite(y[:, insert_ids == g]).any(axis=1)
            valid_run &= ins_ok.sum(axis=1) >= n_min
        else:
            valid_run &= np.isfinite(y).sum(axis=1) >= n_min

    mean = mean[valid_run]
    se = se[valid_run]
    df = df[valid_run]
    n_ok = len(mean)
    if n_ok == 0:
        return {"n_ok": 0}

    # Exact t critical per draw (handles variable df under missingness)
    unique_dfs = np.unique(df)
    t95 = np.empty_like(df)
    t90 = np.empty_like(df)
    for d in unique_dfs:
        idx = df == d
        t95[idx] = stats.t.ppf(0.975, d)
        t90[idx] = stats.t.ppf(0.95, d)

    hw95 = t95 * se
    hw90 = t90 * se
    lo95, hi95 = mean - hw95, mean + hw95
    lo90, hi90 = mean - hw90, mean + hw90

    # 1. Naive point gate
    naive_acc = np.abs(mean) <= delta_eq_um

    # 2. V2 inverted 95% CI gate (reject ONLY if wholly outside [-d, +d])
    v2_rej = (lo95 > delta_eq_um) | (hi95 < -delta_eq_um)
    v2_acc = ~v2_rej

    # 3. TOST 3-state gate (90% CI)
    tost_eq = (lo90 >= -delta_eq_um) & (hi90 <= delta_eq_um)
    tost_unacc = (lo90 > delta_eq_um) | (hi90 < -delta_eq_um)
    tost_inc = ~(tost_eq | tost_unacc)

    # Also track strict 95% CI wholly outside for comparison
    tost_unacc_95 = v2_rej

    # Coverage of true_shift_um by 95% CI
    cov95 = (lo95 <= true_shift_um) & (true_shift_um <= hi95)

    return {
        "n_ok": int(n_ok),
        "mean_hw95_um": float(np.mean(hw95)),
        "mean_hw90_um": float(np.mean(hw90)),
        "coverage_95": float(np.mean(cov95)),
        "naive_p_accept": float(np.mean(naive_acc)),
        "naive_p_reject": float(np.mean(~naive_acc)),
        "v2_p_accept": float(np.mean(v2_acc)),
        "v2_p_reject": float(np.mean(v2_rej)),
        "tost_p_equivalent": float(np.mean(tost_eq)),
        "tost_p_unacceptable": float(np.mean(tost_unacc)),
        "tost_p_inconclusive": float(np.mean(tost_inc)),
        "tost_p_unacceptable_95": float(np.mean(tost_unacc_95)),
    }


def min_n_clr_for_tost_power(
    sd_um: float,
    delta_eq_um: float,
    target_power: float = 0.80,
    true_shift_um: float = 0.0,
    m_per_insert: int = 3,
    icc: float = 0.0,
) -> dict:
    """Minimum n_clr (and inserts) for TOST equivalence power >= target_power."""
    for n in range(4, 2001):
        if icc > 0.0 and m_per_insert > 1:
            n_ins = math.ceil(n / m_per_insert)
            # Effective insert-level df = n_ins - 1 (conservative vs Satterthwaite)
            df = max(n_ins - 1, 1)
            se = effective_se(sd_um, n, m_per_insert, icc)
        else:
            df = n - 1
            se = sd_um / math.sqrt(n)
        res = analytical_tost_3state_t(true_shift_um, se, df, delta_eq_um)
        if res["p_equivalent"] >= target_power:
            return {
                "n_clr": n,
                "n_inserts": math.ceil(n / m_per_insert),
                "df": df,
                "se_um": round(se, 3),
                "power": round(res["p_equivalent"], 4),
            }
    return {"n_clr": None, "note": ">2000"}


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def _plot_v2_vs_tost_oc(core_grid: list[dict], out_prefix: Path) -> None:
    """Operating characteristics across true shift for SD in {5, 10, 15, 20}, n_clr=10 & 30, margin=5."""
    fig, axes = plt.subplots(2, 4, figsize=(14.5, 7.2), sharex=True, sharey=True)
    sds = [5.0, 10.0, 15.0, 20.0]
    ns = [10, 30]
    c_v2 = "#c0392b"
    c_eq = "#1f7a5c"
    c_inc = "#d9822b"
    c_un = "#3b4c5e"

    for r_idx, n_clr in enumerate(ns):
        for c_idx, sd in enumerate(sds):
            ax = axes[r_idx, c_idx]
            rows = [
                x for x in core_grid
                if x["sd_um"] == sd and x["n_clr"] == n_clr and x["delta_eq_um"] == 5.0
            ]
            rows.sort(key=lambda x: x["true_shift_um"])
            xs = [x["true_shift_um"] for x in rows]
            ax.plot(xs, [x["v2_p_accept"] for x in rows], color=c_v2, lw=2.2, ls="-", label="V2 gate: Accept")
            ax.plot(xs, [x["tost_p_equivalent"] for x in rows], color=c_eq, lw=2.2, marker="o", ms=3.5, label="TOST: Equivalent (PASS)")
            ax.plot(xs, [x["tost_p_inconclusive"] for x in rows], color=c_inc, lw=1.8, ls="--", label="TOST: Inconclusive")
            ax.plot(xs, [x["tost_p_unacceptable"] for x in rows], color=c_un, lw=1.8, ls=":", label="TOST: Unacceptable (FAIL)")
            ax.axvline(5.0, color="#666666", lw=1.0, ls="-.", alpha=0.7)
            ax.axhline(0.05, color="#888888", lw=0.8, ls=":", alpha=0.7)
            ax.set_title(f"n_clr={n_clr}, SD={sd:.0f} µm", fontsize=10, fontweight="bold")
            ax.grid(alpha=0.22)
            ax.set_ylim(-0.02, 1.03)
            if c_idx == 0:
                ax.set_ylabel(f"Probability\n(n_clr = {n_clr})", fontsize=9.5)
            if r_idx == 1:
                ax.set_xlabel("True control shift |θ| (µm)", fontsize=9.5)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, 0.99))
    fig.suptitle(
        "E01: V2 Inverted 95% CI Gate vs 3-State TOST Gate (margin ±5 µm, independent normal, MC=10,000)",
        fontsize=11.5, fontweight="bold", y=1.035,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(f"{out_prefix}.png", dpi=180, bbox_inches="tight")
    fig.savefig(f"{out_prefix}.svg", bbox_inches="tight")
    plt.close(fig)


def _plot_tost_margins_nclr(margin_grid: list[dict], out_prefix: Path) -> None:
    """TOST equivalence probability at θ=0 and false-accept at θ=δ_eq across n_clr and margins."""
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.3), sharex=True, sharey=True)
    margins = [5.0, 7.5, 10.0]
    sds = [5.0, 10.0, 15.0, 20.0]
    colors = ["#1b6ca8", "#2d936c", "#d97706", "#b91c1c"]

    for ax, delta_eq in zip(axes, margins):
        for sd, col in zip(sds, colors):
            rows = [
                x for x in margin_grid
                if x["delta_eq_um"] == delta_eq and x["sd_um"] == sd and x["true_shift_um"] == 0.0
            ]
            rows.sort(key=lambda x: x["n_clr"])
            ax.plot(
                [x["n_clr"] for x in rows],
                [x["tost_p_equivalent"] for x in rows],
                color=col, lw=2.0, marker="o", ms=4, label=f"SD = {sd:.0f} µm",
            )
        ax.axhline(0.80, color="#333333", lw=1.0, ls="--", label="80% power")
        ax.set_title(f"Margin δ_eq = ±{delta_eq:g} µm\n({100*delta_eq/15:.0f}% of 15 µm tolerance)", fontsize=10, fontweight="bold")
        ax.set_xlabel("Control corners n_clr (independent)", fontsize=9.5)
        ax.set_ylim(-0.02, 1.03)
        ax.set_xticks([6, 10, 15, 20, 30, 45, 60])
        ax.grid(alpha=0.25)

    axes[0].set_ylabel("P(TOST Equivalent | θ = 0 µm)", fontsize=9.5)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=5, frameon=False, fontsize=9, bbox_to_anchor=(0.5, 1.01))
    fig.suptitle(
        "E01: TOST Equivalence Power vs Control Sample Size (90% CI, independent normal, MC=10,000)",
        fontsize=11.5, fontweight="bold", y=1.08,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(f"{out_prefix}.png", dpi=180, bbox_inches="tight")
    fig.savefig(f"{out_prefix}.svg", bbox_inches="tight")
    plt.close(fig)


def _plot_stress_robustness(
    icc_rows: list[dict], stress_rows: list[dict], out_prefix: Path
) -> None:
    """Left: ICC impact on false equivalence (naive vs cluster-level t). Right: distributional stress."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.8))

    # Left panel: False-accept (Type I error) at true shift = delta_eq (5 µm) for n_clr=30, SD=10, m=3
    iccs = [0.0, 0.15, 0.30, 0.50]
    naive_err = [
        x["tost_p_equivalent"] for x in icc_rows
        if x["true_shift_um"] == 5.0 and not x["cluster_inference"]
    ]
    clust_err = [
        x["tost_p_equivalent"] for x in icc_rows
        if x["true_shift_um"] == 5.0 and x["cluster_inference"]
    ]
    v2_naive = [
        x["v2_p_accept"] for x in icc_rows
        if x["true_shift_um"] == 5.0 and not x["cluster_inference"]
    ]
    x_pos = np.arange(len(iccs))
    w = 0.25
    ax1.bar(x_pos - w, v2_naive, width=w, color="#c0392b", label="V2 gate (naive, θ=5 µm)")
    ax1.bar(x_pos, naive_err, width=w, color="#d9822b", label="TOST (ignores ICC, θ=5 µm)")
    ax1.bar(x_pos + w, clust_err, width=w, color="#1f7a5c", label="TOST (insert-level t, θ=5 µm)")
    ax1.axhline(0.05, color="#111111", ls="--", lw=1.2, label="Nominal α = 0.05")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels([f"{v:.2f}" for v in iccs])
    ax1.set_xlabel("Within-insert ICC (m=3, n_clr=30, SD=10 µm)")
    ax1.set_ylabel("P(Accept / Equivalent | true shift = +5 µm)")
    ax1.set_ylim(0, 1.05)
    ax1.set_title("A. Clustering Error Inflation at Margin Boundary", fontweight="bold", fontsize=10)
    ax1.legend(fontsize=7.8, loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=True)
    ax1.grid(axis="y", alpha=0.25)

    # Right panel: Stress scenarios at n_clr=30, SD=10, δ_eq=5 µm: Type I error at θ=5 vs Power at θ=0
    labels = [r["label"] for r in stress_rows if r["true_shift_um"] == 5.0]
    p_eq_0 = [r["tost_p_equivalent"] for r in stress_rows if r["true_shift_um"] == 0.0]
    p_eq_5 = [r["tost_p_equivalent"] for r in stress_rows if r["true_shift_um"] == 5.0]
    p_v2_5 = [r["v2_p_accept"] for r in stress_rows if r["true_shift_um"] == 5.0]
    y_pos = np.arange(len(labels))
    h = 0.26
    ax2.barh(y_pos + h, p_eq_0, height=h, color="#1b6ca8", label="TOST P(Eq | θ=0 µm) [power]")
    ax2.barh(y_pos, p_eq_5, height=h, color="#1f7a5c", label="TOST P(Eq | θ=5 µm) [Type I]")
    ax2.barh(y_pos - h, p_v2_5, height=h, color="#c0392b", label="V2 P(Accept | θ=5 µm)")
    ax2.axvline(0.05, color="#111111", ls="--", lw=1.0)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=8.3)
    ax2.set_xlabel("Probability")
    ax2.set_xlim(0, 1.05)
    ax2.invert_yaxis()
    ax2.set_title("B. Distributional, Outlier & Missingness Stress\n(n_clr=30, SD=10 µm, δ_eq=±5 µm)", fontweight="bold", fontsize=10)
    ax2.legend(fontsize=7.8, loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=True)
    ax2.grid(axis="x", alpha=0.25)

    plt.tight_layout(rect=[0, 0.08, 1, 1])
    fig.savefig(f"{out_prefix}.png", dpi=180, bbox_inches="tight")
    fig.savefig(f"{out_prefix}.svg", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main runner
# ---------------------------------------------------------------------------

def _git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return "unknown"


def run_all(n_sim: int = 10_000, seed: int = DEFAULT_SEED) -> dict:
    t0 = time.perf_counter()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    shifts = [0.0, 2.0, 3.0, 5.0, 7.5, 10.0, 12.0, 15.0]
    sds = [5.0, 10.0, 15.0, 20.0]
    n_clrs = [6, 10, 15, 20, 30, 45, 60]
    margins = [5.0, 7.5, 10.0]

    # 1. Analytical proof of V2 gate inversion
    proof = v2_inversion_proof_summary()

    # 2. Core MC grid for V2 vs TOST at margin ±5 µm, n_clr in {10, 30}, all SDs & shifts
    core_grid = []
    for n_clr in [10, 30]:
        for sd in sds:
            for sh in shifts:
                se = sd / math.sqrt(n_clr)
                df = n_clr - 1
                mc = simulate_gates(rng, n_sim, n_clr, sh, sd, delta_eq_um=5.0)
                an_v2 = analytical_v2_gate_t(sh, se, df, 5.0)
                an_tost = analytical_tost_3state_t(sh, se, df, 5.0)
                core_grid.append({
                    "n_clr": n_clr, "sd_um": sd, "true_shift_um": sh, "delta_eq_um": 5.0,
                    "analytical_v2_p_accept": round(an_v2["p_accept"], 5),
                    "analytical_tost_p_equivalent": round(an_tost["p_equivalent"], 5),
                    "analytical_tost_p_unacceptable": round(an_tost["p_unacceptable"], 5),
                    "analytical_tost_p_inconclusive": round(an_tost["p_inconclusive"], 5),
                    **{k: round(v, 5) if isinstance(v, float) else v for k, v in mc.items()},
                })

    # 3. Sample size x margin x SD grid at θ=0 (power) and θ=δ_eq (Type I)
    margin_grid = []
    for delta_eq in margins:
        for sd in sds:
            for n_clr in n_clrs:
                for sh in (0.0, delta_eq):
                    se = sd / math.sqrt(n_clr)
                    df = n_clr - 1
                    mc = simulate_gates(rng, n_sim, n_clr, sh, sd, delta_eq_um=delta_eq)
                    an_tost = analytical_tost_3state_t(sh, se, df, delta_eq)
                    margin_grid.append({
                        "delta_eq_um": delta_eq, "sd_um": sd, "n_clr": n_clr, "true_shift_um": sh,
                        "analytical_tost_p_equivalent": round(an_tost["p_equivalent"], 5),
                        **{k: round(v, 5) if isinstance(v, float) else v for k, v in mc.items()},
                    })

    # 4. Clustering sweep (m=3, n_clr=30 -> 10 inserts, SD=10, δ_eq=5): naive vs insert-level t
    icc_rows = []
    for icc in [0.0, 0.15, 0.30, 0.50]:
        for sh in [0.0, 5.0, 10.0]:
            for clust_inf in [False, True]:
                mc = simulate_gates(
                    rng, n_sim, n_clr=30, true_shift_um=sh, sd_um=10.0, delta_eq_um=5.0,
                    m_per_insert=3, icc=icc, use_cluster_inference=clust_inf,
                )
                icc_rows.append({
                    "icc": icc, "m_per_insert": 3, "n_clr": 30, "sd_um": 10.0,
                    "true_shift_um": sh, "delta_eq_um": 5.0, "cluster_inference": clust_inf,
                    **{k: round(v, 5) if isinstance(v, float) else v for k, v in mc.items()},
                })

    # 5. Stress robustness scenarios (n_clr=30, SD=10, δ_eq=5, independent unless noted)
    stress_specs = [
        ("Normal (baseline)", dict(distribution="normal")),
        ("Unequal var (ratio 4:1)", dict(distribution="normal", var_het_ratio=4.0)),
        ("Heavy tails (t_df=4)", dict(distribution="t4")),
        ("Skewed (Gamma k=1.5)", dict(distribution="skewed")),
        ("5% outliers (±3.5σ)", dict(outlier_frac=0.05, outlier_shift_sd=3.5, outlier_mode="symmetric")),
        ("10% outliers (±3.5σ)", dict(outlier_frac=0.10, outlier_shift_sd=3.5, outlier_mode="symmetric")),
        ("5% outliers (+3.5σ asym)", dict(outlier_frac=0.05, outlier_shift_sd=3.5, outlier_mode="positive")),
        ("10% MCAR missing", dict(missing_frac=0.10)),
        ("20% MCAR missing", dict(missing_frac=0.20)),
    ]
    stress_rows = []
    for label, kw in stress_specs:
        for sh in (0.0, 5.0, 10.0):
            mc = simulate_gates(
                rng, n_sim, n_clr=30, true_shift_um=sh, sd_um=10.0, delta_eq_um=5.0, **kw
            )
            stress_rows.append({
                "label": label, "true_shift_um": sh, "n_clr": 30, "sd_um": 10.0, "delta_eq_um": 5.0,
                **{k: round(v, 5) if isinstance(v, float) else v for k, v in mc.items()},
            })

    # 6. Minimum control sample size table for 80% TOST power across margins & SDs & ICC
    sizing_table = []
    for delta_eq in margins:
        for sd in sds:
            for icc in (0.0, 0.30):
                req = min_n_clr_for_tost_power(sd, delta_eq, 0.80, 0.0, m_per_insert=3, icc=icc)
                sizing_table.append({
                    "delta_eq_um": delta_eq,
                    "pct_of_15um_tolerance": round(100.0 * delta_eq / 15.0, 1),
                    "sd_um": sd,
                    "icc": icc,
                    "m_per_insert": 3,
                    **req,
                })

    # Maximum analytical vs MC discrepancy on core grid (sanity metric)
    max_v2_diff = max(abs(r["v2_p_accept"] - r["analytical_v2_p_accept"]) for r in core_grid)
    max_tost_diff = max(abs(r["tost_p_equivalent"] - r["analytical_tost_p_equivalent"]) for r in core_grid)

    # Plots
    _plot_v2_vs_tost_oc(core_grid, FIGURES_DIR / "e01_v2_vs_tost_oc")
    _plot_tost_margins_nclr(margin_grid, FIGURES_DIR / "e01_tost_margins_nclr")
    _plot_stress_robustness(icc_rows, stress_rows, FIGURES_DIR / "e01_stress_robustness")

    runtime_s = round(time.perf_counter() - t0, 3)
    output = {
        "manifest": {
            "experiment": "E01_control_gate_blocker_F",
            "git_commit": _git_commit(),
            "seed": seed,
            "n_sim_per_cell": n_sim,
            "runtime_seconds": runtime_s,
            "python_version": platform.python_version(),
            "numpy_version": np.__version__,
        },
        "mc_vs_analytical_check": {
            "max_abs_diff_v2_accept": round(max_v2_diff, 5),
            "max_abs_diff_tost_equiv": round(max_tost_diff, 5),
        },
        "v2_inversion_proof": proof,
        "core_grid_delta5": core_grid,
        "margin_nclr_grid": margin_grid,
        "icc_clustering_sweep": icc_rows,
        "stress_robustness": stress_rows,
        "min_n_clr_for_80pct_tost_power": sizing_table,
        "recommendation": {
            "primary_control_gate": (
                "Replace V2's inverted 95% CI gate immediately with a 3-state TOST equivalence gate "
                "(90% CI on insert-level mean shift inside [-delta_eq, +delta_eq]): PASS only when wholly inside, "
                "FAIL when wholly outside, PAUSE/INCONCLUSIVE otherwise."
            ),
            "recommended_margin": (
                "For primary practical tolerance delta=15 µm, recommend delta_eq = ±5 µm (33% of delta) "
                "as the strict target margin; ±7.5 µm (50% of delta) may be pre-specified only as a fallback "
                "when pilot SD >= 12 µm and control capacity is capped at ~30–40 corners; ±10 µm consumes 67% "
                "of the primary tolerance and is not recommended for causal DiD control acceptance."
            ),
            "outlier_and_missingness_guard": (
                "Skewness (Gamma k=1.5) inflates TOST boundary Type I error above nominal 0.05 (at θ=+5 µm), "
                "while symmetric/asymmetric outliers inflate variance and slash power at θ=0 µm (from ~0.69 to "
                "~0.20–0.39 at n_clr=30, SD=10 µm); MCAR missingness shrinks effective df. Pair TOST with a "
                "pre-specified robust sensitivity check (trimmed mean or insert-level cluster bootstrap) and "
                "recruit 15–20% attrition buffer above analyzable n_clr."
            ),
        },
    }

    out_path = RESULTS_DIR / "e01_control_gate.json"
    out_path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    return output


if __name__ == "__main__":
    res = run_all()
    print(f"E01 completed in {res['manifest']['runtime_seconds']}s | max MC-vs-analytical diff: "
          f"v2={res['mc_vs_analytical_check']['max_abs_diff_v2_accept']}, "
          f"tost={res['mc_vs_analytical_check']['max_abs_diff_tost_equiv']}")
