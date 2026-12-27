"""Scientific unit tests for v3/stats (E01 control gate, E02 sample size & Riley, E11 tolerance)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

import control_gate as cg
import sample_size as ss
import tolerance_sensitivity as ts


# ---------------------------------------------------------------------------
# E01 / Blocker F: Control gate tests
# ---------------------------------------------------------------------------

def test_tost_3state_logic_and_exclusivity():
    assert cg.classify_tost_3state(-4.9, 4.9, 5.0) == "equivalent"
    assert cg.classify_tost_3state(-5.0, 5.0, 5.0) == "equivalent"
    assert cg.classify_tost_3state(5.01, 9.0, 5.0) == "unacceptable"
    assert cg.classify_tost_3state(-9.0, -5.01, 5.0) == "unacceptable"
    assert cg.classify_tost_3state(3.0, 8.0, 5.0) == "inconclusive"
    assert cg.classify_tost_3state(-8.0, 8.0, 5.0) == "inconclusive"
    with pytest.raises(ValueError):
        cg.classify_tost_3state(2.0, 1.0, 5.0)
    with pytest.raises(ValueError):
        cg.classify_tost_3state(-1.0, 1.0, 0.0)


def test_v2_gate_inversion_property():
    """At true shift = boundary (5 µm), V2 MUST accept > 50% of the time for any SE > 0."""
    for n_clr, sd in [(6, 15.0), (10, 10.2), (10, 15.0), (30, 10.0)]:
        se = sd / math.sqrt(n_clr)
        v2 = cg.analytical_v2_gate_t(5.0, se, n_clr - 1, delta_eq_um=5.0)
        assert v2["p_accept"] > 0.50
        # Higher noise at fixed theta = 10 µm MUST strictly increase V2 false-accept rate
    se_low = 5.0 / math.sqrt(10)
    se_high = 20.0 / math.sqrt(10)
    assert cg.analytical_v2_gate_t(10.0, se_high, 9, 5.0)["p_accept"] > cg.analytical_v2_gate_t(10.0, se_low, 9, 5.0)["p_accept"]


def test_tost_type1_error_control_at_boundary():
    """At true shift = ±delta_eq, TOST P(equivalent) must not exceed alpha_one_sided = 0.05."""
    for n_clr, sd in [(6, 15.0), (10, 10.0), (30, 5.0), (60, 10.0)]:
        se = sd / math.sqrt(n_clr)
        res = cg.analytical_tost_3state_t(5.0, se, n_clr - 1, delta_eq_um=5.0)
        assert res["p_equivalent"] <= 0.05001
        assert math.isclose(
            res["p_equivalent"] + res["p_unacceptable"] + res["p_inconclusive"], 1.0, abs_tol=1e-8
        )


def test_tost_mc_matches_analytical_and_deterministic_seed():
    rng1 = np.random.default_rng(12345)
    rng2 = np.random.default_rng(12345)
    mc1 = cg.simulate_gates(rng1, 8000, n_clr=20, true_shift_um=2.0, sd_um=6.0, delta_eq_um=5.0)
    mc2 = cg.simulate_gates(rng2, 8000, n_clr=20, true_shift_um=2.0, sd_um=6.0, delta_eq_um=5.0)
    assert mc1 == mc2  # deterministic seed

    se = 6.0 / math.sqrt(20)
    an_tost = cg.analytical_tost_3state_t(2.0, se, 19, 5.0)
    an_v2 = cg.analytical_v2_gate_t(2.0, se, 19, 5.0)
    assert abs(mc1["tost_p_equivalent"] - an_tost["p_equivalent"]) < 0.02
    assert abs(mc1["tost_p_unacceptable"] - an_tost["p_unacceptable"]) < 0.02
    assert abs(mc1["v2_p_accept"] - an_v2["p_accept"]) < 0.02


def test_tost_n_clr_monotonicity():
    """Required n_clr strictly decreases (weakly) as margin grows and increases with SD."""
    n_m5 = cg.min_n_clr_for_tost_power(10.0, 5.0, 0.80)["n_clr"]
    n_m75 = cg.min_n_clr_for_tost_power(10.0, 7.5, 0.80)["n_clr"]
    n_m10 = cg.min_n_clr_for_tost_power(10.0, 10.0, 0.80)["n_clr"]
    assert n_m5 > n_m75 > n_m10
    n_sd15 = cg.min_n_clr_for_tost_power(15.0, 5.0, 0.80)["n_clr"]
    assert n_sd15 > n_m5


# ---------------------------------------------------------------------------
# E02 / Blocker E: Sample size, reviewer repro, workload & Riley (2020)
# ---------------------------------------------------------------------------

def test_reproduce_reviewer_and_v2_single_mean_bug():
    rep = ss.reproduce_reviewer_vs_v2_bug()["track_a_24dep_12clr_sd10"]
    assert math.isclose(rep["v2_claimed_single_mean_hw95_um"], 4.0008, abs_tol=0.01)
    assert math.isclose(rep["reviewer_independent_hw95_normal_um"], 6.9295, abs_tol=0.02)
    assert math.isclose(rep["reviewer_clustered_deff1p6_hw95_normal_um"], 8.7652, abs_tol=0.02)
    assert rep["reviewer_clustered_deff1p6_hw95_insert_t_um"] > rep["reviewer_clustered_deff1p6_hw95_normal_um"]
    assert rep["ratio_clust_normal_to_v2"] > 2.1


def test_did_sample_size_monotonicity_and_neyman():
    s_hw5 = ss.size_did_for_halfwidth(5.0, 15.0, 10.0, 1.5, 3, 0.30)
    s_hw75 = ss.size_did_for_halfwidth(7.5, 15.0, 10.0, 1.5, 3, 0.30)
    s_hw10 = ss.size_did_for_halfwidth(10.0, 15.0, 10.0, 1.5, 3, 0.30)
    assert s_hw5["n_total"] > s_hw75["n_total"] > s_hw10["n_total"]

    s_icc0 = ss.size_did_for_halfwidth(7.5, 15.0, 10.0, 1.5, 3, 0.0)
    assert s_hw75["n_total"] > s_icc0["n_total"]

    # Neyman allocation minimizes variance at fixed total N=100 for SD_dep=20, SD_clr=10 (r* = 2.0)
    assert math.isclose(ss.neyman_allocation_ratio(20.0, 10.0), 2.0, abs_tol=1e-9)
    se_opt = ss.did_se_analytical(20.0, 10.0, 67, 33, icc=0.0)["se_um"]
    se_eq = ss.did_se_analytical(20.0, 10.0, 50, 50, icc=0.0)["se_um"]
    se_31 = ss.did_se_analytical(20.0, 10.0, 75, 25, icc=0.0)["se_um"]
    assert se_opt < se_eq and se_opt < se_31


def test_did_mc_vs_analytical_and_coverage():
    rng = np.random.default_rng(777)
    an = ss.did_se_analytical(15.0, 10.0, 54, 36, 3, 3, icc=0.30)
    mc = ss.simulate_did_clustered(rng, 5000, 54, 36, 15.0, 10.0, 3, icc=0.30, true_theta_um=0.0)
    # Analytical SE matches empirical SD of estimator closely
    assert abs(mc["mc_emp_sd_insert_est_um"] - an["se_um"]) < 0.25
    # Insert-level Welch t attains nominal ~95% coverage; naive corner t undercovers!
    assert 0.935 <= mc["mc_cov95_insert_welch"] <= 0.965
    assert mc["mc_cov95_naive_corner"] < 0.92


def test_tost_power_exact_t_properties():
    # At theta = 0, power exceeds power at theta = 3 > power at theta = delta_eq (<= 0.05)
    p0 = ss.tost_power_exact_t(0.0, 15.0, 4.0, 28.0)
    p3 = ss.tost_power_exact_t(3.0, 15.0, 4.0, 28.0)
    p15 = ss.tost_power_exact_t(15.0, 15.0, 4.0, 28.0)
    assert p0 > p3 > p15
    assert p15 <= 0.05001
    # Large df limit converges to normal approximation
    p_large_df = ss.tost_power_exact_t(0.0, 15.0, 4.0, 10000.0)
    z95 = stats.norm.ppf(0.95)
    p_norm = 2.0 * stats.norm.cdf(15.0 / 4.0 - z95) - 1.0
    assert math.isclose(p_large_df, p_norm, abs_tol=1e-3)


def test_equal_n_workload_decomposition():
    wl = ss.equal_n_workload_decomposition()
    assert wl["v2_old_111_111_k3_twice"]["point_clicks"] == 87912
    assert wl["at_equal_n_45_45"]["mark_once_plus_k2_plus_w2_12"]["point_clicks"] == 15642
    # Product of sample-size ratio * equal-n protocol ratio equals total reported ratio
    r_n = wl["sample_size_only_111_to_45"]["click_ratio_sample_size_only"]
    r_p = wl["at_equal_n_45_45"]["click_ratio_protocol_only_vs_old_45"]
    r_tot = wl["v2_reported_total_ratio_111_old_to_45_lean"]
    assert math.isclose(r_n * r_p, r_tot, abs_tol=0.05)


def test_riley_2020_exact_formula():
    # Hand-checked Riley (2020) BMJ example: p=10, phi=0.05, r2_cs=0.08, S=0.90
    res = ss.riley_2020_binary_sample_size(p_params=10, prevalence=0.05, r2_cs=0.08)
    assert res["n_crit1_shrinkage"] == 1075
    assert res["n_crit2_optimism"] == 581
    assert res["n_crit3_intercept"] == 73
    assert res["n_required_indep"] == 1075
    # C-statistic mapping monotonicity
    r2_lo = ss.r2_cs_from_c_stat_and_prevalence(0.35, 0.70)
    r2_hi = ss.r2_cs_from_c_stat_and_prevalence(0.35, 0.85)
    assert 0.0 < r2_lo < r2_hi < 0.75


# ---------------------------------------------------------------------------
# E11: Tolerance sensitivity
# ---------------------------------------------------------------------------

def test_tolerance_sensitivity_monotonicity():
    dels = [5.0, 10.0, 15.0, 20.0, 30.0]
    prevs = [ts.significant_prevalence("biased_N(8,10^2)", d) for d in dels]
    assert all(prevs[i] > prevs[i + 1] for i in range(len(prevs) - 1))

    amb = [ts.replacement_reversal_metrics(d)["normal_270_60_ambiguous_pct"] for d in dels]
    assert all(amb[i] < amb[i + 1] for i in range(len(amb) - 1))

    # When delta <= 2*sigma, guard-band 'within tol' rate MUST be exactly 0 and indeterminate high
    cm5 = ts.classification_metrics_exact("biased_N(8,10^2)", 5.0, sigma_meas_um=5.0, guard_k=2.0)
    assert cm5["gb_tol_rate"] == 0.0
    assert cm5["gb_indeterminate_rate"] > 0.5
    # Probabilities sum to 1
    assert math.isclose(
        cm5["gb_sig_rate"] + cm5["gb_tol_rate"] + cm5["gb_indeterminate_rate"], 1.0, abs_tol=1e-6
    )
