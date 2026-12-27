"""E06: CPU-only Wear-Land Segmentation Baselines & Metric-Mismatch Study.

NO PyTorch / GPU models. Strictly classical CV + scikit-learn Random Forest:
  (a) otsu_adaptive       - Otsu + adaptive Gaussian thresholding
  (b) canny_morph         - Canny edge + morphological closing & edge anchoring
  (c) texture_gradient    - Lab/HSV + Sobel/Laplacian + local std + Gabor bank
  (d) watershed           - Marker-based watershed (wear vs coating vs bg)
  (e) random_forest       - Specimen-level-split pixel RandomForestClassifier

Evaluated across three strictly separated honesty tiers:
  Tier 1: Synthetic ground-truth flank-wear-land images (exact Dice/IoU/BF1/
          Hausdorff/mean & max VB error in µm, strict specimen split).
  Tier 2: Real CT002_3 masks (explicitly Tool_Area=170 SILHOUETTES, NOT
          flank-wear-land masks! 1 edge, 3 views).
  Tier 3: Real ExtraDrey CT017_1-CT019_1 flank images (NO pixel masks exist;
          evaluated via leave-one-parent-tool-out calibrated VB_Max agreement
          against Experiment_Documentation.xlsx).

Also explicitly demonstrates the IoU/Dice vs physical µm error metric mismatch.
"""
from __future__ import annotations

import math
import time
from typing import Any

import cv2
import numpy as np
import pandas as pd
from scipy import ndimage, stats
from scipy.spatial.distance import cdist
from sklearn.ensemble import RandomForestClassifier

try:
    from .common import (
        GLOBAL_SEED,
        RESULTS_DIR,
        assert_no_specimen_leakage,
        ensure_dirs,
        get_git_commit,
        iter_extradrey_tar_images,
        load_ct002_3_pairs,
        load_extradrey_metadata,
        save_json,
    )
    from .measurement_engine import (
        CuttingEdgeDatum,
        detect_extradrey_scalebar,
        extract_cutting_edge_datum,
        extract_tool_mask_extradrey,
        generate_synthetic_wear_profile,
        measure_wear_land,
        segment_extradrey_wear_band_baseline,
    )
except ImportError:
    from common import (
        GLOBAL_SEED,
        RESULTS_DIR,
        assert_no_specimen_leakage,
        ensure_dirs,
        get_git_commit,
        iter_extradrey_tar_images,
        load_ct002_3_pairs,
        load_extradrey_metadata,
        save_json,
    )
    from measurement_engine import (
        CuttingEdgeDatum,
        detect_extradrey_scalebar,
        extract_cutting_edge_datum,
        extract_tool_mask_extradrey,
        generate_synthetic_wear_profile,
        measure_wear_land,
        segment_extradrey_wear_band_baseline,
    )


# ---------------------------------------------------------------------------
# Metrics (exact geometric + segmentation + physical µm error)
# ---------------------------------------------------------------------------

def _boundary_pixels(mask: np.ndarray) -> np.ndarray:
    m = mask.astype(bool)
    if not np.any(m):
        return np.zeros((0, 2), dtype=np.float64)
    eroded = ndimage.binary_erosion(m, iterations=1, border_value=0)
    b = m & (~eroded)
    ys, xs = np.where(b)
    return np.column_stack([ys, xs]).astype(np.float64)


def compute_segmentation_metrics(
    pred: np.ndarray,
    gt: np.ndarray,
    um_per_px: float = 1.0,
    bf1_tol_px: float = 3.0,
    max_boundary_pts: int = 800,
) -> dict[str, float]:
    """Compute Dice, IoU, boundary F1, and symmetric Hausdorff distance (µm)."""
    p = pred.astype(bool)
    g = gt.astype(bool)
    inter = float(np.logical_and(p, g).sum())
    union = float(np.logical_or(p, g).sum())
    ps = float(p.sum())
    gs = float(g.sum())

    if union == 0:
        return {"dice": 1.0, "iou": 1.0, "bf1": 1.0, "hausdorff_um": 0.0, "precision": 1.0, "recall": 1.0}
    if ps == 0 or gs == 0:
        return {"dice": 0.0, "iou": 0.0, "bf1": 0.0, "hausdorff_um": float("nan"), "precision": 0.0, "recall": 0.0}

    dice = 2.0 * inter / (ps + gs)
    iou = inter / union
    prec = inter / ps
    rec = inter / gs

    bp = _boundary_pixels(p)
    bg = _boundary_pixels(g)
    if len(bp) == 0 or len(bg) == 0:
        return {"dice": dice, "iou": iou, "bf1": 0.0, "hausdorff_um": float("nan"), "precision": prec, "recall": rec}

    # Subsample boundaries evenly if huge (keeps Hausdorff/BF1 exact within ~1 px & fast on CPU)
    if len(bp) > max_boundary_pts:
        bp = bp[np.linspace(0, len(bp) - 1, max_boundary_pts, dtype=int)]
    if len(bg) > max_boundary_pts:
        bg = bg[np.linspace(0, len(bg) - 1, max_boundary_pts, dtype=int)]

    dmat = cdist(bp, bg, metric="euclidean")
    d_p2g = dmat.min(axis=1)
    d_g2p = dmat.min(axis=0)
    b_prec = float((d_p2g <= bf1_tol_px).mean())
    b_rec = float((d_g2p <= bf1_tol_px).mean())
    bf1 = (2.0 * b_prec * b_rec / (b_prec + b_rec)) if (b_prec + b_rec) > 0 else 0.0
    hausdorff_px = float(max(d_p2g.max(), d_g2p.max()))
    return {
        "dice": float(dice),
        "iou": float(iou),
        "bf1": float(bf1),
        "hausdorff_um": float(hausdorff_px * um_per_px),
        "precision": float(prec),
        "recall": float(rec),
    }


# ---------------------------------------------------------------------------
# Feature extraction (CPU-only: RGB, Lab, HSV, Sobel, Laplacian, local std, Gabor)
# ---------------------------------------------------------------------------

_GABOR_KERNELS: list[np.ndarray] | None = None


def _get_gabor_kernels() -> list[np.ndarray]:
    global _GABOR_KERNELS
    if _GABOR_KERNELS is None:
        kernels = []
        for theta in (0.0, np.pi / 4.0, np.pi / 2.0, 3.0 * np.pi / 4.0):
            k = cv2.getGaborKernel((15, 15), sigma=3.0, theta=theta, lambd=8.0, gamma=0.5, psi=0.0, ktype=cv2.CV_32F)
            kernels.append(k)
        _GABOR_KERNELS = kernels
    return _GABOR_KERNELS


def extract_pixel_features(
    img_bgr: np.ndarray,
    datum: CuttingEdgeDatum | None = None,
    include_gabor: bool = True,
) -> tuple[np.ndarray, list[str]]:
    """Extract per-pixel feature stack (H, W, C) float32 on CPU."""
    b = img_bgr[:, :, 0].astype(np.float32)
    g = img_bgr[:, :, 1].astype(np.float32)
    r = img_bgr[:, :, 2].astype(np.float32)
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)

    chroma = np.hypot(lab[:, :, 1] - 128.0, lab[:, :, 2] - 128.0)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    grad_mag = np.hypot(gx, gy)
    lap = np.abs(cv2.Laplacian(gray, cv2.CV_32F, ksize=3))
    mu = cv2.blur(gray, (9, 9))
    mu2 = cv2.blur(gray * gray, (9, 9))
    local_std = np.sqrt(np.maximum(mu2 - mu * mu, 0.0))

    feats = [
        b, g, r,
        lab[:, :, 0], lab[:, :, 1], lab[:, :, 2], chroma,
        hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2],
        grad_mag, lap, local_std,
    ]
    names = [
        "B", "G", "R", "Lab_L", "Lab_a", "Lab_b", "Lab_chroma",
        "HSV_H", "HSV_S", "HSV_V", "sobel_mag", "lap_abs", "local_std9",
    ]
    if include_gabor:
        g_resps = [np.abs(cv2.filter2D(gray, cv2.CV_32F, k)) for k in _get_gabor_kernels()]
        g_mean = np.mean(g_resps, axis=0)
        g_max = np.max(g_resps, axis=0)
        feats.extend([g_mean, g_max])
        names.extend(["gabor_mean", "gabor_max"])

    if datum is not None and datum.valid:
        h, w = img_bgr.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = (xx - datum.p0[0]) * datum.inward_normal[0] + (yy - datum.p0[1]) * datum.inward_normal[1]
        feats.append(np.clip(d, -50.0, 500.0))
        names.append("dist_to_edge_px")

    return np.stack(feats, axis=-1), names


# ---------------------------------------------------------------------------
# Classical segmentation baselines (a)-(d)
# ---------------------------------------------------------------------------

def _edge_band_mask(tool_mask: np.ndarray, datum: CuttingEdgeDatum, max_d_px: float = 280.0) -> tuple[np.ndarray, np.ndarray]:
    h, w = tool_mask.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = (xx - datum.p0[0]) * datum.inward_normal[0] + (yy - datum.p0[1]) * datum.inward_normal[1]
    band = tool_mask & (d >= 0.0) & (d <= max_d_px)
    return band, d


def _keep_edge_anchored(mask_bin: np.ndarray, d: np.ndarray, anchor_px: float = 22.0, min_area: int = 120) -> np.ndarray:
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    clean = cv2.morphologyEx(mask_bin.astype(np.uint8), cv2.MORPH_CLOSE, k)
    clean = cv2.morphologyEx(clean, cv2.MORPH_OPEN, k)
    n_cc, labels, stats_cc, _ = cv2.connectedComponentsWithStats(clean)
    keep = np.zeros_like(clean, dtype=bool)
    near = (d >= 0.0) & (d <= anchor_px)
    for i in range(1, n_cc):
        if stats_cc[i, cv2.CC_STAT_AREA] < min_area:
            continue
        comp = labels == i
        if np.any(comp & near):
            keep |= comp
    return keep


def seg_otsu_adaptive(
    img_bgr: np.ndarray,
    tool_mask: np.ndarray,
    datum: CuttingEdgeDatum,
    max_d_px: float = 280.0,
) -> np.ndarray:
    """(a) Otsu thresholding on inverted HSV saturation (metallic wear = low S) inside band."""
    if not datum.valid:
        return np.zeros(img_bgr.shape[:2], dtype=bool)
    band, d = _edge_band_mask(tool_mask, datum, max_d_px=max_d_px)
    if not np.any(band):
        return np.zeros(img_bgr.shape[:2], dtype=bool)
    sat = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)[:, :, 1]
    vals = sat[band]
    thr, _ = cv2.threshold(vals.reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    raw = band & (sat <= thr)
    return _keep_edge_anchored(raw, d)


def seg_adaptive_thresh(
    img_bgr: np.ndarray,
    tool_mask: np.ndarray,
    datum: CuttingEdgeDatum,
    max_d_px: float = 280.0,
) -> np.ndarray:
    """(a2) Adaptive Gaussian thresholding on grayscale inside wear band."""
    if not datum.valid:
        return np.zeros(img_bgr.shape[:2], dtype=bool)
    band, d = _edge_band_mask(tool_mask, datum, max_d_px=max_d_px)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    adap = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 51, -8) > 0
    return _keep_edge_anchored(band & adap, d)


def seg_canny_morph(
    img_bgr: np.ndarray,
    tool_mask: np.ndarray,
    datum: CuttingEdgeDatum,
    max_d_px: float = 280.0,
) -> np.ndarray:
    """(b) Canny edge + morphological closing + edge-anchored region fill."""
    if not datum.valid:
        return np.zeros(img_bgr.shape[:2], dtype=bool)
    band, d = _edge_band_mask(tool_mask, datum, max_d_px=max_d_px)
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    # Run Canny on blurred L & chroma combination
    blur_l = cv2.GaussianBlur(lab[:, :, 0], (5, 5), 1.0)
    edges_l = cv2.Canny(blur_l, 35, 100)
    edges_b = cv2.Canny(cv2.GaussianBlur(lab[:, :, 2], (5, 5), 1.0), 18, 55)
    edges = ((edges_l > 0) | (edges_b > 0)) & band
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    closed = cv2.morphologyEx(edges.astype(np.uint8), cv2.MORPH_CLOSE, k_close)
    # Along each ray from datum inside band, mark wear as [0 .. first strong boundary after edge]
    h, w = img_bgr.shape[:2]
    out = np.zeros((h, w), dtype=bool)
    p0 = np.array(datum.p0, dtype=np.float64)
    t = np.array(datum.tangent, dtype=np.float64)
    n = np.array(datum.inward_normal, dtype=np.float64)
    corners = np.array([[0, 0], [w - 1, 0], [0, h - 1], [w - 1, h - 1]], dtype=np.float64)
    s_proj = (corners - p0) @ t
    s_grid = np.arange(math.ceil(s_proj.min()), math.floor(s_proj.max()) + 1.0, 1.0)
    d_grid = np.arange(0.0, max_d_px, 1.0)
    for s_val in s_grid:
        xs = np.rint(p0[0] + s_val * t[0] + d_grid * n[0]).astype(np.int32)
        ys = np.rint(p0[1] + s_val * t[1] + d_grid * n[1]).astype(np.int32)
        ok = (xs >= 0) & (xs < w) & (ys >= 0) & (ys < h)
        if not np.any(ok):
            continue
        xs, ys = xs[ok], ys[ok]
        if not np.any(tool_mask[ys, xs]):
            continue
        # Ignore first 18 px (edge bevel glare) when searching for wear-land rear boundary
        hits = np.where((closed[ys, xs] > 0) & (np.arange(len(xs)) >= 18))[0]
        if hits.size > 0:
            end_i = int(hits[0])
            out[ys[:end_i], xs[:end_i]] = tool_mask[ys[:end_i], xs[:end_i]]
    return _keep_edge_anchored(out, d)


def seg_texture_gradient_lab(
    img_bgr: np.ndarray,
    tool_mask: np.ndarray,
    datum: CuttingEdgeDatum,
    max_d_px: float = 280.0,
) -> np.ndarray:
    """(c) Multi-cue texture + gradient + Lab/HSV + Gabor wear-land score."""
    if not datum.valid:
        return np.zeros(img_bgr.shape[:2], dtype=bool)
    band, d = _edge_band_mask(tool_mask, datum, max_d_px=max_d_px)
    if not np.any(band):
        return np.zeros(img_bgr.shape[:2], dtype=bool)
    feats, names = extract_pixel_features(img_bgr, datum=datum, include_gabor=True)
    idx = {nm: i for i, nm in enumerate(names)}
    chroma = feats[:, :, idx["Lab_chroma"]]
    sat = feats[:, :, idx["HSV_S"]]
    lum = feats[:, :, idx["Lab_L"]]
    g_mean = feats[:, :, idx["gabor_mean"]]
    l_std = feats[:, :, idx["local_std9"]]

    # Reference unworn coating statistics from deep band (d in [210, 275] px)
    deep = tool_mask & (d >= max_d_px * 0.72) & (d <= max_d_px)
    if deep.sum() > 200:
        ref_sat = float(np.median(sat[deep]))
        ref_chroma = float(np.median(chroma[deep]))
        ref_std = float(np.median(l_std[deep])) + 1e-3
    else:
        ref_sat, ref_chroma, ref_std = 120.0, 42.0, 8.0

    # Score combines low-saturation/low-chroma shift vs deep coating + texture/Gabor energy
    z_sat = np.clip((ref_sat - sat) / max(ref_sat * 0.5, 25.0), -1.0, 2.0)
    z_chr = np.clip((ref_chroma - chroma) / max(ref_chroma * 0.5, 12.0), -1.0, 2.0)
    z_tex = np.clip((l_std - ref_std) / max(ref_std, 6.0), -0.5, 2.0)
    z_gab = np.clip(g_mean / (float(np.percentile(g_mean[band], 85)) + 1e-3), 0.0, 1.5)
    score = 0.45 * z_sat + 0.35 * z_chr + 0.12 * z_tex + 0.08 * z_gab
    raw = band & (score > 0.62) & (lum > 38.0)
    return _keep_edge_anchored(raw, d)


def seg_watershed(
    img_bgr: np.ndarray,
    tool_mask: np.ndarray,
    datum: CuttingEdgeDatum,
    max_d_px: float = 280.0,
) -> np.ndarray:
    """(d) Marker-based watershed separating wear band (edge) from unworn coating."""
    if not datum.valid:
        return np.zeros(img_bgr.shape[:2], dtype=bool)
    band, d = _edge_band_mask(tool_mask, datum, max_d_px=max_d_px)
    h, w = img_bgr.shape[:2]
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)
    sat = hsv[:, :, 1]
    chroma = np.hypot(lab[:, :, 1].astype(np.float32) - 128.0, lab[:, :, 2].astype(np.float32) - 128.0)
    lum = lab[:, :, 0]

    markers = np.zeros((h, w), dtype=np.int32)
    # 1 = background / unworn coating, 2 = sure wear land
    markers[~tool_mask] = 1
    markers[tool_mask & (d > max_d_px * 0.80)] = 1
    markers[band & (sat > 85) & (chroma > 26)] = 1
    markers[band & (d >= 4) & (d <= 22) & (sat < 55) & (chroma < 18) & (lum > 45)] = 2

    if not np.any(markers == 2) or not np.any(markers == 1):
        return np.zeros((h, w), dtype=bool)

    # Smooth image slightly before watershed to reduce sensor-noise flooding
    smooth = cv2.bilateralFilter(img_bgr, 7, 35, 35)
    cv2.watershed(smooth, markers)
    pred = (markers == 2) & band
    return _keep_edge_anchored(pred, d)


# ---------------------------------------------------------------------------
# Tier 1: Synthetic GT flank-wear-land generator (ExtraDrey-like optics)
# ---------------------------------------------------------------------------

def generate_synthetic_flank_image(
    specimen_id: str,
    profile_type: str,
    seed: int,
    h: int = 384,
    w: int = 512,
    um_per_px: float = 1.0,
) -> dict[str, Any]:
    """Generate a synthetic TiAlN-coated turning flank image with EXACT GT wear mask.

    Includes realistic optical confounders:
      - diagonal cutting edge (random angle 28..42 deg)
      - black out-of-focus background
      - golden-bronze brushed coating texture
      - thin-film rainbow thermal oxidation band behind wear land (optical confounder!)
      - intermittent specular glare along cutting edge
      - subtle adhesion/roughness speckling & Gaussian noise
    """
    rng = np.random.default_rng(seed)
    angle_deg = float(rng.uniform(22.0, 34.0))
    ang = math.radians(angle_deg)
    t = np.array([math.cos(ang), math.sin(ang)], dtype=np.float64)
    n = np.array([-math.sin(ang), math.cos(ang)], dtype=np.float64)  # points down-left
    p0 = np.array([w * 0.50, h * rng.uniform(0.28, 0.36)], dtype=np.float64)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    s_map = (xx - p0[0]) * t[0] + (yy - p0[1]) * t[1]
    d_map = (xx - p0[0]) * n[0] + (yy - p0[1]) * n[1]

    tool_mask = d_map >= 0.0
    # Generate GT wear profile w(s) in µm along s in [-340, 340]
    s_axis, w_um = generate_synthetic_wear_profile(profile_type, length_um=680.0, n_px=681, rng=rng)
    # Rescale width into realistic 65..225 µm range for 384x512 FOV
    w_um = np.clip(w_um * rng.uniform(0.55, 0.80), 40.0, 220.0)
    s_shifted = s_axis - 340.0
    w_px_grid = w_um / um_per_px
    w_map_px = np.interp(s_map, s_shifted, w_px_grid)

    wear_mask = tool_mask & (d_map <= w_map_px)

    # Render BGR image
    img = np.zeros((h, w, 3), dtype=np.float32)

    # Brushed coating texture aligned roughly with cutting edge
    tex_raw = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    tex_coat = cv2.GaussianBlur(tex_raw, (15, 5), 3.0) * 18.0
    # Fine isotropic grain for abraded metallic wear land
    tex_wear = cv2.GaussianBlur(rng.normal(0.0, 1.0, (h, w)).astype(np.float32), (3, 3), 0.7) * 16.0

    # Base golden TiAlN coating (BGR)
    gold_bgr = np.array([62.0, 138.0, 188.0], dtype=np.float32)
    grad_illum = 1.0 - 0.18 * np.clip(d_map / 320.0, 0.0, 1.0)
    for c in range(3):
        img[:, :, c] = (gold_bgr[c] + tex_coat) * grad_illum

    # Optical confounder: rainbow thin-film thermal oxidation band behind wear land (w..w+85 px)
    ox_dist = d_map - w_map_px
    ox_alpha = np.exp(-0.5 * ((ox_dist - 36.0) / 28.0) ** 2) * tool_mask * (~wear_mask) * rng.uniform(0.45, 0.85)
    phase = np.clip(ox_dist / 78.0, 0.0, 1.0) * np.pi * 1.8 + rng.uniform(0.0, 0.6)
    rainbow_b = 140.0 + 95.0 * np.sin(phase)
    rainbow_g = 95.0 + 70.0 * np.sin(phase + 2.1)
    rainbow_r = 155.0 + 75.0 * np.sin(phase + 4.2)
    img[:, :, 0] = img[:, :, 0] * (1.0 - ox_alpha) + rainbow_b * ox_alpha
    img[:, :, 1] = img[:, :, 1] * (1.0 - ox_alpha) + rainbow_g * ox_alpha
    img[:, :, 2] = img[:, :, 2] * (1.0 - ox_alpha) + rainbow_r * ox_alpha

    # Abraded metallic wear land (grey/silver low saturation, slight blue/warm tint)
    w_base = rng.uniform(122.0, 152.0)
    wear_tint = rng.uniform(-6.0, 6.0, size=3)
    for c in range(3):
        ch_w = w_base + wear_tint[c] + tex_wear * 1.25
        img[:, :, c] = np.where(wear_mask, ch_w, img[:, :, c])

    # Subtle edge darkening at rear wear boundary + bright specular edge glare
    edge_glare = np.exp(-0.5 * (d_map / 5.5) ** 2) * (0.5 + 0.5 * np.sin(s_map / 37.0 + rng.uniform(0, 6)))
    edge_glare = np.clip(edge_glare * rng.uniform(55.0, 115.0), 0.0, 140.0)
    for c in range(3):
        img[:, :, c] = np.where(tool_mask, img[:, :, c] + edge_glare, rng.uniform(2, 9, (h, w)))

    # Subtle additive Gaussian sensor noise + uint8 clip
    img += rng.normal(0.0, 4.5, img.shape).astype(np.float32)
    img_u8 = np.clip(img, 0, 255).astype(np.uint8)

    datum = CuttingEdgeDatum(
        valid=True, reason="SYNTHETIC_GT",
        p0=(float(p0[0]), float(p0[1])),
        tangent=(float(t[0]), float(t[1])),
        inward_normal=(float(n[0]), float(n[1])),
        angle_deg=angle_deg, inlier_ratio=1.0, residual_mad_px=0.0,
        n_inliers=100, n_total=100,
    )
    return {
        "specimen_id": specimen_id,
        "profile_type": profile_type,
        "image_bgr": img_u8,
        "tool_mask": tool_mask,
        "gt_wear_mask": wear_mask,
        "datum": datum,
        "um_per_px": um_per_px,
    }


def _sample_rf_pixels(
    img_bgr: np.ndarray,
    roi_mask: np.ndarray,
    label_mask: np.ndarray,
    datum: CuttingEdgeDatum | None,
    max_samples: int,
    rng: np.random.Generator,
    include_gabor: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    feats, _ = extract_pixel_features(img_bgr, datum=datum, include_gabor=include_gabor)
    ys, xs = np.where(roi_mask)
    if ys.size == 0:
        return np.zeros((0, feats.shape[-1]), dtype=np.float32), np.zeros((0,), dtype=np.int32)
    y_all = label_mask[ys, xs].astype(np.int32)
    pos_idx = np.where(y_all == 1)[0]
    neg_idx = np.where(y_all == 0)[0]
    half = max_samples // 2
    sel_pos = rng.choice(pos_idx, size=min(half, len(pos_idx)), replace=False) if len(pos_idx) else np.array([], dtype=int)
    sel_neg = rng.choice(neg_idx, size=min(half, len(neg_idx)), replace=False) if len(neg_idx) else np.array([], dtype=int)
    sel = np.concatenate([sel_pos, sel_neg])
    return feats[ys[sel], xs[sel]], y_all[sel]


def _predict_rf_mask(
    clf: RandomForestClassifier,
    img_bgr: np.ndarray,
    roi_mask: np.ndarray,
    datum: CuttingEdgeDatum | None,
    include_gabor: bool = True,
    prob_thresh: float = 0.5,
) -> np.ndarray:
    feats, _ = extract_pixel_features(img_bgr, datum=datum, include_gabor=include_gabor)
    out = np.zeros(img_bgr.shape[:2], dtype=bool)
    ys, xs = np.where(roi_mask)
    if ys.size == 0:
        return out
    X = feats[ys, xs]
    probs = clf.predict_proba(X)[:, 1]
    out[ys, xs] = probs >= prob_thresh
    return out


def run_tier1_synthetic_benchmark(seed: int = GLOBAL_SEED) -> dict[str, Any]:
    """Tier 1: Exact benchmark of all 5+ baselines on synthetic GT wear-land images."""
    rng = np.random.default_rng(seed)
    ptypes = ["uniform", "wavy_low", "wavy_high", "narrow_notch", "double_notch", "tapered_chipped"]
    dataset = []
    # 3 specimens per archetype = 18 specimens (split strictly by specimen_id: 10 train, 8 test -> actually 12 train / 6 test balanced!)
    for i in range(18):
        pt = ptypes[i % len(ptypes)]
        dataset.append(generate_synthetic_flank_image(f"SYN_{i:02d}", pt, seed=seed + i * 97))

    # Strict stratified specimen-level split: first 2 of each type train (12), last 1 of each type test (6)
    # Use 24 specimens (12 train, 12 test) for tighter CIs while staying fast on CPU!
    dataset = []
    for i in range(24):
        pt = ptypes[i % len(ptypes)]
        dataset.append(generate_synthetic_flank_image(f"SYN_{i:02d}", pt, seed=seed + i * 131))
    train_items = [d for i, d in enumerate(dataset) if (i // 6) < 2]  # 12 train specimens
    test_items = [d for i, d in enumerate(dataset) if (i // 6) >= 2]  # 12 test specimens
    assert_no_specimen_leakage(
        [d["specimen_id"] for d in train_items],
        [d["specimen_id"] for d in test_items],
        context="E06_Tier1_Synthetic_RF",
    )

    # Train Random Forest pixel classifier strictly on train specimens
    Xs, ys = [], []
    for item in train_items:
        band, _ = _edge_band_mask(item["tool_mask"], item["datum"], max_d_px=260.0)
        Xi, yi = _sample_rf_pixels(
            item["image_bgr"], band, item["gt_wear_mask"], item["datum"],
            max_samples=1600, rng=rng, include_gabor=True,
        )
        Xs.append(Xi)
        ys.append(yi)
    X_tr = np.vstack(Xs)
    y_tr = np.concatenate(ys)
    rf = RandomForestClassifier(
        n_estimators=60, max_depth=12, min_samples_leaf=8,
        random_state=seed, n_jobs=-1,
    )
    rf.fit(X_tr, y_tr)
    _, feat_names = extract_pixel_features(train_items[0]["image_bgr"], datum=train_items[0]["datum"], include_gabor=True)
    feat_imp = dict(zip(feat_names, [float(x) for x in rf.feature_importances_]))

    methods = ["otsu_sat", "adaptive_gray", "canny_morph", "texture_gradient_lab", "watershed", "random_forest"]
    all_rows: list[dict[str, Any]] = []
    example_vis: dict[str, Any] = {}

    for item in test_items:
        img = item["image_bgr"]
        tm = item["tool_mask"]
        datum = item["datum"]
        gt = item["gt_wear_mask"]
        band, d_map = _edge_band_mask(tm, datum, max_d_px=260.0)
        gt_meas = measure_wear_land(gt, datum, um_per_px=item["um_per_px"], n_stations=11, max_search_px=300)

        preds = {
            "otsu_sat": seg_otsu_adaptive(img, tm, datum, max_d_px=260.0),
            "adaptive_gray": seg_adaptive_thresh(img, tm, datum, max_d_px=260.0),
            "canny_morph": seg_canny_morph(img, tm, datum, max_d_px=260.0),
            "texture_gradient_lab": seg_texture_gradient_lab(img, tm, datum, max_d_px=260.0),
            "watershed": seg_watershed(img, tm, datum, max_d_px=260.0),
            "random_forest": _keep_edge_anchored(
                _predict_rf_mask(rf, img, band, datum, include_gabor=True), d_map
            ),
        }

        for mname in methods:
            pmask = preds[mname]
            sm = compute_segmentation_metrics(pmask, gt, um_per_px=item["um_per_px"])
            pm = measure_wear_land(pmask, datum, um_per_px=item["um_per_px"], n_stations=11, max_search_px=300)
            failed = not pm.status.startswith("VALID")
            mean_err = (pm.vb_b_mean_um - gt_meas.vb_b_mean_um) if (not failed and gt_meas.vb_b_mean_um is not None) else float("nan")
            max_err = (pm.vb_max_continuous_um - gt_meas.vb_max_continuous_um) if (not failed and gt_meas.vb_max_continuous_um is not None) else float("nan")
            all_rows.append({
                "specimen_id": item["specimen_id"],
                "profile_type": item["profile_type"],
                "method": mname,
                "dice": sm["dice"],
                "iou": sm["iou"],
                "bf1": sm["bf1"],
                "hausdorff_um": sm["hausdorff_um"],
                "failed": bool(failed),
                "status": pm.status,
                "vb_mean_err_um": float(mean_err),
                "vb_mean_abs_err_um": float(abs(mean_err)) if np.isfinite(mean_err) else float("nan"),
                "vb_max_err_um": float(max_err),
                "vb_max_abs_err_um": float(abs(max_err)) if np.isfinite(max_err) else float("nan"),
                "gt_vb_mean_um": float(gt_meas.vb_b_mean_um) if gt_meas.vb_b_mean_um is not None else float("nan"),
                "gt_vb_max_um": float(gt_meas.vb_max_continuous_um) if gt_meas.vb_max_continuous_um is not None else float("nan"),
            })

        if item["profile_type"] == "narrow_notch" and not example_vis:
            example_vis = {"item": item, "preds": preds}

    df = pd.DataFrame(all_rows)
    summary: dict[str, Any] = {}
    for mname in methods:
        sub = df[df["method"] == mname]
        ok = sub[~sub["failed"]]
        summary[mname] = {
            "n_test": int(len(sub)),
            "failure_rate": float(sub["failed"].mean()),
            "dice_mean": float(sub["dice"].mean()),
            "dice_median": float(sub["dice"].median()),
            "iou_mean": float(sub["iou"].mean()),
            "bf1_mean": float(sub["bf1"].mean()),
            "hausdorff_um_median": float(sub["hausdorff_um"].dropna().median()) if sub["hausdorff_um"].notna().any() else None,
            "vb_mean_abs_err_um_median": float(ok["vb_mean_abs_err_um"].median()) if len(ok) else None,
            "vb_mean_rmse_um": float(np.sqrt(np.mean(ok["vb_mean_err_um"] ** 2))) if len(ok) else None,
            "vb_max_abs_err_um_median": float(ok["vb_max_abs_err_um"].median()) if len(ok) else None,
            "vb_max_rmse_um": float(np.sqrt(np.mean(ok["vb_max_err_um"] ** 2))) if len(ok) else None,
            "high_iou_but_bad_vbmax_count": int(((ok["iou"] >= 0.80) & (ok["vb_max_abs_err_um"] > 15.0)).sum()),
        }

    return {
        "label_provenance": "SYNTHETIC_GROUND_TRUTH_WEAR_LAND",
        "n_train_specimens": len(train_items),
        "n_test_specimens": len(test_items),
        "leakage_check": "PASSED_DISJOINT_SPECIMEN_IDS",
        "rf_feature_importances": dict(sorted(feat_imp.items(), key=lambda kv: -kv[1])),
        "summary_by_method": summary,
        "per_specimen_records": all_rows,
        "_example_vis": example_vis,  # stripped before JSON dump
    }


# ---------------------------------------------------------------------------
# Tier 2: Real CT002_3 masks (Tool_Area=170 SILHOUETTES, NOT wear-land masks!)
# ---------------------------------------------------------------------------

def run_tier2_ct002_3_tool_area(seed: int = GLOBAL_SEED) -> dict[str, Any]:
    """Evaluate classical + leave-one-view-out RF on CT002_3 real Tool_Area=170 PNG masks."""
    pairs = load_ct002_3_pairs()
    rng = np.random.default_rng(seed)
    rows: list[dict[str, Any]] = []
    pixel_hist: dict[str, dict[str, int]] = {}

    # Downsample by 4x for fast CPU pixel RF (512x384) while keeping exact full-res classical eval
    for p in pairs:
        vals, cnts = np.unique(p["mask"], return_counts=True)
        pixel_hist[p["mask_name"]] = {str(int(v)): int(c) for v, c in zip(vals, cnts)}
        gt_tool = p["mask"] == 170
        img = p["image_bgr"]
        h, w = img.shape[:2]

        # (a) Otsu on grayscale (masking scale bar box)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        otsu_m = otsu > 0
        otsu_m[int(h * 0.87):, int(w * 0.85):] = False
        # (b) Canny + morphological closing largest CC
        ed = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 1.0), 30, 90)
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
        cl = cv2.morphologyEx(ed, cv2.MORPH_CLOSE, k)
        # Fill largest contour
        cnts_cv, _ = cv2.findContours(cl, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cm = np.zeros((h, w), dtype=bool)
        if cnts_cv:
            biggest = max(cnts_cv, key=cv2.contourArea)
            cv2.drawContours(cm_u8 := np.zeros((h, w), np.uint8), [biggest], -1, 1, -1)
            cm = cm_u8 > 0
        # (c) Fixed dark-bg threshold (ExtraDrey tool mask baseline)
        ext_m = extract_tool_mask_extradrey(img, bg_thresh=22)

        for mname, pm in [("otsu_gray", otsu_m), ("canny_contour_fill", cm), ("dark_bg_morph", ext_m)]:
            sm = compute_segmentation_metrics(pm, gt_tool, um_per_px=1.0, max_boundary_pts=1000)
            rows.append({"view": p["image_name"], "method": mname, **sm})

    # Leave-one-view-out RF (explicitly labeled single-specimen n=1 edge!)
    small_pairs = []
    for p in pairs:
        im_s = cv2.resize(p["image_bgr"], (512, 384), interpolation=cv2.INTER_AREA)
        mk_s = cv2.resize((p["mask"] == 170).astype(np.uint8), (512, 384), interpolation=cv2.INTER_NEAREST) > 0
        small_pairs.append((p["image_name"], im_s, mk_s))

    for i in range(len(small_pairs)):
        val_name, val_im, val_mk = small_pairs[i]
        Xs, ys = [], []
        for j, (_, tr_im, tr_mk) in enumerate(small_pairs):
            if j == i:
                continue
            roi = np.ones(tr_mk.shape, dtype=bool)
            Xi, yi = _sample_rf_pixels(tr_im, roi, tr_mk, None, max_samples=2500, rng=rng, include_gabor=False)
            Xs.append(Xi)
            ys.append(yi)
        rf = RandomForestClassifier(n_estimators=50, max_depth=10, random_state=seed, n_jobs=-1)
        rf.fit(np.vstack(Xs), np.concatenate(ys))
        pred_s = _predict_rf_mask(rf, val_im, np.ones(val_mk.shape, dtype=bool), None, include_gabor=False)
        sm = compute_segmentation_metrics(pred_s, val_mk, um_per_px=1.0)
        rows.append({"view": val_name, "method": "rf_leave_one_view_out_SINGLE_EDGE", **sm})

    df = pd.DataFrame(rows)
    summary = {}
    for mname, grp in df.groupby("method"):
        summary[mname] = {
            "n_views": int(len(grp)),
            "dice_mean": float(grp["dice"].mean()),
            "iou_mean": float(grp["iou"].mean()),
            "bf1_mean": float(grp["bf1"].mean()),
            "hausdorff_px_mean": float(grp["hausdorff_um"].mean()),  # 1.0 factor = px here!
        }

    return {
        "label_provenance": "REAL_CT002_3_TOOL_AREA_170_SILHOUETTE_ONLY",
        "warning": (
            "CT002_3 PNG masks contain ONLY {0: Background, 170: Tool_Area} for ONE 0s baseline edge "
            "(no Flank_Wear=85, no Adhesion=255). High Dice here evaluates TOOL-SILHOUETTE extraction, "
            "NOT flank-wear-land segmentation! RF leave-one-view-out shares the same single specimen."
        ),
        "mask_pixel_histograms": pixel_hist,
        "summary_by_method": summary,
        "per_view_records": rows,
    }


# ---------------------------------------------------------------------------
# Tier 3: Real ExtraDrey CT017-CT019 calibrated VB_Max agreement (no GT masks!)
# ---------------------------------------------------------------------------

def run_tier3_extradrey_real_agreement(seed: int = GLOBAL_SEED) -> dict[str, Any]:
    """Compare classical baselines + leave-one-tool-out weak-label RF on real ExtraDrey FF images."""
    meta_df = load_extradrey_metadata()
    edges = ("CT017_1", "CT018_1", "CT019_1")
    # Load representative non-zero FF 150x images (keep downscaled 512x384 copies for RF speed)
    items = []
    for edge in edges:
        sub_meta = meta_df[meta_df["edge_id"] == edge].set_index("time_s")["vb_max_um"].to_dict()
        for meta, img in iter_extradrey_tar_images(edge, views=("FF",), include_low_mag=False, include_high_mag=True):
            t_s = meta["time_s"]
            if t_s == 0 or t_s not in sub_meta or pd.isna(sub_meta[t_s]):
                continue
            sb = detect_extradrey_scalebar(img, known_length_um=100.0)
            if not sb.valid:
                continue
            tm = extract_tool_mask_extradrey(img)
            datum = extract_cutting_edge_datum(tm, side="upper_right", inlier_thresh_px=24.0, seed=seed)
            if not datum.valid:
                continue
            # Downsample 2x (1024x768) for speed while scaling datum & um_per_px EXACTLY!
            scale = 0.5
            im_s = cv2.resize(img, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
            tm_s = cv2.resize(tm.astype(np.uint8), (im_s.shape[1], im_s.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
            datum_s = CuttingEdgeDatum(
                valid=datum.valid, reason=datum.reason,
                p0=(datum.p0[0] * scale, datum.p0[1] * scale),
                tangent=datum.tangent, inward_normal=datum.inward_normal,
                angle_deg=datum.angle_deg, inlier_ratio=datum.inlier_ratio,
                residual_mad_px=datum.residual_mad_px * scale,
                n_inliers=datum.n_inliers, n_total=datum.n_total,
            )
            weak_mask = segment_extradrey_wear_band_baseline(im_s, tm_s, datum_s, max_search_px=150)
            items.append({
                "filename": meta["filename"],
                "tool_id": meta["tool_id"],
                "edge_id": edge,
                "time_s": t_s,
                "gt_vb_max_um": float(sub_meta[t_s]),
                "um_per_px": float(sb.um_per_px / scale),
                "image_bgr": im_s,
                "tool_mask": tm_s,
                "datum": datum_s,
                "weak_label_mask": weak_mask,
            })

    rng = np.random.default_rng(seed)
    rows: list[dict[str, Any]] = []
    tools = sorted(set(it["tool_id"] for it in items))

    # Leave-one-parent-tool-out RF trained on weak classical pseudo-labels of OTHER 2 tools
    rf_preds: dict[str, np.ndarray] = {}
    for held in tools:
        tr_items = [it for it in items if it["tool_id"] != held]
        te_items = [it for it in items if it["tool_id"] == held]
        assert_no_specimen_leakage(
            [it["tool_id"] for it in tr_items],
            [it["tool_id"] for it in te_items],
            context=f"E06_Tier3_LOTO_{held}",
        )
        # Subsample every 3rd timestamp for crisp speed
        Xs, ys = [], []
        for it in tr_items[::2]:
            band, _ = _edge_band_mask(it["tool_mask"], it["datum"], max_d_px=170.0)
            Xi, yi = _sample_rf_pixels(
                it["image_bgr"], band, it["weak_label_mask"], it["datum"],
                max_samples=1200, rng=rng, include_gabor=False,
            )
            if len(yi) > 0 and len(np.unique(yi)) == 2:
                Xs.append(Xi)
                ys.append(yi)
        rf = RandomForestClassifier(n_estimators=50, max_depth=10, min_samples_leaf=10, random_state=seed, n_jobs=-1)
        rf.fit(np.vstack(Xs), np.concatenate(ys))
        for it in te_items:
            band, d_map = _edge_band_mask(it["tool_mask"], it["datum"], max_d_px=170.0)
            pm = _predict_rf_mask(rf, it["image_bgr"], band, it["datum"], include_gabor=False)
            rf_preds[it["filename"]] = _keep_edge_anchored(pm, d_map, anchor_px=14.0, min_area=60)

    # Evaluate all methods against Experiment_Documentation.xlsx VB_Max (µm)
    methods = ["otsu_sat", "canny_morph", "texture_gradient_lab", "watershed", "rf_weak_loto"]
    for it in items:
        im, tm, datum = it["image_bgr"], it["tool_mask"], it["datum"]
        preds = {
            "otsu_sat": seg_otsu_adaptive(im, tm, datum, max_d_px=170.0),
            "canny_morph": seg_canny_morph(im, tm, datum, max_d_px=170.0),
            "texture_gradient_lab": seg_texture_gradient_lab(im, tm, datum, max_d_px=170.0),
            "watershed": seg_watershed(im, tm, datum, max_d_px=170.0),
            "rf_weak_loto": rf_preds[it["filename"]],
        }
        for mname in methods:
            meas = measure_wear_land(preds[mname], datum, um_per_px=it["um_per_px"], n_stations=11, max_search_px=200)
            valid = meas.status.startswith("VALID")
            rows.append({
                "filename": it["filename"],
                "tool_id": it["tool_id"],
                "time_s": it["time_s"],
                "method": mname,
                "gt_vb_max_um": it["gt_vb_max_um"],
                "pred_vb_max_cont_um": meas.vb_max_continuous_um if valid else None,
                "pred_vb_b_mean_11_um": meas.vb_b_mean_um if valid else None,
                "status": meas.status,
                "failed": not valid,
                "err_vb_max_um": (meas.vb_max_continuous_um - it["gt_vb_max_um"]) if valid else None,
            })

    df = pd.DataFrame(rows)
    summary = {}
    for mname in methods:
        sub = df[df["method"] == mname]
        ok = sub[~sub["failed"]].dropna(subset=["err_vb_max_um"])
        if len(ok) > 2:
            r_sp, _ = stats.spearmanr(ok["gt_vb_max_um"], ok["pred_vb_max_cont_um"])
            r_sp_m, _ = stats.spearmanr(ok["gt_vb_max_um"], ok["pred_vb_b_mean_11_um"])
            errs = ok["err_vb_max_um"].to_numpy(dtype=float)
            summary[mname] = {
                "n_total": int(len(sub)),
                "n_measured": int(len(ok)),
                "failure_rate": float(sub["failed"].mean()),
                "bias_um": float(np.mean(errs)),
                "mae_um": float(np.mean(np.abs(errs))),
                "rmse_um": float(np.sqrt(np.mean(errs ** 2))),
                "spearman_rho_vbmax": float(r_sp),
                "spearman_rho_vbmean11": float(r_sp_m),
            }
        else:
            summary[mname] = {
                "n_total": int(len(sub)), "n_measured": int(len(ok)),
                "failure_rate": float(sub["failed"].mean()),
                "bias_um": None, "mae_um": None, "rmse_um": None,
                "spearman_rho_vbmax": None, "spearman_rho_vbmean11": None,
            }

    return {
        "label_provenance": "REAL_EXTRADREY_NO_PIXEL_MASKS_VBMAX_ONLY",
        "warning": (
            "NO ground-truth pixel wear-land masks exist for CT017_1-CT019_1. "
            "rf_weak_loto is trained on weak classical pseudo-labels of the other 2 parent tools "
            "(strict leave-one-tool-out, zero leakage) and evaluated against spreadsheet VB_Max (µm)."
        ),
        "n_images": int(len(items)),
        "tools": tools,
        "summary_by_method": summary,
        "per_image_records": rows,
    }


# ---------------------------------------------------------------------------
# Metric-mismatch demonstration: high IoU/Dice vs catastrophic µm error!
# ---------------------------------------------------------------------------

def demonstrate_iou_vs_um_mismatch() -> dict[str, Any]:
    """Construct controlled boundary errors proving IoU/Dice can hide large µm errors."""
    h, w = 320, 1200
    um_per_px = 1.0
    datum = CuttingEdgeDatum(
        valid=True, reason="ANALYTICAL",
        p0=(0.0, 20.0), tangent=(1.0, 0.0), inward_normal=(0.0, 1.0),
        angle_deg=0.0, inlier_ratio=1.0, residual_mad_px=0.0, n_inliers=100, n_total=100,
    )
    # GT wear band: 150 µm uniform + 1 narrow notch (width 55 µm, depth +85 µm -> peak 235 µm)
    xs = np.arange(w, dtype=np.float64)
    w_gt = 150.0 + 85.0 * np.exp(-0.5 * ((xs - 600.0) / 18.0) ** 2)
    gt = np.zeros((h, w), dtype=bool)
    for x in range(w):
        gt[20:20 + int(round(w_gt[x])), x] = True

    def _mask_from_profile(wp: np.ndarray) -> np.ndarray:
        m = np.zeros((h, w), dtype=bool)
        for x in range(w):
            end = min(h, 20 + max(0, int(round(wp[x]))))
            m[20:end, x] = True
        return m

    scenarios = {
        "missed_narrow_notch_85um": np.full(w, 150.0),
        "false_debris_spike_135um": w_gt + 135.0 * np.exp(-0.5 * ((xs - 260.0) / 10.0) ** 2),
        "uniform_bias_plus_18um": w_gt + 18.0,
        "uniform_bias_minus_18um": w_gt - 18.0,
        "high_freq_ripple_pm12um": w_gt + 12.0 * np.sin(2.0 * np.pi * xs / 60.0),
        "coarse_shift_plus_45um": w_gt + 45.0,
    }
    gt_meas = measure_wear_land(gt, datum, um_per_px=um_per_px, n_stations=11, active_span_s_px=(0.0, float(w - 1)))
    results = []
    for name, prof in scenarios.items():
        pm = _mask_from_profile(prof)
        sm = compute_segmentation_metrics(pm, gt, um_per_px=um_per_px)
        mm = measure_wear_land(pm, datum, um_per_px=um_per_px, n_stations=11, active_span_s_px=(0.0, float(w - 1)))
        results.append({
            "scenario": name,
            "dice": sm["dice"],
            "iou": sm["iou"],
            "bf1": sm["bf1"],
            "hausdorff_um": sm["hausdorff_um"],
            "vb_mean_err_um": float(mm.continuous_mean_um - gt_meas.continuous_mean_um),
            "vb_max_err_um": float(mm.vb_max_continuous_um - gt_meas.vb_max_continuous_um),
            "abs_vb_max_err_um": float(abs(mm.vb_max_continuous_um - gt_meas.vb_max_continuous_um)),
            "exceeds_15um_tolerance": bool(abs(mm.vb_max_continuous_um - gt_meas.vb_max_continuous_um) > 15.0 or abs(mm.continuous_mean_um - gt_meas.continuous_mean_um) > 15.0),
        })
    return {
        "gt_vb_mean_um": float(gt_meas.continuous_mean_um),
        "gt_vb_max_um": float(gt_meas.vb_max_continuous_um),
        "scenarios": results,
    }


def run_e06() -> dict[str, Any]:
    t0 = time.perf_counter()
    ensure_dirs()
    print("[E06] Tier 1: Synthetic GT flank-wear-land benchmark (6 methods, specimen-level split)...")
    t1 = run_tier1_synthetic_benchmark(seed=GLOBAL_SEED)
    print("[E06] Tier 2: Real CT002_3 Tool_Area=170 silhouette masks...")
    t2 = run_tier2_ct002_3_tool_area(seed=GLOBAL_SEED)
    print("[E06] Tier 3: Real ExtraDrey CT017-CT019 calibrated VB_Max agreement (leave-one-tool-out)...")
    t3 = run_tier3_extradrey_real_agreement(seed=GLOBAL_SEED)
    print("[E06] Metric-mismatch analysis (IoU/Dice vs physical µm error)...")
    mismatch = demonstrate_iou_vs_um_mismatch()

    runtime_s = time.perf_counter() - t0
    t1_json = {k: v for k, v in t1.items() if k != "_example_vis"}
    out = {
        "experiment": "E06_segmentation_baselines",
        "git_commit": get_git_commit(),
        "seed": GLOBAL_SEED,
        "runtime_s": float(runtime_s),
        "cpu_only_no_pytorch": True,
        "tier1_synthetic_gt": t1_json,
        "tier2_real_ct002_3_tool_area": t2,
        "tier3_real_extradrey_vbmax": t3,
        "metric_mismatch_demo": mismatch,
    }
    save_json(RESULTS_DIR / "e06_segmentation.json", out)
    print(f"[E06] Done in {runtime_s:.2f}s -> results/e06_segmentation.json")
    return out, t1.get("_example_vis", {})


if __name__ == "__main__":
    run_e06()
