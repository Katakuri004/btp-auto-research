"""Shared utilities for E04 Image Registration Benchmark on ExtraDrey v1.0.

All operations run CPU-only and read JPEG frames selectively from TAR archives
without extracting 3 GB to disk.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import file_digest
from pathlib import Path
import tarfile
import time
from typing import Dict, List, Optional, Sequence, Tuple

import cv2 as cv
import numpy as np

# Repository and ExtraDrey constants
REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_ROOT = REPO_ROOT / "data" / "public" / "extradrey-v1"
OUT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = OUT_DIR / "results"
FIGURES_DIR = OUT_DIR / "figures"

WIDTH, HEIGHT = 2048, 1536
CROP_H = 1344  # Baseline annotation crop limit (rows >= 1344 hold bar + text + banner)
STATIONS = np.arange(384, 1537, 96)
CENTERED_2_3 = np.array([[2.0 / 3.0, 0.0, (WIDTH - 1) / 6.0],
                         [0.0, 2.0 / 3.0, (HEIGHT - 1) / 6.0]], dtype=np.float64)

EXPECTED_SHA256 = {
    "CT017_1": "ac4fcde0b90bf006b30c045c56fcf451baec4aae602884f0728edff44320cac7",
    "CT018_1": "3b4d34bde0c06e8553273122871b3ed99b752d977788c1d4c5915fba7f39fb14",
    "CT019_1": "c01a17665e588d3c8c761ad9d036ed42c52d65ffd38e11beb423e8118d399094",
}

ARCHIVE_RANGES = {
    "CT017_1": (0, 420),
    "CT018_1": (0, 450),
    "CT019_1": (0, 600),
}

# Verified burned-in blue 100 µm scale bar & text ROI (covers both 100× and 150×)
BAR_REGION = (1800, 1390, 2048, 1510)  # x0, y0, x1, y1
LABEL_BOX = (1882, 1451, 1981, 1486)   # x0, y0, x1, y1
BAR_CORE_ROWS = (1416, 1419)           # y0, y1
BAR_SEARCH_COLS = (1820, 2020)         # x0, x1

DEFAULT_SEED = 20261227


def setup_determinism() -> None:
    cv.setNumThreads(1)
    cv.ocl.setUseOpenCL(False)
    cv.setRNGSeed(DEFAULT_SEED)


def verify_sha256(path: Path, expected: Optional[str] = None) -> str:
    with path.open("rb") as f:
        digest = file_digest(f, "sha256").hexdigest()
    if expected is not None and digest != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {digest} != {expected}")
    return digest


def load_frames_from_tar(
    edge: str,
    times: Optional[Sequence[int]] = None,
    tags: Sequence[str] = ("FF", "FFL"),
    data_root: Path = DATA_ROOT,
) -> Dict[Tuple[int, str], np.ndarray]:
    """Selectively decode requested (time_s, tag) BGR frames from an uncompressed TAR."""
    tar_path = data_root / f"{edge}.tar"
    wanted_times = set(times) if times is not None else None
    frames: Dict[Tuple[int, str], np.ndarray] = {}
    with tarfile.open(tar_path, mode="r:") as tar:
        for member in tar:
            if not member.isfile() or "/Images/Image/" not in member.name:
                continue
            fname = Path(member.name).name
            if not fname.endswith(".jpg"):
                continue
            # Expected: CT017_1_150s_FF.jpg
            parts = fname[:-4].split("_")
            if len(parts) < 4:
                continue
            tag = parts[-1]
            if tag not in tags:
                continue
            t_str = parts[-2]
            if not t_str.endswith("s"):
                continue
            t_val = int(t_str[:-1])
            if wanted_times is not None and t_val not in wanted_times:
                continue
            fobj = tar.extractfile(member)
            if fobj is None:
                continue
            raw = fobj.read(50 * 1024 * 1024 + 1)
            if len(raw) > 50 * 1024 * 1024:
                raise ValueError(f"Archive member exceeds 50 MB: {member.name}")
            buf = np.frombuffer(raw, dtype=np.uint8)
            im = cv.imdecode(buf, cv.IMREAD_COLOR | cv.IMREAD_IGNORE_ORIENTATION)
            if im is None or im.shape != (HEIGHT, WIDTH, 3):
                raise ValueError(f"Unexpected shape at {member.name}: {None if im is None else im.shape}")
            frames[(t_val, tag)] = im
    return frames


def detect_scale_bar(im: np.ndarray, setup_im: Optional[np.ndarray] = None) -> dict:
    """Detect the burned-in blue 100 µm scale bar and compute calibrated µm/px.

    Reports both the integer threshold span (matching baseline ct017_flank_alignment.py)
    and a subpixel FWHM (half-maximum) span from the blue-excess profile.
    """
    y0, y1 = BAR_CORE_ROWS
    x0, x1 = BAR_SEARCH_COLS
    b, g, r = cv.split(im[y0:y1, x0:x1].astype(np.int16))
    excess = b - np.maximum(g, r)
    blue = excess > 70
    row_spans = []
    for row in blue:
        xs = np.flatnonzero(row)
        if len(xs) and xs[-1] - xs[0] + 1 == len(xs):
            row_spans.append(len(xs))
    int_span_px = int(np.median(row_spans)) if len(row_spans) == (y1 - y0) else None

    # Subpixel FWHM span from mean row profile
    prof = excess.mean(axis=0).astype(np.float64)
    peak = float(prof.max())
    fwhm_span_px = None
    x_left_sub = None
    x_right_sub = None
    if peak > 80.0:
        thr = 0.5 * peak
        above = np.flatnonzero(prof >= thr)
        if len(above) >= 20 and above[0] > 0 and above[-1] < len(prof) - 1:
            il, ir = int(above[0]), int(above[-1])
            denom_l = max(prof[il] - prof[il - 1], 1e-6)
            denom_r = max(prof[ir] - prof[ir + 1], 1e-6)
            x_left_sub = x0 + il - (prof[il] - thr) / denom_l
            x_right_sub = x0 + ir + (prof[ir] - thr) / denom_r
            fwhm_span_px = float(x_right_sub - x_left_sub)

    label_corr = None
    if setup_im is not None:
        lx0, ly0, lx1, ly1 = LABEL_BOX
        a = cv.cvtColor(im[ly0:ly1, lx0:lx1], cv.COLOR_BGR2GRAY)
        b_ref = cv.cvtColor(setup_im[ly0:ly1, lx0:lx1], cv.COLOR_BGR2GRAY)
        label_corr = float(cv.matchTemplate(a, b_ref, cv.TM_CCOEFF_NORMED)[0, 0])

    # Check exact bounding box of any blue pixels in bottom-right region
    bx0, by0, bx1, by1 = BAR_REGION
    bb, bg, br = cv.split(im[by0:by1, bx0:bx1].astype(np.int16))
    bmask = (bb - np.maximum(bg, br)) > 70
    bys, bxs = np.nonzero(bmask)
    bbox = (
        [int(bx0 + bxs.min()), int(by0 + bys.min()), int(bx0 + bxs.max()), int(by0 + bys.max())]
        if len(bxs)
        else None
    )

    usable = bool(
        int_span_px is not None
        and 45 <= int_span_px <= 125
        and (label_corr is None or label_corr >= 0.98)
    )
    um_per_px_int = 100.0 / int_span_px if int_span_px else None
    um_per_px_fwhm = 100.0 / fwhm_span_px if fwhm_span_px else None
    return {
        "int_span_px": int_span_px,
        "fwhm_span_px": round(fwhm_span_px, 4) if fwhm_span_px is not None else None,
        "um_per_px_int": round(um_per_px_int, 6) if um_per_px_int is not None else None,
        "um_per_px_fwhm": round(um_per_px_fwhm, 6) if um_per_px_fwhm is not None else None,
        "peak_blue_excess": round(peak, 2),
        "label_corr": round(label_corr, 6) if label_corr is not None else None,
        "bar_bbox_xyxy": bbox,
        "usable": usable,
    }


def make_bar_mask(shape_hw: Tuple[int, int] = (HEIGHT, WIDTH)) -> np.ndarray:
    """Boolean mask (uint8 255=keep, 0=exclude) masking only the burned-in bar, text & banner."""
    h, w = shape_hw
    mask = np.full((h, w), 255, dtype=np.uint8)
    if h > CROP_H:
        mask[CROP_H:, :] = 0
    return mask


def make_foreground_mask(gray: np.ndarray, threshold: int = 55, min_depth: int = 64) -> np.ndarray:
    """Interior tool foreground mask (255=keep, 0=exclude) away from clipped black background."""
    fg = (cv.GaussianBlur(gray, (0, 0), 2) > threshold).astype(np.uint8)
    if min_depth > 0:
        dist = cv.distanceTransform(fg, cv.DIST_L2, cv.DIST_MASK_PRECISE)
        return (dist > min_depth).astype(np.uint8) * 255
    return fg * 255


def to_gray(im: np.ndarray, crop: bool = True) -> np.ndarray:
    src = im[:CROP_H] if crop else im
    return cv.cvtColor(src, cv.COLOR_BGR2GRAY) if src.ndim == 3 else src.copy()


def estimate_rigid_ransac(
    src: np.ndarray,
    dst: np.ndarray,
    reproj_threshold: float = 3.0,
    max_iters: int = 3000,
    seed: int = DEFAULT_SEED,
) -> Tuple[Optional[np.ndarray], np.ndarray]:
    """Orientation-preserving strict rigid (SE(2), scale=1.0, det=+1) RANSAC estimator.

    Uses minimal 2-point Kabsch/Procrustes samples and refines on inliers with SVD.
    """
    n = len(src)
    if n < 2:
        return None, np.zeros(n, dtype=bool)
    rng = np.random.default_rng(seed)

    def fit_se2(p: np.ndarray, q: np.ndarray) -> Optional[np.ndarray]:
        pm = p.mean(axis=0)
        qm = q.mean(axis=0)
        pc = p - pm
        qc = q - qm
        h = pc.T @ qc
        u, _, vt = np.linalg.svd(h)
        r = vt.T @ u.T
        if np.linalg.det(r) < 0:
            vt[-1, :] *= -1.0
            r = vt.T @ u.T
        t = qm - r @ pm
        m = np.zeros((2, 3), dtype=np.float64)
        m[:, :2] = r
        m[:, 2] = t
        return m

    best_inliers = np.zeros(n, dtype=bool)
    best_count = 0
    best_err_sum = np.inf
    src_h = np.hstack([src, np.ones((n, 1), dtype=np.float64)])

    # Fast adaptive RANSAC loop
    iters = min(max_iters, max(200, n * 4))
    for _ in range(iters):
        idx = rng.choice(n, size=2, replace=False)
        dp = np.linalg.norm(src[idx[1]] - src[idx[0]])
        if dp < 15.0:
            continue
        m = fit_se2(src[idx], dst[idx])
        if m is None:
            continue
        proj = src_h @ m.T
        errs = np.linalg.norm(proj - dst, axis=1)
        inl = errs <= reproj_threshold
        cnt = int(inl.sum())
        if cnt > best_count or (cnt == best_count and errs[inl].sum() < best_err_sum):
            best_count = cnt
            best_inliers = inl
            best_err_sum = float(errs[inl].sum())

    if best_count < 2:
        return None, best_inliers
    m_ref = fit_se2(src[best_inliers], dst[best_inliers])
    # Re-evaluate inliers after refinement
    proj = src_h @ m_ref.T
    errs = np.linalg.norm(proj - dst, axis=1)
    inl = errs <= reproj_threshold
    if inl.sum() >= 2:
        m_ref = fit_se2(src[inl], dst[inl])
        best_inliers = inl
    return m_ref, best_inliers


def decompose_affine_2x3(mat: np.ndarray) -> dict:
    """Decompose a 2x3 matrix into scale_x, scale_y, shear, rotation_deg, det, tx, ty."""
    a = np.asarray(mat, dtype=np.float64)[:2, :2]
    t = np.asarray(mat, dtype=np.float64)[:2, 2]
    u, s, vt = np.linalg.svd(a)
    det = float(np.linalg.det(a))
    scale_x = float(np.linalg.norm(a[:, 0]))
    scale_y = float(np.linalg.norm(a[:, 1]))
    rot_deg = float(np.degrees(np.arctan2(a[1, 0], a[0, 0])))
    dot = float(np.dot(a[:, 0], a[:, 1]))
    shear = dot / max(scale_x * scale_y, 1e-12)
    return {
        "scale_x": scale_x,
        "scale_y": scale_y,
        "scale_mean": float(np.sqrt(max(det, 0.0))),
        "singular_values": [float(s[0]), float(s[1])],
        "shear_cos": shear,
        "rotation_deg": rot_deg,
        "det": det,
        "tx": float(t[0]),
        "ty": float(t[1]),
    }


def apply_2x3_or_3x3(mat: np.ndarray, pts_xy: np.ndarray) -> np.ndarray:
    m = np.asarray(mat, dtype=np.float64)
    p = np.hstack([pts_xy, np.ones((len(pts_xy), 1), dtype=np.float64)])
    if m.shape == (2, 3):
        return p @ m.T
    q = p @ m.T
    w = np.where(np.abs(q[:, 2:3]) < 1e-12, 1e-12, q[:, 2:3])
    return q[:, :2] / w


def eval_registration_error(
    mat_est: Optional[np.ndarray],
    mat_gt: np.ndarray,
    control_pts: np.ndarray,
    img_center: Tuple[float, float],
    um_per_px: float = 1.0,
) -> dict:
    """Compute geometric errors comparing mat_est vs mat_gt (both map src -> dst).

    Translation error is evaluated properly as the displacement error at the image
    center (avoiding the matrix-origin artifact when rotation/scale != 0).
    """
    if mat_est is None or not np.all(np.isfinite(mat_est)):
        return {
            "ok": False,
            "trans_err_px": None,
            "trans_err_um": None,
            "rot_err_deg": None,
            "scale_err_pct": None,
            "tre_mean_px": None,
            "tre_p90_px": None,
            "tre_mean_um": None,
            "tre_p90_um": None,
        }
    c = np.array([img_center], dtype=np.float64)
    c_est = apply_2x3_or_3x3(mat_est, c)[0]
    c_gt = apply_2x3_or_3x3(mat_gt, c)[0]
    trans_err_px = float(np.linalg.norm(c_est - c_gt))

    est_p = apply_2x3_or_3x3(mat_est, control_pts)
    gt_p = apply_2x3_or_3x3(mat_gt, control_pts)
    errs = np.linalg.norm(est_p - gt_p, axis=1)

    m_est_3 = np.vstack([mat_est, [0, 0, 1]]) if mat_est.shape == (2, 3) else mat_est
    m_gt_3 = np.vstack([mat_gt, [0, 0, 1]]) if mat_gt.shape == (2, 3) else mat_gt
    d_est = decompose_affine_2x3(m_est_3[:2, :])
    d_gt = decompose_affine_2x3(m_gt_3[:2, :])
    rot_diff = (d_est["rotation_deg"] - d_gt["rotation_deg"] + 180.0) % 360.0 - 180.0
    scale_err_pct = 100.0 * (d_est["scale_mean"] / max(d_gt["scale_mean"], 1e-12) - 1.0)
    return {
        "ok": True,
        "trans_err_px": trans_err_px,
        "trans_err_um": trans_err_px * um_per_px,
        "rot_err_deg": float(abs(rot_diff)),
        "scale_err_pct": float(abs(scale_err_pct)),
        "tre_mean_px": float(errs.mean()),
        "tre_p90_px": float(np.percentile(errs, 90)),
        "tre_mean_um": float(errs.mean() * um_per_px),
        "tre_p90_um": float(np.percentile(errs, 90) * um_per_px),
    }


def make_similarity_matrix(
    dx: float,
    dy: float,
    angle_deg: float,
    scale: float,
    center: Tuple[float, float],
) -> np.ndarray:
    """Build 2x3 matrix rotating/scaling around center then translating by (dx, dy)."""
    m = cv.getRotationMatrix2D(center, -angle_deg, scale)  # positive angle = CW in image coords
    m[0, 2] += dx
    m[1, 2] += dy
    return m.astype(np.float64)


# ---------------------------------------------------------------------------
# Registration methods (unified signature: src_gray, dst_gray -> result dict)
# ---------------------------------------------------------------------------

def _hann_window(shape_hw: Tuple[int, int]) -> np.ndarray:
    h, w = shape_hw
    return cv.createHanningWindow((w, h), cv.CV_32F)


def register_phase_corr_translation(
    src_gray: np.ndarray,
    dst_gray: np.ndarray,
    **kwargs,
) -> dict:
    """Hann-windowed FFT phase correlation (translation only)."""
    t0 = time.perf_counter()
    a = src_gray.astype(np.float32)
    b = dst_gray.astype(np.float32)
    win = _hann_window(a.shape)
    (dx, dy), resp = cv.phaseCorrelate(a, b, win)
    mat = np.array([[1.0, 0.0, float(dx)], [0.0, 1.0, float(dy)]], dtype=np.float64)
    dt_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "matrix": mat,
        "runtime_ms": dt_ms,
        "ok": bool(np.isfinite(mat).all()),
        "response": float(resp),
        "transform_type": "translation",
    }


def register_phase_corr_logpolar(
    src_gray: np.ndarray,
    dst_gray: np.ndarray,
    downscale: float = 0.5,
    **kwargs,
) -> dict:
    """Fourier-Mellin (log-polar magnitude phase correlation) for rotation+scale+translation."""
    t0 = time.perf_counter()
    h0, w0 = src_gray.shape
    a = cv.resize(src_gray, None, fx=downscale, fy=downscale, interpolation=cv.INTER_AREA).astype(np.float32)
    b = cv.resize(dst_gray, None, fx=downscale, fy=downscale, interpolation=cv.INTER_AREA).astype(np.float32)
    h, w = a.shape
    win = _hann_window((h, w))

    # High-pass FFT magnitude (spatial scale s <-> frequency scale 1/s!)
    fa = np.fft.fftshift(np.abs(np.fft.fft2(a * win)))
    fb = np.fft.fftshift(np.abs(np.fft.fft2(b * win)))
    fa = np.log1p(fa).astype(np.float32)
    fb = np.log1p(fb).astype(np.float32)

    center = (w / 2.0, h / 2.0)
    max_r = min(w, h) / 2.0
    lp_size = (w, h)
    m_log = w / np.log(max_r)
    lp_a = cv.warpPolar(fa, lp_size, center, max_r, cv.WARP_POLAR_LOG + cv.INTER_LINEAR)
    lp_b = cv.warpPolar(fb, lp_size, center, max_r, cv.WARP_POLAR_LOG + cv.INTER_LINEAR)
    # Suppress DC / very low and very high Nyquist frequencies
    lp_a[:, : max(4, w // 20)] = 0.0
    lp_b[:, : max(4, w // 20)] = 0.0
    lp_a[:, -max(4, w // 12) :] = 0.0
    lp_b[:, -max(4, w // 12) :] = 0.0

    (sx, sy), resp_rs = cv.phaseCorrelate(lp_a, lp_b, win)
    angle_deg = (sy / h) * 360.0
    # Keep smallest angle modulo 180 deg (FFT magnitude is 180-deg symmetric)
    if angle_deg > 90.0:
        angle_deg -= 180.0
    elif angle_deg < -90.0:
        angle_deg += 180.0
    # Spatial zoom-in by s shrinks frequency radius by 1/s => negative log-radius shift
    scale = float(np.exp(-sx / m_log))

    if not (0.5 <= scale <= 2.0):
        dt_ms = (time.perf_counter() - t0) * 1000.0
        return {"matrix": None, "runtime_ms": dt_ms, "ok": False, "response": float(resp_rs), "transform_type": "similarity"}

    # Warp src by recovered (angle, scale) around center, then recover translation via phase correlation
    full_center = (w0 / 2.0, h0 / 2.0)
    m_rs_s = cv.getRotationMatrix2D(center, -angle_deg, scale)
    warped = cv.warpAffine(a, m_rs_s, (w, h), flags=cv.INTER_LINEAR)
    (dx_s, dy_s), resp_t = cv.phaseCorrelate(warped, b, win)
    dx, dy = dx_s / downscale, dy_s / downscale
    mat = make_similarity_matrix(dx, dy, angle_deg, scale, full_center)
    dt_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "matrix": mat,
        "runtime_ms": dt_ms,
        "ok": bool(mat is not None and np.isfinite(mat).all()),
        "response": float(resp_t),
        "response_rs": float(resp_rs),
        "transform_type": "similarity",
    }


def register_ecc(
    src_gray: np.ndarray,
    dst_gray: np.ndarray,
    motion: str = "euclidean",
    downscale: float = 0.5,
    max_iters: int = 120,
    eps: float = 1e-4,
    mask: Optional[np.ndarray] = None,
    **kwargs,
) -> dict:
    """Enhanced Correlation Coefficient (ECC) alignment on downscaled image with full-res matrix."""
    t0 = time.perf_counter()
    mode_map = {
        "translation": cv.MOTION_TRANSLATION,
        "euclidean": cv.MOTION_EUCLIDEAN,
        "affine": cv.MOTION_AFFINE,
    }
    warp_mode = mode_map[motion]

    a = cv.resize(src_gray, None, fx=downscale, fy=downscale, interpolation=cv.INTER_AREA)
    b = cv.resize(dst_gray, None, fx=downscale, fy=downscale, interpolation=cv.INTER_AREA)
    m_small = None
    if mask is not None:
        m_small = cv.resize(mask, (b.shape[1], b.shape[0]), interpolation=cv.INTER_NEAREST)

    # Note: findTransformECC returns warp mapping template(a) -> input(b) when warpInverse=True
    # or input(b) -> template(a) by default. We pass WARP_INVERSE_MAP=False and invert if needed:
    # Actually cv.findTransformECC(template, input, warp, mode): returns warp mapping template -> input!
    # Wait: OpenCV docs say warp maps input (dst) coordinates to template (src) coordinates unless
    # WARP_INVERSE_MAP is set. So calling (src, dst, warp, ..., WARP_INVERSE_MAP) maps src -> dst!
    warp = np.eye(2, 3, dtype=np.float32)
    criteria = (cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_COUNT, max_iters, eps)
    try:
        cc, warp = cv.findTransformECC(
            a, b, warp, warp_mode, criteria, inputMask=m_small, gaussFiltSize=5
        )
        # findTransformECC(template=a, inputImage=b) returns warp mapping a -> b directly.
        m_ab = warp.astype(np.float64)
        m_ab[0, 2] /= downscale
        m_ab[1, 2] /= downscale
        ok = bool(np.isfinite(m_ab).all())
    except cv.error:
        cc, m_ab, ok = 0.0, None, False

    dt_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "matrix": m_ab,
        "runtime_ms": dt_ms,
        "ok": ok,
        "response": float(cc),
        "transform_type": motion,
    }


def extract_features(
    gray: np.ndarray,
    method: str = "sift",
    mask: Optional[np.ndarray] = None,
    nfeatures: int = 6000,
    sift_contrast: float = 0.025,
) -> Tuple[np.ndarray, Optional[np.ndarray], np.ndarray]:
    """Return (pts_xy [N,2], descriptors [N,D], sizes [N]) for SIFT or ORB."""
    if method == "sift":
        det = cv.SIFT_create(nfeatures=nfeatures, contrastThreshold=sift_contrast)
        kps, desc = det.detectAndCompute(gray, mask)
    elif method == "orb":
        det = cv.ORB_create(nfeatures=nfeatures, scaleFactor=1.2, nlevels=8)
        kps, desc = det.detectAndCompute(gray, mask)
    else:
        raise ValueError(f"Unsupported detector: {method}")
    if not kps or desc is None or len(kps) == 0:
        return np.zeros((0, 2), dtype=np.float32), None, np.zeros((0,), dtype=np.float32)
    pts = np.array([k.pt for k in kps], dtype=np.float32)
    sizes = np.array([k.size for k in kps], dtype=np.float32)
    return pts, desc, sizes


def filter_interior_keypoints(
    pts: np.ndarray,
    desc: Optional[np.ndarray],
    sizes: np.ndarray,
    gray: np.ndarray,
    threshold: int = 55,
    min_depth: int = 64,
    size_mult: float = 7.0,
) -> Tuple[np.ndarray, Optional[np.ndarray]]:
    """Replicates baseline ct017_flank_alignment.py interior distance-transform filter."""
    if desc is None or len(pts) == 0:
        return np.zeros((0, 2), dtype=np.float32), None
    h, w = gray.shape
    fg = (cv.GaussianBlur(gray, (0, 0), 2) > threshold).astype(np.uint8)
    depth = cv.distanceTransform(fg, cv.DIST_L2, cv.DIST_MASK_PRECISE)
    keep = []
    for i in range(len(pts)):
        x = int(np.clip(round(float(pts[i, 0])), 0, w - 1))
        y = int(np.clip(round(float(pts[i, 1])), 0, h - 1))
        if depth[y, x] > max(min_depth, size_mult * float(sizes[i])):
            keep.append(i)
    if not keep:
        return np.zeros((0, 2), dtype=np.float32), None
    return pts[keep], desc[keep]


def match_mutual_ratio(
    desc_a: Optional[np.ndarray],
    desc_b: Optional[np.ndarray],
    norm: int = cv.NORM_L2,
    ratio: float = 0.80,
) -> List[Tuple[int, int]]:
    if desc_a is None or desc_b is None or min(len(desc_a), len(desc_b)) < 2:
        return []
    matcher = cv.BFMatcher(norm)

    def best(x, y):
        pairs = matcher.knnMatch(x, y, k=2)
        out = {}
        for pair in pairs:
            if len(pair) == 2 and pair[0].distance < ratio * pair[1].distance:
                out[pair[0].queryIdx] = pair[0].trainIdx
        return out

    fwd = best(desc_a, desc_b)
    rev = best(desc_b, desc_a)
    return [(i, j) for i, j in fwd.items() if rev.get(j) == i]


def fit_from_features(
    left: Tuple[np.ndarray, Optional[np.ndarray]],
    right: Tuple[np.ndarray, Optional[np.ndarray]],
    model: str = "similarity",
    norm: int = cv.NORM_L2,
    ratio: float = 0.80,
    reproj_threshold: float = 3.0,
    seed: int = 17,
) -> dict:
    """Estimate geometric transform and rich QC metrics from pre-extracted features."""
    p, a = left
    q, b = right
    mutual = match_mutual_ratio(a, b, norm=norm, ratio=ratio)
    n_mutual = len(mutual)
    min_req = 4 if model == "homography" else (2 if model == "rigid" else 3)
    base = {
        "n_kp_src": int(len(p)),
        "n_kp_dst": int(len(q)),
        "n_mutual": n_mutual,
        "inliers": 0,
        "inlier_ratio": 0.0,
        "span_xy_px": [0, 0],
        "hull_area_frac": 0.0,
        "quadrant_count": 0,
        "median_reproj_px": None,
        "scale": None,
        "rotation_deg": None,
        "matrix": None,
        "ok": False,
        "supported": False,
        "transform_type": model,
    }
    if n_mutual < min_req:
        return base

    idx_i, idx_j = zip(*mutual)
    src = p[list(idx_i)].astype(np.float64)
    dst = q[list(idx_j)].astype(np.float64)

    cv.setRNGSeed(seed)
    if model == "rigid":
        mat, mask = estimate_rigid_ransac(
            src, dst, reproj_threshold=reproj_threshold, max_iters=3000, seed=seed
        )
        inl_bool = mask.astype(bool)
    elif model == "similarity":
        mat, mask = cv.estimateAffinePartial2D(
            src.astype(np.float32),
            dst.astype(np.float32),
            method=cv.RANSAC,
            ransacReprojThreshold=reproj_threshold,
            maxIters=5000,
            confidence=0.999,
            refineIters=10,
        )
        inl_bool = mask.ravel() > 0 if mask is not None else np.zeros(n_mutual, dtype=bool)
    elif model == "homography":
        mat, mask = cv.findHomography(
            src.astype(np.float32),
            dst.astype(np.float32),
            method=cv.RANSAC,
            ransacReprojThreshold=reproj_threshold,
            maxIters=5000,
            confidence=0.999,
        )
        inl_bool = mask.ravel() > 0 if mask is not None else np.zeros(n_mutual, dtype=bool)
    else:
        raise ValueError(f"Unknown model: {model}")

    if mat is None or not np.all(np.isfinite(mat)) or not inl_bool.any():
        return base

    src_inl = src[inl_bool]
    dst_inl = dst[inl_bool]
    uniq_src = np.unique(np.rint(src_inl).astype(int), axis=0)
    n_inl = int(len(uniq_src))
    span = np.ptp(uniq_src, axis=0) if n_inl else np.array([0, 0])

    # Spatial coverage: convex hull area relative to cropped image area + quadrant occupancy
    hull_frac = 0.0
    if len(uniq_src) >= 3:
        hull = cv.convexHull(uniq_src.astype(np.float32))
        hull_frac = float(cv.contourArea(hull) / (WIDTH * CROP_H))
    cx, cy = WIDTH / 2.0, CROP_H / 2.0
    quads = set(
        zip((uniq_src[:, 0] >= cx).tolist(), (uniq_src[:, 1] >= cy).tolist())
    )

    proj = apply_2x3_or_3x3(mat, src_inl)
    reproj_errs = np.linalg.norm(proj - dst_inl, axis=1)
    med_err = float(np.median(reproj_errs))

    if model == "homography":
        decomp = decompose_affine_2x3(mat[:2, :])
    else:
        decomp = decompose_affine_2x3(mat)
    scale = decomp["scale_mean"] if model == "homography" else decomp["scale_x"]
    rot_deg = decomp["rotation_deg"]

    # Track fraction of inliers lying inside the bottom annotation strip (y >= CROP_H)
    bar_inl_frac = float((src_inl[:, 1] >= CROP_H).mean())

    base.update(
        {
            "inliers": n_inl,
            "raw_inliers": int(inl_bool.sum()),
            "inlier_ratio": float(inl_bool.sum() / max(n_mutual, 1)),
            "span_xy_px": [int(span[0]), int(span[1])],
            "hull_area_frac": round(hull_frac, 5),
            "quadrant_count": len(quads),
            "median_reproj_px": round(med_err, 4),
            "scale": float(scale),
            "rotation_deg": float(rot_deg),
            "bar_inlier_frac": round(bar_inl_frac, 4),
            "matrix": mat.astype(np.float64),
            "ok": True,
            "supported": bool(n_inl >= 12 and span[0] >= 600 and span[1] >= 200),
            "inlier_src_xy": src_inl,
            "inlier_dst_xy": dst_inl,
        }
    )
    return base


def register_feature(
    src_gray: np.ndarray,
    dst_gray: np.ndarray,
    detector: str = "sift",
    model: str = "similarity",
    mask_src: Optional[np.ndarray] = None,
    mask_dst: Optional[np.ndarray] = None,
    interior_filter: bool = False,
    ratio: float = 0.80,
    seed: int = 17,
    **kwargs,
) -> dict:
    t0 = time.perf_counter()
    p, da, sa = extract_features(src_gray, method=detector, mask=mask_src)
    q, db, sb = extract_features(dst_gray, method=detector, mask=mask_dst)
    if interior_filter:
        p, da = filter_interior_keypoints(p, da, sa, src_gray)
        q, db = filter_interior_keypoints(q, db, sb, dst_gray)
    norm = cv.NORM_L2 if detector == "sift" else cv.NORM_HAMMING
    res = fit_from_features(
        (p, da), (q, db), model=model, norm=norm, ratio=ratio, seed=seed
    )
    res["runtime_ms"] = (time.perf_counter() - t0) * 1000.0
    return res


def extract_silhouette_y(gray: np.ndarray, threshold: int = 70) -> np.ndarray:
    """First dark-to-bright vertical crossing down each column (flank edge datum)."""
    h, w = gray.shape
    filtered = cv.GaussianBlur(gray, (0, 0), 2)
    y = (filtered >= threshold).argmax(axis=0)
    x = np.arange(w)
    valid = (y >= 16) & (y < h - 32)
    valid &= filtered[np.maximum(y - 12, 0), x] < threshold
    valid &= filtered[np.minimum(y + 12, h - 1), x] >= threshold
    return np.where(valid, y.astype(np.float64), np.nan)


def register_edge_datum(
    src_gray: np.ndarray,
    dst_gray: np.ndarray,
    threshold: int = 70,
    max_shift_x: int = 80,
    **kwargs,
) -> dict:
    """Rigid alignment via flank silhouette profile correlation + robust line tilt.

    1) Compute vertical silhouette curve y(x) for src and dst.
    2) Estimate horizontal shift dx by maximizing Pearson correlation of dy/dx (slope)
       over lags [-max_shift_x, +max_shift_x].
    3) Estimate relative rotation (tilt) and vertical offset dy using Huber/median fit
       between paired silhouette points (x, y_src(x)) and (x + dx, y_dst(x + dx)).
    """
    t0 = time.perf_counter()
    h, w = src_gray.shape
    ys = extract_silhouette_y(src_gray, threshold=threshold)
    yd = extract_silhouette_y(dst_gray, threshold=threshold)

    xs = np.arange(w, dtype=np.float64)
    # Derivatives emphasize corners/notches for horizontal locking
    ds = np.gradient(np.where(np.isfinite(ys), ys, np.nanmean(ys) if np.any(np.isfinite(ys)) else 0.0))
    dd = np.gradient(np.where(np.isfinite(yd), yd, np.nanmean(yd) if np.any(np.isfinite(yd)) else 0.0))
    valid_s = np.isfinite(ys)
    valid_d = np.isfinite(yd)

    if valid_s.sum() < 200 or valid_d.sum() < 200:
        return {"matrix": None, "runtime_ms": (time.perf_counter() - t0) * 1000.0, "ok": False, "transform_type": "rigid"}

    # Smooth derivative slightly
    ds = cv.GaussianBlur(ds.reshape(1, -1).astype(np.float32), (1, 15), 3).ravel()
    dd = cv.GaussianBlur(dd.reshape(1, -1).astype(np.float32), (1, 15), 3).ravel()

    best_score = -np.inf
    best_dx = 0
    for dx in range(-max_shift_x, max_shift_x + 1, 2):
        if dx >= 0:
            s_sl, d_sl = slice(0, w - dx), slice(dx, w)
        else:
            s_sl, d_sl = slice(-dx, w), slice(0, w + dx)
        m = valid_s[s_sl] & valid_d[d_sl]
        if m.sum() < 200:
            continue
        a_v = ds[s_sl][m]
        b_v = dd[d_sl][m]
        denom = np.linalg.norm(a_v) * np.linalg.norm(b_v)
        if denom < 1e-8:
            continue
        corr = float(np.dot(a_v, b_v) / denom)
        if corr > best_score:
            best_score = corr
            best_dx = dx

    # Refine dx at 1-px resolution around best_dx
    coarse_dx = best_dx
    for dx in range(max(-max_shift_x, coarse_dx - 3), min(max_shift_x, coarse_dx + 3) + 1):
        if dx >= 0:
            s_sl, d_sl = slice(0, w - dx), slice(dx, w)
        else:
            s_sl, d_sl = slice(-dx, w), slice(0, w + dx)
        m = valid_s[s_sl] & valid_d[d_sl]
        if m.sum() < 200:
            continue
        a_v = ds[s_sl][m]
        b_v = dd[d_sl][m]
        denom = np.linalg.norm(a_v) * np.linalg.norm(b_v)
        if denom < 1e-8:
            continue
        corr = float(np.dot(a_v, b_v) / denom)
        if corr > best_score:
            best_score = corr
            best_dx = dx

    # Build paired silhouette points at best_dx and fit rigid 2D transform via trimmed SVD
    if best_dx >= 0:
        s_idx = np.arange(0, w - best_dx, 8)
        d_idx = s_idx + best_dx
    else:
        s_idx = np.arange(-best_dx, w, 8)
        d_idx = s_idx + best_dx
    ok_pts = valid_s[s_idx] & valid_d[d_idx]
    if ok_pts.sum() < 20:
        return {"matrix": None, "runtime_ms": (time.perf_counter() - t0) * 1000.0, "ok": False, "transform_type": "rigid"}

    p_src = np.column_stack([xs[s_idx[ok_pts]], ys[s_idx[ok_pts]]])
    p_dst = np.column_stack([xs[d_idx[ok_pts]], yd[d_idx[ok_pts]]])
    # Fit vertical translation + tiny tilt directly when edge is nearly horizontal, then SVD
    dy_raw = p_dst[:, 1] - p_src[:, 1]
    med_dy = float(np.median(dy_raw))
    in_band = np.abs(dy_raw - med_dy) <= 8.0
    if in_band.sum() >= 20:
        p_src_b, p_dst_b = p_src[in_band], p_dst[in_band]
        pm, qm = p_src_b.mean(axis=0), p_dst_b.mean(axis=0)
        u, _, vt = np.linalg.svd((p_src_b - pm).T @ (p_dst_b - qm))
        r = vt.T @ u.T
        if np.linalg.det(r) < 0:
            vt[-1, :] *= -1.0
            r = vt.T @ u.T
        t = qm - r @ pm
        mat = np.zeros((2, 3), dtype=np.float64)
        mat[:, :2] = r
        mat[:, 2] = t
        # Re-anchor dx using median horizontal shift if small rotation
        inl_cnt = int(in_band.sum())
    else:
        mat, inl = estimate_rigid_ransac(p_src, p_dst, reproj_threshold=6.0, max_iters=600, seed=DEFAULT_SEED)
        inl_cnt = int(inl.sum())
    dt_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "matrix": mat,
        "runtime_ms": dt_ms,
        "ok": bool(mat is not None and np.isfinite(mat).all()),
        "response": float(best_score),
        "inliers": inl_cnt,
        "transform_type": "rigid",
    }
