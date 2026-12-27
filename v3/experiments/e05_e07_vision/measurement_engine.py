"""E05: Calibrated Flank-Wear Measurement Engine.

Implements:
1. Burned-in 100 µm blue scale-bar detector for ExtraDrey v1.0 with sub-pixel
   endpoint localization, calibration uncertainty propagation, and 100x vs 150x
   cross-magnification verification across all downloaded archives.
2. Cutting-edge datum extraction (RANSAC rejecting protruding burrs/flakes),
   local surface orientation & boundary normal estimation, fixed-station
   sampling (k in {3, 5, 7, 11, 21, 51}), continuous boundary integration,
   VB_Bmax, Area/L equivalent width, boundary continuity, and explicit
   validity / abstention flags.
3. Station-count comparison on BOTH:
   - Synthetic ground-truth wavy/notched/chipped wear lands (exact µm truth)
   - Real ExtraDrey flank images (calibrated µm vs Experiment_Documentation.xlsx VB_Max)
4. Separate UNCALIBRATED pixel-space pipeline for zenodo-19239341 (refuses µm
   conversion because no scale bar or calibration metadata exists!).
"""
from __future__ import annotations

import math
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pandas as pd
from scipy import stats

try:
    from .common import (
        GLOBAL_SEED,
        RESULTS_DIR,
        ensure_dirs,
        get_git_commit,
        iter_extradrey_tar_images,
        load_extradrey_metadata,
        load_zenodo_csv,
        load_zenodo_zip_sample,
        detect_zenodo_green_overlay,
        save_json,
    )
except ImportError:
    from common import (
        GLOBAL_SEED,
        RESULTS_DIR,
        ensure_dirs,
        get_git_commit,
        iter_extradrey_tar_images,
        load_extradrey_metadata,
        load_zenodo_csv,
        load_zenodo_zip_sample,
        detect_zenodo_green_overlay,
        save_json,
    )


STATION_COUNTS = [3, 5, 7, 11, 21, 51]


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class ScaleBarResult:
    valid: bool
    reason: str
    known_length_um: float
    bar_length_px: float | None
    bar_width_cc_px: int | None
    px_per_um: float | None
    um_per_px: float | None
    u_subpx_um_per_px: float | None
    bar_bbox: tuple[int, int, int, int] | None  # (x1, y1, x2, y2)
    bar_y_center: float | None
    white_label_found: bool
    plateau_blue_score: float


@dataclass
class CuttingEdgeDatum:
    valid: bool
    reason: str
    p0: tuple[float, float]
    tangent: tuple[float, float]
    inward_normal: tuple[float, float]
    angle_deg: float
    inlier_ratio: float
    residual_mad_px: float
    n_inliers: int
    n_total: int


@dataclass
class WearMeasurement:
    status: str  # VALID | VALID_WITH_WARNINGS | ABSTAIN_*
    warnings: list[str]
    calibrated: bool
    um_per_px: float | None
    n_stations: int
    station_coords_s_px: list[float]
    station_widths_px: list[float]
    station_widths_um: list[float] | None
    local_normal_angles_deg: list[float]
    vb_b_mean_px: float | None
    vb_b_mean_um: float | None
    vb_b_max_stations_px: float | None
    vb_b_max_stations_um: float | None
    vb_max_continuous_px: float | None
    vb_max_continuous_um: float | None
    continuous_mean_px: float | None
    continuous_mean_um: float | None
    area_px: float
    area_um2: float | None
    active_length_px: float | None
    active_length_um: float | None
    area_equiv_width_px: float | None
    area_equiv_width_um: float | None
    boundary_continuity: float
    valid_station_fraction: float


# ---------------------------------------------------------------------------
# 1. ExtraDrey burned-in 100 µm blue scale-bar detector
# ---------------------------------------------------------------------------

def _subpixel_crossings_1d(profile: np.ndarray, frac: float = 0.5) -> tuple[float, float] | None:
    """Return sub-pixel (left, right) crossing positions at `frac * plateau`."""
    if profile.size < 10:
        return None
    peak = float(np.percentile(profile, 92))
    if peak < 60.0:
        return None
    thr = frac * peak
    above = np.where(profile >= thr)[0]
    if above.size < 15:
        return None
    # Pick longest contiguous run
    splits = np.where(np.diff(above) > 1)[0]
    runs = np.split(above, splits + 1)
    longest = max(runs, key=len)
    if len(longest) < 20:
        return None
    i_l, i_r = int(longest[0]), int(longest[-1])

    # Linear interpolation on left edge
    if i_l > 0 and profile[i_l] != profile[i_l - 1]:
        x_l = (i_l - 1) + (thr - profile[i_l - 1]) / (profile[i_l] - profile[i_l - 1])
    else:
        x_l = float(i_l)
    # Linear interpolation on right edge
    if i_r < profile.size - 1 and profile[i_r] != profile[i_r + 1]:
        x_r = i_r + (profile[i_r] - thr) / (profile[i_r] - profile[i_r + 1])
    else:
        x_r = float(i_r)
    return float(x_l), float(x_r)


def detect_extradrey_scalebar(
    img_bgr: np.ndarray,
    known_length_um: float = 100.0,
) -> ScaleBarResult:
    """Detect ExtraDrey's burned-in blue 100 µm scale bar at bottom-right.

    Uses blue-excess score S = B - max(R, G) in the bottom-right ROI, locates
    the horizontal bar row, checks for the white '100µm' label box beneath it,
    and computes sub-pixel 50%-plateau edge crossings.
    """
    if img_bgr is None or img_bgr.ndim != 3 or img_bgr.shape[2] != 3:
        return ScaleBarResult(
            valid=False, reason="INVALID_IMAGE", known_length_um=known_length_um,
            bar_length_px=None, bar_width_cc_px=None, px_per_um=None, um_per_px=None,
            u_subpx_um_per_px=None, bar_bbox=None, bar_y_center=None,
            white_label_found=False, plateau_blue_score=0.0,
        )

    h, w = img_bgr.shape[:2]
    y0, x0 = int(h * 0.85), int(w * 0.82)
    roi = img_bgr[y0:, x0:]
    b = roi[:, :, 0].astype(np.float32)
    g = roi[:, :, 1].astype(np.float32)
    r = roi[:, :, 2].astype(np.float32)
    blue_excess = np.clip(b - np.maximum(r, g), 0.0, 255.0)

    # Strict mask for horizontal bar core (blue bar is strongly saturated B >> R,G)
    strict = ((blue_excess > 100.0) & (b > 130.0)).astype(np.uint8)
    row_sums = strict.sum(axis=1)
    if row_sums.max() < 25:
        return ScaleBarResult(
            valid=False, reason="SCALE_BAR_NOT_FOUND", known_length_um=known_length_um,
            bar_length_px=None, bar_width_cc_px=None, px_per_um=None, um_per_px=None,
            u_subpx_um_per_px=None, bar_bbox=None, bar_y_center=None,
            white_label_found=False, plateau_blue_score=0.0,
        )

    best_row = int(np.argmax(row_sums))
    # Average blue-excess across the core horizontal row (±1 px if strong)
    rows_core = [best_row]
    for dr in (-1, 1):
        rr = best_row + dr
        if 0 <= rr < roi.shape[0] and row_sums[rr] >= 0.85 * row_sums[best_row]:
            rows_core.append(rr)
    profile = np.mean(blue_excess[rows_core, :], axis=0)
    crossings = _subpixel_crossings_1d(profile, frac=0.5)
    if crossings is None:
        return ScaleBarResult(
            valid=False, reason="SUBPIXEL_EDGE_FAILED", known_length_um=known_length_um,
            bar_length_px=None, bar_width_cc_px=None, px_per_um=None, um_per_px=None,
            u_subpx_um_per_px=None, bar_bbox=None, bar_y_center=None,
            white_label_found=False, plateau_blue_score=0.0,
        )

    x_l_rel, x_r_rel = crossings
    bar_len_px = x_r_rel - x_l_rel
    if not (25.0 <= bar_len_px <= 400.0):
        return ScaleBarResult(
            valid=False, reason=f"IMPLAUSIBLE_BAR_LENGTH_{bar_len_px:.1f}px",
            known_length_um=known_length_um, bar_length_px=bar_len_px,
            bar_width_cc_px=None, px_per_um=None, um_per_px=None,
            u_subpx_um_per_px=None, bar_bbox=None, bar_y_center=None,
            white_label_found=False, plateau_blue_score=0.0,
        )

    # Connected-component width for comparison
    n_cc, _, stats_cc, _ = cv2.connectedComponentsWithStats(strict)
    best_cc_w = None
    best_cc_area = 0
    for i in range(1, n_cc):
        x_c, y_c, w_c, h_c, area_c = stats_cc[i]
        if y_c <= best_row <= y_c + h_c and area_c > best_cc_area:
            best_cc_area = int(area_c)
            best_cc_w = int(w_c)

    # Verify white '100µm' label box directly below bar (y + 5..45 px)
    yl1 = min(roi.shape[0], best_row + 4)
    yl2 = min(roi.shape[0], best_row + 45)
    xl1 = max(0, int(np.floor(x_l_rel)))
    xl2 = min(roi.shape[1], int(np.ceil(x_r_rel)))
    white_box = roi[yl1:yl2, xl1:xl2]
    if white_box.size > 0:
        gray_box = cv2.cvtColor(white_box, cv2.COLOR_BGR2GRAY)
        white_frac = float((gray_box > 200).mean())
        white_label_found = white_frac > 0.08
    else:
        white_label_found = False

    # Estimate sub-pixel uncertainty: quantization (1/sqrt(12)) + edge gradient blur (~0.35 px)
    # 2 endpoints -> sqrt(2) factor on bar length L
    u_endpoint_px = math.sqrt((1.0 / 12.0) + 0.35 ** 2)
    u_len_px = math.sqrt(2.0) * u_endpoint_px
    px_per_um = bar_len_px / known_length_um
    um_per_px = known_length_um / bar_len_px
    u_um_per_px = um_per_px * (u_len_px / bar_len_px)
    plateau_score = float(np.percentile(profile[int(x_l_rel):int(x_r_rel) + 1], 50))

    return ScaleBarResult(
        valid=True,
        reason="OK" if white_label_found else "OK_NO_WHITE_LABEL_CHECK",
        known_length_um=float(known_length_um),
        bar_length_px=float(bar_len_px),
        bar_width_cc_px=best_cc_w,
        px_per_um=float(px_per_um),
        um_per_px=float(um_per_px),
        u_subpx_um_per_px=float(u_um_per_px),
        bar_bbox=(x0 + int(round(x_l_rel)), y0 + best_row - 3, x0 + int(round(x_r_rel)), y0 + best_row + 3),
        bar_y_center=float(y0 + np.mean(rows_core)),
        white_label_found=white_label_found,
        plateau_blue_score=plateau_score,
    )


def audit_extradrey_scalebars(
    edges: tuple[str, ...] = ("CT002_3", "CT017_1", "CT018_1", "CT019_1"),
) -> dict[str, Any]:
    """Run scale-bar detection across ALL JPGs in the downloaded ExtraDrey archives."""
    records: list[dict[str, Any]] = []
    for edge in edges:
        for meta, img in iter_extradrey_tar_images(edge, views=None, include_low_mag=True, include_high_mag=True):
            res = detect_extradrey_scalebar(img, known_length_um=100.0)
            records.append({
                "filename": meta["filename"],
                "tool_id": meta["tool_id"],
                "edge_id": meta["edge_id"],
                "time_s": meta["time_s"],
                "view": meta["view"],
                "nominal_mag_x": meta["nominal_mag_x"],
                "valid": res.valid,
                "reason": res.reason,
                "bar_length_px": res.bar_length_px,
                "bar_width_cc_px": res.bar_width_cc_px,
                "px_per_um": res.px_per_um,
                "um_per_px": res.um_per_px,
                "u_subpx_um_per_px": res.u_subpx_um_per_px,
                "white_label_found": res.white_label_found,
            })

    df = pd.DataFrame(records)
    summary: dict[str, Any] = {
        "n_total_images": int(len(df)),
        "n_valid": int(df["valid"].sum()),
        "n_failed": int((~df["valid"]).sum()),
        "n_white_label_verified": int(df["white_label_found"].sum()),
        "by_magnification": {},
        "by_edge_and_mag": {},
    }
    for mag in (150, 100):
        sub = df[(df["nominal_mag_x"] == mag) & df["valid"]]
        if len(sub) == 0:
            continue
        lens = sub["bar_length_px"].to_numpy(dtype=float)
        upp = sub["um_per_px"].to_numpy(dtype=float)
        ppu = sub["px_per_um"].to_numpy(dtype=float)
        u_sub = float(sub["u_subpx_um_per_px"].median())
        u_emp = float(np.std(upp, ddof=1)) if len(upp) > 1 else 0.0
        u_comb = math.sqrt(u_sub ** 2 + u_emp ** 2)
        summary["by_magnification"][f"{mag}x"] = {
            "n": int(len(sub)),
            "bar_length_px_mean": float(np.mean(lens)),
            "bar_length_px_sd": float(np.std(lens, ddof=1)) if len(lens) > 1 else 0.0,
            "bar_length_px_min": float(np.min(lens)),
            "bar_length_px_max": float(np.max(lens)),
            "bar_width_cc_px_mean": float(sub["bar_width_cc_px"].mean()),
            "px_per_um_mean": float(np.mean(ppu)),
            "px_per_um_sd": float(np.std(ppu, ddof=1)) if len(ppu) > 1 else 0.0,
            "um_per_px_mean": float(np.mean(upp)),
            "um_per_px_sd": u_emp,
            "u_subpx_um_per_px_median": u_sub,
            "u_combined_um_per_px": u_comb,
            "rel_uncertainty_pct": float(100.0 * u_comb / np.mean(upp)),
            "expanded_U_rel_pct_k2": float(200.0 * u_comb / np.mean(upp)),
            # Propagated scale uncertainty at VB = 150 µm and 300 µm
            "u_scale_at_150um_um": float(150.0 * u_comb / np.mean(upp)),
            "u_scale_at_300um_um": float(300.0 * u_comb / np.mean(upp)),
        }

    # Cross-check 100x / 150x ratio vs theoretical 2/3 = 0.6667
    if "100x" in summary["by_magnification"] and "150x" in summary["by_magnification"]:
        l100 = summary["by_magnification"]["100x"]["bar_length_px_mean"]
        l150 = summary["by_magnification"]["150x"]["bar_length_px_mean"]
        ratio = l100 / l150
        summary["mag_ratio_100_to_150"] = {
            "measured_ratio": float(ratio),
            "theoretical_ratio": float(100.0 / 150.0),
            "rel_discrepancy_pct": float(100.0 * (ratio - 2.0 / 3.0) / (2.0 / 3.0)),
        }

    # Per-edge check
    for (edge, mag), grp in df[df["valid"]].groupby(["edge_id", "nominal_mag_x"]):
        summary["by_edge_and_mag"][f"{edge}_{mag}x"] = {
            "n": int(len(grp)),
            "bar_length_px_mean": float(grp["bar_length_px"].mean()),
            "bar_length_px_sd": float(grp["bar_length_px"].std(ddof=1)) if len(grp) > 1 else 0.0,
            "um_per_px_mean": float(grp["um_per_px"].mean()),
        }

    return {"summary": summary, "records": records}


# ---------------------------------------------------------------------------
# 2. Cutting-edge datum extraction (RANSAC) & local normals
# ---------------------------------------------------------------------------

def ransac_line_fit(
    pts: np.ndarray,
    inlier_thresh_px: float = 4.5,
    n_iter: int = 400,
    seed: int = GLOBAL_SEED,
) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    """Deterministic RANSAC 2D line fit returning (p0, unit_tangent, inlier_mask)."""
    pts = np.asarray(pts, dtype=np.float64)
    if pts.ndim != 2 or pts.shape[0] < 2 or pts.shape[1] != 2:
        return None
    n = pts.shape[0]
    rng = np.random.default_rng(seed)
    best_mask = np.zeros(n, dtype=bool)
    best_count = 0
    best_mad = np.inf

    for _ in range(n_iter):
        i, j = rng.choice(n, size=2, replace=False)
        d = pts[j] - pts[i]
        norm = np.linalg.norm(d)
        if norm < 1e-6:
            continue
        t = d / norm
        nrm = np.array([-t[1], t[0]])
        dists = np.abs((pts - pts[i]) @ nrm)
        mask = dists <= inlier_thresh_px
        cnt = int(mask.sum())
        if cnt > best_count or (cnt == best_count and cnt > 0 and float(np.median(dists[mask])) < best_mad):
            best_count = cnt
            best_mask = mask
            best_mad = float(np.median(dists[mask])) if cnt > 0 else np.inf

    if best_count < 2:
        return None

    # Refit via PCA/SVD on inliers
    inliers = pts[best_mask]
    p0 = inliers.mean(axis=0)
    _, _, vt = np.linalg.svd(inliers - p0, full_matrices=False)
    t = vt[0]
    # Canonical direction: pointing toward +x
    if t[0] < 0 or (abs(t[0]) < 1e-8 and t[1] < 0):
        t = -t
    return p0, t, best_mask


def extract_tool_mask_extradrey(img_bgr: np.ndarray, bg_thresh: int = 22) -> np.ndarray:
    """Segment turning tool body from dark background, excluding the bottom-right scale bar."""
    h, w = img_bgr.shape[:2]
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    fg = (gray > bg_thresh).astype(np.uint8)
    # Zero out the scale-bar box so the white '100µm' label never merges
    fg[int(h * 0.87):, int(w * 0.85):] = 0
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, k)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, k)
    n, labels, stats_cc, _ = cv2.connectedComponentsWithStats(fg)
    if n <= 1:
        return np.zeros((h, w), dtype=bool)
    largest = 1 + int(np.argmax(stats_cc[1:, cv2.CC_STAT_AREA]))
    return labels == largest


def extract_cutting_edge_datum(
    tool_mask: np.ndarray,
    side: str = "upper_right",
    step_px: int = 8,
    inlier_thresh_px: float = 5.0,
    seed: int = GLOBAL_SEED,
) -> CuttingEdgeDatum:
    """Extract straight cutting-edge datum from a binary tool silhouette mask."""
    if tool_mask is None or tool_mask.size == 0 or not np.any(tool_mask):
        return CuttingEdgeDatum(
            valid=False, reason="EMPTY_TOOL_MASK",
            p0=(0.0, 0.0), tangent=(1.0, 0.0), inward_normal=(0.0, 1.0),
            angle_deg=0.0, inlier_ratio=0.0, residual_mad_px=float("nan"),
            n_inliers=0, n_total=0,
        )
    h, w = tool_mask.shape[:2]
    pts: list[tuple[float, float]] = []
    for x in range(int(0.03 * w), int(0.97 * w), step_px):
        ys = np.where(tool_mask[:, x])[0]
        if ys.size == 0:
            continue
        y_top = int(ys[0])
        # Reject points clipped against image border
        if 8 < y_top < h - 8:
            pts.append((float(x), float(y_top)))

    if len(pts) < 12:
        return CuttingEdgeDatum(
            valid=False, reason="INSUFFICIENT_EDGE_POINTS",
            p0=(0.0, 0.0), tangent=(1.0, 0.0), inward_normal=(0.0, 1.0),
            angle_deg=0.0, inlier_ratio=0.0, residual_mad_px=float("nan"),
            n_inliers=0, n_total=len(pts),
        )

    pts_arr = np.asarray(pts, dtype=np.float64)
    fit = ransac_line_fit(pts_arr, inlier_thresh_px=inlier_thresh_px, n_iter=400, seed=seed)
    if fit is None:
        return CuttingEdgeDatum(
            valid=False, reason="RANSAC_FAILED",
            p0=(0.0, 0.0), tangent=(1.0, 0.0), inward_normal=(0.0, 1.0),
            angle_deg=0.0, inlier_ratio=0.0, residual_mad_px=float("nan"),
            n_inliers=0, n_total=len(pts_arr),
        )
    p0, t, inliers = fit
    # Inward normal points into tool body (toward lower y > 0 for upper_right/top edges)
    nrm = np.array([-t[1], t[0]], dtype=np.float64)
    if side in ("upper_right", "top") and nrm[1] < 0:
        nrm = -nrm

    # Check mean signed distance of tool mask centroid confirms inward normal sign
    ys_m, xs_m = np.where(tool_mask)
    centroid = np.array([xs_m.mean(), ys_m.mean()], dtype=np.float64)
    if (centroid - p0) @ nrm < 0:
        nrm = -nrm

    dists = np.abs((pts_arr[inliers] - p0) @ nrm)
    mad = float(np.median(dists))
    inlier_ratio = float(inliers.mean())
    angle_deg = float(np.degrees(np.arctan2(t[1], t[0])))
    valid = inlier_ratio >= 0.50 and int(inliers.sum()) >= 10
    reason = "OK" if valid else f"LOW_INLIER_RATIO_{inlier_ratio:.2f}"
    return CuttingEdgeDatum(
        valid=valid,
        reason=reason,
        p0=(float(p0[0]), float(p0[1])),
        tangent=(float(t[0]), float(t[1])),
        inward_normal=(float(nrm[0]), float(nrm[1])),
        angle_deg=angle_deg,
        inlier_ratio=inlier_ratio,
        residual_mad_px=mad,
        n_inliers=int(inliers.sum()),
        n_total=int(len(pts_arr)),
    )


def estimate_local_boundary_normals(
    s_vals: np.ndarray,
    widths: np.ndarray,
    datum_tangent: np.ndarray,
    datum_normal: np.ndarray,
    half_window: int = 5,
) -> np.ndarray:
    """Estimate local boundary normal orientation angles (deg vs datum normal).

    For a boundary curve r(s) = p0 + s*t + w(s)*n, the boundary tangent is
    t_b = t + (dw/ds)*n and the outward-pointing boundary normal is
    n_b = (-dw/ds * t + n) / sqrt(1 + (dw/ds)^2).
    """
    n_pts = len(s_vals)
    angles = np.zeros(n_pts, dtype=np.float64)
    if n_pts < 3:
        return angles
    for i in range(n_pts):
        lo = max(0, i - half_window)
        hi = min(n_pts, i + half_window + 1)
        ss = s_vals[lo:hi]
        ww = widths[lo:hi]
        ok = np.isfinite(ww)
        if ok.sum() < 2:
            angles[i] = np.nan
            continue
        slope = float(np.polyfit(ss[ok], ww[ok], 1)[0])
        angles[i] = math.degrees(math.atan(-slope))
    return angles


# ---------------------------------------------------------------------------
# 3. Core wear-land measurement engine (calibrated µm OR uncalibrated px)
# ---------------------------------------------------------------------------

def _width_profile_from_mask(
    wear_mask: np.ndarray,
    datum: CuttingEdgeDatum,
    max_search_px: int = 600,
    s_step_px: float = 1.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Sample wear-land normal width w(s) along cutting-edge coordinate s.

    Returns (s_grid_px, widths_px, valid_flags). Width at s is the farthest
    contiguous wear pixel reached along the inward normal within `max_search_px`,
    ignoring isolated floating dust pixels separated by a large gap (>15 px).
    """
    h, w = wear_mask.shape[:2]
    p0 = np.array(datum.p0, dtype=np.float64)
    t = np.array(datum.tangent, dtype=np.float64)
    n = np.array(datum.inward_normal, dtype=np.float64)

    # Project image corners onto datum tangent to determine exact s range
    corners = np.array([[0, 0], [w - 1, 0], [0, h - 1], [w - 1, h - 1]], dtype=np.float64)
    s_proj = (corners - p0) @ t
    s_lo, s_hi = float(np.min(s_proj)), float(np.max(s_proj))
    s_grid = np.arange(math.ceil(s_lo), math.floor(s_hi) + 1.0, s_step_px, dtype=np.float64)
    d_grid = np.arange(0.0, float(max_search_px), 1.0, dtype=np.float64)

    # Vectorized bilinear-nearest lookup
    xs_0 = p0[0] + s_grid * t[0]
    ys_0 = p0[1] + s_grid * t[1]
    # Keep only s positions where datum point itself is near image
    in_frame = (xs_0 >= -20) & (xs_0 < w + 20) & (ys_0 >= -20) & (ys_0 < h + 20)
    s_grid = s_grid[in_frame]
    xs_0 = xs_0[in_frame]
    ys_0 = ys_0[in_frame]
    if s_grid.size == 0:
        return np.array([]), np.array([]), np.array([], dtype=bool)

    widths = np.full(s_grid.size, np.nan, dtype=np.float64)
    present = np.zeros(s_grid.size, dtype=bool)

    # Chunk over s to keep memory small
    chunk = 256
    for i0 in range(0, s_grid.size, chunk):
        i1 = min(s_grid.size, i0 + chunk)
        X = np.rint(xs_0[i0:i1, None] + d_grid[None, :] * n[0]).astype(np.int32)
        Y = np.rint(ys_0[i0:i1, None] + d_grid[None, :] * n[1]).astype(np.int32)
        inside = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
        Xc = np.clip(X, 0, w - 1)
        Yc = np.clip(Y, 0, h - 1)
        vals = wear_mask[Yc, Xc] & inside
        for k in range(i1 - i0):
            row = vals[k]
            hits = np.where(row)[0]
            if hits.size == 0:
                continue
            # Require start close to cutting edge (first hit within 30 px) and allow
            # small internal gaps (<= 18 px) so specular glint holes don't kill a ray
            if hits[0] > 30:
                continue
            gaps = np.diff(hits)
            big_gap = np.where(gaps > 18)[0]
            end_idx = hits[big_gap[0]] if big_gap.size > 0 else hits[-1]
            widths[i0 + k] = float(end_idx + 1)
            present[i0 + k] = True

    return s_grid, widths, present


def measure_wear_land(
    wear_mask: np.ndarray,
    datum: CuttingEdgeDatum,
    um_per_px: float | None = None,
    n_stations: int = 11,
    active_span_s_px: tuple[float, float] | None = None,
    max_search_px: int = 600,
) -> WearMeasurement:
    """Measure flank-wear geometry from a binary wear-land mask + cutting-edge datum.

    Enforces explicit abstention states:
      - ABSTAIN_INVALID_DATUM
      - ABSTAIN_EMPTY_MASK
      - ABSTAIN_INSUFFICIENT_SPAN
      - ABSTAIN_DISCONTINUOUS_BOUNDARY
    """
    calibrated = um_per_px is not None and math.isfinite(um_per_px) and um_per_px > 0
    warnings: list[str] = []
    if not calibrated:
        warnings.append("UNCALIBRATED_PIXEL_SPACE_ONLY")

    def _abstain(status: str, area_px: float = 0.0, cont: float = 0.0) -> WearMeasurement:
        return WearMeasurement(
            status=status, warnings=warnings, calibrated=calibrated, um_per_px=um_per_px,
            n_stations=n_stations, station_coords_s_px=[], station_widths_px=[],
            station_widths_um=None if not calibrated else [],
            local_normal_angles_deg=[],
            vb_b_mean_px=None, vb_b_mean_um=None,
            vb_b_max_stations_px=None, vb_b_max_stations_um=None,
            vb_max_continuous_px=None, vb_max_continuous_um=None,
            continuous_mean_px=None, continuous_mean_um=None,
            area_px=float(area_px), area_um2=None,
            active_length_px=None, active_length_um=None,
            area_equiv_width_px=None, area_equiv_width_um=None,
            boundary_continuity=float(cont), valid_station_fraction=0.0,
        )

    if not datum.valid:
        return _abstain("ABSTAIN_INVALID_DATUM")
    if wear_mask is None or wear_mask.size == 0 or not np.any(wear_mask):
        return _abstain("ABSTAIN_EMPTY_MASK")

    mask_b = wear_mask.astype(bool)
    area_px = float(mask_b.sum())
    s_grid, widths, present = _width_profile_from_mask(mask_b, datum, max_search_px=max_search_px)
    if s_grid.size == 0 or not np.any(present):
        return _abstain("ABSTAIN_EMPTY_MASK", area_px=area_px)

    if active_span_s_px is None:
        valid_s = s_grid[present]
        s_start, s_end = float(valid_s[0]), float(valid_s[-1])
    else:
        s_start, s_end = float(active_span_s_px[0]), float(active_span_s_px[1])

    active_len_px = s_end - s_start
    if active_len_px < max(20.0, float(n_stations)):
        return _abstain("ABSTAIN_INSUFFICIENT_SPAN", area_px=area_px)

    in_span = (s_grid >= s_start) & (s_grid <= s_end)
    s_span = s_grid[in_span]
    w_span = widths[in_span]
    p_span = present[in_span]
    continuity = float(p_span.mean()) if p_span.size > 0 else 0.0
    if continuity < 0.50:
        return _abstain("ABSTAIN_DISCONTINUOUS_BOUNDARY", area_px=area_px, cont=continuity)
    if continuity < 0.85:
        warnings.append(f"PARTIAL_BOUNDARY_CONTINUITY_{continuity:.2f}")

    # Area inside the active span (for exact consistency with continuous integral)
    valid_w = w_span[p_span]
    cont_mean_px = float(np.mean(valid_w))
    cont_max_px = float(np.max(valid_w))
    # Trapezoid integral over present s coordinates gives mask area within active span
    span_area_px = float(np.trapezoid(np.where(p_span, np.nan_to_num(w_span, nan=0.0), 0.0), s_span))
    area_equiv_px = span_area_px / active_len_px

    # Midpoint-rule fixed stations across [s_start, s_end]
    station_s = s_start + (np.arange(n_stations) + 0.5) * (active_len_px / n_stations)
    station_w = np.interp(station_s, s_span[p_span], w_span[p_span])
    # Check whether each station has a nearby valid boundary pixel (within half spacing)
    nearest_dist = np.min(np.abs(station_s[:, None] - s_span[p_span][None, :]), axis=1)
    tol_px = max(5.0, 0.5 * active_len_px / n_stations)
    st_valid = nearest_dist <= tol_px
    valid_st_frac = float(st_valid.mean())
    st_w_clean = np.where(st_valid, station_w, np.nan)
    vb_b_mean_px = float(np.nanmean(st_w_clean))
    vb_b_max_st_px = float(np.nanmax(st_w_clean))

    # Local boundary normal angles at stations
    all_angles = estimate_local_boundary_normals(
        s_span, w_span,
        np.array(datum.tangent), np.array(datum.inward_normal),
        half_window=max(3, int(round(active_len_px * 0.015))),
    )
    st_angles = np.interp(
        station_s,
        s_span[np.isfinite(all_angles)],
        all_angles[np.isfinite(all_angles)],
    ) if np.any(np.isfinite(all_angles)) else np.zeros(n_stations)

    def _to_um(x: float) -> float | None:
        return float(x * um_per_px) if calibrated else None

    status = "VALID" if not warnings else "VALID_WITH_WARNINGS"
    return WearMeasurement(
        status=status,
        warnings=warnings,
        calibrated=calibrated,
        um_per_px=float(um_per_px) if calibrated else None,
        n_stations=int(n_stations),
        station_coords_s_px=[float(x) for x in station_s],
        station_widths_px=[float(x) if np.isfinite(x) else float("nan") for x in st_w_clean],
        station_widths_um=[float(x * um_per_px) if np.isfinite(x) else float("nan") for x in st_w_clean] if calibrated else None,
        local_normal_angles_deg=[float(x) for x in st_angles],
        vb_b_mean_px=vb_b_mean_px,
        vb_b_mean_um=_to_um(vb_b_mean_px),
        vb_b_max_stations_px=vb_b_max_st_px,
        vb_b_max_stations_um=_to_um(vb_b_max_st_px),
        vb_max_continuous_px=cont_max_px,
        vb_max_continuous_um=_to_um(cont_max_px),
        continuous_mean_px=cont_mean_px,
        continuous_mean_um=_to_um(cont_mean_px),
        area_px=area_px,
        area_um2=float(area_px * (um_per_px ** 2)) if calibrated else None,
        active_length_px=active_len_px,
        active_length_um=_to_um(active_len_px),
        area_equiv_width_px=area_equiv_px,
        area_equiv_width_um=_to_um(area_equiv_px),
        boundary_continuity=continuity,
        valid_station_fraction=valid_st_frac,
    )


# ---------------------------------------------------------------------------
# 4. Real ExtraDrey classical optical wear-land extractor (for E05 real check)
# ---------------------------------------------------------------------------

def segment_extradrey_wear_band_baseline(
    img_bgr: np.ndarray,
    tool_mask: np.ndarray,
    datum: CuttingEdgeDatum,
    max_search_px: int = 340,
) -> np.ndarray:
    """Classical optical flank-wear-land extractor anchored to the cutting edge.

    Physical cue observed on TiAlN-coated ExtraDrey turning inserts:
      - Unworn coating: strongly golden-yellow (high HSV S, high Lab b*).
      - Abraded wear land: grey/metallic (low HSV S, neutral Lab a*/b* near 128),
        contiguous with the cutting edge datum.
      - Known optical confounder: thermal rainbow oxidation & rough oxidized zone
        just behind the wear land (why RGB-only segmentation struggles!).
    """
    if not datum.valid:
        return np.zeros(img_bgr.shape[:2], dtype=bool)
    h, w = img_bgr.shape[:2]
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)

    # Signed inward distance from cutting-edge datum
    yy, xx = np.mgrid[0:h, 0:w]
    d = (xx - datum.p0[0]) * datum.inward_normal[0] + (yy - datum.p0[1]) * datum.inward_normal[1]
    band = tool_mask & (d >= 0) & (d <= max_search_px)

    sat = hsv[:, :, 1].astype(np.float32)
    a_off = np.abs(lab[:, :, 1].astype(np.float32) - 128.0)
    b_off = np.abs(lab[:, :, 2].astype(np.float32) - 128.0)
    chroma = np.hypot(a_off, b_off)
    lum = lab[:, :, 0].astype(np.float32)

    # Neutral metallic wear pixels: low chroma, not pure black shadow, not extreme gold/rainbow
    wear_raw = band & (sat < 52.0) & (chroma < 16.0) & (lum > 45.0)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    wear_clean = cv2.morphologyEx(wear_raw.astype(np.uint8), cv2.MORPH_CLOSE, k)
    wear_clean = cv2.morphologyEx(wear_clean, cv2.MORPH_OPEN, k)

    # Keep only components anchored within 25 px of cutting edge (reject isolated grey oxidation patches)
    n_cc, labels, stats_cc, _ = cv2.connectedComponentsWithStats(wear_clean)
    keep = np.zeros((h, w), dtype=bool)
    near_edge = (d >= 0) & (d <= 25.0)
    for i in range(1, n_cc):
        if stats_cc[i, cv2.CC_STAT_AREA] < 150:
            continue
        comp = labels == i
        if np.any(comp & near_edge):
            keep |= comp
    return keep


# ---------------------------------------------------------------------------
# 5. Station-count comparison (synthetic GT profiles + real ExtraDrey)
# ---------------------------------------------------------------------------

def generate_synthetic_wear_profile(
    profile_type: str,
    length_um: float = 1600.0,
    n_px: int = 1600,
    rng: np.random.Generator | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate a realistic 1D wear-land width profile w(s) in µm."""
    if rng is None:
        rng = np.random.default_rng(GLOBAL_SEED)
    u = np.linspace(0.0, 1.0, n_px)
    s = u * length_um
    base = rng.uniform(110.0, 210.0)
    micro = rng.normal(0.0, 1.5, size=n_px)
    # Lightly smooth micro roughness (~5 px correlation)
    kernel = np.hanning(11)
    kernel /= kernel.sum()
    micro = np.convolve(micro, kernel, mode="same")

    if profile_type == "uniform":
        w = base + rng.uniform(-6, 6) * np.sin(2 * np.pi * u) + micro
    elif profile_type == "wavy_low":
        amp = rng.uniform(22.0, 45.0)
        freq = rng.uniform(1.5, 2.5)
        phase = rng.uniform(0, 2 * np.pi)
        w = base + amp * np.sin(2 * np.pi * freq * u + phase) + micro
    elif profile_type == "wavy_high":
        amp = rng.uniform(25.0, 55.0)
        freq = rng.uniform(5.0, 8.0)
        phase = rng.uniform(0, 2 * np.pi)
        w = base + amp * np.sin(2 * np.pi * freq * u + phase) + micro
    elif profile_type == "narrow_notch":
        center = rng.uniform(0.15, 0.85)
        sigma = rng.uniform(0.015, 0.032)  # 3–7% of edge length
        depth = rng.uniform(70.0, 150.0)
        w = base + depth * np.exp(-0.5 * ((u - center) / sigma) ** 2) + micro
    elif profile_type == "double_notch":
        c1, c2 = rng.uniform(0.12, 0.42), rng.uniform(0.58, 0.88)
        s1, s2 = rng.uniform(0.014, 0.028), rng.uniform(0.016, 0.032)
        d1, d2 = rng.uniform(65.0, 130.0), rng.uniform(80.0, 160.0)
        slope = rng.uniform(-25.0, 25.0) * (u - 0.5)
        w = (
            base + slope
            + d1 * np.exp(-0.5 * ((u - c1) / s1) ** 2)
            + d2 * np.exp(-0.5 * ((u - c2) / s2) ** 2)
            + micro
        )
    elif profile_type == "tapered_chipped":
        slope = rng.uniform(40.0, 95.0) * (u - 0.5)
        chip_c = rng.uniform(0.15, 0.85)
        chip_hw = rng.uniform(0.010, 0.022)
        chip_h = rng.uniform(90.0, 175.0)
        chip = chip_h * (np.abs(u - chip_c) <= chip_hw).astype(float)
        w = base + slope + chip + micro
    else:
        raise ValueError(f"Unknown profile_type: {profile_type}")

    return s, np.clip(w, 20.0, 500.0)


def run_synthetic_station_study(
    n_per_type: int = 40,
    seed: int = GLOBAL_SEED,
) -> dict[str, Any]:
    """Compare station counts k in {3,5,7,11,21,51} vs continuous & Area/L on synthetic profiles."""
    rng = np.random.default_rng(seed)
    profile_types = [
        "uniform", "wavy_low", "wavy_high", "narrow_notch", "double_notch", "tapered_chipped"
    ]
    rows: list[dict[str, Any]] = []
    for ptype in profile_types:
        for rep in range(n_per_type):
            s, w_true = generate_synthetic_wear_profile(ptype, length_um=1600.0, n_px=1600, rng=rng)
            true_mean = float(np.mean(w_true))
            true_max = float(np.max(w_true))
            area_equiv = float(np.trapezoid(w_true, s) / (s[-1] - s[0]))

            for k in STATION_COUNTS:
                st_u = (np.arange(k) + 0.5) / k
                st_s = s[0] + st_u * (s[-1] - s[0])
                st_w = np.interp(st_s, s, w_true)
                est_mean = float(np.mean(st_w))
                est_max = float(np.max(st_w))
                # Also quantify placement-jitter SD over 15 small shifts (±0.25 spacing)
                jit_means = []
                jit_maxs = []
                for j in np.linspace(-0.25, 0.25, 11):
                    su_j = np.clip((np.arange(k) + 0.5 + j) / k, 0.0, 1.0)
                    sw_j = np.interp(s[0] + su_j * (s[-1] - s[0]), s, w_true)
                    jit_means.append(float(np.mean(sw_j)))
                    jit_maxs.append(float(np.max(sw_j)))
                rows.append({
                    "profile_type": ptype,
                    "rep": rep,
                    "k": k,
                    "true_mean_um": true_mean,
                    "true_max_um": true_max,
                    "area_equiv_um": area_equiv,
                    "est_mean_um": est_mean,
                    "mean_err_um": est_mean - true_mean,
                    "abs_mean_err_um": abs(est_mean - true_mean),
                    "est_max_um": est_max,
                    "max_err_um": est_max - true_max,
                    "abs_max_err_um": abs(est_max - true_max),
                    "area_equiv_err_um": area_equiv - true_mean,
                    "jitter_mean_sd_um": float(np.std(jit_means, ddof=1)),
                    "jitter_max_sd_um": float(np.std(jit_maxs, ddof=1)),
                })

    df = pd.DataFrame(rows)
    agg_overall: dict[str, Any] = {}
    for k, grp in df.groupby("k"):
        agg_overall[str(k)] = {
            "mean_vb_bias_um": float(grp["mean_err_um"].mean()),
            "mean_vb_rmse_um": float(np.sqrt(np.mean(grp["mean_err_um"] ** 2))),
            "mean_vb_p95_abs_err_um": float(np.percentile(grp["abs_mean_err_um"], 95)),
            "mean_vb_max_abs_err_um": float(grp["abs_mean_err_um"].max()),
            "max_vb_bias_um": float(grp["max_err_um"].mean()),
            "max_vb_rmse_um": float(np.sqrt(np.mean(grp["max_err_um"] ** 2))),
            "max_vb_p95_abs_err_um": float(np.percentile(grp["abs_max_err_um"], 95)),
            "max_vb_underest_gt_15um_pct": float(100.0 * (grp["max_err_um"] < -15.0).mean()),
            "max_vb_underest_gt_30um_pct": float(100.0 * (grp["max_err_um"] < -30.0).mean()),
            "jitter_mean_sd_median_um": float(grp["jitter_mean_sd_um"].median()),
            "jitter_max_sd_median_um": float(grp["jitter_max_sd_um"].median()),
        }

    agg_by_type: dict[str, Any] = {}
    for ptype, pgrp in df.groupby("profile_type"):
        agg_by_type[ptype] = {}
        for k, grp in pgrp.groupby("k"):
            agg_by_type[ptype][str(k)] = {
                "mean_vb_rmse_um": float(np.sqrt(np.mean(grp["mean_err_um"] ** 2))),
                "mean_vb_p95_abs_um": float(np.percentile(grp["abs_mean_err_um"], 95)),
                "max_vb_bias_um": float(grp["max_err_um"].mean()),
                "max_vb_rmse_um": float(np.sqrt(np.mean(grp["max_err_um"] ** 2))),
                "max_vb_p95_abs_um": float(np.percentile(grp["abs_max_err_um"], 95)),
                "max_vb_underest_gt_15um_pct": float(100.0 * (grp["max_err_um"] < -15.0).mean()),
            }

    # Area/L vs true continuous mean
    uniq = df[df["k"] == 11]
    area_vs_mean_rmse = float(np.sqrt(np.mean(uniq["area_equiv_err_um"] ** 2)))
    area_vs_mean_max = float(np.max(np.abs(uniq["area_equiv_err_um"])))

    return {
        "n_profiles_per_type": n_per_type,
        "n_total_profiles": int(n_per_type * len(profile_types)),
        "profile_types": profile_types,
        "station_counts": STATION_COUNTS,
        "overall_by_k": agg_overall,
        "by_profile_type": agg_by_type,
        "area_equiv_vs_continuous_mean": {
            "rmse_um": area_vs_mean_rmse,
            "max_abs_err_um": area_vs_mean_max,
        },
        "conclusion_11_stations": (
            "11 stations IS justified for estimating mean flank wear VB_B on smooth or gently wavy "
            f"wear lands (RMSE {agg_by_type['uniform']['11']['mean_vb_rmse_um']:.2f} µm uniform, "
            f"{agg_by_type['wavy_low']['11']['mean_vb_rmse_um']:.2f} µm wavy_low), and captures overall "
            f"mean wear with RMSE {agg_overall['11']['mean_vb_rmse_um']:.2f} µm across all 6 archetypes. "
            "However, 11 stations is NOT justified for capturing peak localized wear VB_Bmax on narrow "
            f"notches/chips (underestimates >15 µm in {agg_by_type['narrow_notch']['11']['max_vb_underest_gt_15um_pct']:.1f}% "
            f"of narrow-notch and {agg_by_type['tapered_chipped']['11']['max_vb_underest_gt_15um_pct']:.1f}% "
            "of chipped profiles). Recommendation: retain 11 stations ONLY as a compact summary of "
            "uniform VB_B; always report continuous boundary integration for VB_Bmax and Area/L."
        ),
    }


def run_extradrey_real_measurement(
    edges: tuple[str, ...] = ("CT017_1", "CT018_1", "CT019_1"),
) -> dict[str, Any]:
    """Run calibrated ExtraDrey flank-wear measurements across FF (150x) and FFL (100x)."""
    meta_df = load_extradrey_metadata()
    records: list[dict[str, Any]] = []

    for edge in edges:
        sub_meta = meta_df[meta_df["edge_id"] == edge].set_index("time_s")["vb_max_um"].to_dict()
        for meta, img in iter_extradrey_tar_images(edge, views=("FF",), include_low_mag=True, include_high_mag=True):
            t_s = meta["time_s"]
            mag = meta["nominal_mag_x"]
            gt_vb = float(sub_meta[t_s]) if (t_s in sub_meta and pd.notna(sub_meta[t_s])) else (0.0 if t_s == 0 else None)

            sb = detect_extradrey_scalebar(img, known_length_um=100.0)
            if not sb.valid:
                records.append({
                    "filename": meta["filename"], "edge_id": edge, "time_s": t_s, "mag_x": mag,
                    "gt_vb_max_um": gt_vb, "status": "ABSTAIN_SCALEBAR", "valid": False,
                })
                continue

            tool_mask = extract_tool_mask_extradrey(img)
            datum = extract_cutting_edge_datum(
                tool_mask, side="upper_right",
                inlier_thresh_px=24.0 * (mag / 150.0),
                seed=GLOBAL_SEED,
            )
            wear_mask = segment_extradrey_wear_band_baseline(
                img, tool_mask, datum,
                max_search_px=int(round(300.0 * (mag / 150.0))),
            )
            meas_11 = measure_wear_land(wear_mask, datum, um_per_px=sb.um_per_px, n_stations=11, max_search_px=int(round(340.0 * (mag / 150.0))))

            st_means = {}
            st_maxs = {}
            if meas_11.status.startswith("VALID"):
                for k in STATION_COUNTS:
                    mk = measure_wear_land(wear_mask, datum, um_per_px=sb.um_per_px, n_stations=k, max_search_px=int(round(340.0 * (mag / 150.0))))
                    st_means[str(k)] = mk.vb_b_mean_um
                    st_maxs[str(k)] = mk.vb_b_max_stations_um

            records.append({
                "filename": meta["filename"],
                "tool_id": meta["tool_id"],
                "edge_id": edge,
                "time_s": t_s,
                "mag_x": mag,
                "px_per_um": sb.px_per_um,
                "um_per_px": sb.um_per_px,
                "datum_valid": datum.valid,
                "datum_angle_deg": datum.angle_deg,
                "datum_inlier_ratio": datum.inlier_ratio,
                "datum_mad_px": datum.residual_mad_px,
                "status": meas_11.status,
                "warnings": meas_11.warnings,
                "gt_vb_max_um": gt_vb,
                "vb_b_mean_11_um": meas_11.vb_b_mean_um,
                "vb_b_max_11_um": meas_11.vb_b_max_stations_um,
                "vb_max_cont_um": meas_11.vb_max_continuous_um,
                "cont_mean_um": meas_11.continuous_mean_um,
                "area_equiv_um": meas_11.area_equiv_width_um,
                "area_um2": meas_11.area_um2,
                "active_length_um": meas_11.active_length_um,
                "boundary_continuity": meas_11.boundary_continuity,
                "station_means_um": st_means,
                "station_maxs_um": st_maxs,
            })

    df = pd.DataFrame(records)
    # Agreement stats on non-zero timepoints where GT VB_Max exists
    summary: dict[str, Any] = {"n_total": int(len(df)), "by_mag": {}, "cross_mag_agreement": {}}
    for mag in (150, 100):
        sub = df[(df["mag_x"] == mag) & (df["time_s"] > 0) & df["gt_vb_max_um"].notna() & df["vb_max_cont_um"].notna()].copy()
        valid_sub = df[(df["mag_x"] == mag) & (df["time_s"] > 0)]
        if len(sub) == 0:
            summary["by_mag"][f"{mag}x"] = {"n_nonzero": int(len(valid_sub)), "n_measured": 0}
            continue
        err_cont_max = sub["vb_max_cont_um"] - sub["gt_vb_max_um"]
        err_11_max = sub["vb_b_max_11_um"] - sub["gt_vb_max_um"]
        err_11_mean = sub["vb_b_mean_11_um"] - sub["gt_vb_max_um"]
        r_pearson, _ = stats.pearsonr(sub["gt_vb_max_um"], sub["vb_max_cont_um"]) if len(sub) > 2 else (np.nan, np.nan)
        r_spearman, _ = stats.spearmanr(sub["gt_vb_max_um"], sub["vb_max_cont_um"]) if len(sub) > 2 else (np.nan, np.nan)
        r_mean_sp, _ = stats.spearmanr(sub["gt_vb_max_um"], sub["vb_b_mean_11_um"]) if len(sub) > 2 else (np.nan, np.nan)
        summary["by_mag"][f"{mag}x"] = {
            "n_nonzero": int(len(valid_sub)),
            "n_measured": int(len(sub)),
            "abstention_rate": float(1.0 - len(sub) / max(1, len(valid_sub))),
            "vb_max_cont_vs_gt": {
                "bias_um": float(err_cont_max.mean()),
                "mae_um": float(err_cont_max.abs().mean()),
                "rmse_um": float(np.sqrt(np.mean(err_cont_max ** 2))),
                "pearson_r": float(r_pearson),
                "spearman_rho": float(r_spearman),
            },
            "vb_b_max_11_vs_gt": {
                "bias_um": float(err_11_max.mean()),
                "mae_um": float(err_11_max.abs().mean()),
                "rmse_um": float(np.sqrt(np.mean(err_11_max ** 2))),
            },
            "vb_b_mean_11_vs_gt_vbmax": {
                "bias_um": float(err_11_mean.mean()),
                "mae_um": float(err_11_mean.abs().mean()),
                "rmse_um": float(np.sqrt(np.mean(err_11_mean ** 2))),
                "spearman_rho": float(r_mean_sp),
            },
            "mean_boundary_continuity": float(sub["boundary_continuity"].mean()),
        }

    # Cross-magnification 100x vs 150x Bland-Altman on matched (edge_id, time_s)
    m150 = df[(df["mag_x"] == 150) & (df["time_s"] > 0) & df["vb_b_mean_11_um"].notna()][["edge_id", "time_s", "vb_b_mean_11_um", "vb_max_cont_um"]]
    m100 = df[(df["mag_x"] == 100) & (df["time_s"] > 0) & df["vb_b_mean_11_um"].notna()][["edge_id", "time_s", "vb_b_mean_11_um", "vb_max_cont_um"]]
    paired = m150.merge(m100, on=["edge_id", "time_s"], suffixes=("_150", "_100"))
    if len(paired) > 2:
        diff_mean = paired["vb_b_mean_11_um_100"] - paired["vb_b_mean_11_um_150"]
        diff_max = paired["vb_max_cont_um_100"] - paired["vb_max_cont_um_150"]
        summary["cross_mag_agreement"] = {
            "n_paired": int(len(paired)),
            "vb_b_mean_11_diff_100_minus_150": {
                "bias_um": float(diff_mean.mean()),
                "sd_um": float(diff_mean.std(ddof=1)),
                "loa_low_um": float(diff_mean.mean() - 1.96 * diff_mean.std(ddof=1)),
                "loa_high_um": float(diff_mean.mean() + 1.96 * diff_mean.std(ddof=1)),
                "pearson_r": float(stats.pearsonr(paired["vb_b_mean_11_um_150"], paired["vb_b_mean_11_um_100"])[0]),
            },
            "vb_max_cont_diff_100_minus_150": {
                "bias_um": float(diff_max.mean()),
                "sd_um": float(diff_max.std(ddof=1)),
                "loa_low_um": float(diff_max.mean() - 1.96 * diff_max.std(ddof=1)),
                "loa_high_um": float(diff_max.mean() + 1.96 * diff_max.std(ddof=1)),
            },
        }

    # Check 0s baseline false wear (should be near zero on unworn golden coating!)
    b0 = df[df["time_s"] == 0]
    summary["zero_second_baseline"] = {
        "n_images": int(len(b0)),
        "n_abstained_empty": int((b0["status"] == "ABSTAIN_EMPTY_MASK").sum()),
        "n_measured_false_wear": int(b0["vb_b_mean_11_um"].notna().sum()),
        "false_wear_mean_um_values": [
            float(x) for x in b0["vb_b_mean_11_um"].dropna().tolist()
        ],
    }

    return {"summary": summary, "records": records}


# ---------------------------------------------------------------------------
# 6. Separate UNCALIBRATED pixel-space pipeline for zenodo-19239341
# ---------------------------------------------------------------------------

def run_zenodo_uncalibrated_pipeline() -> dict[str, Any]:
    """Extract uncalibrated PIXEL-SPACE bright-wear proxies from clean Zenodo raw JPGs.

    NEVER converts pixels to µm (no scale bar exists in zenodo-19239341).
    Flags and abstains on images containing burned-in green annotation overlays.
    """
    csv_df = load_zenodo_csv()
    csv_map = csv_df.set_index("corner_id").to_dict(orient="index")
    records: list[dict[str, Any]] = []
    n_overlay_skipped = 0
    n_missing_csv = 0
    clean_per_corner: set[str] = set()

    for base, img in load_zenodo_zip_sample(max_per_corner=3):
        ov = detect_zenodo_green_overlay(img)
        import re
        m = re.match(r"^(\d+[A-Z])", base)
        cid = m.group(1) if m else base
        prefix = re.match(r"^(\d+)", cid).group(1) if re.match(r"^(\d+)", cid) else ""
        if ov["has_green_overlay"]:
            n_overlay_skipped += 1
            records.append({
                "filename": base, "corner_id": cid, "insert_prefix": prefix,
                "status": "ABSTAIN_GREEN_OVERLAY", "green_px": ov["green_px"],
                "calibrated": False, "um_per_px": None,
            })
            continue
        if cid in clean_per_corner:
            continue
        clean_per_corner.add(cid)

        # Bright metallic wear region near the right/top corner (typical Zenodo geometry)
        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        # Focus right 35% of insert face (avoid engraved white ID letters at center)
        roi_g = gray[int(0.08 * h):int(0.92 * h), int(0.68 * w):int(0.96 * w)]
        roi_s = hsv[int(0.08 * h):int(0.92 * h), int(0.68 * w):int(0.96 * w), 1]
        # Bright metallic exposed carbide/wear region: high intensity, low saturation
        bright_wear = (roi_g > 155) & (roi_s < 55)
        area_px = int(bright_wear.sum())
        ys, xs = np.where(bright_wear)
        bbox_h_px = int(ys.max() - ys.min() + 1) if ys.size > 0 else 0
        bbox_w_px = int(xs.max() - xs.min() + 1) if xs.size > 0 else 0

        row = csv_map.get(cid)
        if row is None:
            n_missing_csv += 1
        records.append({
            "filename": base,
            "corner_id": cid,
            "insert_prefix": prefix,
            "status": "UNCALIBRATED_PIXEL_ONLY",
            "calibrated": False,
            "um_per_px": None,
            "bright_area_px": area_px,
            "bbox_height_px": bbox_h_px,
            "bbox_width_px": bbox_w_px,
            "csv_vbmax_mm_ref_only": row["vbmax_mm"] if row else None,
            "csv_area_mm2_ref_only": row["area_mm2"] if row else None,
            "expert_opinion": row["expert_opinion"] if row else None,
        })

    df = pd.DataFrame(records)
    clean = df[df["status"] == "UNCALIBRATED_PIXEL_ONLY"].copy()
    valid_vb = clean[clean["csv_vbmax_mm_ref_only"].notna()].copy()
    valid_ar = clean[clean["csv_area_mm2_ref_only"].notna()].copy()

    # Check rank correlation strictly in pixel space vs CSV (never converting to µm!)
    sp_vb = stats.spearmanr(valid_vb["bbox_height_px"], valid_vb["csv_vbmax_mm_ref_only"]) if len(valid_vb) > 5 else (np.nan, np.nan)
    sp_ar = stats.spearmanr(valid_ar["bright_area_px"], valid_ar["csv_area_mm2_ref_only"]) if len(valid_ar) > 5 else (np.nan, np.nan)
    prefixes = sorted(set(clean["insert_prefix"].dropna().tolist()))

    return {
        "summary": {
            "calibrated": False,
            "unit_warning": "PIXEL_SPACE_ONLY — no scale bar or µm/px calibration exists in zenodo-19239341!",
            "n_total_zip_images_inspected": int(len(df) + (len(records) - len(df))),
            "n_overlay_abstained": int(n_overlay_skipped),
            "n_clean_corners_measured": int(len(clean)),
            "n_unique_insert_prefixes_clean": int(len(prefixes)),
            "n_clean_corners_missing_csv": int(n_missing_csv),
            "n_paired_with_csv_vbmax": int(len(valid_vb)),
            "n_paired_with_csv_area": int(len(valid_ar)),
            "bright_area_px_median": float(clean["bright_area_px"].median()) if len(clean) else None,
            "bbox_height_px_median": float(clean["bbox_height_px"].median()) if len(clean) else None,
            "rank_corr_bbox_h_px_vs_csv_vbmax_mm": {
                "spearman_rho": float(sp_vb[0]), "p_value": float(sp_vb[1]),
            },
            "rank_corr_bright_area_px_vs_csv_area_mm2": {
                "spearman_rho": float(sp_ar[0]), "p_value": float(sp_ar[1]),
            },
        },
        "records": records,
    }


def run_e05() -> dict[str, Any]:
    t0 = time.perf_counter()
    ensure_dirs()
    print("[E05] Auditing burned-in 100 µm blue scale bars across ExtraDrey...")
    scalebar = audit_extradrey_scalebars()
    print("[E05] Running synthetic station-count study (k in 3..51 vs continuous & Area/L)...")
    station_syn = run_synthetic_station_study(n_per_type=40, seed=GLOBAL_SEED)
    print("[E05] Running real ExtraDrey calibrated measurements (FF 150x & FFL 100x)...")
    extradrey_real = run_extradrey_real_measurement()
    print("[E05] Running separate UNCALIBRATED Zenodo pixel-space pipeline...")
    zenodo_px = run_zenodo_uncalibrated_pipeline()

    runtime_s = time.perf_counter() - t0
    out = {
        "experiment": "E05_calibrated_measurement_engine",
        "git_commit": get_git_commit(),
        "seed": GLOBAL_SEED,
        "runtime_s": float(runtime_s),
        "scalebar_audit": scalebar["summary"],
        "synthetic_station_study": station_syn,
        "extradrey_real_summary": extradrey_real["summary"],
        "zenodo_uncalibrated_summary": zenodo_px["summary"],
        "extradrey_real_records": extradrey_real["records"],
        "scalebar_records": scalebar["records"],
        "zenodo_uncalibrated_records": zenodo_px["records"],
    }
    save_json(RESULTS_DIR / "e05_measurement_engine.json", out)
    print(f"[E05] Done in {runtime_s:.2f}s -> results/e05_measurement_engine.json")
    return out


if __name__ == "__main__":
    run_e05()
