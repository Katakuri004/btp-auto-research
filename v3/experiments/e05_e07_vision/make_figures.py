"""Publication-quality figures for E05-E07 (Wave 2 Track B).

Outputs PNGs into `v3/experiments/e05_e07_vision/figures/`:
  1. fig1_extradrey_scalebar_and_11station.png
  2. fig2_station_count_curves.png
  3. fig3_segmentation_and_mismatch.png
  4. fig4_real_extradrey_overlays.png
  5. fig5_ood_feature_shift.png
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

try:
    from .common import FIGURES_DIR, GLOBAL_SEED, ensure_dirs, iter_extradrey_tar_images
    from .measurement_engine import (
        STATION_COUNTS,
        detect_extradrey_scalebar,
        extract_cutting_edge_datum,
        extract_tool_mask_extradrey,
        measure_wear_land,
        segment_extradrey_wear_band_baseline,
    )
    from .segmentation import (
        seg_canny_morph,
        seg_otsu_adaptive,
        seg_texture_gradient_lab,
        seg_watershed,
    )
except ImportError:
    from common import FIGURES_DIR, GLOBAL_SEED, ensure_dirs, iter_extradrey_tar_images
    from measurement_engine import (
        STATION_COUNTS,
        detect_extradrey_scalebar,
        extract_cutting_edge_datum,
        extract_tool_mask_extradrey,
        measure_wear_land,
        segment_extradrey_wear_band_baseline,
    )
    from segmentation import (
        seg_canny_morph,
        seg_otsu_adaptive,
        seg_texture_gradient_lab,
        seg_watershed,
    )


def _style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.titlesize": 10.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 9.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
        "axes.grid": True,
        "grid.alpha": 0.25,
        "savefig.dpi": 180,
    })


def _fetch_extradrey_img(edge: str, target_name: str) -> np.ndarray:
    for meta, img in iter_extradrey_tar_images(edge, views=None, include_low_mag=True, include_high_mag=True):
        if meta["filename"] == target_name:
            return img
    raise FileNotFoundError(target_name)


def make_fig1_scalebar_and_11station(e05: dict[str, Any]) -> Path:
    _style()
    im_ff = _fetch_extradrey_img("CT017_1", "CT017_1_300s_FF.jpg")
    im_ffl = _fetch_extradrey_img("CT017_1", "CT017_1_300s_FFL.jpg")
    sb_ff = detect_extradrey_scalebar(im_ff)
    sb_ffl = detect_extradrey_scalebar(im_ffl)

    tm = extract_tool_mask_extradrey(im_ff)
    datum = extract_cutting_edge_datum(tm, side="upper_right", inlier_thresh_px=24.0, seed=GLOBAL_SEED)
    wear = segment_extradrey_wear_band_baseline(im_ff, tm, datum, max_search_px=300)
    meas = measure_wear_land(wear, datum, um_per_px=sb_ff.um_per_px, n_stations=11, max_search_px=340)

    fig = plt.figure(figsize=(13.2, 7.6), constrained_layout=True)
    gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 0.95])

    # Panel A: Full annotated 11-station wear geometry on CT017_1_240s_FF.jpg
    ax_main = fig.add_subplot(gs[0, :2])
    rgb = cv2.cvtColor(im_ff, cv2.COLOR_BGR2RGB).copy()
    # Semi-transparent green wear-mask overlay
    ov = rgb.copy()
    ov[wear] = [40, 210, 120]
    rgb = cv2.addWeighted(rgb, 0.65, ov, 0.35, 0)
    ax_main.imshow(rgb)
    # Datum line
    p0 = np.array(datum.p0)
    t = np.array(datum.tangent)
    n = np.array(datum.inward_normal)
    ss = np.linspace(-1400, 1400, 200)
    lx, ly = p0[0] + ss * t[0], p0[1] + ss * t[1]
    in_b = (lx >= 0) & (lx < rgb.shape[1]) & (ly >= 0) & (ly < rgb.shape[0])
    ax_main.plot(lx[in_b], ly[in_b], color="#FFDC00", lw=1.8, ls="--", label="RANSAC cutting-edge datum")

    # 11 fixed stations along inward normal
    for i, (s_val, w_px, ang) in enumerate(zip(meas.station_coords_s_px, meas.station_widths_px, meas.local_normal_angles_deg)):
        if not np.isfinite(w_px):
            continue
        p_edge = p0 + s_val * t
        p_end = p_edge + w_px * n
        ax_main.plot([p_edge[0], p_end[0]], [p_edge[1], p_end[1]], color="#FF4136", lw=1.8)
        ax_main.scatter([p_edge[0], p_end[0]], [p_edge[1], p_end[1]], s=14, color=["#FFDC00", "#FF4136"], zorder=5)
        if i % 2 == 0:
            ax_main.text(p_end[0] - 18, p_end[1] + 42, f"{w_px*sb_ff.um_per_px:.0f}", color="white",
                         fontsize=7, ha="center", bbox=dict(boxstyle="round,pad=0.12", fc="#111111", alpha=0.75, lw=0))

    # Highlight scale bar box
    if sb_ff.bar_bbox:
        x1, y1, x2, y2 = sb_ff.bar_bbox
        rect = plt.Rectangle((x1 - 12, y1 - 18), (x2 - x1) + 24, 62, fill=False, ec="#00E5FF", lw=1.8)
        ax_main.add_patch(rect)

    ax_main.set_xlim(0, rgb.shape[1])
    ax_main.set_ylim(rgb.shape[0], 0)
    vb_mean_str = f"{meas.vb_b_mean_um:.1f}" if meas.vb_b_mean_um is not None else "ABSTAIN"
    vb_max_str = f"{meas.vb_max_continuous_um:.1f}" if meas.vb_max_continuous_um is not None else "ABSTAIN"
    ax_main.set_title(
        f"A. Real ExtraDrey CT017_1_300s_FF (150x) — 11-Station Geometry  "
        f"[VB_B={vb_mean_str} µm, VB_max={vb_max_str} µm, Excel=156.6 µm]",
        fontsize=10,
    )
    ax_main.legend(loc="lower left", frameon=True, facecolor="#111111", edgecolor="none", labelcolor="white", fontsize=8)
    ax_main.set_xticks([]); ax_main.set_yticks([])

    # Panel B: Scale-bar histogram across ALL 316 images (100x vs 150x)
    ax_hist = fig.add_subplot(gs[0, 2])
    recs = pd.DataFrame(e05["scalebar_records"])
    for mag, col, lbl in [(100, "#1f77b4", "100x (FFL/CEL/RFL)"), (150, "#d62728", "150x (FF/CE/RF)")]:
        sub = recs[(recs["nominal_mag_x"] == mag) & recs["valid"]]["bar_length_px"]
        ax_hist.hist(sub, bins=np.arange(sub.min() - 0.5, sub.max() + 0.6, 0.2), alpha=0.80, color=col, edgecolor="white", linewidth=0.3,
                     label=f"{lbl}\nn={len(sub)}, {sub.mean():.2f}±{sub.std():.2f} px")
    ratio = e05["scalebar_audit"]["mag_ratio_100_to_150"]
    ax_hist.set_xlim(64.5, 102.5)
    ax_hist.set_xlabel("Detected 100 µm bar length (px)")
    ax_hist.set_ylabel("Image count")
    ax_hist.set_title(f"B. Scale-Bar Audit ({e05['scalebar_audit']['n_valid']}/{e05['scalebar_audit']['n_total_images']} valid)")
    ax_hist.text(
        0.50, 0.42,
        f"100x / 150x ratio:\nmeasured = {ratio['measured_ratio']:.4f}\ntheory = {ratio['theoretical_ratio']:.4f}\nΔ = {ratio['rel_discrepancy_pct']:+.2f}%",
        transform=ax_hist.transAxes, fontsize=8.1, ha="center",
        bbox=dict(boxstyle="round,pad=0.35", fc="#F5F7FA", ec="#CBD5E1"),
    )
    ax_hist.legend(fontsize=7.6, loc="upper center")

    # Panel C & D: Zoomed scale-bar crops (150x vs 100x)
    for idx, (im, sb, title) in enumerate([
        (im_ff, sb_ff, f"C. Zoom 150x (FF): L={sb_ff.bar_length_px:.2f} px ({sb_ff.um_per_px:.4f} µm/px)"),
        (im_ffl, sb_ffl, f"D. Zoom 100x (FFL): L={sb_ffl.bar_length_px:.2f} px ({sb_ffl.um_per_px:.4f} µm/px)"),
    ]):
        ax_z = fig.add_subplot(gs[1, idx])
        crop = cv2.cvtColor(im[1385:1465, 1860:2005], cv2.COLOR_BGR2RGB)
        ax_z.imshow(crop)
        if sb.bar_bbox:
            x1, y1, x2, y2 = sb.bar_bbox
            ax_z.axvline(x1 - 1860, color="#00FF7F", lw=1.5, ls="--")
            ax_z.axvline(x2 - 1860, color="#00FF7F", lw=1.5, ls="--")
            ax_z.axhline(sb.bar_y_center - 1385, color="#FFDC00", lw=0.9, ls=":")
        ax_z.set_title(title, fontsize=9.2)
        ax_z.set_xticks([]); ax_z.set_yticks([])

    # Panel E: Station-by-station profile w(s) with local boundary normal angle
    ax_prof = fig.add_subplot(gs[1, 2])
    st_um = np.array(meas.station_widths_um, dtype=float)
    x_st = np.arange(1, len(st_um) + 1)
    ax_prof.bar(x_st, st_um, color="#3b82f6", alpha=0.82, edgecolor="#1e40af", label="Station VB (µm)")
    ax_prof.axhline(meas.vb_b_mean_um, color="#111827", ls="-", lw=1.5, label=f"VB_B mean={meas.vb_b_mean_um:.1f}")
    ax_prof.axhline(meas.vb_max_continuous_um, color="#dc2626", ls="--", lw=1.5, label=f"Cont. max={meas.vb_max_continuous_um:.1f}")
    ax_prof.axhline(156.575, color="#059669", ls=":", lw=1.8, label="Excel VB_Max=156.6")
    ax_prof.set_xlabel("Station index (1..11)")
    ax_prof.set_ylabel("Flank wear width (µm)")
    ax_prof.set_title("E. Station Widths vs Excel VB_Max")
    ax_prof.set_xticks(x_st)
    ax_prof.legend(fontsize=7.6, loc="upper right")

    out = FIGURES_DIR / "fig1_extradrey_scalebar_and_11station.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig2_station_count_curves(e05: dict[str, Any]) -> Path:
    _style()
    syn = e05["synthetic_station_study"]
    ks = STATION_COUNTS
    by_t = syn["by_profile_type"]
    colors = {
        "uniform": "#0f766e",
        "wavy_low": "#2563eb",
        "wavy_high": "#7c3aed",
        "narrow_notch": "#dc2626",
        "double_notch": "#ea580c",
        "tapered_chipped": "#b91c1c",
    }

    fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.4), constrained_layout=True)

    # A. Mean VB RMSE vs station count k
    ax = axes[0]
    for pt in syn["profile_types"]:
        ys = [by_t[pt][str(k)]["mean_vb_rmse_um"] for k in ks]
        ax.plot(ks, ys, "o-", color=colors[pt], lw=1.8, ms=5, label=pt)
    ax.axvline(11, color="#111827", ls="--", lw=1.2, alpha=0.7)
    ax.set_xscale("log", base=2)
    ax.set_xticks(ks); ax.set_xticklabels([str(k) for k in ks])
    ax.set_xlabel("Number of stations k (log₂ scale)")
    ax.set_ylabel("VB_B mean RMSE (µm)")
    ax.set_title("A. Mean Wear Error vs Station Count")
    ax.legend(fontsize=7.6, frameon=True, loc="upper right")

    # B. Peak VB_Bmax RMSE vs station count k
    ax = axes[1]
    for pt in syn["profile_types"]:
        ys = [by_t[pt][str(k)]["max_vb_rmse_um"] for k in ks]
        ax.plot(ks, ys, "s-", color=colors[pt], lw=1.8, ms=5, label=pt)
    ax.axvline(11, color="#111827", ls="--", lw=1.2, alpha=0.7)
    ax.axhline(15.0, color="#6b7280", ls=":", lw=1.3, label="15 µm practical tol.")
    ax.set_xscale("log", base=2)
    ax.set_xticks(ks); ax.set_xticklabels([str(k) for k in ks])
    ax.set_xlabel("Number of stations k (log₂ scale)")
    ax.set_ylabel("VB_Bmax underestimation RMSE (µm)")
    ax.set_title("B. Peak Notch/Chip Error vs Station Count")
    ax.text(11.6, 5, "k=11", fontsize=8, color="#111827")

    # C. Real ExtraDrey calibrated VB_Max vs Excel VB_Max (150x FF vs 100x FFL)
    ax = axes[2]
    recs = pd.DataFrame(e05["extradrey_real_records"])
    for mag, col, mk, lbl in [(150, "#dc2626", "o", "150x FF"), (100, "#2563eb", "^", "100x FFL")]:
        sub = recs[(recs["mag_x"] == mag) & (recs["time_s"] > 0) & recs["gt_vb_max_um"].notna() & recs["vb_max_cont_um"].notna()]
        ax.scatter(sub["gt_vb_max_um"], sub["vb_max_cont_um"], c=col, marker=mk, s=26, alpha=0.75, label=f"{lbl} (n={len(sub)})")
    lims = [60, 290]
    ax.plot(lims, lims, "k--", lw=1.2, label="1:1 identity")
    ax.fill_between(lims, [l - 15 for l in lims], [l + 15 for l in lims], color="#9ca3af", alpha=0.18, label="±15 µm band")
    ax.set_xlabel("ExtraDrey Excel VB_Max (µm)")
    ax.set_ylabel("Measured cont. VB_max (µm)")
    ax.set_title("C. Real ExtraDrey Calibrated Agreement")
    ax.legend(fontsize=7.6, loc="upper left")

    out = FIGURES_DIR / "fig2_station_count_curves.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig3_segmentation_and_mismatch(e06: dict[str, Any], example_vis: dict[str, Any]) -> Path:
    _style()
    t1 = e06["tier1_synthetic_gt"]
    mm = e06["metric_mismatch_demo"]

    fig = plt.figure(figsize=(13.6, 7.6), constrained_layout=True)
    gs = fig.add_gridspec(2, 4, height_ratios=[0.95, 1.05])

    # Top row: Visual overlays on synthetic narrow_notch test specimen
    if example_vis and "item" in example_vis:
        item = example_vis["item"]
        img_rgb = cv2.cvtColor(item["image_bgr"], cv2.COLOR_BGR2RGB)
        gt = item["gt_wear_mask"]
        show_methods = [
            ("Ground Truth", gt),
            ("Otsu (HSV-S)", example_vis["preds"]["otsu_sat"]),
            ("Texture/Lab/Gabor", example_vis["preds"]["texture_gradient_lab"]),
            ("Random Forest (LOTO)", example_vis["preds"]["random_forest"]),
        ]
        for i, (title, m) in enumerate(show_methods):
            ax = fig.add_subplot(gs[0, i])
            ov = img_rgb.copy()
            # TP=green, FP=red, FN=cyan
            if i == 0:
                ov[gt] = [40, 220, 120]
            else:
                tp = m & gt
                fp = m & (~gt)
                fn = (~m) & gt
                ov[tp] = [40, 220, 120]
                ov[fp] = [240, 60, 60]
                ov[fn] = [0, 210, 255]
            blended = cv2.addWeighted(img_rgb, 0.50, ov, 0.50, 0)
            ax.imshow(blended)
            ax.set_title(title, fontsize=9.5)
            ax.set_xticks([]); ax.set_yticks([])

    # Bottom-left (2 cols): Tier 1 summary Dice/IoU/BF1 vs RMSE_VBmax
    ax_bar = fig.add_subplot(gs[1, :2])
    methods = list(t1["summary_by_method"].keys())
    nice = {
        "otsu_sat": "Otsu\n(HSV-S)",
        "adaptive_gray": "Adaptive\nGray",
        "canny_morph": "Canny +\nMorph",
        "texture_gradient_lab": "Texture +\nLab/Gabor",
        "watershed": "Watershed",
        "random_forest": "Random\nForest",
    }
    x = np.arange(len(methods))
    w = 0.25
    dices = [t1["summary_by_method"][m]["dice_mean"] for m in methods]
    ious = [t1["summary_by_method"][m]["iou_mean"] for m in methods]
    bf1s = [t1["summary_by_method"][m]["bf1_mean"] for m in methods]
    ax_bar.bar(x - w, dices, width=w, color="#2563eb", label="Dice")
    ax_bar.bar(x, ious, width=w, color="#0d9488", label="IoU")
    ax_bar.bar(x + w, bf1s, width=w, color="#7c3aed", label="Boundary F1")
    ax_bar.set_xticks(x); ax_bar.set_xticklabels([nice[m] for m in methods], fontsize=8.3)
    ax_bar.set_ylim(0, 1.08)
    ax_bar.set_ylabel("Segmentation Score (0–1)")
    ax_bar.set_title("Tier 1 Synthetic GT Flank Wear (n=12 test specimens, disjoint IDs)")
    ax_bar.legend(loc="upper left", fontsize=8, ncol=3)

    # Bottom-right (2 cols): IoU vs |VB_max error| (µm) MISMATCH PLOT
    ax_mm = fig.add_subplot(gs[1, 2:])
    df_t1 = pd.DataFrame(t1["per_specimen_records"])
    ok_t1 = df_t1[(~df_t1["failed"]) & df_t1["vb_max_abs_err_um"].notna()]
    ax_mm.scatter(ok_t1["iou"], ok_t1["vb_max_abs_err_um"], s=28, alpha=0.55, color="#64748b", label="Baseline runs (Tier 1)")

    # Overlay controlled mismatch scenarios
    sc_df = pd.DataFrame(mm["scenarios"])
    ax_mm.scatter(sc_df["iou"], sc_df["abs_vb_max_err_um"], s=95, color="#dc2626", marker="D", zorder=6, label="Controlled perturbations")
    offsets = {
        "missed_narrow_notch_85um": (-0.34, 6),
        "false_debris_spike_135um": (-0.38, 12),
        "uniform_bias_plus_18um": (-0.28, 18),
        "uniform_bias_minus_18um": (-0.42, 4),
        "high_freq_ripple_pm12um": (-0.30, -5),
        "coarse_shift_plus_45um": (-0.26, -12),
    }
    ax_mm.set_ylim(-10, 178)
    for _, row in sc_df.iterrows():
        dx, dy = offsets.get(row["scenario"], (-0.1, 4))
        short = row["scenario"].replace("_", " ")
        ax_mm.annotate(
            short,
            xy=(row["iou"], row["abs_vb_max_err_um"]),
            xytext=(max(0.05, row["iou"] + dx), row["abs_vb_max_err_um"] + dy),
            fontsize=7.3,
            color="#991b1b",
            arrowprops=dict(arrowstyle="->", lw=0.7, color="#dc2626"),
        )
    ax_mm.axhline(15.0, color="#059669", ls="--", lw=1.4, label="15 µm practical tolerance")
    ax_mm.axvline(0.85, color="#111827", ls=":", lw=1.2, alpha=0.6, label="IoU = 0.85")
    ax_mm.set_xlabel("Intersection over Union (IoU)")
    ax_mm.set_ylabel("|VB_Bmax Error| (µm)")
    ax_mm.set_title("Metric Mismatch: High IoU Can Still Hide >75 µm Physical Error!")
    ax_mm.legend(fontsize=7.5, loc="upper left")

    out = FIGURES_DIR / "fig3_segmentation_and_mismatch.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig4_real_extradrey_overlays() -> Path:
    _style()
    cases = [
        ("CT017_1", "CT017_1_120s_FF.jpg", "CT017_1 120s (VB_Max=113.6 µm)"),
        ("CT017_1", "CT017_1_420s_FF.jpg", "CT017_1 420s (VB_Max=214.5 µm, debris!)"),
    ]
    fig, axes = plt.subplots(2, 4, figsize=(13.6, 5.9), constrained_layout=True)
    for r, (edge, fname, lbl) in enumerate(cases):
        im = _fetch_extradrey_img(edge, fname)
        im_s = cv2.resize(im, (0, 0), fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(im_s, cv2.COLOR_BGR2RGB)
        tm = extract_tool_mask_extradrey(im_s)
        datum = extract_cutting_edge_datum(tm, side="upper_right", inlier_thresh_px=12.0, seed=GLOBAL_SEED)

        panels = [
            (f"{lbl}\nRaw RGB", None),
            ("Otsu (HSV-S)", seg_otsu_adaptive(im_s, tm, datum, max_d_px=170.0)),
            ("Texture/Lab/Gabor", seg_texture_gradient_lab(im_s, tm, datum, max_d_px=170.0)),
            ("Watershed", seg_watershed(im_s, tm, datum, max_d_px=170.0)),
        ]
        for c, (title, m) in enumerate(panels):
            ax = axes[r, c]
            if m is None:
                ax.imshow(rgb)
            else:
                ov = rgb.copy()
                ov[m] = [40, 225, 130]
                ax.imshow(cv2.addWeighted(rgb, 0.58, ov, 0.42, 0))
            if datum.valid:
                p0, t = np.array(datum.p0), np.array(datum.tangent)
                ss = np.linspace(-800, 800, 100)
                lx, ly = p0[0] + ss * t[0], p0[1] + ss * t[1]
                ok = (lx >= 0) & (lx < rgb.shape[1]) & (ly >= 0) & (ly < rgb.shape[0])
                ax.plot(lx[ok], ly[ok], color="#FFDC00", lw=1.2, ls="--")
            ax.set_title(title, fontsize=8.8)
            ax.set_xticks([]); ax.set_yticks([])

    out = FIGURES_DIR / "fig4_real_extradrey_overlays.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def make_fig5_ood_feature_shift(e07: dict[str, Any]) -> Path:
    _style()
    ood = e07["ood_domain_shift"]
    pts = pd.DataFrame(ood["pca_points"])
    evr = ood["pca_explained_variance_ratio"]

    dom_meta = {
        "extradrey_turning_ff": ("#2563eb", "o", "ExtraDrey Turning (FF, 150x)"),
        "zenodo_turning_raw": ("#059669", "s", "Zenodo Turning (raw clean)"),
        "elte_milling_preview": ("#ea580c", "^", "ELTE Milling (preview)"),
        "ctu_pcbn_glare": ("#dc2626", "D", "CTU PCBN (glare, dedup)"),
    }

    fig, axes = plt.subplots(1, 2, figsize=(13.0, 4.9), constrained_layout=True, gridspec_kw={"width_ratios": [1.05, 1.25]})

    # Panel A: 2D PCA cross-domain cluster separation
    ax = axes[0]
    for dom, (col, mk, lbl) in dom_meta.items():
        sub = pts[pts["domain"] == dom]
        ax.scatter(sub["pc1"], sub["pc2"], c=col, marker=mk, s=42, alpha=0.80, edgecolor="white", linewidth=0.4, label=f"{lbl} (n={len(sub)})")
    ax.set_xlabel(f"PC1 ({100*evr[0]:.1f}% var)")
    ax.set_ylabel(f"PC2 ({100*evr[1]:.1f}% var)")
    ax.set_title("A. OOD Cross-Domain Feature Shift (16-feature PCA)")
    ax.legend(fontsize=7.8, loc="best", frameon=True)

    # Panel B: Standardized Wasserstein-1 distance heatmap vs ExtraDrey
    ax_h = axes[1]
    targets = ["zenodo_turning_raw", "elte_milling_preview", "ctu_pcbn_glare"]
    fnames = ood["feature_names"]
    mat = np.zeros((len(fnames), len(targets)), dtype=float)
    for j, dom in enumerate(targets):
        pf = ood["shift_vs_extradrey"][dom]["per_feature"]
        for i, fn in enumerate(fnames):
            mat[i, j] = pf[fn]["wasserstein_std"]

    im = ax_h.imshow(np.clip(mat, 0, 5.0), aspect="auto", cmap="YlOrRd")
    ax_h.set_yticks(np.arange(len(fnames)))
    ax_h.set_yticklabels(fnames, fontsize=8)
    ax_h.set_xticks(np.arange(len(targets)))
    ax_h.set_xticklabels(["Zenodo\nTurning", "ELTE\nMilling", "CTU\nPCBN Glare"], fontsize=8.8)
    for i in range(len(fnames)):
        for j in range(len(targets)):
            val = mat[i, j]
            ax_h.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=6.8,
                      color="white" if val > 2.6 else "#111827")
    cbar = fig.colorbar(im, ax=ax_h, fraction=0.04, pad=0.03)
    cbar.set_label("Standardized Wasserstein-1 Shift (vs ExtraDrey)")
    ax_h.set_title("B. Per-Feature Distribution Shift Magnitude")
    ax_h.grid(False)

    out = FIGURES_DIR / "fig5_ood_feature_shift.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    return out


def generate_all_figures(e05: dict[str, Any], e06: dict[str, Any], e07: dict[str, Any], example_vis: dict[str, Any]) -> list[str]:
    ensure_dirs()
    paths = [
        make_fig1_scalebar_and_11station(e05),
        make_fig2_station_count_curves(e05),
        make_fig3_segmentation_and_mismatch(e06, example_vis),
        make_fig4_real_extradrey_overlays(),
        make_fig5_ood_feature_shift(e07),
    ]
    return [str(p) for p in paths]
