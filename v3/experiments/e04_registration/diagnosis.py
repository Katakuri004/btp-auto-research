"""Task 2: Quantitative root-cause diagnosis of registration failures on ExtraDrey v1.0.

Measures:
1. Physical scale calibration (µm/px) from the burned-in blue 100 µm bar across ALL 104 FF/FFL frames
   in CT017_1, CT018_1, CT019_1 (integer span + subpixel FWHM span + explicit uncertainty budget).
2. Scale-bar & annotation descriptor pollution: compares unmasked full 2048x1536 frames vs
   cropped/bar-masked frames on real wrong-time pairs (H0->Ht, cross-edge CT017->CT018/CT019!).
3. Frame quality diagnostics: clipped black background fraction, specular glare saturation,
   high-saturation rainbow/interference patch fraction (HSV S > 120).
4. Wear morphology evolution: SIFT inlier decay vs Δt across CT017_1, CT018_1, CT019_1
   for FF(0)->FF(t), FFL(0)->FFL(t), and consecutive FF(t)->FF(t+30).
5. Relative framing drift (translation, rotation, scale) across consecutive 30 s frames.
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
    HEIGHT,
    RESULTS_DIR,
    WIDTH,
    detect_scale_bar,
    extract_features,
    filter_interior_keypoints,
    fit_from_features,
    load_frames_from_tar,
    setup_determinism,
    to_gray,
)


def calibrate_scale_bars(all_frames: dict) -> dict:
    """Measure 100 µm blue bar across every FF (150×) and FFL (100×) frame in all 3 edges."""
    per_edge = {}
    all_ff_int, all_ff_fwhm, all_ffl_int, all_ffl_fwhm = [], [], [], []
    all_ff_label, all_ffl_label = [], []
    all_usable = 0
    total_frames = 0

    for edge, frames in all_frames.items():
        s_ff = frames[(0, "FF")]
        s_ffl = frames[(0, "FFL")]
        e_ff_int, e_ff_fwhm, e_ffl_int, e_ffl_fwhm = [], [], [], []
        for (t, tag), im in sorted(frames.items()):
            setup_im = s_ff if tag == "FF" else s_ffl
            info = detect_scale_bar(im, setup_im)
            total_frames += 1
            if info["usable"]:
                all_usable += 1
            if tag == "FF":
                if info["int_span_px"] is not None:
                    e_ff_int.append(info["int_span_px"])
                    all_ff_int.append(info["int_span_px"])
                if info["fwhm_span_px"] is not None:
                    e_ff_fwhm.append(info["fwhm_span_px"])
                    all_ff_fwhm.append(info["fwhm_span_px"])
                if info["label_corr"] is not None:
                    all_ff_label.append(info["label_corr"])
            else:
                if info["int_span_px"] is not None:
                    e_ffl_int.append(info["int_span_px"])
                    all_ffl_int.append(info["int_span_px"])
                if info["fwhm_span_px"] is not None:
                    e_ffl_fwhm.append(info["fwhm_span_px"])
                    all_ffl_fwhm.append(info["fwhm_span_px"])
                if info["label_corr"] is not None:
                    all_ffl_label.append(info["label_corr"])
        per_edge[edge] = {
            "n_ff": len(e_ff_int),
            "ff_int_span_values": sorted(set(e_ff_int)),
            "ff_fwhm_mean_px": round(float(np.mean(e_ff_fwhm)), 3),
            "ff_fwhm_sd_px": round(float(np.std(e_ff_fwhm, ddof=1)), 3),
            "n_ffl": len(e_ffl_int),
            "ffl_int_span_values": sorted(set(e_ffl_int)),
            "ffl_fwhm_mean_px": round(float(np.mean(e_ffl_fwhm)), 3),
            "ffl_fwhm_sd_px": round(float(np.std(e_ffl_fwhm, ddof=1)), 3),
        }

    def summarize(int_vals, fwhm_vals, label_vals):
        ia = np.asarray(int_vals, dtype=np.float64)
        fa = np.asarray(fwhm_vals, dtype=np.float64)
        um_px_fwhm = 100.0 / fa
        um_px_int = 100.0 / ia
        mean_fwhm_um = float(um_px_fwhm.mean())
        # Type A repeatability SD + Type B endpoint resolution (±1 px rectangular => 1/sqrt(3) px)
        # Note: bar has 2 endpoints -> ±1 px each => combined ±sqrt(2)/sqrt(3) px ≈ 0.816 px
        sd_repeat_px = float(fa.std(ddof=1))
        u_endpoint_px = np.sqrt(2.0) / np.sqrt(3.0)
        u_bar_px = float(np.sqrt(sd_repeat_px**2 + u_endpoint_px**2))
        u_rel_bar = u_bar_px / float(fa.mean())
        # Nominal unverified microscope calibration uncertainty note (explicitly NOT traceable!)
        return {
            "n_frames": len(int_vals),
            "int_span_mean_px": round(float(ia.mean()), 3),
            "int_span_min_max_px": [int(ia.min()), int(ia.max())],
            "fwhm_span_mean_px": round(float(fa.mean()), 3),
            "fwhm_span_sd_px": round(sd_repeat_px, 3),
            "fwhm_span_min_max_px": [round(float(fa.min()), 3), round(float(fa.max()), 3)],
            "um_per_px_int_mean": round(float(um_px_int.mean()), 5),
            "um_per_px_fwhm_mean": round(mean_fwhm_um, 5),
            "u_endpoint_px_type_b": round(float(u_endpoint_px), 3),
            "u_combined_bar_px": round(u_bar_px, 3),
            "u_combined_um_per_px_bar_only": round(mean_fwhm_um * u_rel_bar, 5),
            "u_relative_pct_bar_only": round(100.0 * u_rel_bar, 3),
            "U95_um_per_px_bar_only": round(2.0 * mean_fwhm_um * u_rel_bar, 5),
            "label_corr_min": round(float(min(label_vals)), 5),
            "note": "Image-bar calibration only (NOT NIST/ISO-traceable stage micrometer calibration).",
        }

    ff_sum = summarize(all_ff_int, all_ff_fwhm, all_ff_label)
    ffl_sum = summarize(all_ffl_int, all_ffl_fwhm, all_ffl_label)
    ratio_fwhm = float(np.mean(all_ffl_fwhm) / np.mean(all_ff_fwhm))
    ratio_int = float(np.mean(all_ffl_int) / np.mean(all_ff_int))
    return {
        "total_frames": total_frames,
        "usable_frames": all_usable,
        "FF_150x": ff_sum,
        "FFL_100x": ffl_sum,
        "ratio_FFL_to_FF_nominal": round(100.0 / 150.0, 5),
        "ratio_FFL_to_FF_int": round(ratio_int, 5),
        "ratio_FFL_to_FF_fwhm": round(ratio_fwhm, 5),
        "ratio_discrepancy_pct_fwhm_vs_nominal": round(100.0 * (ratio_fwhm / (2 / 3) - 1.0), 3),
        "by_edge": per_edge,
    }


def measure_image_quality_stats(all_frames: dict) -> dict:
    """Measure clipped black background, specular glare, and chromatic/interference saturation."""
    stats = {}
    for edge, frames in all_frames.items():
        black_fracs, glare_fracs, sat_fracs, blue_in_crop = [], [], [], []
        for (t, tag), im in sorted(frames.items()):
            crop = im[:CROP_H]
            gray = cv.cvtColor(crop, cv.COLOR_BGR2GRAY)
            fg_mask = gray > 55
            black_fracs.append(float((gray < 20).mean()))
            glare_fracs.append(float((gray > 245).mean()))
            hsv = cv.cvtColor(crop, cv.COLOR_BGR2HSV)
            if fg_mask.any():
                sat_fracs.append(float((hsv[:, :, 1][fg_mask] > 120).mean()))
            b, g, r = cv.split(crop.astype(np.int16))
            blue_in_crop.append(int(((b - np.maximum(g, r)) > 70).sum()))
        stats[edge] = {
            "n_frames": len(frames),
            "black_bg_frac_mean": round(float(np.mean(black_fracs)), 4),
            "black_bg_frac_range": [round(float(min(black_fracs)), 4), round(float(max(black_fracs)), 4)],
            "specular_glare_frac_mean": round(float(np.mean(glare_fracs)), 5),
            "specular_glare_frac_max": round(float(max(glare_fracs)), 5),
            "high_sat_fg_frac_mean": round(float(np.mean(sat_fracs)), 4),
            "high_sat_fg_frac_max": round(float(max(sat_fracs)), 4),
            "blue_pixels_in_crop_max": int(max(blue_in_crop)),
            "frames_with_blue_patch_gt200px": int(sum(x > 200 for x in blue_in_crop)),
        }
    return stats


def diagnose_scale_bar_pollution(all_frames: dict) -> dict:
    """Quantify spurious matches induced by leaving the burned-in blue bar & banner unmasked.

    Tests:
    - Cross-EDGE pairs (completely DIFFERENT cutting edges! Ground truth = NO valid match!)
    - Same-edge far-time pairs (0 s vs 360 s)
    - Same-edge same-time cross-mag pairs (150× vs 100×)
    """
    cross_edge_pairs = [
        ("CT017_1", 150, "FF", "CT018_1", 150, "FF"),
        ("CT017_1", 150, "FF", "CT019_1", 150, "FF"),
        ("CT018_1", 150, "FF", "CT019_1", 150, "FF"),
        ("CT017_1", 150, "FFL", "CT018_1", 150, "FFL"),
        ("CT017_1", 150, "FFL", "CT019_1", 150, "FFL"),
        ("CT018_1", 150, "FFL", "CT019_1", 150, "FFL"),
    ]
    far_time_pairs = [
        ("CT017_1", 0, "FF", "CT017_1", 360, "FF"),
        ("CT018_1", 0, "FF", "CT018_1", 360, "FF"),
        ("CT019_1", 0, "FF", "CT019_1", 360, "FF"),
    ]

    def eval_pair(im_a, im_b, mode):
        if mode == "raw_full":
            ga, gb = to_gray(im_a, crop=False), to_gray(im_b, crop=False)
            fa = extract_features(ga, "sift")[:2]
            fb = extract_features(gb, "sift")[:2]
        elif mode == "cropped_only":
            ga, gb = to_gray(im_a, crop=True), to_gray(im_b, crop=True)
            fa = extract_features(ga, "sift")[:2]
            fb = extract_features(gb, "sift")[:2]
        elif mode == "cropped_interior":
            ga, gb = to_gray(im_a, crop=True), to_gray(im_b, crop=True)
            pa, da, sa = extract_features(ga, "sift")
            pb, db, sb = extract_features(gb, "sift")
            fa = filter_interior_keypoints(pa, da, sa, ga)
            fb = filter_interior_keypoints(pb, db, sb, gb)
        else:
            raise ValueError(mode)
        res = fit_from_features(fa, fb, model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)
        return {
            "n_kp_src": res["n_kp_src"],
            "n_mutual": res["n_mutual"],
            "inliers": res["inliers"],
            "inlier_ratio": round(res["inlier_ratio"], 4),
            "bar_inlier_frac": res.get("bar_inlier_frac", 0.0),
            "scale": round(res["scale"], 5) if res["scale"] is not None else None,
            "rotation_deg": round(res["rotation_deg"], 4) if res["rotation_deg"] is not None else None,
            "supported": res["supported"],
            "span_xy_px": res["span_xy_px"],
        }

    # Count keypoints strictly in annotation strip y>=1344 and bar box
    kp_audit = []
    for edge in ("CT017_1", "CT018_1", "CT019_1"):
        for tag in ("FF", "FFL"):
            im = all_frames[edge][(150, tag)]
            g_full = to_gray(im, crop=False)
            pts, _, _ = extract_features(g_full, "sift")
            in_strip = int((pts[:, 1] >= CROP_H).sum())
            in_bar = int(((pts[:, 0] >= 1800) & (pts[:, 1] >= 1390) & (pts[:, 1] < 1510)).sum())
            kp_audit.append({
                "edge": edge, "time_s": 150, "tag": tag,
                "total_kps": len(pts), "in_bottom_strip": in_strip,
                "strip_pct": round(100.0 * in_strip / max(len(pts), 1), 2),
                "in_bar_label_box": in_bar,
            })

    cross_results = []
    for e1, t1, tag1, e2, t2, tag2 in cross_edge_pairs:
        row = {"pair": f"{e1}_{t1}s_{tag1} vs {e2}_{t2}s_{tag2}"}
        for mode in ("raw_full", "cropped_only", "cropped_interior"):
            row[mode] = eval_pair(all_frames[e1][(t1, tag1)], all_frames[e2][(t2, tag2)], mode)
        cross_results.append(row)

    far_results = []
    for e1, t1, tag1, e2, t2, tag2 in far_time_pairs:
        row = {"pair": f"{e1}_{t1}s_{tag1} vs {e2}_{t2}s_{tag2}"}
        for mode in ("raw_full", "cropped_only", "cropped_interior"):
            row[mode] = eval_pair(all_frames[e1][(t1, tag1)], all_frames[e2][(t2, tag2)], mode)
        far_results.append(row)

    return {
        "keypoint_strip_audit": kp_audit,
        "cross_edge_wrong_pairs": cross_results,
        "same_edge_far_time_pairs": far_results,
        "summary": {
            "cross_edge_false_supported_raw_full": sum(r["raw_full"]["supported"] for r in cross_results),
            "cross_edge_false_supported_cropped_only": sum(r["cropped_only"]["supported"] for r in cross_results),
            "cross_edge_false_supported_cropped_interior": sum(r["cropped_interior"]["supported"] for r in cross_results),
            "cross_edge_n": len(cross_results),
            "far_time_false_supported_raw_full": sum(r["raw_full"]["supported"] for r in far_results),
            "far_time_false_supported_cropped_interior": sum(r["cropped_interior"]["supported"] for r in far_results),
            "far_time_n": len(far_results),
        },
    }


def measure_wear_decay_and_drift(all_frames: dict) -> dict:
    """Measure SIFT inlier count decay vs Δt and frame-to-frame drift on CT017_1, CT018_1, CT019_1."""
    out = {}
    for edge, frames in all_frames.items():
        times = sorted({t for (t, tag) in frames if tag == "FF"})
        # Extract interior SIFT features once per frame
        feat_ff = {}
        feat_ffl = {}
        for t in times:
            g_ff = to_gray(frames[(t, "FF")], crop=True)
            p, d, s = extract_features(g_ff, "sift")
            feat_ff[t] = filter_interior_keypoints(p, d, s, g_ff)
            g_ffl = to_gray(frames[(t, "FFL")], crop=True)
            p, d, s = extract_features(g_ffl, "sift")
            feat_ffl[t] = filter_interior_keypoints(p, d, s, g_ffl)

        from_0_ff = []
        from_0_ffl = []
        consec_ff = []
        for t in times[1:]:
            r_ff = fit_from_features(feat_ff[0], feat_ff[t], model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)
            from_0_ff.append({
                "dt_s": t, "inliers": r_ff["inliers"], "supported": r_ff["supported"],
                "scale": round(r_ff["scale"], 5) if r_ff["scale"] else None,
                "rotation_deg": round(r_ff["rotation_deg"], 4) if r_ff["rotation_deg"] else None,
            })
            r_ffl = fit_from_features(feat_ffl[0], feat_ffl[t], model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)
            from_0_ffl.append({
                "dt_s": t, "inliers": r_ffl["inliers"], "supported": r_ffl["supported"],
                "scale": round(r_ffl["scale"], 5) if r_ffl["scale"] else None,
                "rotation_deg": round(r_ffl["rotation_deg"], 4) if r_ffl["rotation_deg"] else None,
            })

        for t0, t1 in zip(times[:-1], times[1:]):
            r = fit_from_features(feat_ff[t0], feat_ff[t1], model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)
            tx, ty = (None, None)
            if r["matrix"] is not None:
                c = np.array([[WIDTH / 2.0, CROP_H / 2.0, 1.0]])
                p1 = c @ r["matrix"].T
                tx = float(p1[0, 0] - WIDTH / 2.0)
                ty = float(p1[0, 1] - CROP_H / 2.0)
            consec_ff.append({
                "pair": f"{t0}->{t1}", "inliers": r["inliers"], "supported": r["supported"],
                "dx_px": round(tx, 2) if tx is not None else None,
                "dy_px": round(ty, 2) if ty is not None else None,
                "rot_deg": round(r["rotation_deg"], 4) if r["rotation_deg"] is not None else None,
                "scale": round(r["scale"], 5) if r["scale"] is not None else None,
            })

        # Same-time cross-mag FF -> FFL
        same_time = []
        for t in times:
            r = fit_from_features(feat_ff[t], feat_ffl[t], model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)
            same_time.append({
                "t_s": t, "inliers": r["inliers"], "supported": r["supported"],
                "scale": round(r["scale"], 5) if r["scale"] else None,
                "rotation_deg": round(r["rotation_deg"], 4) if r["rotation_deg"] is not None else None,
            })

        out[edge] = {
            "from_0_ff": from_0_ff,
            "from_0_ffl": from_0_ffl,
            "consecutive_ff": consec_ff,
            "same_time_ff_to_ffl": same_time,
        }
    return out


def main() -> None:
    t0 = time.perf_counter()
    setup_determinism()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    all_frames = {
        "CT017_1": load_frames_from_tar("CT017_1"),
        "CT018_1": load_frames_from_tar("CT018_1"),
        "CT019_1": load_frames_from_tar("CT019_1"),
    }

    cal = calibrate_scale_bars(all_frames)
    qual = measure_image_quality_stats(all_frames)
    poll = diagnose_scale_bar_pollution(all_frames)
    decay = measure_wear_decay_and_drift(all_frames)

    out = {
        "experiment": "e04_root_cause_diagnosis",
        "opencv": cv.__version__,
        "numpy": np.__version__,
        "runtime_s": round(time.perf_counter() - t0, 3),
        "scale_bar_calibration": cal,
        "image_quality_stats": qual,
        "scale_bar_pollution": poll,
        "wear_decay_and_drift": decay,
    }
    out_path = RESULTS_DIR / "diagnosis.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"Saved {out_path} in {out['runtime_s']} s")
    print(f"  Scale bar FF 150x: {cal['FF_150x']['um_per_px_fwhm_mean']} ± {cal['FF_150x']['U95_um_per_px_bar_only']} µm/px (FWHM={cal['FF_150x']['fwhm_span_mean_px']} px, n={cal['FF_150x']['n_frames']})")
    print(f"  Scale bar FFL 100x: {cal['FFL_100x']['um_per_px_fwhm_mean']} ± {cal['FFL_100x']['U95_um_per_px_bar_only']} µm/px (FWHM={cal['FFL_100x']['fwhm_span_mean_px']} px, n={cal['FFL_100x']['n_frames']})")
    print(f"  Cross-edge false supported: raw_full={poll['summary']['cross_edge_false_supported_raw_full']}/{poll['summary']['cross_edge_n']}, "
          f"cropped_only={poll['summary']['cross_edge_false_supported_cropped_only']}/{poll['summary']['cross_edge_n']}, "
          f"cropped_interior={poll['summary']['cross_edge_false_supported_cropped_interior']}/{poll['summary']['cross_edge_n']}")
    print(f"  Far-time (0->360s) false supported: raw_full={poll['summary']['far_time_false_supported_raw_full']}/{poll['summary']['far_time_n']}, "
          f"cropped_interior={poll['summary']['far_time_false_supported_cropped_interior']}/{poll['summary']['far_time_n']}")


if __name__ == "__main__":
    main()
