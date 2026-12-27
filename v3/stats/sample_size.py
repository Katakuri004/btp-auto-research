"""Blocker E / E02: Controlled-contrast (DiD) sample size, TOST power, workload decomposition,
and Riley et al. (2020) predictive-model sizing.

Verifies:
  1. Reviewer's 24 deposit + 12 control calculation at SD=10 µm (~6.93 µm indep, ~8.77 µm DEFF=1.6)
     AND exposes the V2 single-mean bug (±4.00 µm).
  2. Analytical + Monte Carlo DiD precision (normal, Welch-Satterthwaite corner t, insert-level
     Welch t, and cluster-robust sandwich CR1 SE) across equal/unequal variance, allocation ratios
     (1:1, 2:1, 3:1 + Neyman optimal), clustering (m=1..4, ICC=0..0.5, variable cluster sizes),
     repeat remounts (k=1..3), and attrition (10–30%).
  3. Exact non-central TOST equivalence power when theta != 0 (0, 2, 5 µm).
  4. Provisional pilot + main-study design table with equal-n workload decomposition separating
     measurement-efficiency savings from sample-size savings.
  5. Riley et al. (2020) / pmsampsize-style predictive cleaning model sizing + independent
     validation sizing vs naive 10 EPV rule.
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
from scipy import integrate, optimize, special, stats

ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = ROOT / "figures"

DEFAULT_SEED = 20261228


# ---------------------------------------------------------------------------
# Design effects and DiD precision
# ---------------------------------------------------------------------------

def deff_equal(m: float, icc: float) -> float:
    if m < 1.0 or not (0.0 <= icc < 1.0):
        raise ValueError("Require m >= 1 and 0 <= icc < 1")
    return 1.0 + (m - 1.0) * icc


def deff_unequal_clusters(m_bar: float, cv_m: float, icc: float) -> float:
    """Eldridge et al. (2006) design effect for variable cluster sizes."""
    if m_bar < 1.0 or cv_m < 0.0 or not (0.0 <= icc < 1.0):
        raise ValueError("Require m_bar >= 1, cv_m >= 0, 0 <= icc < 1")
    return 1.0 + ((cv_m * cv_m + 1.0) * m_bar - 1.0) * icc


def composite_pair_sd(
    sigma_bio_um: float,
    sigma_rem_um: float = 5.0,
    sigma_rdr_um: float = 8.0 / 2.534,
    sigma_sys_pair_um: float = 1.53,
    k_remounts: int = 3,
    n_readers: int = 3,
) -> float:
    """Total corner-level paired-shift SD combining biological spread + repeated measurement noise.

    sigma_sys_pair_um ≈ sqrt(u_scale^2 + u_pix_pair^2 + u_reg^2) = sqrt(0.289^2 + 1.225^2 + 0.866^2) = 1.527 µm
    from the registered V2 GUM budget.
    """
    var_rem_pair = 2.0 * (sigma_rem_um ** 2) / k_remounts
    var_rdr_pair = 2.0 * (sigma_rdr_um ** 2) / n_readers
    var_total = sigma_bio_um ** 2 + var_rem_pair + var_rdr_pair + sigma_sys_pair_um ** 2
    return math.sqrt(var_total)


def did_se_analytical(
    sd_dep_um: float,
    sd_clr_um: float,
    n_dep: int,
    n_clr: int,
    m_dep: float = 3.0,
    m_clr: float = 3.0,
    icc: float = 0.0,
    cv_m: float = 0.0,
) -> dict[str, float]:
    """Analytical SE and degrees of freedom for two-group clustered DiD contrast."""
    d_dep = deff_unequal_clusters(m_dep, cv_m, icc)
    d_clr = deff_unequal_clusters(m_clr, cv_m, icc)
    v_dep = (sd_dep_um ** 2) * d_dep / n_dep
    v_clr = (sd_clr_um ** 2) * d_clr / n_clr
    se = math.sqrt(v_dep + v_clr)

    # Satterthwaite df at corner level (when icc=0) vs insert level (when icc>0)
    if icc == 0.0:
        df_dep = max(n_dep - 1.0, 1.0)
        df_clr = max(n_clr - 1.0, 1.0)
    else:
        df_dep = max(n_dep / m_dep - 1.0, 1.0)
        df_clr = max(n_clr / m_clr - 1.0, 1.0)

    df_satt = ((v_dep + v_clr) ** 2) / ((v_dep ** 2) / df_dep + (v_clr ** 2) / df_clr)
    z95 = float(stats.norm.ppf(0.975))
    t95 = float(stats.t.ppf(0.975, df_satt))
    return {
        "deff_dep": d_dep,
        "deff_clr": d_clr,
        "se_um": se,
        "df_satterthwaite": df_satt,
        "hw95_normal_um": z95 * se,
        "hw95_t_um": t95 * se,
    }


def neyman_allocation_ratio(sd_dep_um: float, sd_clr_um: float) -> float:
    """Variance-minimizing n_dep / n_clr ratio for fixed total N = n_dep + n_clr."""
    return sd_dep_um / sd_clr_um


def size_did_for_halfwidth(
    target_hw_um: float,
    sd_dep_um: float,
    sd_clr_um: float,
    alloc_ratio_dep_to_clr: float = 1.0,
    m_per_insert: float = 3.0,
    icc: float = 0.0,
    cv_m: float = 0.0,
    attrition: float = 0.0,
    use_finite_t: bool = True,
) -> dict:
    """Minimum integer (n_clr, n_dep = ceil(r * n_clr)) achieving 95% CI half-width <= target_hw_um."""
    if not (0.0 <= attrition < 1.0):
        raise ValueError("Require 0 <= attrition < 1")
    for n_clr in range(3, 5001):
        n_dep = max(3, math.ceil(alloc_ratio_dep_to_clr * n_clr))
        if icc > 0.0 and n_clr < 2 * m_per_insert:
            continue
        res = did_se_analytical(
            sd_dep_um, sd_clr_um, n_dep, n_clr,
            m_dep=m_per_insert, m_clr=m_per_insert, icc=icc, cv_m=cv_m,
        )
        hw = res["hw95_t_um"] if use_finite_t else res["hw95_normal_um"]
        if hw <= target_hw_um:
            n_dep_rec = math.ceil(n_dep / (1.0 - attrition))
            n_clr_rec = math.ceil(n_clr / (1.0 - attrition))
            return {
                "n_dep": n_dep,
                "n_clr": n_clr,
                "n_total": n_dep + n_clr,
                "n_dep_recruit": n_dep_rec,
                "n_clr_recruit": n_clr_rec,
                "n_total_recruit": n_dep_rec + n_clr_rec,
                "ins_dep_recruit": math.ceil(n_dep_rec / m_per_insert),
                "ins_clr_recruit": math.ceil(n_clr_rec / m_per_insert),
                "se_um": round(res["se_um"], 3),
                "df_satterthwaite": round(res["df_satterthwaite"], 2),
                "hw95_normal_um": round(res["hw95_normal_um"], 3),
                "hw95_t_um": round(res["hw95_t_um"], 3),
            }
    raise ValueError("Required n_clr > 5000")


def tost_power_exact_t(
    true_theta_um: float,
    delta_eq_um: float,
    se_um: float,
    df: float,
    alpha_one_sided: float = 0.05,
) -> float:
    """Exact TOST equivalence power (90% CI wholly inside [-delta_eq, +delta_eq]) at arbitrary theta."""
    t_crit = float(stats.t.ppf(1.0 - alpha_one_sided, df))
    v_max = delta_eq_um / (t_crit * se_um)
    x_max = df * v_max * v_max

    def _integrand(x: float) -> float:
        v = math.sqrt(x / df)
        hi = (delta_eq_um - true_theta_um) / se_um - t_crit * v
        lo = (-delta_eq_um - true_theta_um) / se_um + t_crit * v
        if hi <= lo:
            return 0.0
        return (stats.norm.cdf(hi) - stats.norm.cdf(lo)) * stats.chi2.pdf(x, df)

    p, _ = integrate.quad(_integrand, 0.0, x_max, epsabs=1e-10, epsrel=1e-9, limit=200)
    return max(0.0, min(1.0, float(p)))


def reproduce_reviewer_vs_v2_bug() -> dict:
    """Exact reproduction of reviewer's 24+12 SD=10 µm check and V2's ±4.00 µm single-mean error."""
    v2_single_mean_hw = float(stats.norm.ppf(0.975)) * 10.0 / math.sqrt(24)
    rev_indep = did_se_analytical(10.0, 10.0, 24, 12, m_dep=3.0, m_clr=3.0, icc=0.0)
    rev_clust = did_se_analytical(10.0, 10.0, 24, 12, m_dep=3.0, m_clr=3.0, icc=0.30)
    v2_n45_check = did_se_analytical(15.0, 15.0, 45, 45, m_dep=3.0, m_clr=3.0, icc=0.30)
    df_pooled = (24 / 3) + (12 / 3) - 2
    hw95_pooled_t = float(stats.t.ppf(0.975, df_pooled)) * rev_clust["se_um"]
    return {
        "track_a_24dep_12clr_sd10": {
            "v2_claimed_single_mean_hw95_um": round(v2_single_mean_hw, 4),
            "v2_bug_explanation": (
                "V2 computed z_0.975 * 10 / sqrt(24) = 4.00 µm, omitting (a) control arm variance "
                "(+1/12 -> 3x variance, sqrt(3)=1.732x HW), (b) clustering DEFF=1.6 "
                "(sqrt(1.6)=1.265x HW), and (c) finite insert-level df=6.1 Welch-Satterthwaite "
                "(t_crit/z_crit=1.243x HW; pooled df=10 gives 9.96 µm). "
                "Combined understatement factor: 2.72x (4.00 vs 10.90 µm; 2.49x vs pooled 9.96 µm!)."
            ),
            "reviewer_independent_se_um": round(rev_indep["se_um"], 4),
            "reviewer_independent_hw95_normal_um": round(rev_indep["hw95_normal_um"], 4),
            "reviewer_independent_hw95_welch_t_um": round(rev_indep["hw95_t_um"], 4),
            "reviewer_clustered_deff1p6_se_um": round(rev_clust["se_um"], 4),
            "reviewer_clustered_deff1p6_hw95_normal_um": round(rev_clust["hw95_normal_um"], 4),
            "reviewer_clustered_deff1p6_hw95_pooled_t_df10_um": round(hw95_pooled_t, 4),
            "reviewer_clustered_deff1p6_hw95_insert_t_um": round(rev_clust["hw95_t_um"], 4),
            "insert_level_df": round(rev_clust["df_satterthwaite"], 2),
            "ratio_clust_normal_to_v2": round(rev_clust["hw95_normal_um"] / v2_single_mean_hw, 3),
            "ratio_clust_t_to_v2": round(rev_clust["hw95_t_um"] / v2_single_mean_hw, 3),
        },
        "v2_n45_per_grp_sd15_icc0p3_check": {
            "se_um": round(v2_n45_check["se_um"], 4),
            "hw95_normal_um": round(v2_n45_check["hw95_normal_um"], 4),
            "hw95_insert_t_um": round(v2_n45_check["hw95_t_um"], 4),
            "df_satterthwaite": round(v2_n45_check["df_satterthwaite"], 2),
        },
    }


# ---------------------------------------------------------------------------
# Monte Carlo verification for clustered two-group DiD
# ---------------------------------------------------------------------------

def simulate_did_clustered(
    rng: np.random.Generator,
    n_sim: int,
    n_dep: int,
    n_clr: int,
    sd_dep_um: float,
    sd_clr_um: float,
    m_per_insert: int = 3,
    icc: float = 0.30,
    true_theta_um: float = 0.0,
    delta_eq_um: float = 15.0,
    variable_clusters: bool = False,
) -> dict[str, float]:
    """Simulate two-group clustered DiD comparing:
      - Insert-level Welch t-test (equal-insert weighting)
      - Cluster-robust sandwich SE (CR1 with small-sample factor, equal-corner weighting)
      - Naive corner-level Welch t-test (ignoring ICC — shown for contrast)
    """
    def _make_ids(n: int) -> np.ndarray:
        if not variable_clusters:
            return np.arange(n) // m_per_insert
        # Realistic unbalanced cluster sizes drawn around m_per_insert: cycle [1,2,3,4,2,3,4,3,...]
        pattern = [1, 2, 3, 4, 2, 3, 4, 3, 2, 4]
        ids = []
        g = 0
        idx = 0
        while len(ids) < n:
            sz = min(pattern[idx % len(pattern)], n - len(ids))
            ids.extend([g] * sz)
            g += 1
            idx += 1
        return np.array(ids, dtype=int)

    id_dep = _make_ids(n_dep)
    id_clr = _make_ids(n_clr)
    k_dep = int(id_dep.max()) + 1
    k_clr = int(id_clr.max()) + 1

    def _draw_arm(n: int, ids: np.ndarray, k: int, sd: float, mean: float) -> np.ndarray:
        u = rng.standard_normal((n_sim, k)) * (sd * math.sqrt(icc))
        e = rng.standard_normal((n_sim, n)) * (sd * math.sqrt(1.0 - icc))
        return mean + u[:, ids] + e

    y_dep = _draw_arm(n_dep, id_dep, k_dep, sd_dep_um, true_theta_um)
    y_clr = _draw_arm(n_clr, id_clr, k_clr, sd_clr_um, 0.0)

    # 1. Insert-level means (equal-insert weighting) + Welch t
    m_ins_dep = np.column_stack([y_dep[:, id_dep == g].mean(axis=1) for g in range(k_dep)])
    m_ins_clr = np.column_stack([y_clr[:, id_clr == g].mean(axis=1) for g in range(k_clr)])
    d_ins = m_ins_dep.mean(axis=1) - m_ins_clr.mean(axis=1)
    v_ins_dep = m_ins_dep.var(axis=1, ddof=1) / k_dep
    v_ins_clr = m_ins_clr.var(axis=1, ddof=1) / k_clr
    se_ins = np.sqrt(v_ins_dep + v_ins_clr)
    df_ins = ((v_ins_dep + v_ins_clr) ** 2) / (
        (v_ins_dep ** 2) / max(k_dep - 1, 1) + (v_ins_clr ** 2) / max(k_clr - 1, 1)
    )
    t95_ins = stats.t.ppf(0.975, df_ins)
    t90_ins = stats.t.ppf(0.95, df_ins)
    hw95_ins = t95_ins * se_ins
    cov95_ins = np.abs(d_ins - true_theta_um) <= hw95_ins
    tost_ins = (d_ins - t90_ins * se_ins >= -delta_eq_um) & (d_ins + t90_ins * se_ins <= delta_eq_um)

    # 2. Cluster-robust CR1 SE (equal-corner weighting)
    mean_dep_c = y_dep.mean(axis=1)
    mean_clr_c = y_clr.mean(axis=1)
    d_c = mean_dep_c - mean_clr_c

    def _cr1_var(y: np.ndarray, ids: np.ndarray, k: int, n: int, mean: np.ndarray) -> np.ndarray:
        res = y - mean[:, None]
        s_sq = np.zeros(n_sim)
        for g in range(k):
            gsum = res[:, ids == g].sum(axis=1)
            s_sq += gsum * gsum
        return (k / max(k - 1, 1)) * s_sq / (n * n)

    v_cr_dep = _cr1_var(y_dep, id_dep, k_dep, n_dep, mean_dep_c)
    v_cr_clr = _cr1_var(y_clr, id_clr, k_clr, n_clr, mean_clr_c)
    se_cr = np.sqrt(v_cr_dep + v_cr_clr)
    df_cr = max(k_dep + k_clr - 2, 1)
    t95_cr = float(stats.t.ppf(0.975, df_cr))
    cov95_cr = np.abs(d_c - true_theta_um) <= t95_cr * se_cr

    # 3. Naive corner-level Welch t (ignores clustering)
    vn_dep = y_dep.var(axis=1, ddof=1) / n_dep
    vn_clr = y_clr.var(axis=1, ddof=1) / n_clr
    se_naive = np.sqrt(vn_dep + vn_clr)
    df_naive = ((vn_dep + vn_clr) ** 2) / (
        (vn_dep ** 2) / max(n_dep - 1, 1) + (vn_clr ** 2) / max(n_clr - 1, 1)
    )
    t95_naive = stats.t.ppf(0.975, df_naive)
    cov95_naive = np.abs(d_c - true_theta_um) <= t95_naive * se_naive

    # Empirical cluster-size CV
    _, sz_dep = np.unique(id_dep, return_counts=True)
    cv_m = float(np.std(sz_dep) / np.mean(sz_dep)) if len(sz_dep) > 0 else 0.0

    return {
        "k_dep_inserts": k_dep,
        "k_clr_inserts": k_clr,
        "cv_cluster_size_dep": round(cv_m, 3),
        "mc_emp_sd_insert_est_um": float(np.std(d_ins, ddof=1)),
        "mc_emp_sd_corner_est_um": float(np.std(d_c, ddof=1)),
        "mc_mean_se_insert_um": float(np.mean(se_ins)),
        "mc_mean_hw95_insert_um": float(np.mean(hw95_ins)),
        "mc_cov95_insert_welch": float(np.mean(cov95_ins)),
        "mc_cov95_cr1": float(np.mean(cov95_cr)),
        "mc_cov95_naive_corner": float(np.mean(cov95_naive)),
        "mc_tost_power_insert": float(np.mean(tost_ins)),
    }


# ---------------------------------------------------------------------------
# Workload decomposition (separating measurement efficiency vs sample size)
# ---------------------------------------------------------------------------

def workload_estimate(
    n_dep: int,
    n_clr: int,
    k_remounts: int = 3,
    n_readers: int = 3,
    n_stations: int = 11,
    mark_edge_once: bool = True,
    w2_subset: int = 0,
    n_unused_dmg: int = 0,
) -> dict:
    """Estimate captures, image readings, and manual point clicks."""
    n_total = n_dep + n_clr + n_unused_dmg
    captures = n_total * 2 * k_remounts + w2_subset * k_remounts
    readings = captures * n_readers
    if mark_edge_once:
        clicks = (n_total * n_readers * n_stations) + (readings * n_stations)
    else:
        clicks = readings * 2 * n_stations
    return {
        "n_dep": n_dep,
        "n_clr": n_clr,
        "n_unused_dmg": n_unused_dmg,
        "n_total": n_total,
        "k_remounts": k_remounts,
        "n_readers": n_readers,
        "mark_edge_once": mark_edge_once,
        "w2_subset": w2_subset,
        "captures": captures,
        "image_readings": readings,
        "point_clicks": clicks,
    }


def equal_n_workload_decomposition() -> dict:
    """Separate measurement-efficiency savings from sample-size savings cleanly."""
    v2_old = workload_estimate(111, 111, k_remounts=3, mark_edge_once=False, w2_subset=0)
    # Same n=111+111, changing ONLY measurement protocol:
    same_n_mark_once = workload_estimate(111, 111, k_remounts=3, mark_edge_once=True, w2_subset=0)
    same_n_k2 = workload_estimate(111, 111, k_remounts=2, mark_edge_once=False, w2_subset=0)
    same_n_both_no_w2 = workload_estimate(111, 111, k_remounts=2, mark_edge_once=True, w2_subset=0)
    same_n_both_w2_12 = workload_estimate(111, 111, k_remounts=2, mark_edge_once=True, w2_subset=12)
    # Sample-size change ONLY (keeping old protocol):
    n45_old_proto = workload_estimate(45, 45, k_remounts=3, mark_edge_once=False, w2_subset=0)
    # Combined V2 lean claim (45+45, k=2, mark once, w2=12):
    n45_lean = workload_estimate(45, 45, k_remounts=2, mark_edge_once=True, w2_subset=12)
    # Equal-n ratio at n=45+45:
    n45_mark_once = workload_estimate(45, 45, k_remounts=3, mark_edge_once=True, w2_subset=0)
    n45_both = workload_estimate(45, 45, k_remounts=2, mark_edge_once=True, w2_subset=0)

    return {
        "v2_old_111_111_k3_twice": v2_old,
        "at_equal_n_111_111": {
            "mark_once_only": same_n_mark_once,
            "k2_only": same_n_k2,
            "mark_once_plus_k2": same_n_both_no_w2,
            "mark_once_plus_k2_plus_w2_12": same_n_both_w2_12,
            "click_ratio_mark_once_only": round(v2_old["point_clicks"] / same_n_mark_once["point_clicks"], 3),
            "click_ratio_k2_only": round(v2_old["point_clicks"] / same_n_k2["point_clicks"], 3),
            "click_ratio_protocol_combined_no_w2": round(v2_old["point_clicks"] / same_n_both_no_w2["point_clicks"], 3),
            "click_ratio_protocol_combined_w2_12": round(v2_old["point_clicks"] / same_n_both_w2_12["point_clicks"], 3),
        },
        "sample_size_only_111_to_45": {
            "n45_old_protocol": n45_old_proto,
            "click_ratio_sample_size_only": round(v2_old["point_clicks"] / n45_old_proto["point_clicks"], 3),
        },
        "at_equal_n_45_45": {
            "old_proto": n45_old_proto,
            "mark_once_only": n45_mark_once,
            "mark_once_plus_k2": n45_both,
            "mark_once_plus_k2_plus_w2_12": n45_lean,
            "click_ratio_protocol_only_vs_old_45": round(n45_old_proto["point_clicks"] / n45_lean["point_clicks"], 3),
        },
        "v2_reported_total_ratio_111_old_to_45_lean": round(v2_old["point_clicks"] / n45_lean["point_clicks"], 3),
        "interpretation": (
            "V2's headline 5.62x click reduction (87,912 -> 15,642) conflates two effects: "
            "a 2.47x SAMPLE-SIZE reduction (111+111 -> 45+45, which sacrifices precision from HW ±5.0 to ±7.84 µm) "
            "and only a ~2.28x PROTOCOL/MEASUREMENT-EFFICIENCY reduction (mark-once: 1.71x, k=3->2: 1.50x, "
            "offset slightly by adding W2=12 stability subset)."
        ),
    }


# ---------------------------------------------------------------------------
# Riley et al. (2020) predictive cleaning model sizing + independent validation
# ---------------------------------------------------------------------------

def r2_cs_from_c_stat_and_prevalence(prevalence: float, c_stat: float) -> float:
    """Exact Cox-Snell R^2 for a well-calibrated binary logistic model with normal LP.

    Solves for (mu, sigma) such that E[expit(LP)] = prevalence and AUC(LP, Y) = c_stat
    using 64-point Gauss-Hermite quadrature (deterministic, <1e-7 accuracy).
    """
    if not (0.01 < prevalence < 0.99) or not (0.50 < c_stat < 0.99):
        raise ValueError("Require 0.01 < prevalence < 0.99 and 0.50 < c_stat < 0.99")

    gh_x, gh_w = np.polynomial.hermite.hermgauss(64)
    z = gh_x * math.sqrt(2.0)
    w = gh_w / math.sqrt(math.pi)

    def _stats_for_sigma(sigma: float) -> tuple[float, float, float]:
        # Solve mu so sum w * expit(mu + sigma*z) = prevalence
        def _mean_diff(mu: float) -> float:
            return float(np.sum(w * special.expit(mu + sigma * z)) - prevalence)

        mu = optimize.brentq(_mean_diff, -20.0, 20.0, xtol=1e-10)
        p = special.expit(mu + sigma * z)
        # Positive and negative LP densities on the same Gauss-Hermite grid
        w1 = (w * p) / prevalence
        w0 = (w * (1.0 - p)) / (1.0 - prevalence)
        lp = mu + sigma * z
        # Exact discrete AUC = P(LP1 > LP0) + 0.5 P(LP1 == LP0)
        diff = lp[:, None] - lp[None, :]
        comp = np.where(diff > 0, 1.0, np.where(diff == 0, 0.5, 0.0))
        auc = float(np.sum((w1[:, None] * w0[None, :]) * comp))
        # Log-likelihood per observation
        ll_full = float(np.sum(w * (p * np.log(np.clip(p, 1e-15, 1.0)) + (1.0 - p) * np.log(np.clip(1.0 - p, 1e-15, 1.0)))))
        ll_null = prevalence * math.log(prevalence) + (1.0 - prevalence) * math.log(1.0 - prevalence)
        r2_cs = 1.0 - math.exp(2.0 * (ll_null - ll_full))
        return auc, r2_cs, mu

    def _auc_err(sigma: float) -> float:
        return _stats_for_sigma(sigma)[0] - c_stat

    # Bracket sigma smoothly (typical logistic LP SD for AUC 0.60..0.95 is ~0.3..4.5)
    sig = optimize.brentq(_auc_err, 0.05, 8.0, xtol=1e-5)
    _, r2_cs, _ = _stats_for_sigma(sig)
    return float(r2_cs)


def riley_2020_binary_sample_size(
    p_params: int,
    prevalence: float,
    r2_cs: float,
    target_shrinkage: float = 0.90,
    delta_r2_nag: float = 0.05,
    margin_prevalence: float = 0.05,
    m_per_insert: float = 1.0,
    icc: float = 0.0,
) -> dict:
    """Riley et al. (2020) BMJ 368:m441 3-criteria binary-outcome sample size (+ DEFF check)."""
    ll_null = prevalence * math.log(prevalence) + (1.0 - prevalence) * math.log(1.0 - prevalence)
    max_r2_cs = 1.0 - math.exp(2.0 * ll_null)
    if not (0.0 < r2_cs < min(max_r2_cs, target_shrinkage)):
        raise ValueError(f"r2_cs={r2_cs:.4f} must be in (0, min(max_r2_cs={max_r2_cs:.4f}, S={target_shrinkage}))")

    # Criterion 1: Global shrinkage S >= target_shrinkage
    n1 = p_params / ((target_shrinkage - 1.0) * math.log(1.0 - r2_cs / target_shrinkage))

    # Criterion 2: Small optimism in Nagelkerke R^2 (<= delta_r2_nag)
    s2 = r2_cs / (r2_cs + delta_r2_nag * max_r2_cs)
    n2 = p_params / ((s2 - 1.0) * math.log(1.0 - r2_cs / s2))

    # Criterion 3: Precise estimation of overall outcome risk (margin <= 0.05)
    z95 = float(stats.norm.ppf(0.975))
    n3 = ((z95 / margin_prevalence) ** 2) * prevalence * (1.0 - prevalence)

    n_indep = math.ceil(max(n1, n2, n3))
    d_eff = deff_equal(m_per_insert, icc)
    n_clust = math.ceil(n_indep * d_eff)
    min_events = math.ceil(n_indep * min(prevalence, 1.0 - prevalence))
    epv_riley = min_events / p_params
    n_naive_10epv = math.ceil(10.0 * p_params / min(prevalence, 1.0 - prevalence))

    return {
        "p_params": p_params,
        "prevalence": prevalence,
        "r2_cs": round(r2_cs, 4),
        "max_r2_cs": round(max_r2_cs, 4),
        "r2_nagelkerke": round(r2_cs / max_r2_cs, 4),
        "n_crit1_shrinkage": math.ceil(n1),
        "n_crit2_optimism": math.ceil(n2),
        "n_crit3_intercept": math.ceil(n3),
        "s_crit2": round(s2, 4),
        "n_required_indep": n_indep,
        "n_required_clustered": n_clust,
        "deff": round(d_eff, 3),
        "events_minor_class_indep": min_events,
        "effective_epv_riley": round(epv_riley, 1),
        "naive_10epv_n": n_naive_10epv,
        "ratio_riley_to_10epv": round(n_indep / n_naive_10epv, 2),
    }


def independent_validation_size_for_sensitivity(
    target_sens: float,
    max_lower_ci_drop: float,
    prevalence: float,
    deff_val: float = 1.0,
) -> dict:
    """Minimum events & total corners for exact Clopper-Pearson 95% lower bound >= target_sens - drop."""
    target_lb = target_sens - max_lower_ci_drop
    # Test zero-failure and expected-failure sizes
    for n_pos in range(10, 2001):
        k_obs = round(target_sens * n_pos)
        if k_obs == n_pos:
            lb = 0.025 ** (1.0 / n_pos)
        else:
            lb = float(stats.beta.ppf(0.025, k_obs, n_pos - k_obs + 1))
        if lb >= target_lb:
            n_tot = math.ceil(n_pos / prevalence)
            return {
                "target_sens": target_sens,
                "required_lower_ci": round(target_lb, 3),
                "n_pos_indep": n_pos,
                "n_total_val_indep": n_tot,
                "n_total_val_clustered": math.ceil(n_tot * deff_val),
                "achieved_lower_ci": round(lb, 4),
            }
    return {"n_pos_indep": None}


def build_provisional_design_table() -> list[dict]:
    """Concrete provisional pilot and main-study design table with cost drivers."""
    options = [
        dict(
            option="Pilot (Feasibility & MSA)",
            purpose="Estimate σ_rem, σ_rdr, ICC, registration pass rate, removal completeness; excluded from confirmatory inference",
            ins_dep=4, ins_clr=4, ins_unused=2, m=3,
            n_dep=10, n_clr=10, n_unused=4, k_remounts=3, n_readers=3, w2_subset=4,
            attrition=0.15, sd_dep=15.0, sd_clr=10.0, icc=0.30,
            cost_drivers="Low: 10 inserts, 1-day lathe trial, short microscope block, optional 2-4 SEM checks",
        ),
        dict(
            option="Lean Track A (Minimum Viable Controlled)",
            purpose="Precision-first estimation under optimistic low noise (σ_dep=12, σ_clr=8 µm) or exploratory pilot-gated follow-up",
            ins_dep=12, ins_clr=8, ins_unused=2, m=3,
            n_dep=36, n_clr=24, n_unused=6, k_remounts=2, n_readers=3, w2_subset=8,
            attrition=0.20, sd_dep=12.0, sd_clr=8.0, icc=0.30,
            cost_drivers="Moderate: 22 inserts (+20% attrition -> 28), 1 bar lot, ~1-2 lathe shifts, 12 SEM/3D checks",
        ),
        dict(
            option="Primary Recommended Main (HW ≤ ±7.5 µm @ σ=15/10)",
            purpose="Balanced BTP confirmatory DiD estimation targeting ±7.5 µm 95% HW (insert-level t) & TOST ±15 µm power > 90%",
            ins_dep=18, ins_clr=12, ins_unused=3, m=3,
            n_dep=54, n_clr=36, n_unused=8, k_remounts=2, n_readers=3, w2_subset=12,
            attrition=0.20, sd_dep=15.0, sd_clr=10.0, icc=0.30,
            cost_drivers="High-moderate: 33 inserts (+20% -> 42), 2–3 lathe sessions, heavy microscope/reader time, 16 SEM/3D checks",
        ),
        dict(
            option="High-Precision Main (HW ≤ ±5.0 µm @ σ=15/15)",
            purpose="Tight ±5.0 µm DiD precision or strict ±7.5 µm TOST control gate (likely exceeds single-BTP budget unless m=4 & σ≤10)",
            ins_dep=40, ins_clr=40, ins_unused=4, m=3,
            n_dep=120, n_clr=120, n_unused=10, k_remounts=2, n_readers=3, w2_subset=16,
            attrition=0.20, sd_dep=15.0, sd_clr=15.0, icc=0.30,
            cost_drivers="Very high (multi-semester): 84 inserts (+20% -> 105), major machining & blinded-reading load",
        ),
    ]
    rows = []
    for o in options:
        did = did_se_analytical(
            o["sd_dep"], o["sd_clr"], o["n_dep"], o["n_clr"],
            m_dep=o["m"], m_clr=o["m"], icc=o["icc"],
        )
        tost_0 = tost_power_exact_t(0.0, 15.0, did["se_um"], did["df_satterthwaite"])
        tost_5 = tost_power_exact_t(5.0, 15.0, did["se_um"], did["df_satterthwaite"])
        n_dep_rec = math.ceil(o["n_dep"] / (1.0 - o["attrition"]))
        n_clr_rec = math.ceil(o["n_clr"] / (1.0 - o["attrition"]))
        n_un_rec = math.ceil(o["n_unused"] / (1.0 - o["attrition"]))
        wl = workload_estimate(
            o["n_dep"], o["n_clr"], k_remounts=o["k_remounts"], n_readers=o["n_readers"],
            mark_edge_once=True, w2_subset=o["w2_subset"], n_unused_dmg=o["n_unused"],
        )
        wl_rec = workload_estimate(
            n_dep_rec, n_clr_rec, k_remounts=o["k_remounts"], n_readers=o["n_readers"],
            mark_edge_once=True, w2_subset=o["w2_subset"], n_unused_dmg=n_un_rec,
        )
        rows.append({
            "option": o["option"],
            "purpose": o["purpose"],
            "analyzable_dep_corners": o["n_dep"],
            "analyzable_worn_ctrl_corners": o["n_clr"],
            "unused_damage_ctrl_corners": o["n_unused"],
            "corners_per_insert_m": o["m"],
            "analyzable_inserts_dep_clr_unused": f"{o['ins_dep']} / {o['ins_clr']} / {o['ins_unused']}",
            "k_remounts": o["k_remounts"],
            "n_readers": o["n_readers"],
            "w2_stability_subset": o["w2_subset"],
            "attrition_allowance_pct": int(round(100 * o["attrition"])),
            "recruit_dep_clr_unused": f"{n_dep_rec} / {n_clr_rec} / {n_un_rec}",
            "assumed_sd_dep_clr_um": f"{o['sd_dep']:.0f} / {o['sd_clr']:.0f}",
            "assumed_icc": o["icc"],
            "se_um": round(did["se_um"], 2),
            "df_satterthwaite": round(did["df_satterthwaite"], 1),
            "hw95_normal_um": round(did["hw95_normal_um"], 2),
            "hw95_insert_t_um": round(did["hw95_t_um"], 2),
            "tost15_power_theta0": round(tost_0, 3),
            "tost15_power_theta5": round(tost_5, 3),
            "captures_analyzable": wl["captures"],
            "readings_analyzable": wl["image_readings"],
            "clicks_analyzable_mark_once": wl["point_clicks"],
            "clicks_with_attrition_mark_once": wl_rec["point_clicks"],
            "relative_cost_drivers": o["cost_drivers"],
        })
    return rows


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def _plot_halfwidth_vs_n(hw_curves: list[dict], out_prefix: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.7), sharey=True)
    styles = [
        (10.0, 10.0, 0.0, "#1b6ca8", "-", "SD=10/10, ICC=0.0"),
        (10.0, 10.0, 0.3, "#1b6ca8", "--", "SD=10/10, ICC=0.3"),
        (15.0, 10.0, 0.3, "#2d936c", "-", "SD=15/10, ICC=0.3"),
        (15.0, 15.0, 0.3, "#d97706", "-", "SD=15/15, ICC=0.3"),
        (20.0, 15.0, 0.3, "#b91c1c", "-", "SD=20/15, ICC=0.3"),
    ]
    for sd_d, sd_c, icc, col, ls, lbl in styles:
        rows_11 = [r for r in hw_curves if r["sd_dep"] == sd_d and r["sd_clr"] == sd_c and r["icc"] == icc and r["ratio"] == 1.0]
        rows_21 = [r for r in hw_curves if r["sd_dep"] == sd_d and r["sd_clr"] == sd_c and r["icc"] == icc and r["ratio"] == 2.0]
        ax1.plot([r["n_total"] for r in rows_11], [r["hw95_t_um"] for r in rows_11], color=col, ls=ls, lw=2.0, label=lbl)
        ax2.plot([r["n_total"] for r in rows_21], [r["hw95_t_um"] for r in rows_21], color=col, ls=ls, lw=2.0, label=lbl)

    for ax, ttl in [(ax1, "A. Equal Allocation (1:1, m=3)"), (ax2, "B. Unequal Allocation (2:1 dep:clr, m=3)")]:
        ax.axhline(5.0, color="#111111", ls=":", lw=1.1, label="Target ±5.0 µm")
        ax.axhline(7.5, color="#555555", ls="-.", lw=1.1, label="Target ±7.5 µm")
        ax.axhline(10.0, color="#888888", ls="--", lw=1.0, label="Target ±10.0 µm")
        ax.set_xlabel("Total analyzable corners (n_dep + n_clr)")
        ax.set_title(ttl, fontweight="bold", fontsize=10.5)
        ax.set_ylim(0, 18)
        ax.set_xlim(20, 260)
        ax.grid(alpha=0.25)

    ax1.set_ylabel("95% CI Half-Width (µm, insert-level Welch t)")
    ax2.scatter([36], [10.90], color="#b91c1c", s=65, zorder=6, edgecolor="black")
    ax2.annotate("24+12, SD=10,\nDEFF=1.6 → ±10.90 µm\n(Welch df=6.1; V2: ±4.00!)", xy=(36, 10.90), xytext=(58, 13.8),
                 arrowprops=dict(arrowstyle="->", lw=1.0, color="#b91c1c"), fontsize=8, color="#801515")
    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False, fontsize=8.5, bbox_to_anchor=(0.5, 1.03))
    fig.suptitle("E02: Controlled-Contrast (DiD) 95% CI Half-Width vs Total Corner Count (insert-level t)", fontweight="bold", y=1.09)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(f"{out_prefix}.png", dpi=180, bbox_inches="tight")
    fig.savefig(f"{out_prefix}.svg", bbox_inches="tight")
    plt.close(fig)


def _plot_riley_vs_epv(riley_rows: list[dict], out_prefix: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 4.6), sharey=False)
    prevs = [0.15, 0.25, 0.35, 0.50]
    for p_val, col in [(3, "#1b6ca8"), (5, "#d97706"), (8, "#b91c1c")]:
        rows_c80 = [r for r in riley_rows if r["p_params"] == p_val and r["c_stat"] == 0.80]
        rows_c80.sort(key=lambda r: r["prevalence"])
        ax1.plot(prevs, [r["n_required_indep"] for r in rows_c80], color=col, lw=2.2, marker="o", label=f"Riley 2020 (p={p_val}, C=0.80)")
        ax1.plot(prevs, [r["naive_10epv_n"] for r in rows_c80], color=col, lw=1.4, ls="--", marker="s", ms=4, label=f"Naive 10 EPV (p={p_val})")
    ax1.axhline(90, color="#1f7a5c", ls="-.", lw=1.4, label="Max physical cohort (N=90 dep)")
    ax1.axhline(54, color="#555555", ls=":", lw=1.2, label="Recommended N=54 dep")
    ax1.set_title("A. Development Sample Size: Riley (2020) vs 10 EPV\n(independent corners; ICC>0 inflates further by DEFF)", fontweight="bold", fontsize=9.8)
    ax1.set_xlabel("Event prevalence P(|Δ₁| > 15 µm)")
    ax1.set_ylabel("Required sample size (deposit corners)")
    ax1.set_xticks(prevs)
    ax1.legend(fontsize=7.3, ncol=2, loc="upper right", frameon=True)
    ax1.grid(alpha=0.25)

    # Right: effect of C-statistic and clustering for p=3 predictors, prevalence=0.35
    c_vals = [0.75, 0.80, 0.85]
    x = np.arange(len(c_vals))
    w = 0.25
    sub_ind = [r["n_required_indep"] for r in riley_rows if r["p_params"] == 3 and r["prevalence"] == 0.35]
    sub_cl = [r["n_required_clustered"] for r in riley_rows if r["p_params"] == 3 and r["prevalence"] == 0.35]
    sub_epv = [r["naive_10epv_n"] for r in riley_rows if r["p_params"] == 3 and r["prevalence"] == 0.35]
    ax2.bar(x - w, sub_epv, width=w, color="#888888", label="Naive 10 EPV")
    ax2.bar(x, sub_ind, width=w, color="#1b6ca8", label="Riley 2020 (ICC=0)")
    ax2.bar(x + w, sub_cl, width=w, color="#b91c1c", label="Riley 2020 (DEFF=1.6, ICC=0.3)")
    ax2.axhline(90, color="#1f7a5c", ls="-.", lw=1.4, label="Max cohort N=90")
    for i, val in enumerate(sub_cl):
        ax2.text(x[i] + w, val + 12, f"{val}", ha="center", va="bottom", fontsize=8)
    for i, val in enumerate(sub_ind):
        ax2.text(x[i], val + 12, f"{val}", ha="center", va="bottom", fontsize=8)
    ax2.set_xticks(x)
    ax2.set_xticklabels([f"C = {c:.2f}" for c in c_vals])
    ax2.set_ylim(0, 720)
    ax2.set_ylabel("Required development deposit corners")
    ax2.set_title("B. p=3 Predictors, Prevalence=0.35: Clustering Impact", fontweight="bold", fontsize=9.8)
    ax2.legend(fontsize=7.8, loc="upper left", ncol=2, frameon=True)
    ax2.grid(axis="y", alpha=0.25)

    plt.tight_layout()
    fig.savefig(f"{out_prefix}.png", dpi=180, bbox_inches="tight")
    fig.savefig(f"{out_prefix}.svg", bbox_inches="tight")
    plt.close(fig)


def _plot_workload_decomposition(wl_decomp: dict, out_prefix: Path) -> None:
    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    items = [
        ("V2 Old:\n111+111, k=3,\nmark twice", wl_decomp["v2_old_111_111_k3_twice"]["point_clicks"], "#c0392b"),
        ("Equal-n (111+111):\nmark once only\n(1.71× saved)", wl_decomp["at_equal_n_111_111"]["mark_once_only"]["point_clicks"], "#d97706"),
        ("Equal-n (111+111):\nmark once + k=2\n(2.40× saved)", wl_decomp["at_equal_n_111_111"]["mark_once_plus_k2"]["point_clicks"], "#1b6ca8"),
        ("Sample size only:\n45+45, k=3,\nmark twice (2.47×)", wl_decomp["sample_size_only_111_to_45"]["n45_old_protocol"]["point_clicks"], "#7c3aed"),
        ("V2 Lean (BOTH):\n45+45, k=2,\nonce + W₂=12 (5.62×)", wl_decomp["at_equal_n_45_45"]["mark_once_plus_k2_plus_w2_12"]["point_clicks"], "#1f7a5c"),
    ]
    labels = [x[0] for x in items]
    vals = [x[1] for x in items]
    cols = [x[2] for x in items]
    x = np.arange(len(items))
    bars = ax.bar(x, vals, color=cols, width=0.62)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 1800, f"{v:,}", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.4)
    ax.set_ylabel("Total manual point clicks (3 readers, 11 stations)")
    ax.set_ylim(0, 102000)
    ax.set_title("E02: Equal-n Workload Decomposition — Measurement Efficiency vs Sample-Size Reduction", fontweight="bold", fontsize=10.5)
    ax.grid(axis="y", alpha=0.25)
    plt.tight_layout()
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


def run_all(n_sim: int = 8_000, seed: int = DEFAULT_SEED) -> dict:
    t0 = time.perf_counter()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    # 1. Exact reproduction of reviewer calculation & V2 bug
    repro = reproduce_reviewer_vs_v2_bug()

    # 2. Analytical sizing grid across target HW (5, 7.5, 10), variance scenarios, allocation, ICC, attrition
    sizing_grid = []
    var_scenarios = [
        ("eq_10_10", 10.0, 10.0),
        ("eq_15_15", 15.0, 15.0),
        ("het_15_10", 15.0, 10.0),
        ("het_15_5", 15.0, 5.0),
        ("het_20_10", 20.0, 10.0),
    ]
    for label, sd_d, sd_c in var_scenarios:
        for hw in (5.0, 7.5, 10.0):
            for ratio in (1.0, 2.0, 3.0):
                for icc in (0.0, 0.30):
                    s = size_did_for_halfwidth(
                        hw, sd_d, sd_c, alloc_ratio_dep_to_clr=ratio,
                        m_per_insert=3.0, icc=icc, attrition=0.20, use_finite_t=True,
                    )
                    sizing_grid.append({
                        "scenario": label, "sd_dep_um": sd_d, "sd_clr_um": sd_c,
                        "neyman_ratio": round(neyman_allocation_ratio(sd_d, sd_c), 2),
                        "target_hw_um": hw, "alloc_ratio": ratio, "icc": icc,
                        "m_per_insert": 3, "attrition": 0.20, **s,
                    })

    # 3. Clustering parameter sweep (m=1..4, ICC=0..0.5, variable clusters, repeat k=1..3)
    m_icc_sweep = []
    for m in (1, 2, 3, 4):
        for icc in (0.0, 0.15, 0.30, 0.50):
            s = size_did_for_halfwidth(7.5, 15.0, 10.0, 1.5, m_per_insert=m, icc=icc, attrition=0.20)
            s_var = size_did_for_halfwidth(7.5, 15.0, 10.0, 1.5, m_per_insert=m, icc=icc, cv_m=0.35, attrition=0.20)
            m_icc_sweep.append({
                "m": m, "icc": icc, "deff_equal": round(deff_equal(m, icc), 3),
                "deff_cv0p35": round(deff_unequal_clusters(m, 0.35, icc), 3),
                "n_total_equal_clusters": s["n_total"],
                "n_total_var_clusters_cv0p35": s_var["n_total"],
            })

    # 4. Repeat-measurement sensitivity (k=1..3 remounts for fixed biological SD_bio)
    repeat_k_rows = []
    for sd_bio in (5.0, 10.0, 12.0):
        for rem_sd in (5.0, 10.0, 12.5):
            for k in (1, 2, 3):
                sd_tot = composite_pair_sd(sd_bio, sigma_rem_um=rem_sd, k_remounts=k)
                s = size_did_for_halfwidth(7.5, sd_tot, sd_tot, 1.0, m_per_insert=3, icc=0.30)
                repeat_k_rows.append({
                    "sigma_bio_um": sd_bio, "sigma_rem_um": rem_sd, "k_remounts": k,
                    "composite_pair_sd_um": round(sd_tot, 2),
                    "n_per_grp_hw7p5": s["n_dep"], "n_total_hw7p5": s["n_total"],
                })

    # 5. Attrition sensitivity (10, 20, 30%) for primary scenario (HW ≤ 7.5, SD=15/10, ICC=0.3, m=3, r=1.5)
    attrition_rows = [
        size_did_for_halfwidth(7.5, 15.0, 10.0, 1.5, 3, 0.30, attrition=att) | {"attrition_pct": int(100 * att)}
        for att in (0.0, 0.10, 0.20, 0.30)
    ]

    # 6. Monte Carlo verification of clustered Welch t vs CR1 vs naive corner t
    mc_specs = [
        ("24+12, SD=10/10, ICC=0.0", 24, 12, 10.0, 10.0, 3, 0.0, False),
        ("24+12, SD=10/10, ICC=0.3", 24, 12, 10.0, 10.0, 3, 0.3, False),
        ("45+45, SD=15/15, ICC=0.3", 45, 45, 15.0, 15.0, 3, 0.3, False),
        ("54+36, SD=15/10, ICC=0.3", 54, 36, 15.0, 10.0, 3, 0.3, False),
        ("54+36, SD=15/10, ICC=0.3, var m", 54, 36, 15.0, 10.0, 3, 0.3, True),
        ("120+120, SD=15/15, ICC=0.3", 120, 120, 15.0, 15.0, 3, 0.3, False),
    ]
    mc_verification = []
    for lbl, nd, nc, sd_d, sd_c, m, icc, var_c in mc_specs:
        an = did_se_analytical(sd_d, sd_c, nd, nc, m, m, icc, cv_m=0.32 if var_c else 0.0)
        mc = simulate_did_clustered(rng, n_sim, nd, nc, sd_d, sd_c, m, icc, 0.0, 15.0, var_c)
        mc_verification.append({
            "label": lbl, "n_dep": nd, "n_clr": nc, "sd_dep_um": sd_d, "sd_clr_um": sd_c,
            "icc": icc, "variable_clusters": var_c,
            "analytical_se_um": round(an["se_um"], 3),
            "analytical_hw95_t_um": round(an["hw95_t_um"], 3),
            "analytical_tost15_pwr0": round(tost_power_exact_t(0.0, 15.0, an["se_um"], an["df_satterthwaite"]), 4),
            **{k: round(v, 4) if isinstance(v, float) else v for k, v in mc.items()},
        })

    # 7. TOST equivalence power when true effect != 0 (0, 2, 5 µm) for margins 5, 7.5, 10, 15
    tost_nonzero = []
    for n_dep, n_clr, sd_d, sd_c in [(24, 12, 10, 10), (45, 45, 15, 15), (54, 36, 15, 10), (99, 60, 15, 10)]:
        an = did_se_analytical(sd_d, sd_c, n_dep, n_clr, 3, 3, icc=0.30)
        for delta_eq in (5.0, 7.5, 10.0, 15.0):
            for theta in (0.0, 2.0, 5.0):
                if theta >= delta_eq:
                    pwr = tost_power_exact_t(theta, delta_eq, an["se_um"], an["df_satterthwaite"])
                else:
                    pwr = tost_power_exact_t(theta, delta_eq, an["se_um"], an["df_satterthwaite"])
                tost_nonzero.append({
                    "design": f"{n_dep}+{n_clr} (SD={sd_d}/{sd_c})",
                    "se_um": round(an["se_um"], 2), "df": round(an["df_satterthwaite"], 1),
                    "delta_eq_um": delta_eq, "true_theta_um": theta,
                    "tost_power_exact_t": round(pwr, 4),
                })

    # 8. Half-width curves for plotting
    hw_curves = []
    for sd_d, sd_c, icc in [(10.0, 10.0, 0.0), (10.0, 10.0, 0.3), (15.0, 10.0, 0.3), (15.0, 15.0, 0.3), (20.0, 15.0, 0.3)]:
        for ratio in (1.0, 2.0):
            for n_clr in range(10, 140, 6):
                n_dep = math.ceil(ratio * n_clr)
                an = did_se_analytical(sd_d, sd_c, n_dep, n_clr, 3, 3, icc)
                hw_curves.append({
                    "sd_dep": sd_d, "sd_clr": sd_c, "icc": icc, "ratio": ratio,
                    "n_total": n_dep + n_clr, "hw95_t_um": an["hw95_t_um"],
                })

    # 9. Workload decomposition & provisional design table
    wl_decomp = equal_n_workload_decomposition()
    design_table = build_provisional_design_table()

    # 10. Riley et al. (2020) predictive cleaning model sizing + independent validation
    riley_rows = []
    for p_params in (3, 5, 8):
        for prev in (0.15, 0.25, 0.35, 0.50):
            for c_stat in (0.75, 0.80, 0.85):
                r2_cs = r2_cs_from_c_stat_and_prevalence(prev, c_stat)
                row = riley_2020_binary_sample_size(
                    p_params=p_params, prevalence=prev, r2_cs=r2_cs,
                    target_shrinkage=0.90, delta_r2_nag=0.05, margin_prevalence=0.05,
                    m_per_insert=3.0, icc=0.30,
                )
                row["c_stat"] = c_stat
                riley_rows.append(row)

    # Validation sample size for sensitivity 90%, 95%, 99% (allowable lower-bound drop = 0.05 or 0.10)
    val_rows = []
    for sens in (0.90, 0.95, 0.99):
        for drop in (0.05, 0.10):
            for prev in (0.25, 0.35, 0.50):
                v = independent_validation_size_for_sensitivity(sens, drop, prev, deff_val=1.6)
                v["prevalence"] = prev
                v["max_drop"] = drop
                val_rows.append(v)

    # Plots
    _plot_halfwidth_vs_n(hw_curves, FIGURES_DIR / "e02_halfwidth_vs_n")
    _plot_riley_vs_epv(riley_rows, FIGURES_DIR / "e02_riley_vs_epv")
    _plot_workload_decomposition(wl_decomp, FIGURES_DIR / "e02_workload_decomposition")

    runtime_s = round(time.perf_counter() - t0, 3)
    out = {
        "manifest": {
            "experiment": "E02_sample_size_blocker_E",
            "git_commit": _git_commit(),
            "seed": seed,
            "n_sim_per_cell": n_sim,
            "runtime_seconds": runtime_s,
            "python_version": platform.python_version(),
            "numpy_version": np.__version__,
        },
        "reproduce_reviewer_vs_v2_bug": repro,
        "did_sizing_grid": sizing_grid,
        "m_icc_and_variable_cluster_sweep": m_icc_sweep,
        "repeat_remount_k_sensitivity": repeat_k_rows,
        "attrition_sensitivity_primary": attrition_rows,
        "mc_verification_clustered_did": mc_verification,
        "tost_power_nonzero_theta": tost_nonzero,
        "equal_n_workload_decomposition": wl_decomp,
        "provisional_design_table": design_table,
        "predictive_model_riley_2020": riley_rows,
        "independent_validation_sizing": val_rows,
        "predictive_model_verdict": (
            "The physical BTP cohort (24–90 deposit corners, clustered DEFF=1.6) CANNOT power a confirmatory "
            "predictive cleaning model. Under Riley et al. (2020) with p=3 predictors and prevalence=0.35, "
            "development requires N=350 independent (560 clustered) deposit corners — governed by Criterion 3 "
            "intercept precision ±0.05 (Criterion 1 shrinkage alone requires N=66–141 indep / 106–226 clustered for p=3, "
            "and N=110–234 indep / 176–375 clustered for p=5 across C=0.75–0.85). Even naive 10 EPV gives 86 (p=3) to "
            "143 (p=5) corners. Independent validation for 95% sensitivity (lower CI >= 90%) requires N=363 independent "
            "(581 clustered) additional corners (or N=132 indep / 212 clustered for lower CI >= 85%). The cleaning rule "
            "MUST remain strictly exploratory (hypothesis-generating) unless an external large dataset is secured."
        ),
    }

    (RESULTS_DIR / "e02_sample_size.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all()
    r = res["reproduce_reviewer_vs_v2_bug"]["track_a_24dep_12clr_sd10"]
    print(f"E02 completed in {res['manifest']['runtime_seconds']}s | "
          f"24+12 SD=10: V2={r['v2_claimed_single_mean_hw95_um']:.2f}, "
          f"indep={r['reviewer_independent_hw95_normal_um']:.2f}, "
          f"DEFF1.6={r['reviewer_clustered_deff1p6_hw95_normal_um']:.2f}, "
          f"insert-t={r['reviewer_clustered_deff1p6_hw95_insert_t_um']:.2f} µm")
