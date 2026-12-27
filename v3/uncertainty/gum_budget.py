"""Blocker H / E03: Complete Correlated GUM Uncertainty Budget (JCGM 100:2008).

Rebuilds the V2 paired-difference budget in ``scripts/deposit_contrast.py`` with:
- All 16 physical uncertainty components (Type A/B, distribution, divisor,
  sensitivity coefficient, single-state before/after std u, and before/after
  correlation rho_01).
- Explicit resolution of the V2 inconsistency between a 1.5 um registration
  contribution (1.5 / sqrt(3) = 0.866 um) and a 5.0 um check-landmark acceptance gate.
- One-at-a-time (OAT) sensitivity analysis (no lumped changes).
- Exact analytical propagation for u(W_before), u(W_after), Cov(W_before, W_after),
  and u(Delta_W), verified against correlated Monte Carlo (>= 200,000 draws).
- Single-state threshold crossing (0.30 mm) vs paired-difference uncertainty.
- Explicit distinction between u, U = k*u_c, CI (mean), and PI (single corner).
- Honest optical resolution / TUR assessment for delta in {5, 10, 15, 20, 30} um.

All lengths are in micrometres (um) unless suffixed with ``_mm``.
No private lab data are read or included; planning inputs are explicitly labeled.
"""
from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Callable

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats


SEED = 20261227
N_MC = 250_000
NOMINAL_WEAR_UM = 300.0  # ISO 3685 criterion = 0.30 mm
READER_SD_PROXY_UM = 8.0 / 2.534  # Hartley d2 for 6 operators (Daicu & Oancea 2022)
THRESHOLDS_UM = (5.0, 10.0, 15.0, 20.0, 30.0)


@dataclass(frozen=True)
class UncertaintyComponent:
    """One input uncertainty source in the JCGM 100:2008 measurement model."""
    name: str
    short_label: str
    u_type: str  # "A" or "B"
    distribution: str  # "normal", "rectangular", "triangular", "ushaped"
    half_width_or_sd_before: float  # raw half-width a (Type B) or std dev s (Type A), um
    half_width_or_sd_after: float
    divisor: float  # sqrt(3) rect, sqrt(6) tri, sqrt(2) u-shaped, sqrt(n) or 1 normal
    sensitivity_before: float  # c_0 = d(W_0)/d(x)
    sensitivity_after: float   # c_1 = d(W_1*)/d(x)
    rho_01: float  # correlation between before and after state errors
    rationale: str

    @property
    def u_before(self) -> float:
        return abs(self.sensitivity_before) * self.half_width_or_sd_before / self.divisor

    @property
    def u_after(self) -> float:
        return abs(self.sensitivity_after) * self.half_width_or_sd_after / self.divisor

    @property
    def cov_01(self) -> float:
        # Sign follows c_0 * c_1 * rho_01 for Delta_W = W_0 - W_1*
        s0 = self.sensitivity_before * self.half_width_or_sd_before / self.divisor
        s1 = self.sensitivity_after * self.half_width_or_sd_after / self.divisor
        return self.rho_01 * s0 * s1

    @property
    def var_diff(self) -> float:
        return self.u_before ** 2 + self.u_after ** 2 - 2.0 * self.cov_01

    @property
    def u_diff(self) -> float:
        return math.sqrt(max(0.0, self.var_diff))


def build_v2_baseline_components(
    remount_sd_um: float = 5.0,
    reader_sd_um: float = READER_SD_PROXY_UM,
    k_remounts: int = 3,
    n_readers: int = 3,
    registered_edge: bool = True,
) -> list[UncertaintyComponent]:
    """Exact replica of ``scripts/deposit_contrast.py:paired_difference_budget``."""
    return [
        UncertaintyComponent(
            name="scale_drift_residual",
            short_label="Scale drift residual",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=0.5,
            half_width_or_sd_after=0.0,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=0.0,
            rationale="V2 residual scale drift (0.5/sqrt(3) um) applied directly to Delta_1.",
        ),
        UncertaintyComponent(
            name="pixel_boundary_discretization",
            short_label="Pixel/edge discret.",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=1.5,
            half_width_or_sd_after=1.5,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=0.0,
            rationale="V2 pixel/boundary discretization (1.5/sqrt(3) um per state, independent).",
        ),
        UncertaintyComponent(
            name="registration_or_datum",
            short_label="Reg./datum residual",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=1.5 if registered_edge else 3.0,
            half_width_or_sd_after=0.0 if registered_edge else 3.0,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=0.0,
            rationale="V2 inter-image reg. residual (1.5/sqrt(3)) if registered else 3.0/sqrt(3) per state.",
        ),
        UncertaintyComponent(
            name="remount_repeatability",
            short_label=f"Remount (k={k_remounts})",
            u_type="A",
            distribution="normal",
            half_width_or_sd_before=remount_sd_um,
            half_width_or_sd_after=remount_sd_um,
            divisor=math.sqrt(k_remounts),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=0.0,
            rationale="Independent kinematic remount variance per state, averaged over k remounts.",
        ),
        UncertaintyComponent(
            name="reader_variation",
            short_label=f"Reader (r={n_readers})",
            u_type="A",
            distribution="normal",
            half_width_or_sd_before=reader_sd_um,
            half_width_or_sd_after=reader_sd_um,
            divisor=math.sqrt(n_readers),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=0.0,
            rationale="Independent reader variability per state (Daicu & Oancea 2022 proxy), averaged over r readers.",
        ),
    ]


def build_v3_components(
    *,
    nominal_wear_um: float = NOMINAL_WEAR_UM,
    # Scale / calibration (fractional errors scaled by nominal_wear_um)
    pixel_cal_frac_hw: float = 0.005,     # +/-0.5% stage micrometer + px/mm calibration -> 1.5 um at 300 um
    scale_rho: float = 0.95,              # shared micrometer calibrations cancel most scale error
    cal_drift_um: float = 0.50,           # session-to-session thermal/focus scale drift half-width
    # Optical physics
    diffraction_hw_um: float = 0.65,      # ~0.61*lambda/NA (e.g. 550 nm, NA 0.50 -> 0.67 um Rayleigh)
    diffraction_rho: float = 0.25,        # modest correlation for fixed objective/wavelength
    mag_error_frac_hw: float = 0.003,     # +/-0.3% magnification/telecentricity error -> 0.9 um at 300 um
    mag_rho: float = 0.90,                # strongly correlated if same optical bench/objective
    # Edge & segmentation
    edge_loc_hw_um: float = 1.50,         # +/-1.5 um sub-pixel / discretization edge localization
    edge_loc_rho: float = 0.0,
    seg_before_um: float = 1.80,          # deposit-obscured wear-boundary segmentation ambiguity (W0)
    seg_after_um: float = 1.00,           # cleaner post-removal wear-boundary segmentation (W1*)
    seg_rho: float = 0.0,
    # Operator / reader
    reader_sd_um: float = READER_SD_PROXY_UM,
    n_readers: int = 3,
    reader_rho: float = 0.15,             # mild shared reader criterion bias across blinded images
    # Registration & datum
    reg_half_width_um: float = 5.0,       # gate-consistent check-landmark bound (resolves V2 1.5 vs 5.0!)
    reg_distribution: str = "rectangular",  # "rectangular" (G/sqrt(3)) or "triangular" (G/sqrt(6))
    registered_edge: bool = True,
    datum_hw_um: float = 3.0,             # original edge p_j uncertainty (cancels in registered Delta_W)
    # Remounting & static repeatability
    remount_sd_um: float = 5.0,
    k_remounts: int = 3,
    remount_rho: float = 0.0,
    repeatability_sd_um: float = 0.80,    # static camera/noise repeatability per capture
    k_caps: int = 3,
    # Lighting / focus / lens geometry
    illumination_hw_um: float = 0.60,     # illumination angle/exposure edge shift
    illumination_rho: float = 0.20,
    focus_dof_hw_um: float = 0.80,        # axial defocus / limited DOF lateral shift
    focus_rho: float = 0.0,
    lens_dist_hw_um: float = 0.50,        # residual radial distortion across ROI
    lens_dist_rho: float = 0.90,          # strongly correlated at fixed ROI position
    # Asymmetric treatment & missingness terms
    treatment_hw_um: float = 1.00,        # residual uncompensated treatment shift uncertainty (W1* only)
    missing_seg_hw_um: float = 0.50,      # partial-station boundary loss residual (W0 only)
    n_stations: int = 11,
) -> list[UncertaintyComponent]:
    """Complete 16-component correlated JCGM 100:2008 measurement model.

    Notice how single-state wear width W_0 and W_1* carry datum, calibration,
    magnification, and distortion errors that mostly cancel in Delta_W = W_0 - W_1*
    (high rho_01), whereas registration, remounting, edge localization, and
    asymmetric treatment/missingness terms do NOT cancel.
    """
    reg_divisor = math.sqrt(3.0) if reg_distribution == "rectangular" else math.sqrt(6.0)
    # If registered, registration enters as a single paired residual (W0 vs W1*);
    # if unregistered, datum selection enters independently in both states (rho=0).
    datum_rho = 1.0 if registered_edge else 0.0
    reg_before = reg_half_width_um if registered_edge else 0.0
    # Station averaging factor for spatially uncorrelated edge/diffraction/seg errors:
    # We keep effective spatial factor conservative (=1.0 when errors share local bias
    # across adjacent stations; document station-count caveat explicitly).
    _ = n_stations

    return [
        UncertaintyComponent(
            name="pixel_calibration",
            short_label="Pixel calibration (scale)",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=pixel_cal_frac_hw * nominal_wear_um,
            half_width_or_sd_after=pixel_cal_frac_hw * nominal_wear_um,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=scale_rho,
            rationale=f"Stage-micrometer scale error (+/-{100*pixel_cal_frac_hw:.2f}% of {nominal_wear_um:.0f} um); shared micrometer gives rho={scale_rho}.",
        ),
        UncertaintyComponent(
            name="shared_calibration_drift",
            short_label="Calibration drift",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=cal_drift_um,
            half_width_or_sd_after=0.0,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=0.0,
            rationale="Residual inter-session scale/thermal drift between before and after calibrations.",
        ),
        UncertaintyComponent(
            name="optical_diffraction",
            short_label="Optical diffraction",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=diffraction_hw_um,
            half_width_or_sd_after=diffraction_hw_um,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=diffraction_rho,
            rationale="Finite Rayleigh/Abbe resolution (~0.61*lambda/NA); partially shared across identical objective.",
        ),
        UncertaintyComponent(
            name="magnification_error",
            short_label="Magnification / telecent.",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=mag_error_frac_hw * nominal_wear_um,
            half_width_or_sd_after=mag_error_frac_hw * nominal_wear_um,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=mag_rho,
            rationale=f"Objective magnification/telecentricity (+/-{100*mag_error_frac_hw:.2f}% of {nominal_wear_um:.0f} um); cancels strongly if optics fixed.",
        ),
        UncertaintyComponent(
            name="edge_localization",
            short_label="Edge localization (px)",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=edge_loc_hw_um,
            half_width_or_sd_after=edge_loc_hw_um,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=edge_loc_rho,
            rationale="Sub-pixel quantization and edge-gradient localization bound per state.",
        ),
        UncertaintyComponent(
            name="wear_boundary_segmentation",
            short_label="Boundary segmentation",
            u_type="B",
            distribution="triangular",
            half_width_or_sd_before=seg_before_um,
            half_width_or_sd_after=seg_after_um,
            divisor=math.sqrt(6.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=seg_rho,
            rationale="Ambiguous wear-land boundary q_j; wider before cleaning due to deposit edge clutter.",
        ),
        UncertaintyComponent(
            name="operator_variability",
            short_label=f"Operator / reader (r={n_readers})",
            u_type="A",
            distribution="normal",
            half_width_or_sd_before=reader_sd_um,
            half_width_or_sd_after=reader_sd_um,
            divisor=math.sqrt(n_readers),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=reader_rho,
            rationale=f"Inter-reader SD ({reader_sd_um:.2f} um proxy, Daicu & Oancea 2022) across r={n_readers} readers; mild shared criterion bias rho={reader_rho}.",
        ),
        UncertaintyComponent(
            name="registration_error",
            short_label=f"Registration ({reg_half_width_um:.1f} um {reg_distribution[:4]})",
            u_type="B",
            distribution=reg_distribution,
            half_width_or_sd_before=reg_before,
            half_width_or_sd_after=0.0,
            divisor=reg_divisor,
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=0.0,
            rationale=f"Inter-image check-landmark residual bounded by gate G={reg_half_width_um:.1f} um ({reg_distribution}); enters Delta_W directly.",
        ),
        UncertaintyComponent(
            name="remounting_error",
            short_label=f"Remounting (k={k_remounts})",
            u_type="A",
            distribution="normal",
            half_width_or_sd_before=remount_sd_um,
            half_width_or_sd_after=remount_sd_um,
            divisor=math.sqrt(k_remounts),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=remount_rho,
            rationale=f"Kinematic fixture reseating repeatability (sigma_rem={remount_sd_um:.1f} um, k={k_remounts} remounts/state).",
        ),
        UncertaintyComponent(
            name="illumination",
            short_label="Illumination variation",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=illumination_hw_um,
            half_width_or_sd_after=illumination_hw_um,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=illumination_rho,
            rationale="Ring-light intensity/angle variation shifting apparent edge threshold.",
        ),
        UncertaintyComponent(
            name="focus_dof",
            short_label="Focus / depth-of-field",
            u_type="B",
            distribution="ushaped",
            half_width_or_sd_before=focus_dof_hw_um,
            half_width_or_sd_after=focus_dof_hw_um,
            divisor=math.sqrt(2.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=focus_rho,
            rationale="Axial defocus / limited DOF around tilted flank shifting edge laterally (U-shaped extremal bound).",
        ),
        UncertaintyComponent(
            name="lens_distortion",
            short_label="Lens distortion",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=lens_dist_hw_um,
            half_width_or_sd_after=lens_dist_hw_um,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=lens_dist_rho,
            rationale="Residual radial distortion across ROI; cancels strongly at fixed FOV position.",
        ),
        UncertaintyComponent(
            name="datum_selection",
            short_label="Original-edge datum p_j",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=datum_hw_um,
            half_width_or_sd_after=datum_hw_um,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=datum_rho,
            rationale="Absolute p_j datum error; rho=1 (cancels in Delta_W) if registered, rho=0 if unregistered. ALWAYS enters single-state 0.30 mm check.",
        ),
        UncertaintyComponent(
            name="short_term_repeatability",
            short_label=f"Static repeatability (k={k_caps})",
            u_type="A",
            distribution="normal",
            half_width_or_sd_before=repeatability_sd_um,
            half_width_or_sd_after=repeatability_sd_um,
            divisor=math.sqrt(k_caps),
            sensitivity_before=1.0,
            sensitivity_after=1.0,
            rho_01=0.0,
            rationale="Same-mount camera shot noise & vibration repeatability across k captures.",
        ),
        UncertaintyComponent(
            name="treatment_induced_change",
            short_label="Treatment-induced shift",
            u_type="B",
            distribution="normal",
            half_width_or_sd_before=0.0,
            half_width_or_sd_after=treatment_hw_um,
            divisor=1.0,
            sensitivity_before=0.0,
            sensitivity_after=1.0,
            rho_01=0.0,
            rationale="Residual uncompensated chemical/mechanical effect on W1* (e.g., Co-leaching/edge rounding).",
        ),
        UncertaintyComponent(
            name="missing_boundary_segments",
            short_label="Missing boundary segments",
            u_type="B",
            distribution="rectangular",
            half_width_or_sd_before=missing_seg_hw_um,
            half_width_or_sd_after=0.0,
            divisor=math.sqrt(3.0),
            sensitivity_before=1.0,
            sensitivity_after=0.0,
            rho_01=0.0,
            rationale="Residual bias from partially obscured stations in W0 (complete-map ideal = 0; mild partial = 0.5 um).",
        ),
    ]


def evaluate_budget(components: list[UncertaintyComponent], k_cov: float = 2.0) -> dict:
    """Analytical correlated GUM propagation for W_before, W_after, and Delta_W."""
    var_0 = sum(c.u_before ** 2 for c in components)
    var_1 = sum(c.u_after ** 2 for c in components)
    cov_01 = sum(c.cov_01 for c in components)
    var_diff = var_0 + var_1 - 2.0 * cov_01
    # Exact algebraic identity check
    var_diff_sum = sum(c.var_diff for c in components)
    assert abs(var_diff - var_diff_sum) < 1e-10, f"Mismatch {var_diff} vs {var_diff_sum}"

    u_0 = math.sqrt(max(0.0, var_0))
    u_1 = math.sqrt(max(0.0, var_1))
    u_diff = math.sqrt(max(0.0, var_diff))
    rho_eff = cov_01 / (u_0 * u_1) if u_0 > 0.0 and u_1 > 0.0 else 0.0

    rows = []
    for c in components:
        rows.append({
            "name": c.name,
            "short_label": c.short_label,
            "type": c.u_type,
            "distribution": c.distribution,
            "raw_before_um": round(c.half_width_or_sd_before, 4),
            "raw_after_um": round(c.half_width_or_sd_after, 4),
            "divisor": round(c.divisor, 4),
            "rho_01": round(c.rho_01, 4),
            "u_before_um": round(c.u_before, 4),
            "u_after_um": round(c.u_after, 4),
            "cov_01_um2": round(c.cov_01, 4),
            "var_diff_um2": round(c.var_diff, 4),
            "u_diff_um": round(c.u_diff, 4),
            "var_share_diff_pct": round(100.0 * c.var_diff / var_diff, 2) if var_diff > 0 else 0.0,
            "var_share_before_pct": round(100.0 * (c.u_before ** 2) / var_0, 2) if var_0 > 0 else 0.0,
            "rationale": c.rationale,
        })

    return {
        "u_before_um": round(u_0, 4),
        "u_after_um": round(u_1, 4),
        "var_before_um2": round(var_0, 4),
        "var_after_um2": round(var_1, 4),
        "cov_01_um2": round(cov_01, 4),
        "rho_eff_01": round(rho_eff, 4),
        "var_diff_um2": round(var_diff, 4),
        "u_c_diff_um": round(u_diff, 4),
        "U_k2_before_um": round(k_cov * u_0, 4),
        "U_k2_after_um": round(k_cov * u_1, 4),
        "U_k2_diff_um": round(k_cov * u_diff, 4),
        "k_cov": k_cov,
        "components": rows,
    }


def _sample_marginal(rng: np.random.Generator, dist: str, size: int) -> np.ndarray:
    """Return unit-variance zero-mean draws from the specified distribution."""
    if dist == "normal":
        return rng.standard_normal(size)
    if dist == "rectangular":
        # Uniform on [-sqrt(3), +sqrt(3)] has variance 1
        return rng.uniform(-math.sqrt(3.0), math.sqrt(3.0), size)
    if dist == "triangular":
        # Symmetric triangular on [-sqrt(6), +sqrt(6)] has variance 1
        h = math.sqrt(6.0)
        return rng.triangular(-h, 0.0, h, size)
    if dist == "ushaped":
        # Arcsine on [-sqrt(2), +sqrt(2)] has variance 1
        return math.sqrt(2.0) * np.sin(rng.uniform(-0.5 * math.pi, 0.5 * math.pi, size))
    raise ValueError(f"Unknown distribution: {dist}")


def _sample_correlated_pair(
    rng: np.random.Generator, dist: str, rho: float, size: int
) -> tuple[np.ndarray, np.ndarray]:
    """Sample zero-mean unit-variance pair (Z0, Z1) with exact Pearson corr ~ rho."""
    if abs(rho) < 1e-12:
        return _sample_marginal(rng, dist, size), _sample_marginal(rng, dist, size)
    if abs(rho - 1.0) < 1e-12:
        z = _sample_marginal(rng, dist, size)
        return z, z
    if abs(rho + 1.0) < 1e-12:
        z = _sample_marginal(rng, dist, size)
        return z, -z
    if dist == "normal":
        z0 = rng.standard_normal(size)
        z_ind = rng.standard_normal(size)
        z1 = rho * z0 + math.sqrt(max(0.0, 1.0 - rho * rho)) * z_ind
        return z0, z1
    # Linear-mixture correlation for non-normal marginals gives exact Var=1 & Corr=rho
    # while keeping bounded/symmetric shapes close to the target marginal.
    # For Gaussian copula we'd transform normal -> quantile CDF (exact marginal & ~exact rho).
    # Exact Spearman->Pearson Gaussian copula calibration for uniform marginals:
    # rho_P = (6/pi) * arcsin(rho_G / 2) => rho_G = 2 * sin(pi * rho_P / 6).
    rho_g = 2.0 * math.sin(math.pi * rho / 6.0) if dist == "rectangular" else rho
    rho_g = max(-0.999999, min(0.999999, rho_g))
    g0 = rng.standard_normal(size)
    g_ind = rng.standard_normal(size)
    g1 = rho_g * g0 + math.sqrt(max(0.0, 1.0 - rho_g * rho_g)) * g_ind
    u0 = stats.norm.cdf(g0)
    u1 = stats.norm.cdf(g1)

    def _inv(u: np.ndarray) -> np.ndarray:
        if dist == "rectangular":
            return (2.0 * u - 1.0) * math.sqrt(3.0)
        if dist == "triangular":
            h = math.sqrt(6.0)
            return np.where(u < 0.5, -h + h * np.sqrt(2.0 * u), h - h * np.sqrt(2.0 * (1.0 - u)))
        if dist == "ushaped":
            return math.sqrt(2.0) * np.sin(math.pi * (u - 0.5))
        raise ValueError(f"Unknown distribution: {dist}")

    return _inv(u0), _inv(u1)


def monte_carlo_verify(
    components: list[UncertaintyComponent],
    n_draws: int = N_MC,
    seed: int = SEED,
    return_samples: bool = False,
) -> dict:
    """Verify analytical correlated GUM propagation using >= 200,000 MC draws."""
    rng = np.random.default_rng(seed)
    w0 = np.zeros(n_draws, dtype=np.float64)
    w1 = np.zeros(n_draws, dtype=np.float64)

    for c in components:
        u0 = c.u_before
        u1 = c.u_after
        if u0 == 0.0 and u1 == 0.0:
            continue
        if u0 > 0.0 and u1 > 0.0:
            z0, z1 = _sample_correlated_pair(rng, c.distribution, c.rho_01, n_draws)
            w0 += c.sensitivity_before * (c.half_width_or_sd_before / c.divisor) * z0
            w1 += c.sensitivity_after * (c.half_width_or_sd_after / c.divisor) * z1
        elif u0 > 0.0:
            z0 = _sample_marginal(rng, c.distribution, n_draws)
            w0 += c.sensitivity_before * (c.half_width_or_sd_before / c.divisor) * z0
        else:
            z1 = _sample_marginal(rng, c.distribution, n_draws)
            w1 += c.sensitivity_after * (c.half_width_or_sd_after / c.divisor) * z1

    diff = w0 - w1
    cov_mat = np.cov(w0, w1, ddof=1)
    mc_u0 = float(np.sqrt(cov_mat[0, 0]))
    mc_u1 = float(np.sqrt(cov_mat[1, 1]))
    mc_cov = float(cov_mat[0, 1])
    mc_rho = mc_cov / (mc_u0 * mc_u1) if mc_u0 > 0 and mc_u1 > 0 else 0.0
    mc_udiff = float(np.std(diff, ddof=1))
    q_lo, q_hi = np.quantile(diff, [0.025, 0.975])
    q_half_95 = 0.5 * (float(q_hi) - float(q_lo))
    q_lo9545, q_hi9545 = np.quantile(diff, [0.02275, 0.97725])
    kurt = float(stats.kurtosis(diff, fisher=True))

    out = {
        "n_draws": n_draws,
        "seed": seed,
        "mc_u_before_um": round(mc_u0, 4),
        "mc_u_after_um": round(mc_u1, 4),
        "mc_cov_01_um2": round(mc_cov, 4),
        "mc_rho_eff_01": round(mc_rho, 4),
        "mc_u_diff_um": round(mc_udiff, 4),
        "mc_U_95_quantile_half_width_um": round(q_half_95, 4),
        "mc_U_9545_quantile_half_width_um": round(0.5 * (float(q_hi9545) - float(q_lo9545)), 4),
        "mc_q025_um": round(float(q_lo), 4),
        "mc_q975_um": round(float(q_hi), 4),
        "excess_kurtosis_diff": round(kurt, 4),
    }
    if return_samples:
        out["samples_diff_um"] = diff
        out["samples_w0_um"] = w0
        out["samples_w1_um"] = w1
    return out


def registration_gate_resolution(gate_um: float = 5.0) -> list[dict]:
    """Resolve V2 inconsistency: 1.5 um reg. budget vs 5.0 um check-landmark gate."""
    rows = []
    # Case 1: V2 claimed (1.5 / sqrt(3))
    c_v2 = build_v3_components(reg_half_width_um=1.5, reg_distribution="rectangular")
    b_v2 = evaluate_budget(c_v2)
    rows.append({
        "model": "V2 assumed (+/-1.5 um uniform)",
        "reg_u_um": round(1.5 / math.sqrt(3.0), 4),
        "u_c_diff_um": b_v2["u_c_diff_um"],
        "U_k2_diff_um": b_v2["U_k2_diff_um"],
        "reg_var_share_pct": next(r["var_share_diff_pct"] for r in b_v2["components"] if r["name"] == "registration_error"),
    })
    # Case 2: Triangular on [-5, +5]
    c_tri = build_v3_components(reg_half_width_um=gate_um, reg_distribution="triangular")
    b_tri = evaluate_budget(c_tri)
    rows.append({
        "model": f"Gate-consistent triangular (+/-{gate_um:.1f} um)",
        "reg_u_um": round(gate_um / math.sqrt(6.0), 4),
        "u_c_diff_um": b_tri["u_c_diff_um"],
        "U_k2_diff_um": b_tri["U_k2_diff_um"],
        "reg_var_share_pct": next(r["var_share_diff_pct"] for r in b_tri["components"] if r["name"] == "registration_error"),
    })
    # Case 3: Rectangular (worst-case uniform) on [-5, +5]
    c_rect = build_v3_components(reg_half_width_um=gate_um, reg_distribution="rectangular")
    b_rect = evaluate_budget(c_rect)
    rows.append({
        "model": f"Gate-consistent uniform (+/-{gate_um:.1f} um)",
        "reg_u_um": round(gate_um / math.sqrt(3.0), 4),
        "u_c_diff_um": b_rect["u_c_diff_um"],
        "U_k2_diff_um": b_rect["U_k2_diff_um"],
        "reg_var_share_pct": next(r["var_share_diff_pct"] for r in b_rect["components"] if r["name"] == "registration_error"),
    })
    # Case 4: Truncated normal N(0, sigma_raw^2) gated at |r| <= 5.0 um
    for sigma_raw in (1.5, 2.5, 4.0, 6.0):
        a, b = -gate_um / sigma_raw, gate_um / sigma_raw
        sd_trunc = float(stats.truncnorm.std(a, b, loc=0.0, scale=sigma_raw))
        accept_rate = float(stats.norm.cdf(b) - stats.norm.cdf(a))
        c_tn = build_v3_components(reg_half_width_um=sd_trunc * math.sqrt(3.0), reg_distribution="rectangular")
        b_tn = evaluate_budget(c_tn)
        rows.append({
            "model": f"Truncated normal (sigma_raw={sigma_raw:.1f} um, gate +/-{gate_um:.1f})",
            "reg_u_um": round(sd_trunc, 4),
            "u_c_diff_um": b_tn["u_c_diff_um"],
            "U_k2_diff_um": b_tn["U_k2_diff_um"],
            "reg_var_share_pct": next(r["var_share_diff_pct"] for r in b_tn["components"] if r["name"] == "registration_error"),
            "gate_accept_pct": round(100.0 * accept_rate, 1),
        })
    return rows


def oat_sensitivity(base_kwargs: dict | None = None) -> list[dict]:
    """Strict one-at-a-time (OAT) sensitivity analysis around V3 baseline."""
    kw = dict(base_kwargs or {})
    base_b = evaluate_budget(build_v3_components(**kw))
    base_U = base_b["U_k2_diff_um"]
    base_uc = base_b["u_c_diff_um"]

    sweeps: list[tuple[str, str, list]] = [
        ("remount_sd_um", "Remount SD (um)", [2.0, 5.0, 8.0, 12.5]),
        ("k_remounts", "Remounts per state (k)", [1, 2, 3, 5]),
        ("reader_sd_um", "Reader SD (um)", [1.5, READER_SD_PROXY_UM, 5.0, 8.0]),
        ("n_readers", "Number of readers (r)", [1, 3, 5]),
        ("reg_half_width_um", "Reg. gate half-width (um)", [1.5, 3.0, 5.0, 7.5]),
        ("reg_distribution", "Reg. distribution", ["triangular", "rectangular"]),
        ("registered_edge", "Edge registration mode", [True, False]),
        ("scale_rho", "Scale calibration corr. rho", [0.0, 0.5, 0.95, 1.0]),
        ("diffraction_hw_um", "Optical diffraction (um)", [0.3, 0.65, 1.5, 2.5]),
        ("seg_before_um", "Boundary seg. W0 (um)", [0.5, 1.8, 3.0, 5.0]),
        ("treatment_hw_um", "Treatment-induced u (um)", [0.0, 1.0, 3.0, 5.0]),
        ("missing_seg_hw_um", "Missing segment hw (um)", [0.0, 0.5, 2.0, 5.0]),
        ("illumination_hw_um", "Illumination hw (um)", [0.2, 0.6, 1.5, 3.0]),
        ("focus_dof_hw_um", "Focus/DOF hw (um)", [0.2, 0.8, 2.0, 4.0]),
        ("lens_dist_hw_um", "Lens distortion hw (um)", [0.2, 0.5, 1.5, 3.0]),
        ("cal_drift_um", "Scale drift resid. (um)", [0.0, 0.5, 1.5, 3.0]),
    ]

    results = []
    for param, label, values in sweeps:
        vals_out = []
        for v in values:
            test_kw = dict(kw)
            test_kw[param] = v
            b = evaluate_budget(build_v3_components(**test_kw))
            vals_out.append({
                "value": v if not isinstance(v, float) else round(v, 3),
                "u_c_diff_um": b["u_c_diff_um"],
                "U_k2_diff_um": b["U_k2_diff_um"],
                "delta_U_from_base_um": round(b["U_k2_diff_um"] - base_U, 3),
            })
        u_vals = [x["U_k2_diff_um"] for x in vals_out]
        results.append({
            "parameter": param,
            "label": label,
            "base_u_c_um": base_uc,
            "base_U_k2_um": base_U,
            "min_U_k2_um": min(u_vals),
            "max_U_k2_um": max(u_vals),
            "span_U_k2_um": round(max(u_vals) - min(u_vals), 3),
            "sweep": vals_out,
        })
    results.sort(key=lambda r: r["span_U_k2_um"], reverse=True)
    return results


def interval_distinction_table(
    u_c_um: float,
    between_corner_sd_um: float = 10.0,
    icc: float = 0.30,
    m_per_insert: float = 3.0,
) -> list[dict]:
    """Clearly distinguish u, U (k=2), 95% CI (mean), and 95% PI (single corner)."""
    # Total observed single-corner SD combines true heterogeneity + measurement u_c
    s_tot = math.sqrt(between_corner_sd_um ** 2 + u_c_um ** 2)
    deff = 1.0 + (m_per_insert - 1.0) * icc
    rows = []
    for n in (1, 10, 24, 36, 45, 60):
        n_eff = n / deff
        t_crit = float(stats.t.ppf(0.975, max(1.0, n_eff - 1.0))) if n > 1 else float("nan")
        ci_hw = t_crit * s_tot / math.sqrt(n_eff) if n > 1 else float("nan")
        pi_hw = t_crit * s_tot * math.sqrt(1.0 + 1.0 / n_eff) if n > 1 else float("nan")
        rows.append({
            "n_corners": n,
            "n_eff_clustered": round(n_eff, 2),
            "u_c_um": round(u_c_um, 3),
            "U_k2_um": round(2.0 * u_c_um, 3),
            "s_total_obs_um": round(s_tot, 3),
            "ci95_mean_hw_indep_um": round(float(stats.t.ppf(0.975, n - 1)) * s_tot / math.sqrt(n), 3) if n > 1 else None,
            "ci95_mean_hw_clustered_um": round(ci_hw, 3) if n > 1 else None,
            "pi95_corner_hw_clustered_um": round(pi_hw, 3) if n > 1 else None,
        })
    return rows


def resolution_tur_matrix(scenarios: dict[str, dict]) -> list[dict]:
    """Honest TUR = delta / U(k=2) assessment for delta in {5, 10, 15, 20, 30} um."""
    rows = []
    for sname, bud in scenarios.items():
        U = bud["U_k2_diff_um"]
        u_c = bud["u_c_diff_um"]
        for d in THRESHOLDS_UM:
            tur = d / U if U > 0 else float("inf")
            if tur >= 4.0:
                verdict = "RESOLVABLE (TUR>=4)"
            elif tur >= 2.0:
                verdict = "MARGINAL (2<=TUR<4)"
            elif tur >= 1.0:
                verdict = "WEAK/GUARD-BAND-WIDE (1<=TUR<2)"
            else:
                verdict = "UNRESOLVABLE (TUR<1)"
            rows.append({
                "scenario": sname,
                "u_c_um": u_c,
                "U_k2_um": U,
                "delta_um": d,
                "tur_delta_over_U": round(tur, 3),
                "u_over_delta": round(u_c / d, 3),
                "verdict": verdict,
            })
    return rows


def rho_sweep(u_before: float, u_after: float) -> list[dict]:
    """Explicit Var(Delta_W) = Var(W0) + Var(W1*) - 2*Cov(W0, W1*) over rho."""
    out = []
    for rho in (-0.5, -0.2, 0.0, 0.25, 0.5, 0.75, 0.9, 0.95):
        cov = rho * u_before * u_after
        var_d = u_before ** 2 + u_after ** 2 - 2.0 * cov
        out.append({
            "rho": rho,
            "cov_01_um2": round(cov, 3),
            "u_diff_um": round(math.sqrt(var_d), 3),
            "U_k2_diff_um": round(2.0 * math.sqrt(var_d), 3),
            "ratio_to_uncorrelated": round(math.sqrt(var_d / (u_before ** 2 + u_after ** 2)), 3),
        })
    return out


def make_figures(
    fig_dir: Path,
    scenarios: dict[str, dict],
    oat_rows: list[dict],
    mc_v3: dict,
    samples_diff: np.ndarray,
    v3_budget: dict,
    tur_rows: list[dict],
) -> list[str]:
    """Generate publication-quality PNG/SVG figures for E03."""
    fig_dir.mkdir(parents=True, exist_ok=True)
    saved = []

    plt.rcParams.update({
        "font.size": 9.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
    })

    # --- Figure 1: Variance contribution comparison ---
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    names = list(scenarios.keys())
    x = np.arange(len(names))
    groups = [
        ("Remounting", lambda r: "remount" in r["name"], "#2b5c8f"),
        ("Registration / Datum", lambda r: r["name"] in ("registration_error", "datum_selection", "registration_or_datum"), "#d95f02"),
        ("Operator / Reader", lambda r: "reader" in r["name"] or "operator" in r["name"], "#7570b3"),
        ("Edge / Segmentation / Optics", lambda r: r["name"] in ("edge_localization", "pixel_boundary_discretization", "wear_boundary_segmentation", "optical_diffraction", "illumination", "focus_dof"), "#1b9e77"),
        ("Scale / Mag / Distortion", lambda r: r["name"] in ("pixel_calibration", "shared_calibration_drift", "scale_drift_residual", "magnification_error", "lens_distortion"), "#e6ab02"),
        ("Treatment / Missing / Repeat.", lambda r: r["name"] in ("treatment_induced_change", "missing_boundary_segments", "short_term_repeatability"), "#666666"),
    ]
    bottom = np.zeros(len(names))
    for gname, pred, color in groups:
        vals = []
        for sname in names:
            v = sum(r["var_diff_um2"] for r in scenarios[sname]["components"] if pred(r))
            vals.append(v)
        arr = np.array(vals)
        ax.bar(x, arr, bottom=bottom, label=gname, color=color, width=0.58, edgecolor="white", linewidth=0.6)
        bottom += arr
    for i, sname in enumerate(names):
        U = scenarios[sname]["U_k2_diff_um"]
        uc = scenarios[sname]["u_c_diff_um"]
        ax.text(i, bottom[i] + 2.5, f"u_c={uc:.2f}\nU={U:.2f} µm", ha="center", va="bottom", fontsize=8.2, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=15, ha="right")
    ax.set_ylabel("Variance contribution to Var(ΔW)  [µm²]")
    ax.set_title("E03: Paired-Difference Variance Decomposition — V2 vs Gate-Consistent V3 Budgets")
    ax.set_ylim(0, max(bottom) * 1.18)
    ax.legend(loc="upper left", frameon=True, fontsize=8.2)
    plt.tight_layout()
    for ext in ("png", "svg"):
        p = fig_dir / f"e03_variance_contributions.{ext}"
        fig.savefig(p, dpi=180)
        saved.append(str(p))
    plt.close(fig)

    # --- Figure 2: One-at-a-time sensitivity tornado ---
    top = oat_rows[:12][::-1]
    base_U = top[0]["base_U_k2_um"]
    fig, ax = plt.subplots(figsize=(9.6, 5.8))
    y = np.arange(len(top))
    for i, row in enumerate(top):
        lo = row["min_U_k2_um"] - base_U
        hi = row["max_U_k2_um"] - base_U
        ax.barh(i, hi - lo, left=lo, height=0.62, color="#2b5c8f" if abs(hi) >= abs(lo) else "#d95f02", alpha=0.85, edgecolor="white")
        ax.text(hi + 0.25, i, f"{row['max_U_k2_um']:.2f}", va="center", ha="left", fontsize=7.8)
        ax.text(lo - 0.25, i, f"{row['min_U_k2_um']:.2f}", va="center", ha="right", fontsize=7.8)
    ax.axvline(0.0, color="black", linestyle="--", linewidth=1.1, label=f"V3 baseline U = {base_U:.2f} µm")
    ax.set_yticks(y)
    ax.set_yticklabels([r["label"] for r in top])
    ax.set_xlabel("Change in expanded uncertainty ΔU(k=2) relative to V3 baseline  [µm]")
    ax.set_title("E03: One-at-a-Time (OAT) Sensitivity Tornado for Paired ΔW Uncertainty")
    ax.legend(loc="lower right", fontsize=8.5)
    plt.tight_layout()
    for ext in ("png", "svg"):
        p = fig_dir / f"e03_oat_sensitivity_tornado.{ext}"
        fig.savefig(p, dpi=180)
        saved.append(str(p))
    plt.close(fig)

    # --- Figure 3: Single-state 0.30 mm crossing ambiguity vs paired-difference + rho effect ---
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6))
    w_grid = np.linspace(260.0, 340.0, 321)
    u_single = v3_budget["u_before_um"]
    u_diff = v3_budget["u_c_diff_um"]
    p_ambig_single = stats.norm.cdf((300.0 + 2.0 * u_single - w_grid) / u_single) - stats.norm.cdf((300.0 - 2.0 * u_single - w_grid) / u_single)
    # Probability a single corner at true W is misclassified across 0.30 mm threshold
    p_misclass_single = np.where(w_grid < 300.0, 1.0 - stats.norm.cdf((300.0 - w_grid) / u_single), stats.norm.cdf((300.0 - w_grid) / u_single))
    # Probability paired difference detects true shift Delta = W - 285 (zero at 285) vs noise-only
    delta_grid = np.abs(w_grid - 300.0)
    p_detect_paired = stats.norm.cdf((delta_grid - 2.0 * u_diff) / u_diff)
    axes[0].plot(w_grid, 100.0 * p_misclass_single, color="#d95f02", linewidth=2.0, label=f"Single-state 0.30 mm misclass. (u={u_single:.2f} µm)")
    axes[0].axvspan(300.0 - 2.0 * u_single, 300.0 + 2.0 * u_single, color="#d95f02", alpha=0.12, label=f"Single-state ±U = ±{2*u_single:.1f} µm")
    axes[0].axvspan(300.0 - 2.0 * u_diff, 300.0 + 2.0 * u_diff, color="#2b5c8f", alpha=0.16, label=f"Paired ΔW ±U = ±{2*u_diff:.1f} µm")
    axes[0].axvline(300.0, color="black", linestyle=":", linewidth=1.0)
    axes[0].set_xlabel("True flank wear width W  [µm]  (ISO 3685 limit = 300 µm)")
    axes[0].set_ylabel("Misclassification probability  [%]")
    axes[0].set_title("Single-State 0.30 mm Crossing vs Paired Ambiguity")
    axes[0].set_ylim(0, 68)
    axes[0].legend(fontsize=7.6, loc="upper right", framealpha=0.92)

    rho_vals = np.linspace(-0.5, 0.98, 120)
    u_d_rho = np.sqrt(v3_budget["var_before_um2"] + v3_budget["var_after_um2"] - 2.0 * rho_vals * v3_budget["u_before_um"] * v3_budget["u_after_um"])
    axes[1].plot(rho_vals, u_d_rho, color="#2b5c8f", linewidth=2.2, label="u(ΔW) from Var(W0)+Var(W1*)−2ρu0u1")
    axes[1].axhline(v3_budget["u_before_um"], color="#d95f02", linestyle="--", linewidth=1.3, label=f"Single-state u(W0) = {v3_budget['u_before_um']:.2f} µm")
    axes[1].scatter([v3_budget["rho_eff_01"]], [v3_budget["u_c_diff_um"]], color="#1b9e77", s=65, zorder=5,
                    label=f"V3 effective ρ={v3_budget['rho_eff_01']:.2f} → u={v3_budget['u_c_diff_um']:.2f} µm")
    axes[1].set_xlabel("Effective before/after correlation ρ_eff")
    axes[1].set_ylabel("Combined standard uncertainty u(ΔW)  [µm]")
    axes[1].set_title("Effect of Before–After Correlation on Paired Precision")
    axes[1].legend(fontsize=8.0, loc="upper right")
    plt.tight_layout()
    for ext in ("png", "svg"):
        p = fig_dir / f"e03_paired_vs_single_crossing.{ext}"
        fig.savefig(p, dpi=180)
        saved.append(str(p))
    plt.close(fig)

    # --- Figure 4: MC verification histogram & TUR heatmap ---
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.7))
    axes[0].hist(samples_diff, bins=90, density=True, color="#2b5c8f", alpha=0.55, edgecolor="none", label=f"Correlated MC (n={mc_v3['n_draws']:,})")
    xg = np.linspace(-30.0, 30.0, 400)
    axes[0].plot(xg, stats.norm.pdf(xg, 0.0, v3_budget["u_c_diff_um"]), color="#d95f02", linewidth=2.0,
                 label=f"Analytical N(0, {v3_budget['u_c_diff_um']:.2f}²)")
    axes[0].axvline(mc_v3["mc_q025_um"], color="#2b5c8f", linestyle="--", linewidth=1.1, label="MC 2.5% / 97.5% quantiles")
    axes[0].axvline(mc_v3["mc_q975_um"], color="#2b5c8f", linestyle="--", linewidth=1.1)
    axes[0].axvline(-v3_budget["U_k2_diff_um"], color="#d95f02", linestyle=":", linewidth=1.2, label="GUM ±2u_c")
    axes[0].axvline(v3_budget["U_k2_diff_um"], color="#d95f02", linestyle=":", linewidth=1.2)
    axes[0].set_xlabel("Paired difference error ΔW − θ  [µm]")
    axes[0].set_ylabel("Probability density")
    axes[0].set_title(f"MC vs Analytical GUM (kurtosis={mc_v3['excess_kurtosis_diff']:.2f})")
    axes[0].legend(fontsize=7.6, loc="upper right")

    scen_order = list(scenarios.keys())
    mat = np.zeros((len(scen_order), len(THRESHOLDS_UM)))
    for i, sn in enumerate(scen_order):
        for j, d in enumerate(THRESHOLDS_UM):
            val = next(r["tur_delta_over_U"] for r in tur_rows if r["scenario"] == sn and r["delta_um"] == d)
            mat[i, j] = val
    im = axes[1].imshow(mat, aspect="auto", cmap="RdYlGn", vmin=0.0, vmax=4.0)
    for i in range(len(scen_order)):
        for j in range(len(THRESHOLDS_UM)):
            txt = f"{mat[i, j]:.2f}"
            axes[1].text(j, i, txt, ha="center", va="center", fontsize=8.5, fontweight="bold",
                         color="black" if 0.8 <= mat[i, j] <= 3.3 else "black")
    axes[1].set_xticks(range(len(THRESHOLDS_UM)))
    axes[1].set_xticklabels([f"{int(d)} µm" for d in THRESHOLDS_UM])
    axes[1].set_yticks(range(len(scen_order)))
    axes[1].set_yticklabels(scen_order, fontsize=8.2)
    axes[1].set_xlabel("Practical tolerance δ")
    axes[1].set_title("Test Uncertainty Ratio  TUR = δ / U(k=2)")
    cbar = fig.colorbar(im, ax=axes[1], fraction=0.046, pad=0.04)
    cbar.set_label("TUR (≥4 resolvable; <1 unresolvable)")
    plt.tight_layout()
    for ext in ("png", "svg"):
        p = fig_dir / f"e03_mc_verification_and_tur.{ext}"
        fig.savefig(p, dpi=180)
        saved.append(str(p))
    plt.close(fig)

    return saved


def run_e03(out_dir: Path | None = None) -> dict:
    t0 = time.perf_counter()
    base_dir = out_dir or Path(__file__).resolve().parent
    res_dir = base_dir / "results"
    fig_dir = base_dir / "figures"
    res_dir.mkdir(parents=True, exist_ok=True)
    fig_dir.mkdir(parents=True, exist_ok=True)

    # 1. Core scenario budgets
    v2_tgt_k3 = evaluate_budget(build_v2_baseline_components(5.0, READER_SD_PROXY_UM, 3, 3, True))
    v2_tgt_k2 = evaluate_budget(build_v2_baseline_components(5.0, READER_SD_PROXY_UM, 2, 3, True))
    v2_upr_k3_unreg = evaluate_budget(build_v2_baseline_components(12.5, READER_SD_PROXY_UM, 3, 3, False))

    v3_tgt_k3_gate5 = evaluate_budget(build_v3_components(remount_sd_um=5.0, k_remounts=3, reg_half_width_um=5.0, reg_distribution="rectangular"))
    v3_tgt_k3_tri5 = evaluate_budget(build_v3_components(remount_sd_um=5.0, k_remounts=3, reg_half_width_um=5.0, reg_distribution="triangular"))
    v3_tgt_k2_gate5 = evaluate_budget(build_v3_components(remount_sd_um=5.0, k_remounts=2, reg_half_width_um=5.0, reg_distribution="rectangular"))
    v3_upr_k3_gate5 = evaluate_budget(build_v3_components(remount_sd_um=12.5, k_remounts=3, reg_half_width_um=5.0, reg_distribution="rectangular"))

    scenarios = {
        "V2 Tgt k=3 (reg 1.5)": v2_tgt_k3,
        "V3 Tgt k=3 (gate 5 tri)": v3_tgt_k3_tri5,
        "V3 Tgt k=3 (gate 5 rect)": v3_tgt_k3_gate5,
        "V3 Tgt k=2 (gate 5 rect)": v3_tgt_k2_gate5,
        "V2 Upr k=3 (unreg)": v2_upr_k3_unreg,
        "V3 Upr k=3 (gate 5 rect)": v3_upr_k3_gate5,
    }

    # 2. Correlated MC verification on V3 target k=3 gate=5 rect (keep samples for plot)
    comps_v3_main = build_v3_components(remount_sd_um=5.0, k_remounts=3, reg_half_width_um=5.0, reg_distribution="rectangular")
    mc_v3_raw = monte_carlo_verify(comps_v3_main, n_draws=N_MC, seed=SEED, return_samples=True)
    samples_diff = mc_v3_raw.pop("samples_diff_um")
    mc_v3_raw.pop("samples_w0_um")
    mc_v3_raw.pop("samples_w1_um")

    # Also verify V3 upper k=3 and V2 baseline
    mc_v3_upr = monte_carlo_verify(build_v3_components(remount_sd_um=12.5, k_remounts=3, reg_half_width_um=5.0, reg_distribution="rectangular"), n_draws=N_MC, seed=SEED + 1)
    mc_v2 = monte_carlo_verify(build_v2_baseline_components(5.0, READER_SD_PROXY_UM, 3, 3, True), n_draws=N_MC, seed=SEED + 2)

    # 3. Registration gate inconsistency resolution
    reg_gate_rows = registration_gate_resolution(5.0)

    # 4. One-at-a-time sensitivity analysis
    oat_rows = oat_sensitivity({"remount_sd_um": 5.0, "k_remounts": 3, "reg_half_width_um": 5.0, "reg_distribution": "rectangular"})

    # 5. Single-state vs paired correlation sweep
    rho_rows = rho_sweep(v3_tgt_k3_gate5["u_before_um"], v3_tgt_k3_gate5["u_after_um"])

    # 6. u, U, CI, PI distinction
    distinction_rows = interval_distinction_table(v3_tgt_k3_gate5["u_c_diff_um"], between_corner_sd_um=10.0)

    # 7. TUR optical resolution matrix
    tur_rows = resolution_tur_matrix(scenarios)

    # 8. Figures
    fig_paths = make_figures(fig_dir, scenarios, oat_rows, mc_v3_raw, samples_diff, v3_tgt_k3_gate5, tur_rows)

    runtime_s = round(time.perf_counter() - t0, 3)
    result = {
        "experiment": "E03_GUM_Uncertainty_Budget",
        "seed": SEED,
        "n_mc_draws": N_MC,
        "runtime_s": runtime_s,
        "nominal_wear_um": NOMINAL_WEAR_UM,
        "reader_sd_proxy_um": round(READER_SD_PROXY_UM, 4),
        "scenarios": scenarios,
        "mc_verification": {
            "v2_tgt_k3": mc_v2,
            "v3_tgt_k3_gate5_rect": mc_v3_raw,
            "v3_upr_k3_gate5_rect": mc_v3_upr,
        },
        "registration_gate_resolution": reg_gate_rows,
        "oat_sensitivity": oat_rows,
        "rho_sweep_v3_main": rho_rows,
        "interval_distinction_table": distinction_rows,
        "tur_resolution_matrix": tur_rows,
        "figures": fig_paths,
    }
    out_json = res_dir / "e03_gum_budget.json"
    out_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    res = run_e03()
    main_b = res["scenarios"]["V3 Tgt k=3 (gate 5 rect)"]
    main_mc = res["mc_verification"]["v3_tgt_k3_gate5_rect"]
    print(f"E03 complete in {res['runtime_s']}s")
    print(f"V2 Tgt k=3: u_c={res['scenarios']['V2 Tgt k=3 (reg 1.5)']['u_c_diff_um']} um, U={res['scenarios']['V2 Tgt k=3 (reg 1.5)']['U_k2_diff_um']} um")
    print(f"V3 Tgt k=3 (gate 5 rect): u(W0)={main_b['u_before_um']}, u(W1*)={main_b['u_after_um']}, rho_eff={main_b['rho_eff_01']}, u_c(dW)={main_b['u_c_diff_um']}, U={main_b['U_k2_diff_um']} um")
    print(f"MC verify (n={main_mc['n_draws']}): mc_u_diff={main_mc['mc_u_diff_um']}, q95_hw={main_mc['mc_U_95_quantile_half_width_um']}, kurt={main_mc['excess_kurtosis_diff']}")
