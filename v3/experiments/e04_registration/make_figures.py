"""Task 5: Generate publication-quality figures for E04 Image Registration Benchmark.

Figures saved under v3/experiments/e04_registration/figures/:
  1. fig1_scale_bar_pollution.png  — Unmasked burned-in blue 100 µm bar false matches vs masked
  2. fig2_real_success_vs_failure.png — Real longitudinal successes & failures side-by-side
  3. fig3_synthetic_error_curves.png — Synthetic TRE (µm) vs occlusion, glare, blur, noise, deposit
  4. fig4_longitudinal_decay_and_roc.png — Inlier decay vs Δt, missing-mate ROC, overlap distributions
  5. fig5_runtime_comparison.png — Per-pair runtime (ms) vs TRE (µm) trade-off chart
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2 as cv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from common import (  # noqa: E402
    CROP_H,
    FIGURES_DIR,
    RESULTS_DIR,
    WIDTH,
    apply_2x3_or_3x3,
    extract_features,
    extract_silhouette_y,
    filter_interior_keypoints,
    fit_from_features,
    load_frames_from_tar,
    setup_determinism,
    to_gray,
)

# Clean typography & restrained scientific palette
plt.rcParams.update({
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 180,
    "savefig.bbox": "tight",
})

PALETTE = {
    "sift_similarity": "#1f4e79",
    "sift_rigid": "#2e8b57",
    "orb_similarity": "#d95f02",
    "ecc_euclidean": "#7570b3",
    "phase_corr_logpolar": "#e7298a",
    "edge_datum": "#666666",
    "sift_homography_diag": "#b2182b",
    "ecc_affine_diag": "#c994c7",
    "ecc_translation": "#80b1d3",
    "phase_corr_trans": "#fdb462",
}


def make_checkerboard(img_a: np.ndarray, img_b: np.ndarray, tile: int = 96) -> np.ndarray:
    h, w = img_a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    checker = ((xx // tile) + (yy // tile)) % 2 == 0
    if img_a.ndim == 3:
        checker = checker[:, :, None]
    return np.where(checker, img_a, img_b)


def draw_match_panel(ax, im_a, im_b, src_xy, dst_xy, title, max_lines=60, color_line="#00e5ff", color_bar="#ff2a2a"):
    """Side-by-side BGR->RGB image with matched keypoint lines; highlights y>=CROP_H matches in red."""
    h, w = im_a.shape[:2]
    canvas = np.hstack([cv.cvtColor(im_a, cv.COLOR_BGR2RGB), cv.cvtColor(im_b, cv.COLOR_BGR2RGB)])
    ax.imshow(canvas)
    if len(src_xy) > 0:
        # Always show bar-region matches prominently
        is_bar = (src_xy[:, 1] >= CROP_H) | (dst_xy[:, 1] >= CROP_H)
        bar_idx = np.flatnonzero(is_bar)
        ok_idx = np.flatnonzero(~is_bar)
        if len(ok_idx) > max_lines:
            ok_idx = ok_idx[np.linspace(0, len(ok_idx) - 1, max_lines).astype(int)]
        if len(bar_idx) > max_lines:
            bar_idx = bar_idx[np.linspace(0, len(bar_idx) - 1, max_lines).astype(int)]
        for i in ok_idx:
            ax.plot([src_xy[i, 0], dst_xy[i, 0] + w], [src_xy[i, 1], dst_xy[i, 1]],
                    color=color_line, lw=0.7, alpha=0.65)
        for i in bar_idx:
            ax.plot([src_xy[i, 0], dst_xy[i, 0] + w], [src_xy[i, 1], dst_xy[i, 1]],
                    color=color_bar, lw=1.0, alpha=0.85)
    # Draw crop line on full images
    if h > CROP_H:
        ax.axhline(CROP_H, color="#ffd700", lw=1.2, ls="--")
        ax.text(30, CROP_H - 25, "crop y=1344 (annotation strip below)", color="#ffd700", fontsize=7.5, fontweight="bold")
    ax.set_title(title)
    ax.axis("off")


def fig1_scale_bar_pollution(f17, f18):
    """Compare unmasked raw_full vs cropped+masked on a cross-edge WRONG pair (CT017_1 vs CT018_1)."""
    im_a = f17[(150, "FF")]
    im_b = f18[(150, "FF")]
    # Unmasked
    ga_u, gb_u = to_gray(im_a, crop=False), to_gray(im_b, crop=False)
    fa_u = extract_features(ga_u, "sift")[:2]
    fb_u = extract_features(gb_u, "sift")[:2]
    ru = fit_from_features(fa_u, fb_u, model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)

    # Cropped + interior mask
    ga_c, gb_c = to_gray(im_a, crop=True), to_gray(im_b, crop=True)
    pa, da, sa = extract_features(ga_c, "sift")
    pb, db, sb = extract_features(gb_c, "sift")
    fa_c = filter_interior_keypoints(pa, da, sa, ga_c)
    fb_c = filter_interior_keypoints(pb, db, sb, gb_c)
    rc = fit_from_features(fa_c, fb_c, model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)

    fig = plt.figure(figsize=(13.5, 7.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 0.85], width_ratios=[1, 1], hspace=0.26, wspace=0.16)

    ax1 = fig.add_subplot(gs[0, 0])
    draw_match_panel(
        ax1, im_a, im_b,
        ru.get("inlier_src_xy", np.zeros((0, 2))),
        ru.get("inlier_dst_xy", np.zeros((0, 2))),
        f"(a) Unmasked raw_full — Bar-locked false match\n"
        f"CT017_1 vs CT018_1: {ru['inliers']} inliers ({100*ru.get('bar_inlier_frac',0):.0f}% in y≥1344), sup={ru['supported']}",
        max_lines=80,
    )
    ax1.set_title(ax1.get_title(), fontsize=9.0, fontweight="bold")

    ax2 = fig.add_subplot(gs[0, 1])
    draw_match_panel(
        ax2, im_a[:CROP_H], im_b[:CROP_H],
        rc.get("inlier_src_xy", np.zeros((0, 2))),
        rc.get("inlier_dst_xy", np.zeros((0, 2))),
        f"(b) Cropped + interior mask — Rejected\n"
        f"CT017_1 vs CT018_1: {rc['inliers']} inliers, sup={rc['supported']}",
        max_lines=40,
    )
    ax2.set_title(ax2.get_title(), fontsize=9.0, fontweight="bold")

    # Zoomed insets showing the burned-in blue 100 µm bar at 150x and 100x
    ax3 = fig.add_subplot(gs[1, 0])
    crop_ff = cv.cvtColor(im_a[1390:1505, 1850:2020], cv.COLOR_BGR2RGB)
    ax3.imshow(crop_ff)
    ax3.set_title("(c) Zoom: Burned-in blue 100 µm bar (150× FF, ~100 px)")
    ax3.set_xlabel("x - 1850 (px)")
    ax3.set_ylabel("y - 1390 (px)")

    ax4 = fig.add_subplot(gs[1, 1])
    im_ffl = f17[(150, "FFL")]
    crop_ffl = cv.cvtColor(im_ffl[1390:1505, 1850:2020], cv.COLOR_BGR2RGB)
    ax4.imshow(crop_ffl)
    ax4.set_title("(d) Zoom: Burned-in blue 100 µm bar (100× FFL, ~68 px)")
    ax4.set_xlabel("x - 1850 (px)")
    ax4.set_ylabel("y - 1390 (px)")

    fig.suptitle("Root Cause #1: Static Burned-In Scale Bar & Annotation Strip Pollute Descriptors", fontsize=12.5, fontweight="bold", y=0.98)
    out_p = FIGURES_DIR / "fig1_scale_bar_pollution.png"
    fig.savefig(out_p)
    plt.close(fig)
    return out_p


def fig2_real_success_vs_failure(f17, f19):
    """2x2 panel showing real registration successes and failure cases side-by-side."""
    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.0))
    plt.subplots_adjust(hspace=0.30, wspace=0.14)

    # (a) SUCCESS: CT017_1 150s FF -> FFL same-time interior SIFT checkerboard overlay
    im_ff = f17[(150, "FF")][:CROP_H]
    im_ffl = f17[(150, "FFL")][:CROP_H]
    g_ff, g_ffl = to_gray(im_ff, crop=False), to_gray(im_ffl, crop=False)
    p1, d1, s1 = extract_features(g_ff, "sift")
    p2, d2, s2 = extract_features(g_ffl, "sift")
    f_ff = filter_interior_keypoints(p1, d1, s1, g_ff)
    f_ffl = filter_interior_keypoints(p2, d2, s2, g_ffl)
    r_ok = fit_from_features(f_ff, f_ffl, model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)
    warped_ff = cv.warpAffine(im_ff, r_ok["matrix"], (WIDTH, CROP_H), borderValue=0)
    chk = make_checkerboard(cv.cvtColor(warped_ff, cv.COLOR_BGR2RGB), cv.cvtColor(im_ffl, cv.COLOR_BGR2RGB), tile=128)
    axes[0, 0].imshow(chk)
    axes[0, 0].set_title(
        f"(a) SUCCESS — Same-time cross-mag interior texture\n"
        f"CT017_1 150s FF→FFL: {r_ok['inliers']} inliers, scale={r_ok['scale']:.4f}, rot={r_ok['rotation_deg']:.2f}°"
    )
    axes[0, 0].axis("off")

    # (b) FAILURE: Silhouette threshold discrepancy on the SAME CT017_1 150s pair!
    y_ff_55 = extract_silhouette_y(g_ff, threshold=55)
    y_ffl_55 = extract_silhouette_y(g_ffl, threshold=55)
    y_ffl_90 = extract_silhouette_y(g_ffl, threshold=90)
    xs = np.arange(0, WIDTH, 4)
    # Project FF silhouette into FFL coordinates using r_ok matrix
    ok_ff = np.isfinite(y_ff_55[xs])
    pts_ff = np.column_stack([xs[ok_ff], y_ff_55[xs[ok_ff]]])
    pts_proj = apply_2x3_or_3x3(r_ok["matrix"], pts_ff)
    axes[0, 1].imshow(cv.cvtColor(im_ffl, cv.COLOR_BGR2RGB))
    axes[0, 1].plot(pts_proj[:, 0], pts_proj[:, 1], color="#00ffff", lw=1.4, label="Projected FF edge (thr=55)")
    axes[0, 1].plot(xs, y_ffl_55[xs], color="#ff4444", lw=1.1, ls="--", label="FFL edge (thr=55)")
    axes[0, 1].plot(xs, y_ffl_90[xs], color="#ffd700", lw=1.1, ls=":", label="FFL edge (thr=90)")
    axes[0, 1].set_ylim(CROP_H, 0)
    axes[0, 1].set_xlim(0, WIDTH)
    axes[0, 1].legend(loc="upper right", fontsize=7.5, framealpha=0.85)
    axes[0, 1].set_title(
        "(b) FAILURE — Silhouette alignment (0/11 pairs pass)\n"
        "CT017_1 150s: thr=55 p90=28.2 px, thr=90 p90=8.6 px (>8 px limit)"
    )
    axes[0, 1].axis("off")

    # (c) FAILURE: Longitudinal wear evolution H0 -> H180 (0/11 datum transfers)
    im_h0 = f17[(0, "FF")][:CROP_H]
    im_h180 = f17[(180, "FF")][:CROP_H]
    g0, g180 = to_gray(im_h0, crop=False), to_gray(im_h180, crop=False)
    p0, d0, s0 = extract_features(g0, "sift")
    p180, d180, s180 = extract_features(g180, "sift")
    f0 = filter_interior_keypoints(p0, d0, s0, g0)
    f180 = filter_interior_keypoints(p180, d180, s180, g180)
    r_long = fit_from_features(f0, f180, model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)
    draw_match_panel(
        axes[1, 0], im_h0, im_h180,
        r_long.get("inlier_src_xy", np.zeros((0, 2))),
        r_long.get("inlier_dst_xy", np.zeros((0, 2))),
        f"(c) FAILURE — Datum transfer (0/11 H0→Ht usable)\n"
        f"CT017_1 H0→H180: {r_long['inliers']} inliers (wear erases texture)",
        max_lines=50,
    )
    axes[1, 0].set_title(axes[1, 0].get_title(), fontsize=9.2, fontweight="bold")

    # (d) FAILURE: Missing-mate false selection CT019_1 210s FFL matched to wrong 180s FF (-30s)
    im_180 = f19[(180, "FF")][:CROP_H]
    im_210l = f19[(210, "FFL")][:CROP_H]
    g180_19, g210l_19 = to_gray(im_180, crop=False), to_gray(im_210l, crop=False)
    pa, da, sa = extract_features(g180_19, "sift")
    pb, db, sb = extract_features(g210l_19, "sift")
    fa = filter_interior_keypoints(pa, da, sa, g180_19)
    fb = filter_interior_keypoints(pb, db, sb, g210l_19)
    r_mm = fit_from_features(fa, fb, model="similarity", norm=cv.NORM_L2, ratio=0.80, seed=17)
    draw_match_panel(
        axes[1, 1], im_180, im_210l,
        r_mm.get("inlier_src_xy", np.zeros((0, 2))),
        r_mm.get("inlier_dst_xy", np.zeros((0, 2))),
        f"(d) FAILURE — Missing-mate FALSE ACCEPT (CT019_1 210s)\n"
        f"Wrong −30s FF→FFL: {r_mm['inliers']} inliers (vs +30s: 58, +60s: 17)",
        max_lines=60, color_line="#ff5555",
    )
    axes[1, 1].set_title(axes[1, 1].get_title(), fontsize=9.2, fontweight="bold")

    fig.suptitle("Real ExtraDrey Registration Outcomes: Same-Time Texture Works, Datum & Missing-Mate Fail", fontsize=12.5, fontweight="bold", y=0.98)
    out_p = FIGURES_DIR / "fig2_real_success_vs_failure.png"
    fig.savefig(out_p)
    plt.close(fig)
    return out_p


def fig3_synthetic_error_curves(synth: dict):
    """2x3 grid of synthetic median TRE (µm) across 5 perturbation sweeps + baseline suite bars."""
    sweeps = synth["perturbation_sweeps"]
    meta = synth["methods_meta"]
    sweep_titles = [
        ("occlusion_frac", "Partial Occlusion Fraction", "Occluded foreground fraction"),
        ("glare_level", "Specular Glare & Contrast Shift", "Glare / contrast level (0–1)"),
        ("blur_sigma_px", "Gaussian Defocus Blur", "Blur σ (bench px)"),
        ("noise_sigma", "Additive Gaussian Noise", "Noise σ (gray levels)"),
        ("boundary_deposit_px", "Simulated Boundary Deposit", "Deposit radius (native px)"),
    ]
    sweep_methods = ["sift_similarity", "sift_rigid", "orb_similarity", "ecc_euclidean", "phase_corr_logpolar", "edge_datum"]

    fig, axes = plt.subplots(2, 3, figsize=(14.5, 8.2))
    flat = axes.ravel()

    for ax, (key, title, xlabel) in zip(flat[:5], sweep_titles):
        data = sweeps[key]
        xs = [float(k) for k in sorted(data.keys(), key=float)]
        for m in sweep_methods:
            ys = []
            for k in sorted(data.keys(), key=float):
                val = data[k][m]["tre_med_um"]
                ys.append(min(val, 150.0) if val is not None else np.nan)
            ax.plot(xs, ys, marker="o", lw=1.8, markersize=4.5, color=PALETTE[m], label=meta[m]["label"])
        ax.axhline(5.0, color="#222222", ls=":", lw=1.0, label="5 µm target")
        ax.set_yscale("symlog", linthresh=1.0)
        ax.set_ylim(0, 180)
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Median TRE (µm, cap=150)")

    # 6th panel: Baseline Full Similarity (30 trials) success rate @ 5 µm
    ax_bar = flat[5]
    full = synth["suites"]["full_similarity_30"]
    order = sorted(full.keys(), key=lambda m: full[m]["success_rate_5um"], reverse=True)
    labels = [meta[m]["label"] for m in order]
    vals = [100.0 * full[m]["success_rate_5um"] for m in order]
    colors = [PALETTE.get(m, "#555555") for m in order]
    bars = ax_bar.barh(labels[::-1], vals[::-1], color=colors[::-1], alpha=0.9)
    for b, v in zip(bars, vals[::-1]):
        ax_bar.text(v + 1.5, b.get_y() + b.get_height() / 2, f"{v:.0f}%", va="center", fontsize=8)
    ax_bar.set_xlim(0, 118)
    ax_bar.set_title("Random Similarity Suite (30 trials)\nSuccess Rate (TRE ≤ 5 µm)")
    ax_bar.set_xlabel("Success rate (%)")

    # Shared legend at bottom
    handles, leg_labels = flat[0].get_legend_handles_labels()
    fig.legend(handles, leg_labels, loc="lower center", ncol=4, frameon=True, bbox_to_anchor=(0.5, -0.02), fontsize=8.8)
    fig.suptitle("Controlled Synthetic Known-Transform Benchmark (Real ExtraDrey Flank Frames, * = non-rigid diagnostic)", fontsize=12.5, fontweight="bold", y=0.99)
    fig.tight_layout(rect=[0, 0.05, 1, 0.96])
    out_p = FIGURES_DIR / "fig3_synthetic_error_curves.png"
    fig.savefig(out_p)
    plt.close(fig)
    return out_p


def fig4_longitudinal_decay_and_roc(diag: dict, real: dict):
    """3-panel: (a) Inlier decay vs Δt, (b) Missing-mate ROC/operating curve, (c) Present vs Absent overlap."""
    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.9))

    # (a) Wear-driven inlier decay from t=0
    ax = axes[0]
    decay = diag["wear_decay_and_drift"]
    edge_colors = {"CT017_1": "#1f4e79", "CT018_1": "#d95f02", "CT019_1": "#2e8b57"}
    for edge, c in edge_colors.items():
        ff0 = decay[edge]["from_0_ff"]
        ax.plot([r["dt_s"] for r in ff0], [r["inliers"] for r in ff0], marker="o", lw=1.8, color=c, label=f"{edge} (FF0→FFt)")
        ffl0 = decay[edge]["from_0_ffl"]
        ax.plot([r["dt_s"] for r in ffl0], [r["inliers"] for r in ffl0], marker="s", lw=1.2, ls="--", color=c, alpha=0.65, label=f"{edge} (FFL0→FFLt)")
    ax.axhline(12, color="#b2182b", ls=":", lw=1.2, label="Baseline threshold (12)")
    ax.axhline(250, color="#555555", ls="-.", lw=1.0, label="Strict gate (250)")
    ax.set_title("(a) Longitudinal Inlier Decay vs Δt")
    ax.set_xlabel("Time elapsed from fresh 0 s edge (s)")
    ax.set_ylabel("Unique interior SIFT inliers")
    ax.legend(fontsize=7.2, loc="upper right")

    # (b) ROC / Operating curve: False Accept Rate (absent) vs Correct Accept Rate (present)
    ax = axes[1]
    for mode, label, color, marker in [
        ("raw_full", "Unmasked raw_full (with bar)", "#b2182b", "x"),
        ("cropped_interior", "Cropped + interior mask", "#1f4e79", "o"),
    ]:
        grid = real["modes"][mode]["roc_grid"]
        # Extract Pareto frontier across grid points
        pts = sorted({(g["false_accept_rate"], g["correct_accept_rate"]) for g in grid})
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=24, alpha=0.45, color=color, marker=marker)
        # Upper envelope
        env_x, env_y = [], []
        best_y = -1.0
        for fx, cy in pts:
            if cy > best_y:
                env_x.append(fx)
                env_y.append(cy)
                best_y = cy
        ax.step(env_x, env_y, where="post", lw=2.0, color=color, label=f"{label} envelope")
        # Mark baseline 2x point
        b = real["modes"][mode]["baseline_2x_all3"]
        ax.scatter([b["false_accept_rate"]], [b["correct_accept_rate"]], s=110, color=color, edgecolor="black", lw=1.0, zorder=5,
                   label=f"Base 2× ({label.split()[0]}): FAR={b['false_accept_rate']:.2f}, CAR={b['correct_accept_rate']:.2f}")
    ax.set_xlim(-0.03, 1.03)
    ax.set_ylim(-0.03, 1.05)
    ax.set_title("(b) Missing-Mate Operating Points (All 3 Edges)")
    ax.set_xlabel("False-accept rate on missing-mate triplets")
    ax.set_ylabel("Correct-accept rate on present triplets")
    ax.legend(fontsize=7.0, loc="lower right")

    # (c) Winner inliers vs margin scatter for cropped_interior (showing exact overlap!)
    ax = axes[2]
    cm = real["modes"]["cropped_interior"]
    pr = cm["present_records"]
    ab = cm["absent_records"]
    ax.scatter([r["winner_inliers"] for r in pr], [r["margin"] for r in pr],
               c="#2e8b57", s=34, alpha=0.8, edgecolor="white", lw=0.4, label=f"True mate present (n={len(pr)})")
    ax.scatter([r["winner_inliers"] for r in ab], [r["margin"] for r in ab],
               c="#b2182b", s=34, alpha=0.8, marker="^", edgecolor="white", lw=0.4, label=f"Missing mate (n={len(ab)})")
    ax.axhline(2.0, color="#333333", ls="--", lw=1.0, label="Baseline 2× margin")
    ax.axvline(250, color="#1f4e79", ls="-.", lw=1.0, label="Strict τ_inliers = 250")
    ax.set_yscale("log")
    ax.set_title("(c) Present vs Missing-Mate Overlap (Masked)")
    ax.set_xlabel("Winning candidate unique inliers")
    ax.set_ylabel("Winner / runner-up margin (log)")
    ax.legend(fontsize=7.4, loc="upper left")

    fig.suptitle("Longitudinal Decay, Scale-Bar Masking & Missing-Mate Confidence Gate (CT017_1, CT018_1, CT019_1)", fontsize=12.0, fontweight="bold", y=1.01)
    fig.tight_layout()
    out_p = FIGURES_DIR / "fig4_longitudinal_decay_and_roc.png"
    fig.savefig(out_p)
    plt.close(fig)
    return out_p


def fig5_runtime_comparison(synth: dict):
    """Horizontal bar chart of median runtime (ms, log scale) paired with median TRE (µm)."""
    full = synth["suites"]["full_similarity_30"]
    meta = synth["methods_meta"]
    order = sorted(full.keys(), key=lambda m: full[m]["runtime_med_ms"])
    labels = [meta[m]["label"] for m in order]
    rt = [full[m]["runtime_med_ms"] for m in order]
    tre = [full[m]["tre_med_um"] for m in order]
    colors = [PALETTE.get(m, "#555555") for m in order]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8), sharey=True)
    bars1 = ax1.barh(labels, rt, color=colors, alpha=0.9)
    ax1.set_xscale("log")
    ax1.set_xlim(1, 5000)
    for b, v in zip(bars1, rt):
        ax1.text(v * 1.12, b.get_y() + b.get_height() / 2, f"{v:.1f} ms", va="center", fontsize=8)
    ax1.set_title("Median Per-Pair Runtime (CPU, 1 thread)")
    ax1.set_xlabel("Runtime (ms, log scale)")

    tre_plot = [min(v, 100.0) if v is not None else 0.0 for v in tre]
    bars2 = ax2.barh(labels, tre_plot, color=colors, alpha=0.9)
    ax2.axvline(5.0, color="#222222", ls=":", lw=1.1, label="5 µm target")
    ax2.set_xlim(0, 128)
    for b, v in zip(bars2, tre):
        txt = "fail" if v is None else (f"{v:.2f} µm" if v < 100 else f">100 µm ({v:.0f})")
        ax2.text(min(v, 100.0) + 1.5, b.get_y() + b.get_height() / 2, txt, va="center", fontsize=8)
    ax2.set_title("Median TRE on Random Similarity Suite (30 trials)")
    ax2.set_xlabel("Median TRE (µm, capped at 100)")
    ax2.legend(loc="upper right", fontsize=8, framealpha=0.92)

    fig.suptitle("Accuracy vs Compute Trade-Off (1024×672 bench frames; * = non-rigid diagnostic)", fontsize=12.0, fontweight="bold", y=1.01)
    fig.tight_layout()
    out_p = FIGURES_DIR / "fig5_runtime_comparison.png"
    fig.savefig(out_p)
    plt.close(fig)
    return out_p


def main() -> None:
    setup_determinism()
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    diag = json.loads((RESULTS_DIR / "diagnosis.json").read_text())
    synth = json.loads((RESULTS_DIR / "synthetic_benchmark.json").read_text())
    real = json.loads((RESULTS_DIR / "real_longitudinal.json").read_text())

    # Load only the few frames needed for visual figures
    f17 = load_frames_from_tar("CT017_1", times=[0, 150, 180])
    f18 = load_frames_from_tar("CT018_1", times=[150], tags=("FF",))
    f19 = load_frames_from_tar("CT019_1", times=[180, 210])

    paths = [
        fig1_scale_bar_pollution(f17, f18),
        fig2_real_success_vs_failure(f17, f19),
        fig3_synthetic_error_curves(synth),
        fig4_longitudinal_decay_and_roc(diag, real),
        fig5_runtime_comparison(synth),
    ]
    for p in paths:
        print(f"Generated {p} ({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
