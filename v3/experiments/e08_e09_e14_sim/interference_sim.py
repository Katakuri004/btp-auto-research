"""E08: Physics-Informed Geometric & Optical Deposit Interference Simulation.

Explicitly separates:
  1. Latent wear-land boundary: (p_true(x), q_true(x)), W_true
  2. Apparent geometric boundary: (p_geom(x), q_geom(x)), W_geom, Delta_W_geom
  3. Optical & metrological observation: (p_obs_j, q_obs_j), W_obs, Delta_W_obs
     incorporating partial occlusion, Gaussian blur, specular glare, contrast loss,
     registration error (0-20 um), calibration scale error, measurement noise
     (2-20 um SD), and missing stations.

IMPORTANT:
  All parameter ranges explored here (W_true 50-450 um, displacement -100 to +100 um,
  coverage 0-60%, registration error 0-20 um, noise SD 2-20 um) are PROVISIONAL
  STRESS-TESTING RANGES -- NOT measured population distributions.
  Real ExtraDrey flank patches are used solely as visual/textural substrates for
  clearly labelled SYNTHETIC OVERLAYS, with strict parent-tool-level splits
  (CT017 -> train, CT018 -> val, CT019 -> test) so synthetic derivatives never
  cross splits.
"""

from __future__ import annotations

import json
import math
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Paths & constants
# ---------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
ASSETS_DIR = HERE / "assets"
RESULTS_DIR = HERE / "results"
FIGURES_DIR = HERE / "figures"

DEFAULT_SEED = 20261227
ZONE_B_LENGTH_UM = 1000.0
N_STATIONS = 11
N_GRID = 1001  # 1.0 um resolution for zone B = 1000 um

MORPHOLOGY_TYPES = (
    "interior",
    "boundary_intersecting",
    "protruding_bue",
    "boundary_masking_bul",
    "thin_transfer",
    "irregular_multipatch",
    "edge_localised_pj",
)

PROVISIONAL_STRESS_RANGES: Dict[str, Any] = {
    "disclaimer": (
        "PROVISIONAL STRESS-TESTING RANGES -- NOT measured population distributions. "
        "Replace with empirical distributions from the physical lathe/cleaning study."
    ),
    "reference_wear_um": [50.0, 450.0],
    "boundary_displacement_um": [-100.0, 100.0],
    "deposit_coverage_frac": [0.0, 0.60],
    "registration_error_um": [0.0, 20.0],
    "measurement_noise_sd_um": [2.0, 20.0],
    "calibration_scale_err_frac": [-0.02, 0.02],
    "blur_sigma_um": [0.0, 12.0],
    "specular_glare_frac": [0.0, 0.25],
    "contrast_loss_frac": [0.0, 0.50],
    "opacity_range": [0.25, 1.0],
}


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------
@dataclass
class WearLand:
    """Latent wear-land geometry across ISO 3685-style zone B."""

    w_true_um: float
    zone_b_um: float = ZONE_B_LENGTH_UM
    geom_type: str = "uniform"  # uniform | sloped | scalloped | notched
    roughness_amp_um: float = 0.0
    slope_um: float = 0.0
    notch_amp_um: float = 0.0
    notch_pos_frac: float = 0.85
    notch_width_frac: float = 0.12
    n_grid: int = N_GRID
    n_stations: int = N_STATIONS

    def grid(self) -> np.ndarray:
        return np.linspace(0.0, self.zone_b_um, self.n_grid)

    def stations(self) -> np.ndarray:
        return np.linspace(0.0, self.zone_b_um, self.n_stations)

    def p_true(self, x: np.ndarray) -> np.ndarray:
        """Nominal original cutting-edge datum (um)."""
        return np.zeros_like(x, dtype=float)

    def q_true(self, x: np.ndarray) -> np.ndarray:
        """Latent lower wear-land boundary (um), normalized so mean == w_true_um."""
        u = x / self.zone_b_um
        if self.geom_type == "uniform":
            profile = np.zeros_like(u)
        elif self.geom_type == "sloped":
            profile = self.slope_um * (u - 0.5)
        elif self.geom_type == "scalloped":
            profile = self.roughness_amp_um * np.sin(2.0 * np.pi * 2.5 * u)
        elif self.geom_type == "notched":
            g = np.exp(-0.5 * ((u - self.notch_pos_frac) / max(self.notch_width_frac, 1e-3)) ** 2)
            profile = self.notch_amp_um * (g - np.mean(g))
        else:
            raise ValueError(f"Unknown geom_type: {self.geom_type}")
        # Keep strictly positive while preserving target mean
        q = self.w_true_um + profile
        if np.min(q) < 10.0:
            q = np.maximum(q, 10.0)
        return q

    def mean_abs_curvature(self) -> float:
        """Mean absolute curvature |q''| / (1 + q'^2)^(3/2) in 1/um."""
        x = self.grid()
        q = self.q_true(x)
        dq = np.gradient(q, x)
        d2q = np.gradient(dq, x)
        kappa = np.abs(d2q) / np.power(1.0 + dq ** 2, 1.5)
        return float(np.mean(kappa))

    def exact_mean_width(self) -> float:
        x = self.grid()
        return float(np.trapezoid(self.q_true(x) - self.p_true(x), x) / self.zone_b_um)


@dataclass
class DepositLobe:
    """Single contiguous deposit patch defined over [x0, x1] in zone B."""

    x0_um: float
    x1_um: float
    y_lo_offset: np.ndarray  # absolute y (um) along x_grid where active (<= y_hi)
    y_hi_offset: np.ndarray  # absolute y (um) along x_grid where active
    active: np.ndarray       # boolean mask on x_grid
    opacity: float = 1.0
    role: str = "interior"   # interior | qj_mask | qj_protrude | qj_straddle | thin_transfer | pj_occlude
    shift_sign: float = 0.0  # +1 protrude/overhang, -1 mask/inward, 0 ambiguous/interior
    boundary_bias_override: Optional[np.ndarray] = None  # optional per-x displacement at q_j
    pj_shift_um: Optional[np.ndarray] = None             # optional per-x shift of p_j datum


@dataclass
class DepositScene:
    """Collection of one or more deposit lobes forming a morphology."""

    kind: str
    lobes: List[DepositLobe] = field(default_factory=list)
    opacity: float = 1.0


@dataclass
class OpticalParams:
    """Optical & metrological degradation settings."""

    reg_err_um: float = 0.0           # rigid registration residual (0-20 um)
    reg_mode: str = "registered"      # registered | unregistered
    scale_err_frac: float = 0.0       # calibration scale error (e.g. -0.02..+0.02)
    noise_sd_um: float = 0.0          # base per-station localization noise SD (2-20 um)
    blur_sigma_um: float = 0.0        # Gaussian blur width (um)
    glare_frac: float = 0.0           # fraction of edge band affected by specular glare
    contrast_loss_frac: float = 0.0   # 0 = crisp, 0.5 = 50% contrast reduction
    missing_prob_base: float = 0.0    # baseline random station dropout probability
    allow_deposit_missing: bool = True
    visibility_threshold: float = 0.35


@dataclass
class GeometryOutcome:
    """Exact separation of latent vs apparent geometric boundaries + morphology metrics."""

    morphology: str
    w_true_continuous_um: float
    w_true_station_um: float
    w_geom_continuous_um: float
    w_geom_station_um: float
    delta_w_geom_continuous_um: float
    delta_w_geom_station_um: float
    # Exact morphology descriptors (used in E09)
    total_deposit_area_um2: float
    deposit_area_fraction: float
    qj_contact_length_um: float
    pj_contact_length_um: float
    boundary_intersection_length_um: float
    location_class: str  # none | interior | qj_boundary | pj_cutting_edge | both_boundaries
    dist_from_cutting_edge_um: float
    min_dist_to_qj_um: float
    local_protrusion_amp_signed_um: float
    local_protrusion_amp_abs_um: float
    deposit_aspect_ratio: float
    boundary_curvature_inv_um: float
    wear_land_geom: str
    n_obscured_stations: int
    n_qj_obscured_stations: int
    n_pj_obscured_stations: int
    mean_opacity: float
    # Curves for plotting / downstream observation
    p_true: np.ndarray = field(repr=False, default_factory=lambda: np.array([]))
    q_true: np.ndarray = field(repr=False, default_factory=lambda: np.array([]))
    p_geom: np.ndarray = field(repr=False, default_factory=lambda: np.array([]))
    q_geom: np.ndarray = field(repr=False, default_factory=lambda: np.array([]))
    station_obscured: np.ndarray = field(repr=False, default_factory=lambda: np.array([]))
    station_opacity: np.ndarray = field(repr=False, default_factory=lambda: np.array([]))


# ---------------------------------------------------------------------------
# Deposit constructors (all 7 morphologies + exact analytic rectangles)
# ---------------------------------------------------------------------------
def _smooth_bump(u: np.ndarray, shape: str = "rounded") -> np.ndarray:
    """Normalized bump profile on u in [0, 1] with values in [0, 1]."""
    u_c = np.clip(u, 0.0, 1.0)
    if shape == "rect":
        return np.ones_like(u_c)
    if shape == "rounded":
        return np.sqrt(np.clip(1.0 - (2.0 * u_c - 1.0) ** 2, 0.0, 1.0))
    if shape == "organic":
        base = np.sin(np.pi * u_c) ** 0.75
        mod = 1.0 + 0.22 * np.sin(3.0 * np.pi * u_c) - 0.12 * np.cos(5.0 * np.pi * u_c)
        out = np.clip(base * mod, 0.0, None)
        return out / max(float(out.max()), 1e-12)
    raise ValueError(f"Unknown shape: {shape}")


def make_rect_protrusion(
    land: WearLand, width_um: float, height_um: float, center_frac: float = 0.5, opacity: float = 1.0
) -> DepositScene:
    """Exact rectangular protrusion past q_true (analytic Delta_W = +width*height/L_B)."""
    x = land.grid()
    q = land.q_true(x)
    xc = center_frac * land.zone_b_um
    x0 = max(0.0, xc - 0.5 * width_um)
    x1 = min(land.zone_b_um, xc + 0.5 * width_um)
    active = (x >= x0) & (x <= x1)
    y_lo = q - 0.15 * max(height_um, 10.0)
    y_hi = q + height_um
    lobe = DepositLobe(
        x0_um=x0, x1_um=x1, y_lo_offset=y_lo, y_hi_offset=y_hi,
        active=active, opacity=opacity, role="qj_protrude", shift_sign=1.0,
    )
    return DepositScene(kind="protruding_bue", lobes=[lobe], opacity=opacity)


def make_rect_mask(
    land: WearLand, width_um: float, depth_um: float, center_frac: float = 0.5, opacity: float = 1.0
) -> DepositScene:
    """Exact rectangular boundary-masking deposit inside q_true (analytic Delta_W = -width*depth/L_B)."""
    x = land.grid()
    q = land.q_true(x)
    xc = center_frac * land.zone_b_um
    x0 = max(0.0, xc - 0.5 * width_um)
    x1 = min(land.zone_b_um, xc + 0.5 * width_um)
    active = (x >= x0) & (x <= x1)
    d_eff = np.minimum(depth_um, q - 5.0)
    y_lo = q - d_eff
    y_hi = q.copy()
    lobe = DepositLobe(
        x0_um=x0, x1_um=x1, y_lo_offset=y_lo, y_hi_offset=y_hi,
        active=active, opacity=opacity, role="qj_mask", shift_sign=-1.0,
    )
    return DepositScene(kind="boundary_masking_bul", lobes=[lobe], opacity=opacity)


def make_morphology_scene(
    land: WearLand,
    kind: str,
    width_um: float = 320.0,
    height_um: float = 55.0,
    center_frac: float = 0.5,
    opacity: Optional[float] = None,
    rng: Optional[np.random.Generator] = None,
    signed_shift: Optional[float] = None,
    shape: str = "organic",
) -> DepositScene:
    """Construct one of the 7 deposit morphologies on a given WearLand."""
    if kind not in MORPHOLOGY_TYPES:
        raise ValueError(f"Unknown morphology: {kind}")
    x = land.grid()
    q = land.q_true(x)
    p = land.p_true(x)
    xc = center_frac * land.zone_b_um
    x0 = float(np.clip(xc - 0.5 * width_um, 0.0, land.zone_b_um - 10.0))
    x1 = float(np.clip(xc + 0.5 * width_um, x0 + 10.0, land.zone_b_um))
    active = (x >= x0) & (x <= x1)
    u = np.zeros_like(x)
    u[active] = (x[active] - x0) / max(x1 - x0, 1e-9)
    prof = _smooth_bump(u, shape=shape)

    if kind == "interior":
        op = 0.92 if opacity is None else opacity
        h = min(height_um, max(12.0, float(np.min(q[active])) * 0.45)) if active.any() else height_um
        yc = np.maximum(p + 12.0 + 0.5 * h, 0.48 * q)
        # Guarantee strictly away from both p and q
        y_lo = np.maximum(p + 8.0, yc - 0.5 * h * prof)
        y_hi = np.minimum(q - 8.0, yc + 0.5 * h * prof)
        y_hi = np.maximum(y_hi, y_lo + 1.0)
        return DepositScene(
            kind=kind,
            lobes=[DepositLobe(x0, x1, y_lo, y_hi, active, op, "interior", 0.0)],
            opacity=op,
        )

    if kind == "boundary_intersecting":
        op = 0.85 if opacity is None else opacity
        sgn = -1.0 if (signed_shift is not None and signed_shift < 0) else 1.0
        amp_out = 0.35 * height_um if sgn > 0 else 0.15 * height_um
        amp_in = 0.45 * height_um if sgn > 0 else 0.55 * height_um
        y_lo = np.maximum(p + 5.0, q - amp_in * prof)
        y_hi = q + amp_out * prof
        return DepositScene(
            kind=kind,
            lobes=[DepositLobe(x0, x1, y_lo, y_hi, active, op, "qj_straddle", sgn)],
            opacity=op,
        )

    if kind == "protruding_bue":
        op = 0.96 if opacity is None else opacity
        h = height_um if signed_shift is None else abs(signed_shift)
        y_lo = np.maximum(p + 5.0, q - 0.28 * h * prof)
        y_hi = q + h * prof
        return DepositScene(
            kind=kind,
            lobes=[DepositLobe(x0, x1, y_lo, y_hi, active, op, "qj_protrude", 1.0)],
            opacity=op,
        )

    if kind == "boundary_masking_bul":
        op = 0.94 if opacity is None else opacity
        h = height_um if signed_shift is None else abs(signed_shift)
        d = np.minimum(h * prof, np.maximum(q - 8.0, 0.0))
        y_lo = q - d
        y_hi = q + 0.0 * prof
        return DepositScene(
            kind=kind,
            lobes=[DepositLobe(x0, x1, y_lo, y_hi, active, op, "qj_mask", -1.0)],
            opacity=op,
        )

    if kind == "thin_transfer":
        op = 0.48 if opacity is None else opacity
        sgn = float(signed_shift) if signed_shift is not None else -1.0
        sgn = -1.0 if sgn < 0 else 1.0
        h = max(8.0, min(height_um, 40.0))
        if sgn > 0:
            y_lo = np.maximum(p + 6.0, q - 0.8 * h * prof)
            y_hi = q + 0.55 * h * prof
            role = "thin_transfer"
        else:
            d = np.minimum(0.55 * h * prof, np.maximum(q - 8.0, 0.0))
            y_lo = q - d
            y_hi = q + 0.05 * h * prof
            role = "thin_transfer"
        return DepositScene(
            kind=kind,
            lobes=[DepositLobe(x0, x1, y_lo, y_hi, active, op, role, sgn)],
            opacity=op,
        )

    if kind == "edge_localised_pj":
        op = 0.96 if opacity is None else opacity
        # Occluding p_j: positive signed_shift means overhang outward (y < 0, apparent wear LARGER);
        # negative signed_shift means deposit masks edge inward onto wear land (y > 0, apparent wear SMALLER).
        sgn = 1.0 if (signed_shift is None or signed_shift >= 0) else -1.0
        h = height_um if signed_shift is None else abs(signed_shift)
        if sgn > 0:
            y_lo = p - h * prof          # overhangs above cutting edge
            y_hi = np.minimum(q - 5.0, p + 0.45 * h * prof)
            pj_shift = -h * prof         # p_geom shifts negative => w = q - p increases!
        else:
            d = np.minimum(h * prof, np.maximum(q - 10.0, 0.0))
            y_lo = p.copy()
            y_hi = p + d
            pj_shift = +d                # p_geom shifts positive => w = q - p decreases!
        return DepositScene(
            kind=kind,
            lobes=[DepositLobe(x0, x1, y_lo, y_hi, active, op, "pj_occlude", sgn, pj_shift_um=pj_shift)],
            opacity=op,
        )

    # irregular_multipatch: 3 smaller lobes (interior + protruding + masking/edge)
    r = np.random.default_rng(DEFAULT_SEED) if rng is None else rng
    lobes: List[DepositLobe] = []
    centers = [0.22, 0.52, 0.80]
    roles = ["interior", "qj_protrude", "qj_mask"]
    op_default = 0.88 if opacity is None else opacity
    for c_f, rl in zip(centers, roles):
        lw = float(width_um * r.uniform(0.35, 0.55))
        lh = float(height_um * r.uniform(0.55, 1.05))
        lx0 = float(np.clip(c_f * land.zone_b_um - 0.5 * lw, 0.0, land.zone_b_um - 10.0))
        lx1 = float(np.clip(lx0 + lw, lx0 + 10.0, land.zone_b_um))
        la = (x >= lx0) & (x <= lx1)
        lu = np.zeros_like(x)
        lu[la] = (x[la] - lx0) / max(lx1 - lx0, 1e-9)
        lp = _smooth_bump(lu, shape="organic")
        if rl == "interior":
            yc = 0.45 * q
            yl = np.maximum(p + 8.0, yc - 0.4 * lh * lp)
            yh = np.minimum(q - 8.0, yc + 0.4 * lh * lp)
            yh = np.maximum(yh, yl + 1.0)
            lobes.append(DepositLobe(lx0, lx1, yl, yh, la, op_default * 0.9, "interior", 0.0))
        elif rl == "qj_protrude":
            yl = np.maximum(p + 5.0, q - 0.25 * lh * lp)
            yh = q + lh * lp
            lobes.append(DepositLobe(lx0, lx1, yl, yh, la, op_default, "qj_protrude", 1.0))
        else:
            d = np.minimum(lh * lp, np.maximum(q - 8.0, 0.0))
            lobes.append(DepositLobe(lx0, lx1, q - d, q.copy(), la, op_default, "qj_mask", -1.0))
    return DepositScene(kind=kind, lobes=lobes, opacity=op_default)


# ---------------------------------------------------------------------------
# Forward geometric model
# ---------------------------------------------------------------------------
def evaluate_geometry(land: WearLand, scene: DepositScene) -> GeometryOutcome:
    """Compute exact latent vs apparent geometric boundaries and morphology descriptors."""
    x = land.grid()
    dx = x[1] - x[0]
    p_true = land.p_true(x)
    q_true = land.q_true(x)
    p_geom = p_true.copy()
    q_geom = q_true.copy()

    # Track per-x deposit occupancy and boundary contacts
    qj_touch = np.zeros_like(x, dtype=bool)
    pj_touch = np.zeros_like(x, dtype=bool)
    qj_opacity_max = np.zeros_like(x, dtype=float)
    pj_opacity_max = np.zeros_like(x, dtype=float)
    signed_protrusion_per_x = np.zeros_like(x, dtype=float)

    # Track deposit 2D union mask roughly via bounding intervals for exact area
    # (for multi-lobe scenes, integrate union per x-column cleanly)
    y_min_all = float(min(-140.0, np.min(p_true) - 10.0))
    y_max_all = float(max(np.max(q_true) + 150.0, 560.0))
    for lobe in scene.lobes:
        if lobe.active.any():
            y_min_all = min(y_min_all, float(np.min(lobe.y_lo_offset[lobe.active])) - 2.0)
            y_max_all = max(y_max_all, float(np.max(lobe.y_hi_offset[lobe.active])) + 2.0)

    # Compute exact union area via interval merge per x-column (no raster discretization error!)
    col_intervals: List[List[Tuple[float, float]]] = [[] for _ in range(len(x))]
    any_active = np.zeros_like(x, dtype=bool)
    min_y_vals = []
    max_y_vals = []
    min_gap_qj = float("inf")
    min_dist_pj = float("inf")

    for lobe in scene.lobes:
        act = lobe.active & (lobe.y_hi_offset > lobe.y_lo_offset)
        if not act.any():
            continue
        any_active |= act
        idxs = np.where(act)[0]
        for i in idxs:
            lo = float(lobe.y_lo_offset[i])
            hi = float(lobe.y_hi_offset[i])
            col_intervals[i].append((lo, hi))
        min_y_vals.append(float(np.min(lobe.y_lo_offset[act])))
        max_y_vals.append(float(np.max(lobe.y_hi_offset[act])))

        # Distances to boundaries
        dist_pj_lobe = np.maximum(0.0, lobe.y_lo_offset[act] - p_true[act])
        min_dist_pj = min(min_dist_pj, float(np.min(dist_pj_lobe)))

        # Contact with q_j: deposit interval covers/touches q_true[act] (tolerance 0.5 um)
        q_act = q_true[act]
        gap_below = q_act - lobe.y_hi_offset[act]
        gap_above = lobe.y_lo_offset[act] - q_act
        gap_q = np.maximum(0.0, np.maximum(gap_below, gap_above))
        min_gap_qj = min(min_gap_qj, float(np.min(gap_q)))
        t_q = gap_q <= 0.5

        # Contact with p_j: deposit interval covers/touches p_true[act] (tolerance 0.5 um)
        p_act = p_true[act]
        gap_p = np.maximum(0.0, np.maximum(p_act - lobe.y_hi_offset[act], lobe.y_lo_offset[act] - p_act))
        t_p = gap_p <= 0.5

        if t_q.any():
            qi = idxs[t_q]
            qj_touch[qi] = True
            qj_opacity_max[qi] = np.maximum(qj_opacity_max[qi], lobe.opacity)
            if lobe.role == "qj_protrude":
                shift = (lobe.y_hi_offset[qi] - q_true[qi]) * lobe.opacity
                q_geom[qi] = np.maximum(q_geom[qi], q_true[qi] + shift)
                signed_protrusion_per_x[qi] += shift
            elif lobe.role == "qj_mask":
                shift = -(q_true[qi] - lobe.y_lo_offset[qi]) * lobe.opacity
                q_geom[qi] = np.minimum(q_geom[qi], q_true[qi] + shift)
                signed_protrusion_per_x[qi] += shift
            elif lobe.role in ("qj_straddle", "thin_transfer"):
                if lobe.shift_sign >= 0:
                    shift = (lobe.y_hi_offset[qi] - q_true[qi]) * lobe.opacity
                else:
                    shift = -(q_true[qi] - lobe.y_lo_offset[qi]) * lobe.opacity
                q_geom[qi] = q_true[qi] + shift
                signed_protrusion_per_x[qi] += shift

        if t_p.any():
            pi = idxs[t_p]
            pj_touch[pi] = True
            pj_opacity_max[pi] = np.maximum(pj_opacity_max[pi], lobe.opacity)
            if lobe.pj_shift_um is not None:
                shift_p = lobe.pj_shift_um[pi] * lobe.opacity
                p_geom[pi] = p_true[pi] + shift_p
                # Note: negative p_geom shift increases apparent wear (+Delta_W)
                signed_protrusion_per_x[pi] += -shift_p
            elif lobe.role == "pj_occlude":
                if lobe.shift_sign >= 0:
                    shift_p = (lobe.y_lo_offset[pi] - p_true[pi]) * lobe.opacity
                else:
                    shift_p = (lobe.y_hi_offset[pi] - p_true[pi]) * lobe.opacity
                p_geom[pi] = p_true[pi] + shift_p
                signed_protrusion_per_x[pi] += -shift_p

    # Exact union area via trapezoid of merged vertical spans
    heights = np.zeros_like(x)
    for i, ivs in enumerate(col_intervals):
        if not ivs:
            continue
        ivs.sort()
        merged_lo, merged_hi = ivs[0]
        total_h = 0.0
        for lo, hi in ivs[1:]:
            if lo <= merged_hi:
                merged_hi = max(merged_hi, hi)
            else:
                total_h += merged_hi - merged_lo
                merged_lo, merged_hi = lo, hi
        total_h += merged_hi - merged_lo
        heights[i] = total_h
    total_area_um2 = float(np.trapezoid(heights, x))
    area_frac = total_area_um2 / max(land.zone_b_um * land.exact_mean_width(), 1e-9)

    # Arc lengths along q_true and p_true where touched
    dq = np.gradient(q_true, x)
    ds_q = np.sqrt(1.0 + dq ** 2) * dx
    dp = np.gradient(p_true, x)
    ds_p = np.sqrt(1.0 + dp ** 2) * dx
    qj_contact_len = float(np.sum(ds_q[qj_touch]))
    pj_contact_len = float(np.sum(ds_p[pj_touch]))
    total_contact_len = qj_contact_len + pj_contact_len

    # Aspect ratio of deposit bounding box
    if any_active.any():
        xs_act = x[any_active]
        span_x = max(float(xs_act.max() - xs_act.min()), dx)
        span_y = max(max(max_y_vals) - min(min_y_vals), 1e-3)
        aspect_ratio = span_x / span_y
    else:
        aspect_ratio = 0.0
        min_dist_pj = land.exact_mean_width()
        min_gap_qj = land.exact_mean_width()

    # Location class
    has_q = bool(qj_touch.any())
    has_p = bool(pj_touch.any())
    if not any_active.any():
        loc_class = "none"
    elif has_q and has_p:
        loc_class = "both_boundaries"
    elif has_p:
        loc_class = "pj_cutting_edge"
    elif has_q:
        loc_class = "qj_boundary"
    else:
        loc_class = "interior"

    # Station evaluation (11 stations)
    x_st = land.stations()
    p_true_st = np.interp(x_st, x, p_true)
    q_true_st = np.interp(x_st, x, q_true)
    p_geom_st = np.interp(x_st, x, p_geom)
    q_geom_st = np.interp(x_st, x, q_geom)
    qj_op_st = np.interp(x_st, x, qj_opacity_max)
    pj_op_st = np.interp(x_st, x, pj_opacity_max)
    st_op = np.maximum(qj_op_st, pj_op_st)
    n_qj_obs = int(np.sum(qj_op_st >= 0.25))
    n_pj_obs = int(np.sum(pj_op_st >= 0.25))
    st_obscured = st_op >= 0.25
    n_obscured = int(np.sum(st_obscured))

    w_true_cont = float(np.trapezoid(q_true - p_true, x) / land.zone_b_um)
    w_geom_cont = float(np.trapezoid(q_geom - p_geom, x) / land.zone_b_um)
    w_true_st = float(np.mean(q_true_st - p_true_st))
    w_geom_st = float(np.mean(q_geom_st - p_geom_st))

    # Signed max protrusion amplitude
    if np.any(signed_protrusion_per_x != 0):
        idx_max = int(np.argmax(np.abs(signed_protrusion_per_x)))
        prot_signed = float(signed_protrusion_per_x[idx_max])
        prot_abs = float(abs(prot_signed))
    else:
        prot_signed = 0.0
        prot_abs = 0.0

    mean_op = float(np.mean([l.opacity for l in scene.lobes])) if scene.lobes else 0.0

    return GeometryOutcome(
        morphology=scene.kind,
        w_true_continuous_um=w_true_cont,
        w_true_station_um=w_true_st,
        w_geom_continuous_um=w_geom_cont,
        w_geom_station_um=w_geom_st,
        delta_w_geom_continuous_um=w_geom_cont - w_true_cont,
        delta_w_geom_station_um=w_geom_st - w_true_st,
        total_deposit_area_um2=total_area_um2,
        deposit_area_fraction=area_frac,
        qj_contact_length_um=qj_contact_len,
        pj_contact_length_um=pj_contact_len,
        boundary_intersection_length_um=total_contact_len,
        location_class=loc_class,
        dist_from_cutting_edge_um=min_dist_pj,
        min_dist_to_qj_um=min_gap_qj,
        local_protrusion_amp_signed_um=prot_signed,
        local_protrusion_amp_abs_um=prot_abs,
        deposit_aspect_ratio=aspect_ratio,
        boundary_curvature_inv_um=land.mean_abs_curvature(),
        wear_land_geom=land.geom_type,
        n_obscured_stations=n_obscured,
        n_qj_obscured_stations=n_qj_obs,
        n_pj_obscured_stations=n_pj_obs,
        mean_opacity=mean_op,
        p_true=p_true,
        q_true=q_true,
        p_geom=p_geom,
        q_geom=q_geom,
        station_obscured=st_obscured,
        station_opacity=st_op,
    )


def apply_optical_metrology(
    land: WearLand,
    geom: GeometryOutcome,
    opt: OpticalParams,
    rng: np.random.Generator,
) -> Dict[str, Any]:
    """Apply optical & metrological degradations to produce observed station wear."""
    x = land.grid()
    x_st = land.stations()
    p_g = np.interp(x_st, x, geom.p_geom)
    q_g = np.interp(x_st, x, geom.q_geom)
    w_true_st = np.interp(x_st, x, geom.q_true - geom.p_true)

    # Effective localization jitter inflates with blur, contrast loss, glare, and deposit opacity
    blur_term = 0.35 * opt.blur_sigma_um
    contrast_mult = 1.0 + 1.1 * opt.contrast_loss_frac
    glare_mask = rng.random(len(x_st)) < opt.glare_frac
    station_sd = np.sqrt(
        (opt.noise_sd_um * contrast_mult) ** 2
        + blur_term ** 2
        + (glare_mask * 8.0) ** 2
        + (geom.station_opacity * 3.5) ** 2
    )
    station_noise = rng.normal(0.0, station_sd)

    # Registration error (0-20 um)
    if opt.reg_mode == "registered":
        # Residual alignment offset (small fraction of reg_err_um if p_j marked once)
        reg_shift = float(rng.normal(0.0, opt.reg_err_um * 0.5)) if opt.reg_err_um > 0 else 0.0
    else:
        reg_shift = float(rng.normal(0.0, opt.reg_err_um)) if opt.reg_err_um > 0 else 0.0

    # Calibration scale factor
    s_app = 1.0 + opt.scale_err_frac

    # Station visibility & missingness
    vis = (
        1.0
        - 0.45 * opt.contrast_loss_frac
        - 0.025 * opt.blur_sigma_um
        - 0.35 * glare_mask.astype(float)
        - (0.40 * geom.station_opacity if opt.allow_deposit_missing else 0.0)
    )
    rand_drop = rng.random(len(x_st)) < opt.missing_prob_base
    observed_mask = (vis >= opt.visibility_threshold) & (~rand_drop)

    w_obs_st = s_app * ((q_g - p_g) + reg_shift + station_noise)
    n_missing = int(np.sum(~observed_mask))

    if np.any(observed_mask):
        w_obs_mean = float(np.mean(w_obs_st[observed_mask]))
    else:
        w_obs_mean = float("nan")

    w_true_mean = float(np.mean(w_true_st))
    delta_w_obs = w_obs_mean - w_true_mean if np.isfinite(w_obs_mean) else float("nan")
    decision_true_replace = w_true_mean >= 300.0
    decision_obs_replace = bool(w_obs_mean >= 300.0) if np.isfinite(w_obs_mean) else None
    decision_flip = (
        (decision_obs_replace != decision_true_replace) if decision_obs_replace is not None else None
    )

    return {
        "w_true_um": w_true_mean,
        "w_geom_um": geom.w_geom_station_um,
        "w_obs_um": w_obs_mean,
        "delta_w_geom_um": geom.delta_w_geom_station_um,
        "delta_w_obs_um": delta_w_obs,
        "reg_shift_um": reg_shift,
        "scale_err_frac": opt.scale_err_frac,
        "n_missing_stations": n_missing,
        "complete_11_of_11": n_missing == 0,
        "glare_stations": int(np.sum(glare_mask)),
        "decision_true_300": decision_true_replace,
        "decision_obs_300": decision_obs_replace,
        "decision_flip_300": decision_flip,
    }


# ---------------------------------------------------------------------------
# Analytic validation: rectangular protrusion & masking
# ---------------------------------------------------------------------------
def validate_analytic_rectangles() -> Dict[str, Any]:
    """Compare exact continuous integral shift (+/- b*h/L_B) against discrete simulations."""
    results = []
    cases = [
        ("protrude", 200.0, 50.0, 1000.0, 250.0),
        ("protrude", 400.0, 80.0, 1000.0, 250.0),
        ("mask", 250.0, 60.0, 1000.0, 250.0),
        ("mask", 500.0, 40.0, 1000.0, 300.0),
        ("protrude", 300.0, 100.0, 1000.0, 200.0),
        ("interior_zero", 300.0, 60.0, 1000.0, 250.0),
    ]
    for mode, width, height, lb, w_true in cases:
        land = WearLand(w_true_um=w_true, zone_b_um=lb, geom_type="uniform", n_grid=2001)
        if mode == "protrude":
            scene = make_rect_protrusion(land, width, height, center_frac=0.5, opacity=1.0)
            exact = +(width * height) / lb
        elif mode == "mask":
            scene = make_rect_mask(land, width, height, center_frac=0.5, opacity=1.0)
            exact = -(width * height) / lb
        else:
            scene = make_morphology_scene(land, "interior", width_um=width, height_um=height)
            exact = 0.0
        g = evaluate_geometry(land, scene)
        cont_err = abs(g.delta_w_geom_continuous_um - exact)
        # Discretization bound for 11 equally spaced stations (dx_st = L_B / 10):
        # at most 1 station-spacing of width error (dx_st * height / L_B)
        max_disc_bound = (lb / (land.n_stations - 1)) * height / lb
        disc_err = abs(g.delta_w_geom_station_um - exact)
        results.append({
            "mode": mode,
            "width_um": width,
            "height_um": height,
            "zone_b_um": lb,
            "w_true_um": w_true,
            "exact_delta_w_um": exact,
            "sim_continuous_um": round(g.delta_w_geom_continuous_um, 6),
            "sim_station11_um": round(g.delta_w_geom_station_um, 6),
            "continuous_abs_err_um": round(cont_err, 6),
            "station11_abs_err_um": round(disc_err, 6),
            "station11_disc_bound_um": round(max_disc_bound, 6),
            "within_cont_tol_0p5um": bool(cont_err <= 0.5),
            "within_disc_bound": bool(disc_err <= max_disc_bound + 1e-6),
        })
    return {
        "n_cases": len(results),
        "all_continuous_pass": all(r["within_cont_tol_0p5um"] for r in results),
        "all_station_within_bound": all(r["within_disc_bound"] for r in results),
        "cases": results,
    }


# ---------------------------------------------------------------------------
# 2D synthetic rendering (analytic + real ExtraDrey flank substrate)
# ---------------------------------------------------------------------------
def load_extradrey_manifest() -> List[Dict[str, Any]]:
    manifest_path = ASSETS_DIR / "extradrey_base_manifest.json"
    if not manifest_path.exists():
        return []
    return json.loads(manifest_path.read_text())


def verify_extradrey_split_isolation(manifest: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Assert strict parent-tool isolation across train/val/test."""
    split_tools: Dict[str, set] = {}
    for row in manifest:
        split_tools.setdefault(row["split"], set()).add(row["parent_tool"])
    splits = list(split_tools.keys())
    overlaps = []
    for i in range(len(splits)):
        for j in range(i + 1, len(splits)):
            common = split_tools[splits[i]] & split_tools[splits[j]]
            if common:
                overlaps.append({"splits": [splits[i], splits[j]], "tools": sorted(common)})
    if overlaps:
        raise AssertionError(f"Parent-tool leakage detected across ExtraDrey splits: {overlaps}")
    return {
        "n_independent_base_images": len(manifest),
        "n_parent_tools": len({r["parent_tool"] for r in manifest}),
        "split_tools": {k: sorted(v) for k, v in split_tools.items()},
        "zero_overlap": True,
    }


def _extract_rotated_flank_patch(img_bgr: np.ndarray, um_per_px: float = 2.0) -> Tuple[np.ndarray, float]:
    """Rotate an ExtraDrey FF image so the cutting edge runs approximately horizontal.

    Returns (patch_rgb, um_per_px) cropped around the central flank wear zone (~1000 um wide).
    """
    h, w = img_bgr.shape[:2]
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    # Find cutting-edge transition row (dark background above -> tool below) in central x columns
    xs = np.arange(int(w * 0.28), int(w * 0.80), 20)
    ys = []
    valid_xs = []
    for xx in xs:
        col = gray[:, xx]
        hits = np.where(col > 55)[0]
        if len(hits) > 0:
            ys.append(float(hits[0]))
            valid_xs.append(float(xx))
    if len(valid_xs) >= 4:
        slope, intercept = np.polyfit(valid_xs, ys, 1)
        angle_deg = float(np.degrees(np.arctan(slope)))
    else:
        angle_deg = 32.0
    center = (w / 2.0, h / 2.0)
    rot_m = cv2.getRotationMatrix2D(center, angle_deg, 1.0)
    rotated = cv2.warpAffine(img_bgr, rot_m, (w, h), flags=cv2.INTER_LINEAR, borderValue=(10, 10, 10))
    # Re-locate horizontal cutting edge row in rotated image
    rgray = cv2.cvtColor(rotated, cv2.COLOR_BGR2GRAY)
    mid_band = rgray[:, int(w * 0.28):int(w * 0.78)]
    row_med = np.median(mid_band, axis=1)
    edge_hits = np.where(row_med > 50)[0]
    edge_y = int(edge_hits[0]) if len(edge_hits) > 0 else int(h * 0.35)
    # Crop: 120 px above edge (background) to 300 px below edge, 520 px wide (~1040 um)
    patch_w = min(int(round(1040.0 / um_per_px)), w - 40)
    y0 = max(0, edge_y - int(round(140.0 / um_per_px)))
    y1 = min(h, y0 + int(round(620.0 / um_per_px)))
    x0 = max(0, int(w * 0.50) - patch_w // 2)
    x1 = x0 + patch_w
    crop_bgr = rotated[y0:y1, x0:x1]
    patch_rgb = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB)
    edge_row_local = edge_y - y0
    return patch_rgb, float(edge_row_local)


def render_analytic_2d_panel(
    land: WearLand,
    scene: DepositScene,
    geom: GeometryOutcome,
    width_px: int = 500,
    height_px: int = 310,
    apply_optics: bool = False,
    blur_sigma_px: float = 0.0,
    glare_strength: float = 0.0,
    contrast_keep: float = 1.0,
) -> Tuple[np.ndarray, float, float]:
    """Render an analytic wear-land panel in RGB with optional optical degradations.

    Returns (img_rgb, px_per_um, edge_y_px).
    """
    px_per_um = width_px / land.zone_b_um
    edge_y_px = 70.0  # y = 0 um sits at row 70 (background above)
    img = np.zeros((height_px, width_px, 3), dtype=np.float32)

    xs_px = np.arange(width_px, dtype=np.float32)
    ys_px = np.arange(height_px, dtype=np.float32)[:, None]
    x_um = xs_px / px_per_um
    y_um = (ys_px - edge_y_px) / px_per_um

    p_curve = np.interp(x_um, land.grid(), geom.p_true)
    q_curve = np.interp(x_um, land.grid(), geom.q_true)

    # Background (dark matte), wear land (bright abraded carbide), flank (warm bronze TiAlN)
    bg_color = np.array([18.0, 20.0, 24.0], dtype=np.float32)
    wear_color = np.array([188.0, 190.0, 195.0], dtype=np.float32)
    flank_color = np.array([175.0, 132.0, 88.0], dtype=np.float32)

    img[:] = bg_color
    in_tool = y_um >= p_curve[None, :]
    in_wear = in_tool & (y_um <= q_curve[None, :])
    in_flank = in_tool & (y_um > q_curve[None, :])

    # Add subtle deterministic striation texture
    striation = 7.0 * np.sin(0.55 * xs_px[None, :]) + 4.0 * np.cos(0.19 * ys_px)
    img[in_wear] = np.clip(wear_color + striation[in_wear, None], 0, 255)
    img[in_flank] = np.clip(flank_color + 0.5 * striation[in_flank, None], 0, 255)

    # Deposit rendering (dark oxide/smeared steel BUE/BUL with metallic tint)
    dep_alpha = np.zeros((height_px, width_px), dtype=np.float32)
    for lobe in scene.lobes:
        lo_x = np.interp(x_um, land.grid(), lobe.y_lo_offset)
        hi_x = np.interp(x_um, land.grid(), lobe.y_hi_offset)
        act_x = np.interp(x_um, land.grid(), lobe.active.astype(float)) > 0.5
        mask = act_x[None, :] & (y_um >= lo_x[None, :]) & (y_um <= hi_x[None, :])
        dep_alpha[mask] = np.maximum(dep_alpha[mask], float(lobe.opacity))

    if np.any(dep_alpha > 0):
        dep_color = np.array([92.0, 74.0, 62.0], dtype=np.float32)
        if scene.kind == "thin_transfer":
            dep_color = np.array([115.0, 118.0, 130.0], dtype=np.float32)
        elif scene.kind == "protruding_bue":
            dep_color = np.array([78.0, 62.0, 56.0], dtype=np.float32)
        elif scene.kind == "edge_localised_pj":
            dep_color = np.array([68.0, 82.0, 108.0], dtype=np.float32)
        a = dep_alpha[..., None]
        img = img * (1.0 - a) + dep_color * a

    if apply_optics:
        if blur_sigma_px > 0:
            img = cv2.GaussianBlur(img, (0, 0), sigmaX=blur_sigma_px)
        if glare_strength > 0:
            gx = np.exp(-0.5 * ((xs_px[None, :] - 0.52 * width_px) / 48.0) ** 2)
            gy = np.exp(-0.5 * ((ys_px - (edge_y_px + 5.0)) / 14.0) ** 2)
            img = np.clip(img + glare_strength * 230.0 * (gx * gy)[..., None], 0, 255)
        if contrast_keep < 1.0:
            mu = float(np.mean(img))
            img = np.clip(mu + contrast_keep * (img - mu), 0, 255)

    return img.astype(np.uint8), px_per_um, edge_y_px


def detect_2d_lower_boundary(img_rgb: np.ndarray, edge_y_px: float, px_per_um: float) -> np.ndarray:
    """Simple vertical-gradient edge detector measuring optical boundary in 2D RGB renders."""
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    gray = cv2.GaussianBlur(gray, (5, 3), sigmaX=1.0)
    dy = np.abs(np.gradient(gray, axis=0))
    y_start = int(max(edge_y_px + 12.0 * px_per_um, 2))
    y_end = int(min(img_rgb.shape[0] - 4, edge_y_px + 420.0 * px_per_um))
    q_det_px = np.argmax(dy[y_start:y_end, :], axis=0) + y_start
    return (q_det_px - edge_y_px) / px_per_um


def run_2d_optical_check() -> Dict[str, Any]:
    """Verify 2D RGB synthetic rendering reproduces signed geometric shift direction."""
    land = WearLand(w_true_um=200.0, zone_b_um=1000.0, geom_type="uniform")
    cases = [
        ("clean_ref", None),
        ("interior", make_morphology_scene(land, "interior", width_um=340.0, height_um=55.0)),
        ("protruding_bue", make_morphology_scene(land, "protruding_bue", width_um=340.0, height_um=70.0, shape="rect")),
        ("boundary_masking_bul", make_morphology_scene(land, "boundary_masking_bul", width_um=340.0, height_um=65.0, shape="rect")),
    ]
    rows = []
    w_clean = None
    for name, sc in cases:
        if sc is None:
            sc_use = DepositScene(kind="none", lobes=[], opacity=0.0)
        else:
            sc_use = sc
        g = evaluate_geometry(land, sc_use)
        img_clean, ppu, ey = render_analytic_2d_panel(land, sc_use, g, apply_optics=False)
        img_deg, _, _ = render_analytic_2d_panel(
            land, sc_use, g, apply_optics=True, blur_sigma_px=1.6, glare_strength=0.35, contrast_keep=0.75
        )
        w_det_clean = float(np.mean(detect_2d_lower_boundary(img_clean, ey, ppu)))
        w_det_deg = float(np.mean(detect_2d_lower_boundary(img_deg, ey, ppu)))
        if name == "clean_ref":
            w_clean = w_det_clean
        rows.append({
            "case": name,
            "geom_delta_w_um": round(g.delta_w_geom_continuous_um, 2),
            "pixel_det_clean_um": round(w_det_clean, 2),
            "pixel_det_bias_vs_clean_um": round(w_det_clean - (w_clean or 0.0), 2),
            "pixel_det_degraded_um": round(w_det_deg, 2),
            "pixel_det_degraded_bias_um": round(w_det_deg - (w_clean or 0.0), 2),
        })
    return {"cases": rows}


def overlay_deposit_on_real_patch(
    patch_rgb: np.ndarray, edge_row_px: float, um_per_px: float, scene: DepositScene, land: WearLand
) -> np.ndarray:
    """Apply a clearly synthetic deposit overlay onto a real ExtraDrey flank patch."""
    out = patch_rgb.astype(np.float32).copy()
    h, w = out.shape[:2]
    px_per_um = 1.0 / um_per_px
    x_um = np.linspace(0.0, land.zone_b_um, w)
    y_um = (np.arange(h, dtype=np.float32)[:, None] - edge_row_px) / px_per_um

    dep_alpha = np.zeros((h, w), dtype=np.float32)
    for lobe in scene.lobes:
        lo_x = np.interp(x_um, land.grid(), lobe.y_lo_offset)
        hi_x = np.interp(x_um, land.grid(), lobe.y_hi_offset)
        act_x = np.interp(x_um, land.grid(), lobe.active.astype(float)) > 0.5
        mask = act_x[None, :] & (y_um >= lo_x[None, :]) & (y_um <= hi_x[None, :])
        dep_alpha[mask] = np.maximum(dep_alpha[mask], float(lobe.opacity) * 0.72)

    dep_color = np.array([220.0, 95.0, 45.0], dtype=np.float32)  # distinct copper-red tint for clear overlay visibility
    a = dep_alpha[..., None]
    out = out * (1.0 - a) + dep_color * a
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# Provisional stress-test grid & Monte Carlo draw generation
# ---------------------------------------------------------------------------
def run_stress_test_grid(seed: int = DEFAULT_SEED, n_draws_per_cell: int = 20) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Explore the provisional stress-test grid over wear, displacement, coverage, reg, noise."""
    rng = np.random.default_rng(seed)
    w_vals = [50.0, 150.0, 250.0, 350.0, 450.0]
    disp_vals = [-100.0, -50.0, -25.0, 0.0, 25.0, 50.0, 100.0]
    cov_vals = [0.0, 0.15, 0.30, 0.45, 0.60]
    reg_vals = [0.0, 5.0, 10.0, 20.0]
    noise_vals = [2.0, 5.0, 10.0, 20.0]

    # Factor-of-interest Slice 1: coverage x displacement (holding W=250, reg=5, noise=5)
    rows = []
    for cov in cov_vals:
        for disp in disp_vals:
            for k in range(n_draws_per_cell):
                land = WearLand(w_true_um=250.0, zone_b_um=ZONE_B_LENGTH_UM, geom_type="uniform")
                if cov == 0.0 or disp == 0.0:
                    scene = DepositScene(kind="none", lobes=[], opacity=0.0)
                elif disp > 0:
                    scene = make_morphology_scene(
                        land, "protruding_bue", width_um=cov * ZONE_B_LENGTH_UM, height_um=abs(disp),
                        center_frac=float(rng.uniform(0.32, 0.68)), opacity=1.0, shape="rect"
                    )
                else:
                    scene = make_morphology_scene(
                        land, "boundary_masking_bul", width_um=cov * ZONE_B_LENGTH_UM, height_um=abs(disp),
                        center_frac=float(rng.uniform(0.32, 0.68)), opacity=1.0, shape="rect"
                    )
                geom = evaluate_geometry(land, scene)
                opt = OpticalParams(
                    reg_err_um=5.0, scale_err_frac=float(rng.uniform(-0.005, 0.005)),
                    noise_sd_um=5.0, blur_sigma_um=2.0, glare_frac=0.05, contrast_loss_frac=0.10,
                )
                obs = apply_optical_metrology(land, geom, opt, rng)
                rows.append({
                    "slice": "cov_x_disp",
                    "w_true_um": 250.0,
                    "coverage_frac": cov,
                    "displacement_um": disp,
                    "reg_err_um": 5.0,
                    "noise_sd_um": 5.0,
                    "delta_w_geom_um": geom.delta_w_geom_station_um,
                    "delta_w_obs_um": obs["delta_w_obs_um"],
                    "n_missing": obs["n_missing_stations"],
                    "decision_flip_300": obs["decision_flip_300"],
                })

    # Slice 2: noise_sd x reg_err (mixed deposit coverage=0.30, disp=+/-50 um)
    for reg in reg_vals:
        for nsd in noise_vals:
            for k in range(n_draws_per_cell * 2):
                w_true = float(rng.uniform(50.0, 450.0))
                disp = float(rng.choice([-50.0, 50.0]))
                land = WearLand(w_true_um=w_true, zone_b_um=ZONE_B_LENGTH_UM, geom_type="uniform")
                kind = "protruding_bue" if disp > 0 else "boundary_masking_bul"
                scene = make_morphology_scene(
                    land, kind, width_um=300.0, height_um=abs(disp),
                    center_frac=float(rng.uniform(0.30, 0.70)), opacity=0.92, shape="organic",
                )
                geom = evaluate_geometry(land, scene)
                opt = OpticalParams(
                    reg_err_um=reg, scale_err_frac=float(rng.uniform(-0.01, 0.01)),
                    noise_sd_um=nsd, blur_sigma_um=3.0, glare_frac=0.08, contrast_loss_frac=0.15,
                )
                obs = apply_optical_metrology(land, geom, opt, rng)
                rows.append({
                    "slice": "reg_x_noise",
                    "w_true_um": w_true,
                    "coverage_frac": 0.30,
                    "displacement_um": disp,
                    "reg_err_um": reg,
                    "noise_sd_um": nsd,
                    "delta_w_geom_um": geom.delta_w_geom_station_um,
                    "delta_w_obs_um": obs["delta_w_obs_um"],
                    "n_missing": obs["n_missing_stations"],
                    "decision_flip_300": obs["decision_flip_300"],
                })

    # Slice 3: reference wear W_true sweep (showing scale error & 0.30 mm flip zone)
    for w_true in w_vals:
        for disp in [-60.0, -30.0, 0.0, 30.0, 60.0]:
            for k in range(n_draws_per_cell):
                land = WearLand(w_true_um=w_true, zone_b_um=ZONE_B_LENGTH_UM, geom_type="uniform")
                if disp == 0.0:
                    scene = DepositScene(kind="none", lobes=[], opacity=0.0)
                else:
                    kind = "protruding_bue" if disp > 0 else "boundary_masking_bul"
                    scene = make_morphology_scene(
                        land, kind, width_um=350.0, height_um=abs(disp),
                        center_frac=0.5, opacity=0.95, shape="organic",
                    )
                geom = evaluate_geometry(land, scene)
                opt = OpticalParams(
                    reg_err_um=6.0, scale_err_frac=float(rng.uniform(-0.015, 0.015)),
                    noise_sd_um=6.0, blur_sigma_um=2.0, glare_frac=0.06, contrast_loss_frac=0.12,
                )
                obs = apply_optical_metrology(land, geom, opt, rng)
                rows.append({
                    "slice": "wtrue_x_disp",
                    "w_true_um": w_true,
                    "coverage_frac": 0.35 if disp != 0 else 0.0,
                    "displacement_um": disp,
                    "reg_err_um": 6.0,
                    "noise_sd_um": 6.0,
                    "delta_w_geom_um": geom.delta_w_geom_station_um,
                    "delta_w_obs_um": obs["delta_w_obs_um"],
                    "n_missing": obs["n_missing_stations"],
                    "decision_flip_300": obs["decision_flip_300"],
                })

    df = pd.DataFrame(rows)
    valid = df["delta_w_obs_um"].dropna()
    summary = {
        "n_synthetic_draws": int(len(df)),
        "slices": {s: int((df["slice"] == s).sum()) for s in df["slice"].unique()},
        "overall_mean_delta_w_obs_um": round(float(valid.mean()), 3),
        "overall_mae_delta_w_obs_um": round(float(valid.abs().mean()), 3),
        "overall_sd_delta_w_obs_um": round(float(valid.std(ddof=1)), 3),
        "overall_exceed_15um_frac": round(float((valid.abs() > 15.0).mean()), 4),
        "overall_exceed_30um_frac": round(float((valid.abs() > 30.0).mean()), 4),
        "mean_missing_stations": round(float(df["n_missing"].mean()), 3),
        "decision_flip_300_rate": round(float(df["decision_flip_300"].dropna().mean()), 4),
        "zero_deposit_check_mean_obs_um": round(
            float(df.loc[df["coverage_frac"] == 0.0, "delta_w_obs_um"].mean()), 3
        ),
        "zero_deposit_check_sd_obs_um": round(
            float(df.loc[df["coverage_frac"] == 0.0, "delta_w_obs_um"].std(ddof=1)), 3
        ),
    }
    return df, summary


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
def plot_deposit_gallery(manifest: List[Dict[str, Any]]) -> None:
    """Create 2x4 gallery: all 7 morphologies on analytic land + 1 real ExtraDrey overlay."""
    fig, axes = plt.subplots(2, 4, figsize=(15.5, 7.6), dpi=180)
    fig.patch.set_facecolor("white")
    land = WearLand(w_true_um=190.0, zone_b_um=1000.0, geom_type="uniform")
    titles = {
        "interior": "1. Interior deposit\n(no boundary contact)",
        "boundary_intersecting": "2. Boundary-intersecting\n(straddles $q_j$)",
        "protruding_bue": "3. Protruding (BUE-like)\n(+$\\Delta W$ past $q_j$)",
        "boundary_masking_bul": "4. Boundary-masking (BUL)\n($-\\Delta W$ inside $q_j$)",
        "thin_transfer": "5. Thin transfer layer\n(semi-transparent, loss)",
        "irregular_multipatch": "6. Irregular multi-patch\n(mixed local shifts)",
        "edge_localised_pj": "7. Edge-localised ($p_j$)\n(occludes datum $p_j$)",
    }

    rng = np.random.default_rng(DEFAULT_SEED)
    for ax, kind in zip(axes.ravel()[:7], MORPHOLOGY_TYPES):
        scene = make_morphology_scene(
            land, kind, width_um=360.0, height_um=62.0, center_frac=0.5, rng=rng,
            signed_shift=62.0 if kind == "edge_localised_pj" else None,
        )
        g = evaluate_geometry(land, scene)
        img, ppu, ey = render_analytic_2d_panel(
            land, scene, g, apply_optics=(kind == "thin_transfer"),
            blur_sigma_px=1.0 if kind == "thin_transfer" else 0.0,
            glare_strength=0.22 if kind == "thin_transfer" else 0.0,
            contrast_keep=0.80 if kind == "thin_transfer" else 1.0,
        )
        ax.imshow(img)
        xs = np.linspace(0, img.shape[1] - 1, land.n_grid)
        ax.plot(xs, ey + g.p_true * ppu, color="#22d3ee", lw=1.2, ls="--", label="Latent $p_j$")
        ax.plot(xs, ey + g.q_true * ppu, color="#4ade80", lw=1.4, ls="--", label="Latent $q_j$")
        ax.plot(xs, ey + g.q_geom * ppu, color="#facc15", lw=1.3, label="Apparent $q_j$")
        if kind == "edge_localised_pj":
            ax.plot(xs, ey + g.p_geom * ppu, color="#fb7185", lw=1.4, label="Apparent $p_j$")
        ax.set_title(titles[kind], fontsize=9.2, fontweight="bold", pad=6)
        ax.text(
            0.03, 0.05,
            f"A={g.total_deposit_area_um2/1e3:.1f}k $\\mu m^2$  |  $\\Delta W$={g.delta_w_geom_continuous_um:+.1f} $\\mu m$",
            transform=ax.transAxes, fontsize=7.6, color="white",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#0f172a", alpha=0.82, edgecolor="none"),
        )
        ax.set_xticks([])
        ax.set_yticks([])

    # Panel 8: Real ExtraDrey flank patch (CT019 test split) with clearly labelled SYNTHETIC OVERLAY
    ax = axes.ravel()[7]
    pick = next((r for r in manifest if r["parent_tool"] == "CT019" and r["time_s"] == 180), manifest[-1] if manifest else None)
    if pick is not None and (ASSETS_DIR / pick["filename"]).exists():
        raw_bgr = cv2.imread(str(ASSETS_DIR / pick["filename"]))
        um_per_px = float(pick["approx_um_per_px_saved"] or 2.0)
        patch_rgb, edge_row = _extract_rotated_flank_patch(raw_bgr, um_per_px=um_per_px)
        land_r = WearLand(w_true_um=165.0, zone_b_um=patch_rgb.shape[1] * um_per_px, geom_type="uniform")
        scene_r = make_morphology_scene(land_r, "protruding_bue", width_um=320.0, height_um=68.0, center_frac=0.52)
        over = overlay_deposit_on_real_patch(patch_rgb, edge_row, um_per_px, scene_r, land_r)
        ax.imshow(over)
        # Draw 100 um scale bar
        sb_px = 100.0 / um_per_px
        ax.plot([over.shape[1] - sb_px - 16, over.shape[1] - 16], [over.shape[0] - 16, over.shape[0] - 16],
                color="#38bdf8", lw=3.0)
        ax.text(over.shape[1] - sb_px / 2 - 16, over.shape[0] - 24, "100 $\\mu m$",
                color="white", fontsize=7.0, ha="center",
                bbox=dict(boxstyle="square,pad=0.1", facecolor="black", alpha=0.6, edgecolor="none"))
        ax.set_title("8. Real ExtraDrey (CT019, 180 s)\n+ SYNTHETIC OVERLAY", fontsize=9.0, fontweight="bold", color="#b91c1c", pad=6)
        ax.text(
            0.03, 0.05, "SYNTHETIC OVERLAY — NOT real deposit pair",
            transform=ax.transAxes, fontsize=6.9, color="#fef08a", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#7f1d1d", alpha=0.88, edgecolor="none"),
        )
    else:
        ax.text(0.5, 0.5, "ExtraDrey patch unavailable", ha="center", va="center")
    ax.set_xticks([])
    ax.set_yticks([])

    # Shared legend
    handles = [
        plt.Line2D([0], [0], color="#22d3ee", lw=1.6, ls="--", label="Latent edge $p_j$"),
        plt.Line2D([0], [0], color="#4ade80", lw=1.6, ls="--", label="Latent boundary $q_j$"),
        plt.Line2D([0], [0], color="#facc15", lw=1.8, label="Apparent boundary $q_j^{\\mathrm{geom}}$"),
        plt.Line2D([0], [0], color="#fb7185", lw=1.8, label="Apparent edge $p_j^{\\mathrm{geom}}$"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=True, fontsize=8.8, bbox_to_anchor=(0.5, 0.01))
    fig.suptitle(
        "E08 Deposit Interference Morphology Gallery (Analytic Geometry & Real ExtraDrey Flank Substrate)\n"
        "All deposit overlays are synthetic geometric stress-test constructs — NOT real paired before/after images",
        fontsize=11.5, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0.05, 1, 0.93])
    fig.savefig(FIGURES_DIR / "e08_deposit_gallery.png", dpi=180)
    fig.savefig(FIGURES_DIR / "e08_deposit_gallery.svg")
    plt.close(fig)


def plot_stress_grid_heatmap(df: pd.DataFrame) -> None:
    """Two-panel heatmap of E08 provisional stress-test grid."""
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.2), dpi=180)

    # Panel A: mean observed Delta_W across coverage x displacement
    s1 = df[df["slice"] == "cov_x_disp"]
    piv1 = s1.pivot_table(index="coverage_frac", columns="displacement_um", values="delta_w_obs_um", aggfunc="mean")
    im1 = axes[0].imshow(piv1.values, cmap="RdBu_r", vmin=-65, vmax=65, aspect="auto", origin="lower")
    axes[0].set_xticks(range(len(piv1.columns)))
    axes[0].set_xticklabels([f"{c:+.0f}" for c in piv1.columns], fontsize=8.5)
    axes[0].set_yticks(range(len(piv1.index)))
    axes[0].set_yticklabels([f"{r*100:.0f}%" for r in piv1.index], fontsize=8.5)
    axes[0].set_xlabel("Boundary displacement $\\delta_b$ ($\\mu m$, provisional range)", fontsize=9.5)
    axes[0].set_ylabel("Deposit coverage fraction (provisional range)", fontsize=9.5)
    axes[0].set_title("A. Mean observed $\\Delta W_{\\mathrm{obs}}$ ($\\mu m$)\n($W_{\\mathrm{true}}=250\\,\\mu m$, reg=5 $\\mu m$, noise=5 $\\mu m$)", fontsize=10, fontweight="bold")
    for i in range(piv1.shape[0]):
        for j in range(piv1.shape[1]):
            v = piv1.values[i, j]
            axes[0].text(j, i, f"{v:+.0f}", ha="center", va="center", fontsize=7.6,
                         color="white" if abs(v) > 32 else "#111827")
    cbar1 = fig.colorbar(im1, ax=axes[0], shrink=0.9)
    cbar1.set_label("$\\Delta W_{\\mathrm{obs}}$ ($\\mu m$)", fontsize=9)

    # Panel B: exceedance P(|Delta_W| > 15 um) across reg_err x noise_sd
    s2 = df[df["slice"] == "reg_x_noise"].copy()
    s2["exceed15"] = (s2["delta_w_obs_um"].abs() > 15.0).astype(float)
    piv2 = s2.pivot_table(index="noise_sd_um", columns="reg_err_um", values="exceed15", aggfunc="mean")
    im2 = axes[1].imshow(piv2.values * 100.0, cmap="YlOrRd", vmin=0, vmax=100, aspect="auto", origin="lower")
    axes[1].set_xticks(range(len(piv2.columns)))
    axes[1].set_xticklabels([f"{c:.0f}" for c in piv2.columns], fontsize=8.5)
    axes[1].set_yticks(range(len(piv2.index)))
    axes[1].set_yticklabels([f"{r:.0f}" for r in piv2.index], fontsize=8.5)
    axes[1].set_xlabel("Registration error SD ($\\mu m$, provisional range)", fontsize=9.5)
    axes[1].set_ylabel("Measurement noise SD ($\\mu m$, provisional range)", fontsize=9.5)
    axes[1].set_title("B. Fraction with $|\\Delta W_{\\mathrm{obs}}| > 15\\,\\mu m$ (%)\n(30% coverage, $\\pm 50\\,\\mu m$ mixed deposit)", fontsize=10, fontweight="bold")
    for i in range(piv2.shape[0]):
        for j in range(piv2.shape[1]):
            v = piv2.values[i, j] * 100.0
            axes[1].text(j, i, f"{v:.0f}%", ha="center", va="center", fontsize=8.0,
                         color="white" if v > 55 else "#111827")
    cbar2 = fig.colorbar(im2, ax=axes[1], shrink=0.9)
    cbar2.set_label("P($|\\Delta W| > 15\\,\\mu m$) [%]", fontsize=9)

    fig.suptitle(
        "E08 Provisional Stress-Test Grid: Deposit Bias & Optical/Metrological Error\n"
        "(Provisional stress-test ranges — NOT measured population distributions)",
        fontsize=11.5, fontweight="bold", y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(FIGURES_DIR / "e08_stress_grid_heatmap.png", dpi=180)
    fig.savefig(FIGURES_DIR / "e08_stress_grid_heatmap.svg")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def run_e08(seed: int = DEFAULT_SEED) -> Dict[str, Any]:
    t0 = time.perf_counter()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    manifest = load_extradrey_manifest()
    split_check = verify_extradrey_split_isolation(manifest)
    analytic_check = validate_analytic_rectangles()
    optical_2d_check = run_2d_optical_check()
    df_grid, grid_summary = run_stress_test_grid(seed=seed, n_draws_per_cell=20)

    # Also summarize the 7 canonical morphologies at equal typical scale
    land_ref = WearLand(w_true_um=200.0, zone_b_um=ZONE_B_LENGTH_UM, geom_type="uniform")
    rng = np.random.default_rng(seed + 1)
    morph_table = []
    for kind in MORPHOLOGY_TYPES:
        sc = make_morphology_scene(
            land_ref, kind, width_um=350.0, height_um=60.0, rng=rng,
            signed_shift=60.0 if kind == "edge_localised_pj" else None,
        )
        g = evaluate_geometry(land_ref, sc)
        morph_table.append({
            "morphology": kind,
            "location_class": g.location_class,
            "total_area_um2": round(g.total_deposit_area_um2, 1),
            "area_fraction": round(g.deposit_area_fraction, 4),
            "qj_contact_len_um": round(g.qj_contact_length_um, 1),
            "pj_contact_len_um": round(g.pj_contact_length_um, 1),
            "n_obscured_stations": g.n_obscured_stations,
            "delta_w_geom_continuous_um": round(g.delta_w_geom_continuous_um, 3),
            "delta_w_geom_station11_um": round(g.delta_w_geom_station_um, 3),
            "opacity": round(g.mean_opacity, 2),
        })

    # Save CSV + JSON + figures
    df_grid.to_csv(RESULTS_DIR / "e08_synthetic_draws.csv", index=False)
    plot_deposit_gallery(manifest)
    plot_stress_grid_heatmap(df_grid)

    elapsed = time.perf_counter() - t0
    out = {
        "experiment": "E08_physics_informed_deposit_interference_sim",
        "seed": seed,
        "runtime_s": round(elapsed, 3),
        "provisional_stress_ranges": PROVISIONAL_STRESS_RANGES,
        "data_provenance_counts": {
            "independent_real_extradrey_base_images": split_check["n_independent_base_images"],
            "independent_real_parent_tools": split_check["n_parent_tools"],
            "extradrey_split_tools": split_check["split_tools"],
            "synthetic_grid_draws": grid_summary["n_synthetic_draws"],
            "synthetic_morphology_gallery_draws": len(MORPHOLOGY_TYPES) + 1,
        },
        "extradrey_split_isolation": split_check,
        "analytic_rectangle_validation": analytic_check,
        "canonical_morphology_table": morph_table,
        "optical_2d_render_check": optical_2d_check,
        "stress_grid_summary": grid_summary,
    }
    (RESULTS_DIR / "e08_interference_sim.json").write_text(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    res = run_e08()
    print(json.dumps(res["stress_grid_summary"], indent=2))
    print("Analytic pass:", res["analytic_rectangle_validation"]["all_continuous_pass"])
    print("Runtime (s):", res["runtime_s"])
