"""Design, sizing, noise-floor, GUM uncertainty and analysis helpers for flank-wear cleaning bias.

Python standard library only; no private lab data are read or included.
All length arguments carry explicit units (_mm or _um).
"""
from __future__ import annotations

import argparse
import json
import math
import statistics


def norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Inverse standard normal CDF via bisection on erf (accurate to <1e-11)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must lie strictly between 0 and 1")
    lo, hi = -10.0, 10.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _gamma_p(a: float, x: float) -> float:
    """Regularized lower incomplete gamma function P(a, x) for a > 0, x >= 0."""
    if x <= 0.0:
        return 0.0
    if x < a + 1.0:
        term = 1.0 / a
        total = term
        for n in range(1, 500):
            term *= x / (a + n)
            total += term
            if abs(term) < abs(total) * 1e-14:
                break
        return total * math.exp(-x + a * math.log(x) - math.lgamma(a))
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b if abs(b) > tiny else 1.0 / tiny
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    q = math.exp(-x + a * math.log(x) - math.lgamma(a)) * h
    return max(0.0, min(1.0, 1.0 - q))


def chi2_ppf(p: float, df: float) -> float:
    if not 0.0 < p < 1.0 or df <= 0.0:
        raise ValueError("Require 0 < p < 1 and df > 0")
    lo, hi = 0.0, max(df * 5.0, 50.0)
    while _gamma_p(0.5 * df, 0.5 * hi) < p:
        hi *= 2.0
    for _ in range(90):
        mid = 0.5 * (lo + hi)
        if _gamma_p(0.5 * df, 0.5 * mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def upper_sd_confidence_limit(pilot_sd: float, df: int, confidence: float = 0.80) -> float:
    if pilot_sd < 0.0 or df < 1 or not 0.5 < confidence < 1.0:
        raise ValueError("Require pilot_sd >= 0, df >= 1 and 0.5 < confidence < 1")
    return pilot_sd * math.sqrt(df / chi2_ppf(1.0 - confidence, df))


def repeat_treatment_diagnostic(true_b_um: float = 10.0) -> list[dict]:
    """Evaluate D = (W0 - W1) - (W1 - W2) = B + (a1 - a2) - 2*r1 + r2.

    Sign convention: a_i > 0 is a non-deposit reduction in apparent width (width shrinks)
    caused by treatment step i; r_i >= 0 is residual deposit left after step i.
    """
    cases = [
        ("T1 removes all; no side effects", 0.0, 0.0, 0.0, 0.0),
        ("T1 and T2 each remove half", 0.0, 0.0, true_b_um / 2.0, 0.0),
        ("T1 removes none; T2 removes all", 0.0, 0.0, true_b_um, 0.0),
        ("One-off 4 um reduction in T1 only", 4.0, 0.0, 0.0, 0.0),
        ("Same 4 um reduction in T1 and T2", 4.0, 4.0, 0.0, 0.0),
    ]
    rows = []
    for label, a1, a2, r1, r2 in cases:
        w0 = true_b_um
        w1 = r1 - a1
        w2 = r2 - a1 - a2
        d_from_states = (w0 - w1) - (w1 - w2)
        d_formula = true_b_um + (a1 - a2) - 2.0 * r1 + r2
        assert abs(d_from_states - d_formula) < 1e-12
        rows.append({
            "case": label, "true_b_um": true_b_um, "a1_um": a1, "a2_um": a2,
            "r1_um": r1, "r2_um": r2, "delta1_um": w0 - w1, "delta2_um": w1 - w2,
            "d_um": d_from_states,
        })
    return rows


def capture_noise_summary(remount_sd_um: float = 12.5, k_remounts: int = 3) -> dict:
    sigma_state = remount_sd_um / math.sqrt(k_remounts)
    sigma_delta1 = math.sqrt(2.0) * sigma_state
    sigma_d = math.sqrt(6.0) * sigma_state
    sigma_did_per_pair = math.sqrt(4.0) * sigma_state
    return {
        "remount_sd_um": remount_sd_um,
        "k_remounts": k_remounts,
        "single_state_sd_um": round(sigma_state, 4),
        "delta1_sd_um": round(sigma_delta1, 4),
        "d_sd_um": round(sigma_d, 4),
        "did_effective_pair_sd_um": round(sigma_did_per_pair, 4),
        "variance_ratio_d_to_delta1": 3.0,
        "variance_ratio_d_to_did_equal_n": 1.5,
    }


def folded_normal_null_floor(sd_um: float, delta_um: float = 15.0) -> dict:
    """Expected |X| and P(|X| > delta) when X ~ N(0, sd^2) (zero true deposit effect)."""
    if sd_um < 0.0 or delta_um <= 0.0:
        raise ValueError("Require sd_um >= 0 and delta_um > 0")
    mean_abs = sd_um * math.sqrt(2.0 / math.pi)
    share_gt = 2.0 * norm_cdf(-delta_um / sd_um) if sd_um > 0.0 else 0.0
    return {
        "sd_um": round(sd_um, 2),
        "delta_um": delta_um,
        "expected_abs_um": round(mean_abs, 2),
        "share_gt_delta_pct": round(100.0 * share_gt, 1),
    }


def excess_deposit_sd(var_dep: float, var_clr: float) -> float:
    """Estimate deposit-attributable spread sqrt(max(0, var_dep - var_clr))."""
    return math.sqrt(max(0.0, var_dep - var_clr))


def deff(m_per_insert: float, icc: float) -> float:
    if m_per_insert < 1.0 or not 0.0 <= icc < 1.0:
        raise ValueError("Require m >= 1 and 0 <= icc < 1")
    return 1.0 + (m_per_insert - 1.0) * icc


def power_exceeds_margin(
    true_shift_um: float, margin_um: float, se_um: float, alpha: float = 0.05
) -> float:
    """Probability two-sided 95% CI lower bound exceeds +margin_um (H0: theta <= margin_um).

    At true_shift_um == margin_um this equals alpha/2 = 0.025 by construction.
    """
    z_two = norm_ppf(1.0 - alpha / 2.0)
    return 1.0 - norm_cdf(z_two - (true_shift_um - margin_um) / se_um)


def n_for_margin_power(
    sd_um: float,
    true_shift_um: float,
    margin_um: float = 15.0,
    m_per_insert: float = 3.0,
    icc: float = 0.30,
    target_power: float = 0.80,
    alpha: float = 0.05,
) -> int:
    """Equal group size for 2-sided 95% CI lower bound > margin_um with target_power."""
    if true_shift_um <= margin_um:
        raise ValueError("true_shift_um must exceed margin_um")
    z_two = norm_ppf(1.0 - alpha / 2.0)
    z_pow = norm_ppf(target_power)
    d_eff = deff(m_per_insert, icc)
    return math.ceil(2.0 * d_eff * (sd_um * (z_two + z_pow) / (true_shift_um - margin_um)) ** 2)


def did_estimation_precision(
    sd_um: float,
    n_dep: int,
    n_clr: int,
    m_per_insert: float = 3.0,
    icc: float = 0.30,
    delta_um: float = 15.0,
    alpha: float = 0.05,
) -> dict:
    """Precision of two-group DiD estimator + pre-specified TOST equivalence power at theta=0."""
    d_eff = deff(m_per_insert, icc)
    n_eff_dep = n_dep / d_eff
    n_eff_clr = n_clr / d_eff
    se = sd_um * math.sqrt(1.0 / n_eff_dep + 1.0 / n_eff_clr)
    z_two = norm_ppf(1.0 - alpha / 2.0)
    z_one = norm_ppf(1.0 - alpha)
    # Pre-specified TOST at true theta = 0 (90% CI inside [-delta, +delta]).
    power_tost = max(0.0, 2.0 * norm_cdf(delta_um / se - z_one) - 1.0)
    return {
        "sd_um": round(sd_um, 2),
        "n_dep": n_dep,
        "n_clr": n_clr,
        "m": m_per_insert,
        "icc": icc,
        "deff": round(d_eff, 3),
        "n_eff_dep": round(n_eff_dep, 2),
        "se_um": round(se, 3),
        "half_width_95_um": round(z_two * se, 2),
        "power_tost_at_zero": round(power_tost, 3),
    }


def n_for_half_width(
    sd_um: float, target_h_um: float, m_per_insert: float = 3.0, icc: float = 0.30, alpha: float = 0.05
) -> int:
    z_two = norm_ppf(1.0 - alpha / 2.0)
    d_eff = deff(m_per_insert, icc)
    return math.ceil(2.0 * d_eff * (z_two * sd_um / target_h_um) ** 2)


def size_did_tost(
    sd_um: float,
    delta_um: float = 15.0,
    m_per_insert: float = 3.0,
    icc: float = 0.30,
    target_power: float = 0.80,
    alpha: float = 0.05,
) -> int:
    for n in range(6, 2001):
        if did_estimation_precision(sd_um, n, n, m_per_insert, icc, delta_um, alpha)["power_tost_at_zero"] >= target_power:
            return n
    raise ValueError("Required n exceeds 2000 per group")


def single_mean_half_width(sd_um: float, n: int, alpha: float = 0.05) -> float:
    return norm_ppf(1.0 - alpha / 2.0) * sd_um / math.sqrt(n)


def control_gate_false_fail_pct(sd_um: float, n_clr: int = 10, limit_um: float = 5.0) -> float:
    """Probability |mean_clr| > limit_um when true shift is 0 (ignoring clustering)."""
    se = sd_um / math.sqrt(n_clr)
    return round(100.0 * 2.0 * norm_cdf(-limit_um / se), 1)


def uncertainty_budget(components_um: list[tuple[str, str, float]]) -> dict:
    """GUM (JCGM 100:2008) root-sum-of-squares budget from (name, Type A/B, standard_u_um)."""
    var_total = sum(u * u for _, _, u in components_um)
    uc = math.sqrt(var_total)
    rows = []
    for name, u_type, u in components_um:
        pct = 100.0 * (u * u) / var_total if var_total > 0.0 else 0.0
        rows.append({"component": name, "type": u_type, "u_um": round(u, 3), "var_share_pct": round(pct, 1)})
    return {"components": rows, "u_c_um": round(uc, 3), "U_k2_um": round(2.0 * uc, 3)}


def paired_difference_budget(
    remount_sd_um: float,
    reader_sd_um: float,
    k_remounts: int = 3,
    n_readers: int = 3,
    registered_edge: bool = True,
) -> dict:
    """GUM budget for the paired shift Delta_1 = W0 - W1* (two states).

    If registered_edge=True, W0 and W1* are registered on unworn features and p_j is marked once,
    so absolute edge-datum error cancels (leaving only a small inter-image registration residual).
    """
    u_rem_pair = math.sqrt(2.0) * remount_sd_um / math.sqrt(k_remounts)
    u_rdr_pair = math.sqrt(2.0) * reader_sd_um / math.sqrt(n_readers)
    u_pix_pair = math.sqrt(2.0) * (1.5 / math.sqrt(3.0))
    u_scale_resid = 0.5 / math.sqrt(3.0)  # residual drift if same micrometer calibrates both states
    u_reg_or_datum = (
        1.5 / math.sqrt(3.0) if registered_edge else math.sqrt(2.0) * (3.0 / math.sqrt(3.0))
    )
    items = [
        ("Scale drift residual (0.5 / sqrt(3))", "B", u_scale_resid),
        ("Pixel / boundary discretization (x sqrt(2))", "B", u_pix_pair),
        ("Inter-image reg. residual (1.5 / sqrt(3))" if registered_edge else "Unregistered datum (x sqrt(2))",
         "B", u_reg_or_datum),
        (f"Remount repeatability, k={k_remounts} (x sqrt(2))", "A", u_rem_pair),
        (f"Reader variation, r={n_readers} (x sqrt(2))", "A", u_rdr_pair),
    ]
    full = uncertainty_budget(items)
    rep_only_uc = math.sqrt(u_rem_pair ** 2 + u_rdr_pair ** 2)
    full["rep_and_reader_only_U_k2_um"] = round(2.0 * rep_only_uc, 2)
    return full


def workload_estimate(
    n_dep: int, n_clr: int, k_remounts: int = 3, n_readers: int = 3,
    n_stations: int = 11, mark_edge_once: bool = True, w2_subset: int = 12,
) -> dict:
    """Estimate captures, blind readings and point clicks."""
    n_total = n_dep + n_clr
    captures = n_total * 2 * k_remounts + w2_subset * k_remounts
    # Blinded averaged state images or per-remount images (here per-remount for full variance split).
    readings = captures * n_readers
    # Mark once: p_j marked once per pair (11 pts) + q_j on each image (11 pts); else 22 pts/image.
    if mark_edge_once:
        clicks = (n_total * n_readers * n_stations) + (readings * n_stations)
    else:
        clicks = readings * 2 * n_stations
    return {
        "n_dep": n_dep, "n_clr": n_clr, "k_remounts": k_remounts,
        "w2_subset": w2_subset, "captures": captures,
        "image_readings": readings, "point_clicks": clicks,
    }


def missingness_bound_impact(missing_frac: float, width_span_mm: float) -> float:
    """Contribution (in um) of missing fraction * width_span_mm."""
    return round(1000.0 * missing_frac * width_span_mm, 2)


def _quantile(values: list[float], q: float) -> float:
    s = sorted(values)
    if not s:
        raise ValueError("Empty values")
    pos = (len(s) - 1) * q
    lo, hi = int(math.floor(pos)), int(math.ceil(pos))
    return s[lo] if lo == hi else s[lo] + (s[hi] - s[lo]) * (pos - lo)


def analyze_corners(
    rows: list[dict],
    delta_um: float = 15.0,
    criterion_mm: float = 0.30,
    expanded_u_mm: float | None = None,
    neighbor_span_mm: float = 0.05,
) -> dict:
    """Compute controlled DiD contrast, noise-adjusted spread, LoA, crossings and station bounds.

    Each corner dict uses mm for lengths:
      group ('deposit' or 'clear'), insert_id, complete_map (bool), w0_mm, w1_mm,
      optional w2_mm, p_scatter_mm, partial_stations_missing (int, out of n_stations=11),
      partial_mean_mm (mean across readable stations), n_stations (default 11),
      optional deposit_frac (0..1) for threshold-rule evaluation.
    """
    delta_mm = delta_um / 1000.0
    dep_complete = [r for r in rows if r["group"] == "deposit" and r["complete_map"]]
    clr_complete = [r for r in rows if r["group"] == "clear" and r["complete_map"]]
    dep_all = [r for r in rows if r["group"] == "deposit"]
    clr_all = [r for r in rows if r["group"] == "clear"]

    d1_dep = [r["w0_mm"] - r["w1_mm"] for r in dep_complete]
    d1_clr = [r["w0_mm"] - r["w1_mm"] for r in clr_complete]
    if not d1_dep or not d1_clr:
        raise ValueError("Need at least one complete-map deposit corner and one clear corner")

    mean_dep = math.fsum(d1_dep) / len(d1_dep)
    mean_clr = math.fsum(d1_clr) / len(d1_clr)
    did = mean_dep - mean_clr
    sd_dep = statistics.stdev(d1_dep) if len(d1_dep) >= 2 else 0.0
    sd_clr = statistics.stdev(d1_clr) if len(d1_clr) >= 2 else 0.0
    exc_sd = excess_deposit_sd(sd_dep ** 2, sd_clr ** 2)

    cross = {"above_to_below": 0, "below_to_above": 0, "stay_below": 0, "stay_above": 0, "ambiguous": 0}
    for r in dep_complete:
        w0, w1 = r["w0_mm"], r["w1_mm"]
        if expanded_u_mm is not None and (
            abs(w0 - criterion_mm) <= expanded_u_mm or abs(w1 - criterion_mm) <= expanded_u_mm
        ):
            cross["ambiguous"] += 1
        elif w0 >= criterion_mm > w1:
            cross["above_to_below"] += 1
        elif w0 < criterion_mm <= w1:
            cross["below_to_above"] += 1
        elif w0 < criterion_mm and w1 < criterion_mm:
            cross["stay_below"] += 1
        else:
            cross["stay_above"] += 1

    # Station-level partial-map bounds (replaces overly wide [0, 0.6] mm corner bounds).
    lo_all, hi_all = [], []
    for r in dep_all:
        if r["complete_map"]:
            d1 = r["w0_mm"] - r["w1_mm"]
            lo_all.append(d1)
            hi_all.append(d1)
        elif "partial_d1_mm" in r and "partial_stations_missing" in r:
            n_st = r.get("n_stations", 11)
            half_band = (r["partial_stations_missing"] / n_st) * neighbor_span_mm
            lo_all.append(r["partial_d1_mm"] - half_band)
            hi_all.append(r["partial_d1_mm"] + half_band)

    d2_dep = [r["w1_mm"] - r["w2_mm"] for r in dep_complete if r.get("w2_mm") is not None]
    edge_sc = [r["p_scatter_mm"] for r in dep_complete if r.get("p_scatter_mm") is not None]

    return {
        "denominators": {
            "deposit_eligible": len(dep_all),
            "deposit_complete": len(dep_complete),
            "clear_eligible": len(clr_all),
            "clear_complete": len(clr_complete),
        },
        "delta_um": delta_um,
        "mean_delta1_dep_um": round(1000.0 * mean_dep, 3),
        "mean_delta1_clr_um": round(1000.0 * mean_clr, 3),
        "did_contrast_um": round(1000.0 * did, 3),
        "mean_abs_dep_um": round(1000.0 * math.fsum(abs(x) for x in d1_dep) / len(d1_dep), 3),
        "mean_abs_clr_um": round(1000.0 * math.fsum(abs(x) for x in d1_clr) / len(d1_clr), 3),
        "share_gt_delta_dep": round(sum(abs(x) > delta_mm for x in d1_dep) / len(d1_dep), 4),
        "share_gt_delta_clr": round(sum(abs(x) > delta_mm for x in d1_clr) / len(d1_clr), 4),
        "sd_dep_um": round(1000.0 * sd_dep, 3),
        "sd_clr_um": round(1000.0 * sd_clr, 3),
        "excess_deposit_sd_um": round(1000.0 * exc_sd, 3),
        "bland_altman_dep_um": {
            "bias": round(1000.0 * mean_dep, 3),
            "sd": round(1000.0 * sd_dep, 3),
            "loa_low": round(1000.0 * (mean_dep - 1.96 * sd_dep), 3),
            "loa_high": round(1000.0 * (mean_dep + 1.96 * sd_dep), 3),
        },
        "crossings_at_criterion": cross,
        "edge_scatter_p_mean_um": round(1000.0 * math.fsum(edge_sc) / len(edge_sc), 3) if edge_sc else None,
        "secondary_delta2_mean_um": round(1000.0 * math.fsum(d2_dep) / len(d2_dep), 3) if d2_dep else None,
        "station_level_bounds_um": (
            [round(1000.0 * math.fsum(lo_all) / len(lo_all), 3),
             round(1000.0 * math.fsum(hi_all) / len(hi_all), 3)]
            if len(lo_all) == len(dep_all) else None
        ),
    }


def default_report() -> dict:
    """Reproduce every planning, noise-floor, GUM, margin-power and workload number."""
    se_45 = 15.0 * math.sqrt(2.0 * deff(3.0, 0.30) / 45.0)
    reader_sd_proxy = 8.0 / 2.534  # Hartley d2 factor for 6 operators (Daicu 2022)
    return {
        "repeat_treatment_counterexamples": repeat_treatment_diagnostic(10.0),
        "capture_noise_12p5_k3": capture_noise_summary(12.5, 3),
        "capture_noise_12p5_k2": capture_noise_summary(12.5, 2),
        "capture_noise_5p0_k3": capture_noise_summary(5.0, 3),
        "folded_normal_null_floors_delta15": [
            folded_normal_null_floor(sd, 15.0) for sd in (5.0, 10.2, 15.0, 20.0)
        ],
        "why_not_superiority_against_15_sd15_icc0p3_n45": {
            "se_um": round(se_45, 3),
            "power_at_15um_pct": round(100.0 * power_exceeds_margin(15.0, 15.0, se_45), 1),
            "power_at_20um_pct": round(100.0 * power_exceeds_margin(20.0, 15.0, se_45), 1),
            "power_at_25um_pct": round(100.0 * power_exceeds_margin(25.0, 15.0, se_45), 1),
            "n_per_grp_80pct_at_20um": n_for_margin_power(15.0, 20.0, 15.0, 3.0, 0.30),
            "n_per_grp_80pct_at_25um": n_for_margin_power(15.0, 25.0, 15.0, 3.0, 0.30),
        },
        "did_estimation_grid_delta15": [
            did_estimation_precision(sd, n, n, 3.0, icc, 15.0)
            for sd, icc, n in [
                (10.2, 0.0, 24),
                (10.2, 0.3, 30),
                (10.2, 0.3, 45),
                (15.0, 0.0, 36),
                (15.0, 0.3, 36),
                (15.0, 0.3, 45),
                (15.0, 0.3, 60),
                (17.7, 0.3, 99),
                (20.0, 0.3, 99),
            ]
        ],
        "required_n_per_group_delta15_tost80": {
            f"sd{sd}_icc{icc}": size_did_tost(sd, 15.0, 3.0, icc, 0.80)
            for sd in (10.2, 15.0, 17.7, 20.0)
            for icc in (0.0, 0.3)
        },
        "required_n_per_group_hw": {
            f"sd{sd}_hw{hw}_icc0p3": n_for_half_width(sd, hw, 3.0, 0.3)
            for sd in (10.2, 15.0, 17.7, 20.0)
            for hw in (5.0, 7.5)
        },
        "track_a_scale_check_24_corners_sd10": round(single_mean_half_width(10.0, 24), 2),
        "control_gate_false_fail_pct_n10_limit5": {
            "sd10.2": control_gate_false_fail_pct(10.2, 10, 5.0),
            "sd15.0": control_gate_false_fail_pct(15.0, 10, 5.0),
        },
        "pilot_sd_upper80_multipliers": {
            "df9_corners": round(upper_sd_confidence_limit(1.0, 9, 0.80), 3),
            "df3_inserts": round(upper_sd_confidence_limit(1.0, 3, 0.80), 3),
            "df19_pooled": round(upper_sd_confidence_limit(1.0, 19, 0.80), 3),
        },
        "paired_delta1_gum_budget_target5_k3_reg": paired_difference_budget(5.0, reader_sd_proxy, 3, 3, True),
        "paired_delta1_gum_budget_upper12p5_k3_unreg": paired_difference_budget(12.5, reader_sd_proxy, 3, 3, False),
        "paired_delta1_gum_budget_target5_k2_reg": paired_difference_budget(5.0, reader_sd_proxy, 2, 3, True),
        "missingness_comparison_3pct": {
            "corner_level_0_to_0p6mm_um": missingness_bound_impact(0.03, 0.60),
            "station_level_2of11_span0p05mm_um": missingness_bound_impact(0.03, (2.0 / 11.0) * 0.05),
        },
        "workload_comparison": {
            "old_111_per_grp_k3_mark_twice_no_w2": workload_estimate(111, 111, 3, 3, 11, False, 0),
            "lean_45_per_grp_k2_mark_once_w2_12": workload_estimate(45, 45, 2, 3, 11, True, 12),
            "track_a_24_dep_12_clr_k2_mark_once_w2_8": workload_estimate(24, 12, 2, 3, 11, True, 8),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", action="store_true", help="Print JSON diagnostics")
    parser.add_argument("--input", type=str, help="Local corner-summary JSON to analyse")
    parser.add_argument("--delta-um", type=float, default=15.0)
    args = parser.parse_args()
    out = analyze_corners(json.load(open(args.input, encoding="utf-8")), delta_um=args.delta_um) if args.input else default_report()
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
