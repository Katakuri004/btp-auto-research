"""Blocker G / E10: Informative Missingness (MNAR) & 7-State Measurement Outcomes.

Addresses the V2 proposal defects:
- Heavy-deposit exclusion is MNAR informative missingness, NOT MCAR/MAR.
- Defines 7 explicit measurement outcome states (including UNREADABLE as a valid
  engineering outcome, not a nuisance row to silently drop).
- Quantitatively critiques the unsubstantiated V2 +/-50 um neighbour envelope
  across spans {10, 25, 50, 100, 150} um and empirical AR(1)/GP station-correlation models.
- Compares MCAR, MAR, and MNAR across increasing deposit severity using:
  (a) complete-case analysis (CCA)
  (b) partial-map mean
  (c) interval-valued / partial-identification bounds (Manski worst-case & neighbour envelopes)
  (d) pattern-mixture sensitivity / tipping-point analysis
  (e) explicit unreadability/abstention outcome vs forced linear boundary reconstruction.
"""
from __future__ import annotations

import json
import math
import time
from enum import Enum
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats


SEED = 20261229
N_STATIONS = 11
N_CORNERS = 60
N_CAMPAIGNS = 1_500
NEIGHBOR_SPANS_UM = (10.0, 25.0, 50.0, 100.0, 150.0)
# Physically plausible worst-case bounds for ΔW = W0 - W1* (um)
# V2 corner-level width range [0, 0.60] mm = [0, 600] um -> ΔW in [-300, +300] um
# (or strictly non-negative width range [0, 600] um -> ΔW in [-600, +600] um).
# We use [-150, +250] um as a domain-informed Manski bound and also report full [-300, +300] um.
WORST_CASE_LO_UM = -300.0
WORST_CASE_HI_UM = 300.0


class OutcomeState(str, Enum):
    """7 distinct measurement outcome states for a turning insert corner."""
    FULLY_MEASURABLE = "fully_measurable_wear_land"
    PARTIALLY_OBSCURED = "partially_obscured_wear_land"
    COMPLETELY_UNREADABLE = "completely_unreadable_boundary"
    REGISTRATION_FAILURE = "registration_failure"
    INCOMPLETE_REMOVAL = "incomplete_deposit_removal"
    TREATMENT_DAMAGE = "treatment_damage"
    UNRESOLVED_STATE = "unresolved_measurement_state"


OUTCOME_STATE_DEFINITIONS = {
    OutcomeState.FULLY_MEASURABLE.value: {
        "criterion": "11/11 stations readable, check-landmark residual <= G, deposit removal verified, no damage.",
        "action": "Include in primary complete-map estimator and variance decomposition.",
    },
    OutcomeState.PARTIALLY_OBSCURED.value: {
        "criterion": "1..10 of 11 stations readable; remaining stations occluded by deposit/shadow.",
        "action": "Exclude from strict 11/11 CCA; include in partial-identification bounds & pattern-mixture sensitivity.",
    },
    OutcomeState.COMPLETELY_UNREADABLE.value: {
        "criterion": "0/11 stations have a defensible wear-land boundary q_j (heavy BUE/adhesion).",
        "action": "Report as primary engineering outcome 'UNREADABLE — clean/verify required'; enter Manski/tipping-point bounds.",
    },
    OutcomeState.REGISTRATION_FAILURE.value: {
        "criterion": "Check-landmark residual > gate G (e.g., 5 um) or insufficient unworn flank features.",
        "action": "Flag datum-failed; exclude from paired Delta_W; audit fixture/features and report failure rate.",
    },
    OutcomeState.INCOMPLETE_REMOVAL.value: {
        "criterion": "Residual deposit persists on zone B after max approved removal cycles.",
        "action": "Cannot treat W1* as verified exposed land; retain in outcome ledger & sensitivity analysis.",
    },
    OutcomeState.TREATMENT_DAMAGE.value: {
        "criterion": "Etching, Co-leaching, micro-chipping, or coating loss observed on land or clean control.",
        "action": "Halt/flag affected treatment protocol; report damage rate separately from deposit bias.",
    },
    OutcomeState.UNRESOLVED_STATE.value: {
        "criterion": "Severe reader disagreement, lighting artefact, missing metadata, or ambiguous verification.",
        "action": "Abstain from binary classification; escalate to 3D/SEM-EDS or record as unresolved.",
    },
}


def compute_worst_case_bounds(
    observed_values: np.ndarray,
    is_observed: np.ndarray,
    lo: float = WORST_CASE_LO_UM,
    hi: float = WORST_CASE_HI_UM,
) -> tuple[float, float]:
    """Manski worst-case partial-identification bounds for the population mean."""
    n = len(observed_values)
    obs = observed_values[is_observed]
    n_miss = n - len(obs)
    sum_obs = float(np.sum(obs)) if len(obs) > 0 else 0.0
    return (sum_obs + n_miss * lo) / n, (sum_obs + n_miss * hi) / n


def _simulate_station_profiles(
    n_corners: int,
    rng: np.random.Generator,
    localized_spike_prob: float = 0.45,
    spike_mean_um: float = 65.0,
    ar_rho: float = 0.78,
) -> tuple[np.ndarray, np.ndarray]:
    """Simulate 11-station paired shift profiles Delta_w_j = w0_j - w1_j (um).

    Combines smooth AR(1) background deposit bias with optional localized BUE /
    adhesion spikes affecting 1-3 adjacent stations (realistic turning adhesion).
    Returns: (profiles [n_corners, 11], spike_mask [n_corners, 11] bool).
    """
    prof = np.zeros((n_corners, N_STATIONS), dtype=np.float64)
    spikes = np.zeros((n_corners, N_STATIONS), dtype=bool)
    base_mu = rng.uniform(0.0, 25.0, size=(n_corners, 1))
    innov_sd = 12.0 * math.sqrt(max(1e-6, 1.0 - ar_rho ** 2))
    prof[:, 0] = base_mu[:, 0] + rng.normal(0.0, 12.0, size=n_corners)
    for j in range(1, N_STATIONS):
        prof[:, j] = base_mu[:, 0] + ar_rho * (prof[:, j - 1] - base_mu[:, 0]) + rng.normal(0.0, innov_sd, size=n_corners)

    has_spike = rng.random(n_corners) < localized_spike_prob
    for i in np.where(has_spike)[0]:
        width = int(rng.integers(1, 4))
        start = int(rng.integers(0, N_STATIONS - width + 1))
        amp = float(rng.gamma(shape=3.0, scale=spike_mean_um / 3.0))
        prof[i, start:start + width] += amp
        spikes[i, start:start + width] = True
    return prof, spikes


def critique_neighbor_envelope(seed: int = SEED) -> dict:
    """Quantitatively test V2 +/-50 um neighbour envelope & AR(1)/GP models."""
    rng = np.random.default_rng(seed)
    n_prof = 10_000
    # Test two regimes: (a) smooth correlated profile (no spikes), (b) realistic localized BUE spikes
    results_by_regime = {}
    for regime, sp_prob in [("smooth_only", 0.0), ("realistic_localized_bue", 0.45), ("heavy_bue_spikes", 0.80)]:
        prof, spikes = _simulate_station_profiles(n_prof, rng, localized_spike_prob=sp_prob, spike_mean_um=65.0, ar_rho=0.78)
        # Mask 2 adjacent stations at a plausible deposit-prone position (more likely on spike if present)
        diffs = []
        recon_errors_lin = []
        for i in range(n_prof):
            if np.any(spikes[i]):
                idx = np.where(spikes[i])[0]
                m_start = int(idx[0])
                m_end = min(N_STATIONS, m_start + min(2, len(idx)))
                miss = np.arange(m_start, m_end)
            else:
                m_start = int(rng.integers(1, N_STATIONS - 2))
                miss = np.arange(m_start, m_start + 2)
            obs_mask = np.ones(N_STATIONS, dtype=bool)
            obs_mask[miss] = False
            obs_idx = np.where(obs_mask)[0]
            obs_vals = prof[i, obs_idx]
            # Nearest readable neighbour reference
            ref = float(np.mean(obs_vals))
            lin_pred = np.interp(miss, obs_idx, obs_vals)
            diffs.extend((prof[i, miss] - ref).tolist())
            recon_errors_lin.extend((prof[i, miss] - lin_pred).tolist())
        diffs_arr = np.asarray(diffs)
        lin_err = np.asarray(recon_errors_lin)

        span_table = []
        for span in NEIGHBOR_SPANS_UM:
            # Corner mean true deviation vs partial-map mean when m missing stations lie outside +/- span
            violation_pct = 100.0 * float(np.mean(np.abs(diffs_arr) > span))
            # Half-band added to corner mean for 2/11 missing stations
            half_band_2of11 = (2.0 / N_STATIONS) * span
            span_table.append({
                "span_um": span,
                "station_violation_pct": round(violation_pct, 2),
                "station_containment_pct": round(100.0 - violation_pct, 2),
                "corner_half_band_2of11_um": round(half_band_2of11, 2),
                "half_band_at_3pct_corners_um": round(0.03 * half_band_2of11, 3),
                "half_band_at_25pct_corners_um": round(0.25 * half_band_2of11, 3),
            })

        results_by_regime[regime] = {
            "station_diff_sd_um": round(float(np.std(diffs_arr, ddof=1)), 2),
            "station_diff_p95_abs_um": round(float(np.quantile(np.abs(diffs_arr), 0.95)), 2),
            "linear_interp_bias_um": round(float(np.mean(lin_err)), 2),
            "linear_interp_mae_um": round(float(np.mean(np.abs(lin_err))), 2),
            "linear_interp_rmse_um": round(float(np.sqrt(np.mean(lin_err ** 2))), 2),
            "spans": span_table,
        }

    # Empirical station-correlation model: conditional predictive SD for a gap of 2 stations
    # under stationary AR(1) (sigma_station = 20 um) and RBF GP (ell in stations)
    sigma_st = 20.0
    corr_models = []
    idx = np.arange(N_STATIONS)
    obs_idx = np.array([0, 1, 2, 3, 6, 7, 8, 9, 10])
    miss_idx = np.array([4, 5])
    for name, rho in [("AR1_rho0.30", 0.30), ("AR1_rho0.60", 0.60), ("AR1_rho0.85", 0.85), ("AR1_rho0.95", 0.95)]:
        cov = (sigma_st ** 2) * (rho ** np.abs(idx[:, None] - idx[None, :]))
        k_oo = cov[np.ix_(obs_idx, obs_idx)]
        k_mo = cov[np.ix_(miss_idx, obs_idx)]
        k_mm = cov[np.ix_(miss_idx, miss_idx)]
        cond_cov = k_mm - k_mo @ np.linalg.inv(k_oo) @ k_mo.T
        cond_sd_st = float(np.sqrt(np.mean(np.diag(cond_cov))))
        cond_sd_avg = float(np.sqrt(np.ones(2) @ cond_cov @ np.ones(2)) / 2.0)
        corr_models.append({
            "model": name,
            "marginal_sd_um": sigma_st,
            "cond_station_sd_um": round(cond_sd_st, 2),
            "cond_95_half_band_um": round(1.96 * cond_sd_st, 2),
            "cond_gap_mean_95_hb_um": round(1.96 * cond_sd_avg, 2),
        })
    for ell in (1.0, 2.0, 3.5):
        dist = np.abs(idx[:, None] - idx[None, :])
        cov = (sigma_st ** 2) * (np.exp(-0.5 * (dist / ell) ** 2) + 1e-4 * np.eye(N_STATIONS))
        k_oo = cov[np.ix_(obs_idx, obs_idx)]
        k_mo = cov[np.ix_(miss_idx, obs_idx)]
        k_mm = cov[np.ix_(miss_idx, miss_idx)]
        cond_cov = k_mm - k_mo @ np.linalg.inv(k_oo) @ k_mo.T
        cond_sd_st = float(np.sqrt(np.mean(np.diag(cond_cov))))
        cond_sd_avg = float(np.sqrt(np.ones(2) @ cond_cov @ np.ones(2)) / 2.0)
        corr_models.append({
            "model": f"RBF_GP_ell{ell:.1f}_stations",
            "marginal_sd_um": sigma_st,
            "cond_station_sd_um": round(cond_sd_st, 2),
            "cond_95_half_band_um": round(1.96 * cond_sd_st, 2),
            "cond_gap_mean_95_hb_um": round(1.96 * cond_sd_avg, 2),
        })

    return {"regimes": results_by_regime, "station_correlation_models": corr_models}


def _simulate_campaigns_mechanism(
    mechanism: str,
    target_miss_rate: float,
    rng: np.random.Generator,
    n_campaigns: int = N_CAMPAIGNS,
    n_corners: int = N_CORNERS,
) -> dict:
    """Simulate MCAR, MAR, and MNAR informative missingness across n_campaigns."""
    true_means = np.zeros(n_campaigns)
    cca_means = np.zeros(n_campaigns)
    cca_cov95 = np.zeros(n_campaigns)
    partial_means = np.zeros(n_campaigns)
    manski_lo = np.zeros(n_campaigns)
    manski_hi = np.zeros(n_campaigns)
    manski_contains = np.zeros(n_campaigns)
    nbr50_lo = np.zeros(n_campaigns)
    nbr50_hi = np.zeros(n_campaigns)
    nbr50_contains = np.zeros(n_campaigns)
    miss_fracs = np.zeros(n_campaigns)

    # Severity slopes for MNAR/MAR calibrated via quick logistic shift
    if mechanism == "MCAR":
        a0 = math.log(target_miss_rate / (1.0 - target_miss_rate))
        b_s = b_w0 = 0.0
    elif mechanism == "MAR":
        # Depends on observed wear W0 (independent of latent deposit shift S given W0)
        b_w0 = 0.045  # per um of centered W0
        b_s = 0.0
        # Calibrate intercept via bisection so marginal missing rate matches target
        w_cal = rng.normal(250.0, 45.0, size=20_000)
        lo_a, hi_a = -12.0, 12.0
        for _ in range(40):
            mid = 0.5 * (lo_a + hi_a)
            p_m = float(np.mean(1.0 / (1.0 + np.exp(-np.clip(mid + b_w0 * (w_cal - 250.0), -25.0, 25.0)))))
            if p_m < target_miss_rate:
                lo_a = mid
            else:
                hi_a = mid
        a0 = 0.5 * (lo_a + hi_a)
    elif mechanism == "MNAR":
        # Heavy deposit severity S drives BOTH true bias theta AND unreadability!
        b_s = 6.5
        b_w0 = 0.0
        # Calibrate intercept so marginal missing rate is close to target
        s_cal = rng.beta(1.8, 3.2, size=20_000)
        lo_a, hi_a = -12.0, 12.0
        for _ in range(40):
            mid = 0.5 * (lo_a + hi_a)
            p_m = float(np.mean(1.0 / (1.0 + np.exp(-np.clip(mid + b_s * (s_cal - 0.36), -25.0, 25.0)))))
            if p_m < target_miss_rate:
                lo_a = mid
            else:
                hi_a = mid
        a0 = 0.5 * (lo_a + hi_a)
    else:
        raise ValueError(f"Unknown mechanism: {mechanism}")

    # True population super-mean E[theta] = 65 * E[Beta(1.8, 3.2)] = 65 * 1.8 / 5.0 = 23.4 um
    mu_pop = 65.0 * (1.8 / (1.8 + 3.2))

    for c in range(n_campaigns):
        # Latent deposit severity S in (0, 1); mean = 0.36
        s = rng.beta(1.8, 3.2, size=n_corners)
        # Observed baseline wear W0_clean (independent of S under MAR control)
        w0_clean = rng.normal(250.0, 45.0, size=n_corners)
        # True deposit bias theta grows strongly with deposit severity S
        theta = 65.0 * s + rng.normal(0.0, 8.0, size=n_corners)
        # Measurement noise (paired shift)
        eps = rng.normal(0.0, 10.2, size=n_corners)
        obs_full = theta + eps

        # Missingness indicator
        logit = a0 + b_s * (s - 0.36) + b_w0 * (w0_clean - 250.0)
        p_miss = 1.0 / (1.0 + np.exp(-np.clip(logit, -20.0, 20.0)))
        is_miss = rng.random(n_corners) < p_miss
        # Among missing corners: ~60% are partially obscured (2-5 of 11 stations missing), ~40% completely unreadable
        n_miss_st = np.where(is_miss, rng.integers(2, 6, size=n_corners), 0)
        is_unreadable = is_miss & (rng.random(n_corners) < 0.40)
        n_miss_st = np.where(is_unreadable, N_STATIONS, n_miss_st)
        is_complete = n_miss_st == 0
        is_partial = (n_miss_st > 0) & (n_miss_st < N_STATIONS)

        tmean = float(np.mean(theta))
        true_means[c] = tmean
        miss_fracs[c] = float(np.mean(is_miss))

        # (a) Complete-case analysis: evaluate 95% CI coverage against population super-mean mu_pop
        # so MCAR/MAR achieve nominal ~95.0% coverage (not inflated finite-sample coverage).
        if int(np.sum(is_complete)) >= 3:
            yc = obs_full[is_complete]
            mc = float(np.mean(yc))
            se = float(np.std(yc, ddof=1) / math.sqrt(len(yc)))
            tcrit = float(stats.t.ppf(0.975, len(yc) - 1))
            cca_means[c] = mc
            cca_cov95[c] = float(abs(mc - mu_pop) <= tcrit * se)
        else:
            cca_means[c] = np.nan
            cca_cov95[c] = 0.0

        # (b) Partial-map mean (uses readable stations on partial corners, drops 0/11 unreadable)
        # Under MNAR, missing stations systematically hold higher deposit bias than readable stations
        usable = is_complete | is_partial
        partial_vals = np.full(n_corners, np.nan, dtype=np.float64)
        partial_vals[is_complete] = obs_full[is_complete]
        att = 0.55 * (n_miss_st[is_partial] / N_STATIONS) if mechanism == "MNAR" else 0.0
        partial_vals[is_partial] = theta[is_partial] * (1.0 - att) + eps[is_partial]
        pm_mean = float(np.mean(partial_vals[usable])) if int(np.sum(usable)) > 0 else np.nan
        partial_means[c] = pm_mean

        # (c1) Manski worst-case bounds on observed complete corners (true range [-300, +300] um)
        mlo, mhi = compute_worst_case_bounds(obs_full, is_complete, WORST_CASE_LO_UM, WORST_CASE_HI_UM)
        manski_lo[c], manski_hi[c] = mlo, mhi
        manski_contains[c] = float(mlo <= tmean <= mhi)

        # (c2) V2 +/-50 um neighbour envelope (NO data leakage!):
        # - complete corners: observed value
        # - partial corners: readable-station mean +/- (m/11)*50 um
        # - completely unreadable (0/11): NO observation available -> must use +/-50 um around pm_mean or worst-case
        #   Here we test V2's optimistic assumption (+/-50 um around observed mean on unreadable corners)
        #   so we expose its exact under-coverage under MNAR!
        fallback_center = pm_mean if not np.isnan(pm_mean) else 0.0
        lo_arr = np.empty(n_corners, dtype=np.float64)
        hi_arr = np.empty(n_corners, dtype=np.float64)
        lo_arr[is_complete] = obs_full[is_complete]
        hi_arr[is_complete] = obs_full[is_complete]
        lo_arr[is_partial] = partial_vals[is_partial] - (n_miss_st[is_partial] / N_STATIONS) * 50.0
        hi_arr[is_partial] = partial_vals[is_partial] + (n_miss_st[is_partial] / N_STATIONS) * 50.0
        lo_arr[is_unreadable] = fallback_center - 50.0
        hi_arr[is_unreadable] = fallback_center + 50.0
        nlo, nhi = float(np.mean(lo_arr)), float(np.mean(hi_arr))
        nbr50_lo[c], nbr50_hi[c] = nlo, nhi
        nbr50_contains[c] = float(nlo <= tmean <= nhi)

    valid_cca = ~np.isnan(cca_means)
    valid_pm = ~np.isnan(partial_means)
    return {
        "mechanism": mechanism,
        "target_miss_rate": target_miss_rate,
        "achieved_miss_rate": round(float(np.mean(miss_fracs)), 4),
        "true_mean_um": round(float(np.mean(true_means)), 3),
        "cca_bias_um": round(float(np.mean(cca_means[valid_cca] - true_means[valid_cca])), 3),
        "cca_rmse_um": round(float(np.sqrt(np.mean((cca_means[valid_cca] - true_means[valid_cca]) ** 2))), 3),
        "cca_ci95_coverage_pct": round(100.0 * float(np.mean(cca_cov95[valid_cca])), 2),
        "partial_map_bias_um": round(float(np.mean(partial_means[valid_pm] - true_means[valid_pm])), 3),
        "partial_map_rmse_um": round(float(np.sqrt(np.mean((partial_means[valid_pm] - true_means[valid_pm]) ** 2))), 3),
        "manski_width_um": round(float(np.mean(manski_hi - manski_lo)), 2),
        "manski_containment_pct": round(100.0 * float(np.mean(manski_contains)), 2),
        "nbr50_width_um": round(float(np.mean(nbr50_hi - nbr50_lo)), 2),
        "nbr50_containment_pct": round(100.0 * float(np.mean(nbr50_contains)), 2),
    }


def pattern_mixture_sensitivity(
    observed_mean_um: float = 12.0,
    miss_frac: float = 0.20,
    decision_threshold_um: float = 15.0,
) -> dict:
    """Pattern-mixture sensitivity & tipping-point analysis.

    E[theta] = (1 - p) * mu_obs + p * (mu_obs + delta_tip) = mu_obs + p * delta_tip
    """
    offsets = np.linspace(-60.0, 100.0, 33)
    rows = []
    for d_tip in offsets:
        est = observed_mean_um + miss_frac * float(d_tip)
        rows.append({
            "delta_tip_um": round(float(d_tip), 1),
            "implied_overall_mean_um": round(est, 3),
            "exceeds_15um": bool(est > decision_threshold_um),
        })
    exact_tipping_pos = (decision_threshold_um - observed_mean_um) / miss_frac if miss_frac > 0 else float("inf")
    exact_tipping_neg = (-decision_threshold_um - observed_mean_um) / miss_frac if miss_frac > 0 else float("-inf")
    return {
        "observed_mean_um": observed_mean_um,
        "missing_fraction": miss_frac,
        "decision_threshold_um": decision_threshold_um,
        "tipping_offset_to_exceed_pos_delta_um": round(exact_tipping_pos, 2),
        "tipping_offset_to_exceed_neg_delta_um": round(exact_tipping_neg, 2),
        "curve": rows,
    }


def outcome_ledger_by_severity(seed: int = SEED + 7) -> list[dict]:
    """Simulate the 7-state measurement outcome distribution across deposit severity."""
    rng = np.random.default_rng(seed)
    n = 10_000
    rows = []
    for label, sev_mean in [("Low (mean 10%)", 0.10), ("Moderate (mean 30%)", 0.30), ("High (mean 55%)", 0.55), ("Extreme (mean 75%)", 0.75)]:
        alpha = sev_mean * 6.0
        beta = (1.0 - sev_mean) * 6.0
        s = rng.beta(alpha, beta, size=n)
        counts = {st.value: 0 for st in OutcomeState}
        for si in s:
            u = rng.random()
            # Mutually exclusive realistic hierarchy of failure/outcome states
            if u < 0.03 + 0.05 * si:
                counts[OutcomeState.TREATMENT_DAMAGE.value] += 1
            elif u < 0.03 + 0.05 * si + 0.04 + 0.12 * si:
                counts[OutcomeState.REGISTRATION_FAILURE.value] += 1
            elif u < 0.03 + 0.05 * si + 0.04 + 0.12 * si + 0.02 + 0.16 * si:
                counts[OutcomeState.INCOMPLETE_REMOVAL.value] += 1
            elif u < 0.03 + 0.05 * si + 0.04 + 0.12 * si + 0.02 + 0.16 * si + 0.03:
                counts[OutcomeState.UNRESOLVED_STATE.value] += 1
            elif si > 0.68:
                counts[OutcomeState.COMPLETELY_UNREADABLE.value] += 1
            elif si > 0.38:
                counts[OutcomeState.PARTIALLY_OBSCURED.value] += 1
            else:
                counts[OutcomeState.FULLY_MEASURABLE.value] += 1
        rows.append({
            "severity_regime": label,
            "mean_deposit_severity": sev_mean,
            "pct_by_state": {k: round(100.0 * v / n, 2) for k, v in counts.items()},
        })
    return rows


def make_figures(
    fig_dir: Path,
    mech_rows: list[dict],
    env_critique: dict,
    pm_data: dict,
    ledger_rows: list[dict],
) -> list[str]:
    fig_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    plt.rcParams.update({
        "font.size": 9.2,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
    })

    # --- Figure 1: MCAR/MAR/MNAR bias & CI coverage ---
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6))
    for mech, col, mk in [("MCAR", "#1b9e77", "o"), ("MAR", "#2b5c8f", "s"), ("MNAR", "#d95f02", "^")]:
        sub = [r for r in mech_rows if r["mechanism"] == mech]
        rates = [100 * r["achieved_miss_rate"] for r in sub]
        axes[0].plot(rates, [r["cca_bias_um"] for r in sub], f"{mk}-", color=col, linewidth=2.0, label=f"{mech} — CCA")
        if mech == "MNAR":
            axes[0].plot(rates, [r["partial_map_bias_um"] for r in sub], "x--", color="#7570b3", linewidth=1.8, label="MNAR — Partial-map mean")
        axes[1].plot(rates, [r["cca_ci95_coverage_pct"] for r in sub], f"{mk}-", color=col, linewidth=2.0, label=f"{mech} — CCA 95% CI")
    axes[0].axhline(0.0, color="black", linestyle=":", linewidth=1.0)
    axes[0].set_xlabel("Achieved missing / obscured corner rate  [%]")
    axes[0].set_ylabel("Estimation bias  (est − true mean)  [µm]")
    axes[0].set_title("Bias Under MCAR vs MAR vs MNAR Heavy-Deposit Exclusion")
    axes[0].legend(fontsize=8.0)

    axes[1].axhline(95.0, color="black", linestyle="--", linewidth=1.0, label="Nominal 95% coverage")
    axes[1].set_xlabel("Achieved missing / obscured corner rate  [%]")
    axes[1].set_ylabel("Empirical 95% CI coverage  [%]")
    axes[1].set_title("Complete-Case 95% CI Coverage Collapse Under MNAR")
    axes[1].set_ylim(0, 102)
    axes[1].legend(fontsize=8.0)
    plt.tight_layout()
    for ext in ("png", "svg"):
        p = fig_dir / f"e10_mechanisms_bias_coverage.{ext}"
        fig.savefig(p, dpi=180)
        saved.append(str(p))
    plt.close(fig)

    # --- Figure 2: Critique of V2 ±50 µm neighbour envelope ---
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6))
    for regime, col, lbl in [
        ("smooth_only", "#1b9e77", "Smooth AR(1) only"),
        ("realistic_localized_bue", "#2b5c8f", "Realistic localized BUE (45%)"),
        ("heavy_bue_spikes", "#d95f02", "Heavy BUE spikes (80%)"),
    ]:
        sp_rows = env_critique["regimes"][regime]["spans"]
        axes[0].plot([r["span_um"] for r in sp_rows], [r["station_violation_pct"] for r in sp_rows], "o-", color=col, linewidth=2.0, label=lbl)
    axes[0].axvline(50.0, color="black", linestyle="--", linewidth=1.2, label="V2 provisional ±50 µm")
    axes[0].set_xlabel("Neighbour envelope half-width ±Δ_nbr  [µm]")
    axes[0].set_ylabel("True station falling OUTSIDE envelope  [%]")
    axes[0].set_title("Bound Violation Rate of Fixed Neighbour Envelopes")
    axes[0].legend(fontsize=7.8)

    cmodels = env_critique["station_correlation_models"]
    y = np.arange(len(cmodels))
    axes[1].barh(y, [r["cond_95_half_band_um"] for r in cmodels], color="#2b5c8f", alpha=0.85, height=0.6)
    axes[1].axvline(50.0, color="#d95f02", linestyle="--", linewidth=1.4, label="V2 fixed ±50 µm")
    axes[1].set_yticks(y)
    axes[1].set_yticklabels([r["model"] for r in cmodels], fontsize=8.0)
    axes[1].set_xlabel("Model-implied 95% conditional half-band  [µm]")
    axes[1].set_title("Station-Correlation Bands (2-station gap, σ=20 µm)")
    axes[1].legend(fontsize=8.0)
    plt.tight_layout()
    for ext in ("png", "svg"):
        p = fig_dir / f"e10_neighbor_envelope_critique.{ext}"
        fig.savefig(p, dpi=180)
        saved.append(str(p))
    plt.close(fig)

    # --- Figure 3: Pattern-mixture tipping point & 7-state outcome breakdown ---
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.7))
    curve = pm_data["curve"]
    d_tips = [r["delta_tip_um"] for r in curve]
    means = [r["implied_overall_mean_um"] for r in curve]
    axes[0].plot(d_tips, means, color="#2b5c8f", linewidth=2.2, label=f"p_miss={100*pm_data['missing_fraction']:.0f}%, obs mean={pm_data['observed_mean_um']:.1f} µm")
    axes[0].axhline(15.0, color="#d95f02", linestyle="--", linewidth=1.3, label="Decision threshold δ = +15 µm")
    axes[0].axvline(pm_data["tipping_offset_to_exceed_pos_delta_um"], color="#7570b3", linestyle=":", linewidth=1.3,
                    label=f"Tipping offset = +{pm_data['tipping_offset_to_exceed_pos_delta_um']:.1f} µm")
    axes[0].set_xlabel("Unobserved vs observed mean difference δ_tip  [µm]")
    axes[0].set_ylabel("Implied population mean E[θ]  [µm]")
    axes[0].set_title("Pattern-Mixture Tipping-Point Sensitivity Analysis")
    axes[0].legend(fontsize=7.8)

    regimes = [r["severity_regime"] for r in ledger_rows]
    x = np.arange(len(regimes))
    palette = {
        OutcomeState.FULLY_MEASURABLE.value: "#1b9e77",
        OutcomeState.PARTIALLY_OBSCURED.value: "#66a61e",
        OutcomeState.COMPLETELY_UNREADABLE.value: "#e6ab02",
        OutcomeState.REGISTRATION_FAILURE.value: "#2b5c8f",
        OutcomeState.INCOMPLETE_REMOVAL.value: "#7570b3",
        OutcomeState.TREATMENT_DAMAGE.value: "#d95f02",
        OutcomeState.UNRESOLVED_STATE.value: "#666666",
    }
    bottom = np.zeros(len(regimes))
    for st in OutcomeState:
        vals = np.array([r["pct_by_state"][st.value] for r in ledger_rows])
        axes[1].bar(x, vals, bottom=bottom, label=st.value.replace("_", " "), color=palette[st.value], width=0.58)
        bottom += vals
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(regimes, rotation=12, ha="right", fontsize=8.0)
    axes[1].set_ylabel("Share of corners  [%]")
    axes[1].set_title("7-State Measurement Outcome Distribution vs Deposit Severity")
    axes[1].legend(fontsize=6.8, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    plt.tight_layout()
    for ext in ("png", "svg"):
        p = fig_dir / f"e10_pattern_mixture_tipping.{ext}"
        fig.savefig(p, dpi=180)
        saved.append(str(p))
    plt.close(fig)
    return saved


def run_e10(out_dir: Path | None = None) -> dict:
    t0 = time.perf_counter()
    base_dir = out_dir or Path(__file__).resolve().parent
    res_dir = base_dir / "results"
    fig_dir = base_dir / "figures"
    res_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(SEED)
    # 1. MCAR / MAR / MNAR comparison across increasing severity (5% to 45% missing)
    mech_rows = []
    for mech in ("MCAR", "MAR", "MNAR"):
        for rate in (0.05, 0.15, 0.25, 0.35, 0.45):
            mech_rows.append(_simulate_campaigns_mechanism(mech, rate, rng))

    # 2. Quantitative critique of V2 +/-50 um neighbour envelope
    env_critique = critique_neighbor_envelope(SEED + 3)

    # 3. Pattern-mixture tipping-point analysis
    pm_data = pattern_mixture_sensitivity(observed_mean_um=12.0, miss_frac=0.20, decision_threshold_um=15.0)

    # 4. 7-state measurement outcome ledger across severity
    ledger_rows = outcome_ledger_by_severity(SEED + 7)

    fig_paths = make_figures(fig_dir, mech_rows, env_critique, pm_data, ledger_rows)
    runtime_s = round(time.perf_counter() - t0, 3)

    result = {
        "experiment": "E10_Informative_Missingness_MNAR",
        "seed": SEED,
        "n_campaigns": N_CAMPAIGNS,
        "n_corners_per_campaign": N_CORNERS,
        "worst_case_bounds_um": [WORST_CASE_LO_UM, WORST_CASE_HI_UM],
        "runtime_s": runtime_s,
        "outcome_state_definitions": OUTCOME_STATE_DEFINITIONS,
        "mechanism_comparison": mech_rows,
        "neighbor_envelope_critique": env_critique,
        "pattern_mixture_sensitivity": pm_data,
        "outcome_ledger_by_severity": ledger_rows,
        "figures": fig_paths,
    }
    out_json = res_dir / "e10_missingness.json"
    out_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    res = run_e10()
    print(f"E10 complete in {res['runtime_s']}s")
    for r in res["mechanism_comparison"]:
        if r["target_miss_rate"] in (0.15, 0.35):
            print(f"  {r['mechanism']:4s} miss={r['achieved_miss_rate']:.2f}: CCA bias={r['cca_bias_um']:+.2f} um, "
                  f"CI95 cov={r['cca_ci95_coverage_pct']:.1f}%, Manski width={r['manski_width_um']:.1f} ({r['manski_containment_pct']:.1f}%), "
                  f"nbr50 contain={r['nbr50_containment_pct']:.1f}%")
    rb = res["neighbor_envelope_critique"]["regimes"]["realistic_localized_bue"]
    print(f"  V2 +/-50 um envelope violation (realistic BUE): "
          f"{next(s['station_violation_pct'] for s in rb['spans'] if s['span_um']==50.0):.1f}% | "
          f"linear interp bias={rb['linear_interp_bias_um']:+.2f} um, RMSE={rb['linear_interp_rmse_um']:.2f} um")
