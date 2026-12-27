"""Task 3: Controlled synthetic known-transform benchmark on real ExtraDrey flank frames.

Strictly separate from real longitudinal pairs!
Takes 6 representative real ExtraDrey FF (150×) frames (0 s fresh + mid-life worn across
CT017_1, CT018_1, CT019_1), applies known ground-truth rigid/similarity transforms plus
controlled abuse perturbations:
  - Baseline random suite (30 trials): dx,dy in [-40,40] px, rot in [-15,15] deg, scale in [0.90,1.10]
  - Rigid-only random suite (18 trials): dx,dy in [-40,40] px, rot in [-15,15] deg, scale=1.0
  - Translation-only suite (12 trials): dx,dy in [-40,40] px, rot=0, scale=1.0
  - Perturbation sweeps (canonical rigid+scale transform across 6 frames):
      * Partial occlusion: 0, 10, 20, 30, 40% of tool foreground area
      * Glare / contrast shift: 0, 0.25, 0.5, 0.75, 1.0
      * Gaussian blur: sigma = 0, 1, 2, 3, 4 px
      * Gaussian noise: sigma = 0, 5, 10, 20, 35 gray levels
      * Simulated boundary deposit: 0, 15, 30, 50, 75 px blob across flank edge

Note on AKAZE: opencv-python-headless 5.1.0 omits AKAZE_create/KAZE_create/BRISK_create;
explicitly documented as unavailable in the runtime environment. We benchmark:
  phase_corr_trans, phase_corr_logpolar, ecc_translation, ecc_euclidean, ecc_affine (diag),
  sift_rigid (SE(2) SVD), sift_similarity, sift_homography (diag), orb_similarity, edge_datum.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from common import (  # noqa: E402
    CROP_H,
    DEFAULT_SEED,
    RESULTS_DIR,
    WIDTH,
    eval_registration_error,
    extract_silhouette_y,
    load_frames_from_tar,
    make_similarity_matrix,
    register_ecc,
    register_edge_datum,
    register_feature,
    register_phase_corr_logpolar,
    register_phase_corr_translation,
    setup_determinism,
    to_gray,
)

# Downscale synthetic ROI to 1024x672 for fast, repeatable CPU-only sweeps across 10 methods
# while reporting errors in BOTH native 150× pixels (x2) and calibrated µm!
BENCH_SCALE = 0.5
UM_PER_PX_150X = 1.004  # Updated dynamically from diagnosis.json when available


def load_um_per_px() -> float:
    diag_p = RESULTS_DIR / "diagnosis.json"
    if diag_p.exists():
        d = json.loads(diag_p.read_text())
        return float(d["scale_bar_calibration"]["FF_150x"]["um_per_px_fwhm_mean"])
    return UM_PER_PX_150X


def make_control_points(gray: np.ndarray, n_grid: int = 5) -> np.ndarray:
    """Deterministic grid of interior tool-foreground points for TRE computation."""
    h, w = gray.shape
    fg = cv.GaussianBlur(gray, (0, 0), 2) > 55
    xs = np.linspace(w * 0.15, w * 0.85, 8)
    ys = np.linspace(h * 0.20, h * 0.90, n_grid)
    pts = []
    for y in ys:
        for x in xs:
            ix, iy = int(round(x)), int(round(y))
            if fg[iy, ix]:
                pts.append([float(x), float(y)])
    if len(pts) < 10:
        pts = [[float(x), float(y)] for y in ys for x in xs]
    return np.asarray(pts, dtype=np.float64)


def apply_occlusion(img: np.ndarray, frac: float, rng: np.random.Generator) -> np.ndarray:
    """Occlude `frac` of the bright tool foreground with random dark/gray rectangular patches."""
    if frac <= 0.0:
        return img
    out = img.copy()
    fg = img > 55
    ys, xs = np.nonzero(fg)
    if len(xs) < 100:
        return out
    target_area = frac * len(xs)
    occluded = np.zeros_like(fg, dtype=bool)
    h, w = img.shape
    for _ in range(40):
        if occluded.sum() >= target_area:
            break
        idx = int(rng.integers(0, len(xs)))
        cx, cy = int(xs[idx]), int(ys[idx])
        rw = int(rng.integers(w // 12, w // 5))
        rh = int(rng.integers(h // 10, h // 4))
        x0, x1 = max(0, cx - rw // 2), min(w, cx + rw // 2)
        y0, y1 = max(0, cy - rh // 2), min(h, cy + rh // 2)
        val = int(rng.integers(10, 45))
        out[y0:y1, x0:x1] = val
        occluded[y0:y1, x0:x1] = fg[y0:y1, x0:x1]
    return out


def apply_glare_contrast(img: np.ndarray, level: float, rng: np.random.Generator) -> np.ndarray:
    """Gamma/contrast shift + localized Gaussian specular glare patch."""
    if level <= 0.0:
        return img
    h, w = img.shape
    f = img.astype(np.float32) / 255.0
    gamma = 1.0 - 0.35 * level  # brighter/flatter glare
    f = np.power(np.clip(f, 0.0, 1.0), gamma)
    # Contrast reduction toward mid-level + slight offset
    contrast = 1.0 - 0.35 * level
    f = 0.5 + contrast * (f - 0.5) + 0.08 * level
    # Add localized specular glare blob on foreground
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    gx = w * (0.45 + 0.1 * rng.uniform(-1, 1))
    gy = h * (0.55 + 0.1 * rng.uniform(-1, 1))
    sigma = min(w, h) * (0.14 + 0.10 * level)
    blob = np.exp(-((xx - gx) ** 2 + (yy - gy) ** 2) / (2.0 * sigma**2))
    f = f + (0.65 * level) * blob
    return np.clip(f * 255.0, 0, 255).astype(np.uint8)


def apply_blur(img: np.ndarray, sigma: float) -> np.ndarray:
    if sigma <= 0.0:
        return img
    return cv.GaussianBlur(img, (0, 0), sigmaX=sigma, sigmaY=sigma)


def apply_noise(img: np.ndarray, sigma: float, rng: np.random.Generator) -> np.ndarray:
    if sigma <= 0.0:
        return img
    noise = rng.normal(0.0, sigma, size=img.shape)
    return np.clip(img.astype(np.float32) + noise, 0, 255).astype(np.uint8)


def apply_boundary_deposit(img: np.ndarray, size_px: float, rng: np.random.Generator) -> np.ndarray:
    """Simulate irregular built-up/deposit blob growing across the flank cutting edge boundary."""
    if size_px <= 0.0:
        return img
    out = img.copy()
    h, w = img.shape
    edge_y = extract_silhouette_y(img, threshold=65)
    valid = np.flatnonzero(np.isfinite(edge_y))
    if len(valid) < 50:
        return out
    # Place 3 overlapping irregular blobs along the edge
    for k in range(3):
        cx = int(valid[len(valid) * (k + 1) // 4])
        cy = int(np.clip(edge_y[cx], 20, h - 20))
        rx = int(size_px * rng.uniform(1.1, 1.8))
        ry = int(size_px * rng.uniform(0.7, 1.2))
        val = int(rng.integers(185, 235)) if (k % 2 == 0) else int(rng.integers(25, 55))
        cv.ellipse(out, (cx, cy + ry // 4), (max(rx, 4), max(ry, 4)),
                   float(rng.uniform(-18, 18)), 0, 360, val, -1)
    # Softly blend deposit boundary
    out = cv.GaussianBlur(out, (5, 5), 1.0)
    return out


METHODS = {
    "phase_corr_trans": {
        "fn": lambda s, d: register_phase_corr_translation(s, d),
        "constrained_valid": True,
        "label": "Phase Corr (Trans)",
    },
    "phase_corr_logpolar": {
        "fn": lambda s, d: register_phase_corr_logpolar(s, d, downscale=1.0),
        "constrained_valid": True,
        "label": "Phase Corr (Log-Polar)",
    },
    "ecc_translation": {
        "fn": lambda s, d: register_ecc(s, d, motion="translation", downscale=0.5, max_iters=100),
        "constrained_valid": True,
        "label": "ECC (Translation)",
    },
    "ecc_euclidean": {
        "fn": lambda s, d: register_ecc(s, d, motion="euclidean", downscale=0.5, max_iters=100),
        "constrained_valid": True,
        "label": "ECC (Euclidean)",
    },
    "ecc_affine_diag": {
        "fn": lambda s, d: register_ecc(s, d, motion="affine", downscale=0.5, max_iters=100),
        "constrained_valid": False,
        "label": "ECC (Affine, diag*)",
    },
    "sift_rigid": {
        "fn": lambda s, d: register_feature(s, d, detector="sift", model="rigid", ratio=0.80, seed=17),
        "constrained_valid": True,
        "label": "SIFT + RANSAC (Rigid)",
    },
    "sift_similarity": {
        "fn": lambda s, d: register_feature(s, d, detector="sift", model="similarity", ratio=0.80, seed=17),
        "constrained_valid": True,
        "label": "SIFT + RANSAC (Sim)",
    },
    "sift_homography_diag": {
        "fn": lambda s, d: register_feature(s, d, detector="sift", model="homography", ratio=0.80, seed=17),
        "constrained_valid": False,
        "label": "SIFT + RANSAC (Homog*)",
    },
    "orb_similarity": {
        "fn": lambda s, d: register_feature(s, d, detector="orb", model="similarity", ratio=0.80, seed=17),
        "constrained_valid": True,
        "label": "ORB + RANSAC (Sim)",
    },
    "edge_datum": {
        "fn": lambda s, d: register_edge_datum(s, d, threshold=70, max_shift_x=60),
        "constrained_valid": True,
        "label": "Edge-Datum Silhouette",
    },
}


def agg_metrics(rows: list, success_tre_um: float = 5.0) -> dict:
    ok_rows = [r for r in rows if r["ok"]]
    runtimes = [r["runtime_ms"] for r in rows]
    if not ok_rows:
        return {
            "n": len(rows), "n_ok": 0, "success_rate_5um": 0.0,
            "trans_err_med_px": None, "trans_err_med_um": None,
            "rot_err_med_deg": None, "scale_err_med_pct": None,
            "tre_med_px": None, "tre_p90_px": None, "tre_med_um": None, "tre_p90_um": None,
            "runtime_med_ms": round(float(np.median(runtimes)), 2) if runtimes else None,
            "runtime_mean_ms": round(float(np.mean(runtimes)), 2) if runtimes else None,
        }
    tre_um = np.array([r["tre_mean_um"] for r in ok_rows], dtype=np.float64)
    tre_px = np.array([r["tre_mean_px"] for r in ok_rows], dtype=np.float64)
    succ = float(np.sum(tre_um <= success_tre_um) / len(rows))
    return {
        "n": len(rows),
        "n_ok": len(ok_rows),
        "success_rate_5um": round(succ, 4),
        "trans_err_med_px": round(float(np.median([r["trans_err_px"] for r in ok_rows])), 3),
        "trans_err_med_um": round(float(np.median([r["trans_err_um"] for r in ok_rows])), 3),
        "rot_err_med_deg": round(float(np.median([r["rot_err_deg"] for r in ok_rows])), 3),
        "scale_err_med_pct": round(float(np.median([r["scale_err_pct"] for r in ok_rows])), 3),
        "tre_med_px": round(float(np.median(tre_px)), 3),
        "tre_p90_px": round(float(np.percentile(tre_px, 90)), 3),
        "tre_med_um": round(float(np.median(tre_um)), 3),
        "tre_p90_um": round(float(np.percentile(tre_um, 90)), 3),
        "runtime_med_ms": round(float(np.median(runtimes)), 2),
        "runtime_mean_ms": round(float(np.mean(runtimes)), 2),
    }


def main() -> None:
    t_start = time.perf_counter()
    setup_determinism()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    um_per_px_native = load_um_per_px()
    # Because frames are scaled by BENCH_SCALE=0.5, 1 bench px == 2 native px
    um_per_px_bench = um_per_px_native / BENCH_SCALE
    px_to_native = 1.0 / BENCH_SCALE

    # Select 6 real ExtraDrey FF frames: fresh (0s) and worn (180s) from each edge
    frame_specs = [
        ("CT017_1", 0), ("CT017_1", 180),
        ("CT018_1", 0), ("CT018_1", 180),
        ("CT019_1", 0), ("CT019_1", 240),
    ]
    base_frames = []
    for edge in ("CT017_1", "CT018_1", "CT019_1"):
        ts = [t for e, t in frame_specs if e == edge]
        loaded = load_frames_from_tar(edge, times=ts, tags=("FF",))
        for t in ts:
            g = to_gray(loaded[(t, "FF")], crop=True)
            gs = cv.resize(g, None, fx=BENCH_SCALE, fy=BENCH_SCALE, interpolation=cv.INTER_AREA)
            base_frames.append({"id": f"{edge}_{t}s_FF", "gray": gs, "pts": make_control_points(gs)})

    h, w = base_frames[0]["gray"].shape
    center = (w / 2.0, h / 2.0)
    rng = np.random.default_rng(DEFAULT_SEED)

    def run_suite(trials: list, methods_subset=None) -> dict:
        from common import extract_features, fit_from_features, match_mutual_ratio

        m_names = methods_subset or list(METHODS.keys())
        per_method = {m: [] for m in m_names}
        need_sift = any(m.startswith("sift_") for m in m_names)
        for src_img, dst_img, mat_gt, pts in trials:
            sift_cache = None
            sift_ext_ms = 0.0
            if need_sift:
                t_e0 = time.perf_counter()
                pa, da, _ = extract_features(src_img, "sift")
                pb, db, _ = extract_features(dst_img, "sift")
                sift_ext_ms = (time.perf_counter() - t_e0) * 1000.0
                sift_cache = ((pa, da), (pb, db))

            for m_name in m_names:
                if m_name.startswith("sift_") and sift_cache is not None:
                    model = m_name.replace("sift_", "").replace("_diag", "")
                    t_f0 = time.perf_counter()
                    res = fit_from_features(
                        sift_cache[0], sift_cache[1], model=model, norm=cv.NORM_L2, ratio=0.80, seed=17
                    )
                    res["runtime_ms"] = sift_ext_ms + (time.perf_counter() - t_f0) * 1000.0
                else:
                    res = METHODS[m_name]["fn"](src_img, dst_img)
                err = eval_registration_error(res["matrix"], mat_gt, pts, center, um_per_px=um_per_px_bench)
                # Convert pixel errors to native 150× pixels for reporting consistency
                if err["ok"]:
                    for k in ("trans_err_px", "tre_mean_px", "tre_p90_px"):
                        err[k] = err[k] * px_to_native
                err["runtime_ms"] = res["runtime_ms"]
                per_method[m_name].append(err)
        return {m: agg_metrics(rows) for m, rows in per_method.items()}

    # 1. Full similarity random suite (30 trials: dx,dy ±40 native px, rot ±15 deg, scale 0.90-1.10)
    full_trials = []
    for i in range(30):
        bf = base_frames[i % len(base_frames)]
        dx_nat = float(rng.uniform(-40, 40))
        dy_nat = float(rng.uniform(-40, 40))
        rot = float(rng.uniform(-15, 15))
        scale = float(rng.uniform(0.90, 1.10))
        m_gt = make_similarity_matrix(dx_nat * BENCH_SCALE, dy_nat * BENCH_SCALE, rot, scale, center)
        dst = cv.warpAffine(bf["gray"], m_gt, (w, h), flags=cv.INTER_LINEAR, borderValue=0)
        full_trials.append((bf["gray"], dst, m_gt, bf["pts"]))
    print("Running full similarity suite (30 trials x 10 methods)...")
    res_full = run_suite(full_trials)

    # 2. Rigid-only random suite (18 trials: dx,dy ±40 native px, rot ±15 deg, scale=1.0)
    rigid_trials = []
    for i in range(18):
        bf = base_frames[i % len(base_frames)]
        dx_nat = float(rng.uniform(-40, 40))
        dy_nat = float(rng.uniform(-40, 40))
        rot = float(rng.uniform(-15, 15))
        m_gt = make_similarity_matrix(dx_nat * BENCH_SCALE, dy_nat * BENCH_SCALE, rot, 1.0, center)
        dst = cv.warpAffine(bf["gray"], m_gt, (w, h), flags=cv.INTER_LINEAR, borderValue=0)
        rigid_trials.append((bf["gray"], dst, m_gt, bf["pts"]))
    print("Running rigid suite (18 trials x 10 methods)...")
    res_rigid = run_suite(rigid_trials)

    # 3. Translation-only suite (12 trials: dx,dy ±40 native px, rot=0, scale=1.0)
    trans_trials = []
    for i in range(12):
        bf = base_frames[i % len(base_frames)]
        dx_nat = float(rng.uniform(-40, 40))
        dy_nat = float(rng.uniform(-40, 40))
        m_gt = make_similarity_matrix(dx_nat * BENCH_SCALE, dy_nat * BENCH_SCALE, 0.0, 1.0, center)
        dst = cv.warpAffine(bf["gray"], m_gt, (w, h), flags=cv.INTER_LINEAR, borderValue=0)
        trans_trials.append((bf["gray"], dst, m_gt, bf["pts"]))
    print("Running translation suite (12 trials x 10 methods)...")
    res_trans = run_suite(trans_trials)

    # 4. Controlled perturbation sweeps (canonical rigid+scale transform across all 6 frames)
    sweep_methods = [
        "phase_corr_logpolar",
        "ecc_euclidean",
        "sift_rigid",
        "sift_similarity",
        "orb_similarity",
        "edge_datum",
    ]
    canon_dx_nat, canon_dy_nat, canon_rot, canon_scale = 22.0, -18.0, 5.0, 1.04
    m_canon = make_similarity_matrix(
        canon_dx_nat * BENCH_SCALE, canon_dy_nat * BENCH_SCALE, canon_rot, canon_scale, center
    )

    sweep_specs = {
        "occlusion_frac": ([0.0, 0.10, 0.20, 0.30, 0.40], lambda img, v, r: apply_occlusion(img, v, r)),
        "glare_level": ([0.0, 0.25, 0.50, 0.75, 1.0], lambda img, v, r: apply_glare_contrast(img, v, r)),
        "blur_sigma_px": ([0.0, 1.0, 2.0, 3.0, 4.0], lambda img, v, r: apply_blur(img, v)),
        "noise_sigma": ([0.0, 5.0, 10.0, 20.0, 35.0], lambda img, v, r: apply_noise(img, v, r)),
        "boundary_deposit_px": ([0.0, 15.0, 30.0, 50.0, 75.0], lambda img, v, r: apply_boundary_deposit(img, v * BENCH_SCALE, r)),
    }
    sweeps = {}
    for s_name, (levels, fn) in sweep_specs.items():
        print(f"Running perturbation sweep: {s_name} ({levels})...")
        s_out = {}
        for lv in levels:
            trials = []
            for bf in base_frames:
                dst = cv.warpAffine(bf["gray"], m_canon, (w, h), flags=cv.INTER_LINEAR, borderValue=0)
                dst_p = fn(dst, lv, rng)
                trials.append((bf["gray"], dst_p, m_canon, bf["pts"]))
            s_out[str(lv)] = run_suite(trials, methods_subset=sweep_methods)
        sweeps[s_name] = s_out

    out = {
        "experiment": "e04_synthetic_benchmark",
        "seed": DEFAULT_SEED,
        "opencv": cv.__version__,
        "numpy": np.__version__,
        "akaze_available": hasattr(cv, "AKAZE_create"),
        "akaze_note": "opencv-python-headless 5.1.0 omits AKAZE_create/KAZE_create/BRISK_create; substituted ORB (binary) + SIFT (float).",
        "bench_scale": BENCH_SCALE,
        "bench_resolution": [w, h],
        "um_per_px_150x": round(um_per_px_native, 5),
        "frames_used": [bf["id"] for bf in base_frames],
        "methods_meta": {k: {"label": v["label"], "constrained_valid": v["constrained_valid"]} for k, v in METHODS.items()},
        "suites": {
            "full_similarity_30": res_full,
            "rigid_only_18": res_rigid,
            "translation_only_12": res_trans,
        },
        "canonical_transform_for_sweeps": {
            "dx_native_px": canon_dx_nat, "dy_native_px": canon_dy_nat,
            "rotation_deg": canon_rot, "scale": canon_scale,
        },
        "perturbation_sweeps": sweeps,
        "runtime_s": round(time.perf_counter() - t_start, 3),
    }
    out_path = RESULTS_DIR / "synthetic_benchmark.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path} in {out['runtime_s']} s")
    print("\nSummary (Full similarity 30 trials — TRE med µm / succ@5µm / runtime ms):")
    for m_name, st in res_full.items():
        print(f"  {m_name:22s}: TRE={str(st['tre_med_um']):>7s} µm | succ={st['success_rate_5um']:.2f} | rot={str(st['rot_err_med_deg']):>6s}° | sc={str(st['scale_err_med_pct']):>6s}% | t={st['runtime_med_ms']:>6.1f} ms")


if __name__ == "__main__":
    main()
