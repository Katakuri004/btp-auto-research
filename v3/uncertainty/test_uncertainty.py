"""Unit and mathematical verification tests for v3/uncertainty/.

Covers:
- Analytical GUM vs V2 baseline reproduction (exact match to deposit_contrast.py)
- Analytical vs correlated Monte Carlo covariance math (rho = -0.5, 0, 0.5, 0.9)
- Single-state vs paired Var(DeltaW) = Var(W0) + Var(W1*) - 2*Cov(W0, W1*) formulas
- Registration gate inconsistency resolution monotonicity (1.5 vs 5.0 tri vs 5.0 rect)
- Guard-band 3-state monotonicity & critical threshold where WITHIN is impossible
- Label-corruption limiting cases (sigma -> 0 exact classification, zero Brier, zero ECE)
- EB shrinkage exact recovery when sigma -> 0
- Missingness worst-case Manski bound guaranteed containment & monotonicity
- OutcomeState taxonomy completeness (exactly 7 distinct states)
"""
from __future__ import annotations

import math
import numpy as np
import pytest

import gum_budget as gb
import label_uncertainty as lu
import missingness as ms


class TestGUMBudget:
    def test_v2_baseline_exact_reproduction(self):
        b_reg3 = gb.evaluate_budget(gb.build_v2_baseline_components(5.0, gb.READER_SD_PROXY_UM, 3, 3, True))
        b_reg2 = gb.evaluate_budget(gb.build_v2_baseline_components(5.0, gb.READER_SD_PROXY_UM, 2, 3, True))
        b_unreg3 = gb.evaluate_budget(gb.build_v2_baseline_components(12.5, gb.READER_SD_PROXY_UM, 3, 3, False))
        assert math.isclose(b_reg3["u_c_diff_um"], 5.063, abs_tol=0.005)
        assert math.isclose(b_reg3["U_k2_diff_um"], 10.126, abs_tol=0.01)
        assert math.isclose(b_reg2["u_c_diff_um"], 5.829, abs_tol=0.005)
        assert math.isclose(b_reg2["U_k2_diff_um"], 11.658, abs_tol=0.01)
        assert math.isclose(b_unreg3["u_c_diff_um"], 10.878, abs_tol=0.01)
        assert math.isclose(b_unreg3["U_k2_diff_um"], 21.756, abs_tol=0.02)

    @pytest.mark.parametrize("rho", [-0.5, 0.0, 0.5, 0.9])
    @pytest.mark.parametrize("dist", ["normal", "rectangular"])
    def test_analytical_vs_mc_covariance(self, rho: float, dist: str):
        divisor = 1.0 if dist == "normal" else math.sqrt(3.0)
        hw = 4.0 if dist == "normal" else 4.0 * math.sqrt(3.0)
        comp = gb.UncertaintyComponent(
            name="test_pair",
            short_label="test",
            u_type="B",
            distribution=dist,
            half_width_or_sd_before=hw,
            half_width_or_sd_after=hw * 1.25,
            divisor=divisor,
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=rho,
            rationale="Synthetic covariance test",
        )
        ana = gb.evaluate_budget([comp])
        mc = gb.monte_carlo_verify([comp], n_draws=200_000, seed=12345)

        expected_var = 4.0 ** 2 + 5.0 ** 2 - 2.0 * rho * 4.0 * 5.0
        assert math.isclose(ana["var_diff_um2"], expected_var, rel_tol=1e-6)
        assert math.isclose(ana["u_before_um"], 4.0, rel_tol=1e-6)
        assert math.isclose(ana["u_after_um"], 5.0, rel_tol=1e-6)
        assert math.isclose(ana["rho_eff_01"], rho, rel_tol=1e-6)

        assert math.isclose(mc["mc_u_before_um"], ana["u_before_um"], rel_tol=0.015)
        assert math.isclose(mc["mc_u_after_um"], ana["u_after_um"], rel_tol=0.015)
        assert math.isclose(mc["mc_rho_eff_01"], rho, abs_tol=0.015)
        assert math.isclose(mc["mc_u_diff_um"], ana["u_c_diff_um"], rel_tol=0.015)

    def test_single_state_vs_paired_datum_cancellation(self):
        c_reg = gb.evaluate_budget(gb.build_v3_components(registered_edge=True))
        c_unreg = gb.evaluate_budget(gb.build_v3_components(registered_edge=False))
        # Single-state u(W0) includes datum & shared scale; paired diff cancels datum when registered
        assert c_reg["cov_01_um2"] > c_unreg["cov_01_um2"]
        # Check exact Var(DeltaW) identity
        assert math.isclose(
            c_reg["var_diff_um2"],
            c_reg["var_before_um2"] + c_reg["var_after_um2"] - 2.0 * c_reg["cov_01_um2"],
            abs_tol=0.01,
        )
        # Positive correlation reduces u(DeltaW) relative to uncorrelated sum
        uncorr_u = math.sqrt(c_reg["var_before_um2"] + c_reg["var_after_um2"])
        assert c_reg["u_c_diff_um"] < uncorr_u

    def test_registration_gate_resolution_ordering(self):
        b15 = gb.evaluate_budget(gb.build_v3_components(reg_half_width_um=1.5, reg_distribution="rectangular"))
        b5_tri = gb.evaluate_budget(gb.build_v3_components(reg_half_width_um=5.0, reg_distribution="triangular"))
        b5_rect = gb.evaluate_budget(gb.build_v3_components(reg_half_width_um=5.0, reg_distribution="rectangular"))
        assert b15["u_c_diff_um"] < b5_tri["u_c_diff_um"] < b5_rect["u_c_diff_um"]
        # Check 1.5/sqrt(3) = 0.866 and 5.0/sqrt(3) = 2.887 exactly
        reg_15 = next(r for r in b15["components"] if r["name"] == "registration_error")
        reg_5 = next(r for r in b5_rect["components"] if r["name"] == "registration_error")
        assert math.isclose(reg_15["u_diff_um"], 1.5 / math.sqrt(3.0), abs_tol=1e-3)
        assert math.isclose(reg_5["u_diff_um"], 5.0 / math.sqrt(3.0), abs_tol=1e-3)

    def test_v3_full_model_mc_agreement(self):
        comps = gb.build_v3_components(remount_sd_um=5.0, k_remounts=3, reg_half_width_um=5.0, reg_distribution="rectangular")
        ana = gb.evaluate_budget(comps)
        mc = gb.monte_carlo_verify(comps, n_draws=200_000, seed=99)
        assert math.isclose(mc["mc_u_before_um"], ana["u_before_um"], rel_tol=0.015)
        assert math.isclose(mc["mc_u_after_um"], ana["u_after_um"], rel_tol=0.015)
        assert math.isclose(mc["mc_u_diff_um"], ana["u_c_diff_um"], rel_tol=0.015)
        assert math.isclose(mc["mc_cov_01_um2"], ana["cov_01_um2"], rel_tol=0.03)


class TestLabelUncertainty:
    def test_sigma_zero_limiting_case_exact(self):
        rng = np.random.default_rng(7)
        theta = lu.sample_latent_theta("bimodal", 20_000, rng)
        naive = lu.evaluate_naive(theta, theta, delta_um=15.0)
        gb95 = lu.evaluate_guard_band(theta, theta, u_obs=0.0, delta_um=15.0, k_cov=1.96)
        eb = lu.evaluate_eb_shrinkage(theta, theta, sigma_obs=0.0, delta_um=15.0)

        assert naive["fp_rate"] == 0.0
        assert naive["fn_rate"] == 0.0
        assert naive["brier"] == 0.0
        assert naive["prevalence_bias_pp"] == 0.0
        assert gb95["indeterminate_rate"] == 0.0
        assert gb95["fp_rate_uncond"] == 0.0
        assert gb95["fn_rate_uncond"] == 0.0
        assert eb["brier"] == 0.0

    def test_guard_band_monotonicity_and_impossible_within(self):
        x = np.linspace(-30.0, 30.0, 601)
        # Indeterminate fraction must be non-decreasing with u_obs
        indet_rates = [
            float(np.mean(lu.classify_guard_band(x, u, delta_um=15.0, k_cov=1.96) == lu.STATE_INDETERMINATE))
            for u in (0.0, 1.0, 3.0, 5.0, 7.65, 10.0, 15.0)
        ]
        for a, b in zip(indet_rates, indet_rates[1:]):
            assert b >= a - 1e-12

        # When k_cov * u_obs > delta, WITHIN_TOLERANCE is mathematically impossible
        st_wide = lu.classify_guard_band(x, u_obs=8.0, delta_um=15.0, k_cov=1.96)  # g = 15.68 > 15
        assert int(np.sum(st_wide == lu.STATE_WITHIN)) == 0
        # For |x| > 30.68 nothing is significant in [-30, 30], so all are indeterminate
        assert np.all(st_wide == lu.STATE_INDETERMINATE)

    def test_guard_band_strictly_monotone_in_abs_x(self):
        x = np.linspace(0.0, 40.0, 401)
        st = lu.classify_guard_band(x, u_obs=3.0, delta_um=15.0, k_cov=1.96)
        # State indices 0 (within) -> 1 (indet) -> 2 (significant) must never decrease with |x|
        assert np.all(np.diff(st) >= 0)


class TestMissingness:
    def test_seven_distinct_outcome_states(self):
        states = list(ms.OutcomeState)
        assert len(states) == 7
        assert len({s.value for s in states}) == 7
        assert set(ms.OUTCOME_STATE_DEFINITIONS.keys()) == {s.value for s in states}

    def test_worst_case_bounds_always_contain_true_mean(self):
        rng = np.random.default_rng(42)
        for miss_prob in (0.0, 0.05, 0.25, 0.50, 0.80, 1.0):
            for _ in range(50):
                true_vals = rng.uniform(-250.0, 250.0, size=60)
                is_obs = rng.random(60) >= miss_prob
                lo, hi = ms.compute_worst_case_bounds(true_vals, is_obs, lo=-300.0, hi=300.0)
                tmean = float(np.mean(true_vals))
                assert lo <= tmean + 1e-12
                assert tmean <= hi + 1e-12
                if miss_prob == 0.0 or bool(np.all(is_obs)):
                    assert math.isclose(lo, tmean, abs_tol=1e-9)
                    assert math.isclose(hi, tmean, abs_tol=1e-9)

    def test_worst_case_bounds_widen_monotonically_with_missingness(self):
        vals = np.linspace(-50.0, 50.0, 20)
        widths = []
        for n_miss in (0, 2, 5, 10, 15, 20):
            is_obs = np.ones(20, dtype=bool)
            if n_miss > 0:
                is_obs[:n_miss] = False
            lo, hi = ms.compute_worst_case_bounds(vals, is_obs, lo=-300.0, hi=300.0)
            widths.append(hi - lo)
        for a, b in zip(widths, widths[1:]):
            assert b > a

    def test_pattern_mixture_tipping_exact(self):
        pm = ms.pattern_mixture_sensitivity(observed_mean_um=12.0, miss_frac=0.20, decision_threshold_um=15.0)
        # 12 + 0.20 * d_tip = 15 => d_tip = 15.0
        assert math.isclose(pm["tipping_offset_to_exceed_pos_delta_um"], 15.0, abs_tol=1e-6)
        assert math.isclose(pm["tipping_offset_to_exceed_neg_delta_um"], -135.0, abs_tol=1e-6)
