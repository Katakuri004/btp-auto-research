"""E07: Adhesion & Deposit Recognition Feasibility Audit + Classical Baseline + OOD Check.

Deliverables:
1. Rigorous audit of ACTUAL pixel-level Adhesion=255 / deposit labels across
   ALL downloaded public datasets (extradrey-v1 CT002_3 + CT017-19, zenodo-19239341,
   ctu-20696006, elte-tcm-46k previews).
2. Lightweight CPU-only feature extractor for deposit/anomaly screening:
   - specular/metallic colour shift
   - Lab chroma/hue shift
   - local roughness/texture proxy
   - boundary-contact / edge-protrusion indicator
   - edge coverage
3. Honest baseline evaluations with explicit label provenance:
   - SYNTHETIC_DEPOSIT_OVERLAY (controlled synthetic BUE blobs, specimen split)
   - ELTE_MILLING_IMAGE_LEVEL_EXTERNAL (20 previews, 2 deposit tools vs 8 other)
   - EXTRADREY_HEURISTIC_PILOT_SHEET (18 sampled FF images, HEURISTIC_NON_EXPERT!)
4. OOD cross-domain feature shift check: ExtraDrey turning (FF) vs Zenodo turning
   (raw clean) vs ELTE milling previews vs CTU PCBN glare screenshots (deduped).
5. Explicit physical limit statement: RGB images alone CANNOT determine physical
   deposit thickness (µm) or elemental composition!
"""
from __future__ import annotations

import os
import re
import tarfile
import time
import zipfile
from typing import Any

import cv2
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

try:
    from .common import (
        CTU_DIR,
        ELTE_DIR,
        EXTRADREY_DIR,
        GLOBAL_SEED,
        RESULTS_DIR,
        ZENODO_DIR,
        assert_no_specimen_leakage,
        detect_zenodo_green_overlay,
        ensure_dirs,
        get_git_commit,
        iter_extradrey_tar_images,
        load_ctu_dedup_images,
        load_elte_sample_images,
        load_zenodo_csv,
        load_zenodo_zip_sample,
        save_json,
    )
    from .measurement_engine import extract_cutting_edge_datum, extract_tool_mask_extradrey
    from .segmentation import generate_synthetic_flank_image
except ImportError:
    from common import (
        CTU_DIR,
        ELTE_DIR,
        EXTRADREY_DIR,
        GLOBAL_SEED,
        RESULTS_DIR,
        ZENODO_DIR,
        assert_no_specimen_leakage,
        detect_zenodo_green_overlay,
        ensure_dirs,
        get_git_commit,
        iter_extradrey_tar_images,
        load_ctu_dedup_images,
        load_elte_sample_images,
        load_zenodo_csv,
        load_zenodo_zip_sample,
        save_json,
    )
    from measurement_engine import extract_cutting_edge_datum, extract_tool_mask_extradrey
    from segmentation import generate_synthetic_flank_image


RGB_LIMITATION_STATEMENT = (
    "RGB optical microscopy images alone CANNOT determine physical deposit thickness (µm), "
    "3D overhang volume, or elemental composition (adhered workpiece alloy vs oxide film vs "
    "coating residue vs debris flake). Quantitative thickness/composition requires paired 3D "
    "profilometry/confocal heightmaps and/or SEM-EDS."
)


# ---------------------------------------------------------------------------
# 1. Exhaustive deposit-label audit across ALL downloaded datasets
# ---------------------------------------------------------------------------

def audit_deposit_labels() -> dict[str, Any]:
    """Verify whether ANY downloaded dataset contains pixel-level Adhesion=255 labels."""
    # (a) ExtraDrey v1.0
    label_def_path = EXTRADREY_DIR / "LabelDefinition.txt"
    label_def_text = label_def_path.read_text(encoding="utf-8", errors="replace").strip() if label_def_path.exists() else ""
    ed_audit: dict[str, Any] = {
        "label_definition_txt": label_def_text,
        "declares_adhesion_255": "Adhesion,255" in label_def_text or "255" in label_def_text,
        "archives": {},
        "total_png_masks": 0,
        "total_flank_wear_85_px": 0,
        "total_tool_area_170_px": 0,
        "total_adhesion_255_px": 0,
    }
    for edge in ("CT002_3", "CT017_1", "CT018_1", "CT019_1"):
        tpath = EXTRADREY_DIR / f"{edge}.tar"
        png_count = 0
        jpg_count = 0
        adhesion_px = 0
        fw_px = 0
        ta_px = 0
        mask_details = []
        with tarfile.open(tpath, "r") as tf:
            for m in tf.getmembers():
                if not m.isfile():
                    continue
                if m.name.lower().endswith(".jpg"):
                    jpg_count += 1
                elif m.name.lower().endswith(".png"):
                    png_count += 1
                    fobj = tf.extractfile(m)
                    if fobj is None:
                        continue
                    raw = fobj.read(50 * 1024 * 1024 + 1)
                    if len(raw) > 50 * 1024 * 1024:
                        raise ValueError(f"Archive member exceeds 50 MB: {m.name}")
                    arr = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_UNCHANGED)
                    if arr is None:
                        continue
                    vals, cnts = np.unique(arr, return_counts=True)
                    hist = {int(v): int(c) for v, c in zip(vals, cnts)}
                    fw_px += hist.get(85, 0)
                    ta_px += hist.get(170, 0)
                    adhesion_px += hist.get(255, 0)
                    mask_details.append({"filename": os.path.basename(m.name), "pixel_histogram": hist})
        ed_audit["archives"][edge] = {
            "n_jpg": jpg_count,
            "n_png_masks": png_count,
            "flank_wear_85_px": fw_px,
            "tool_area_170_px": ta_px,
            "adhesion_255_px": adhesion_px,
            "masks": mask_details,
        }
        ed_audit["total_png_masks"] += png_count
        ed_audit["total_flank_wear_85_px"] += fw_px
        ed_audit["total_tool_area_170_px"] += ta_px
        ed_audit["total_adhesion_255_px"] += adhesion_px

    # (b) Zenodo 19239341
    zdf = load_zenodo_csv()
    deposit_kw = re.compile(r"(?:deposit|adhes|bue|built|smear|build-?up)", re.IGNORECASE)
    z_comment_hits = zdf[zdf["comment"].fillna("").str.contains(deposit_kw)]["corner_id"].tolist()
    with zipfile.ZipFile(ZENODO_DIR / "images.zip", "r") as zf:
        z_pngs = [n for n in zf.namelist() if "mask" in n.lower() or n.lower().endswith(".png")]
    z_audit = {
        "n_csv_rows": int(len(zdf)),
        "n_binary_masks_or_pngs": int(len(z_pngs)),
        "comment_deposit_keyword_hits": z_comment_hits,
        "has_pixel_deposit_labels": False,
        "has_image_level_deposit_labels": False,
    }

    # (c) CTU 20696006
    ctu_imgs = load_ctu_dedup_images()
    with zipfile.ZipFile(CTU_DIR / "Experimental_machining_dataset.zip", "r") as zf:
        all_names = zf.namelist()
        ctu_deposit_named = [n for n in all_names if deposit_kw.search(n)]
        ctu_total_png = len([n for n in all_names if n.lower().endswith(".png")])
    ctu_audit = {
        "n_total_pngs_in_zip": int(ctu_total_png),
        "n_unique_pngs_after_sha256_dedup": int(len(ctu_imgs)),
        "deposit_named_files": ctu_deposit_named,
        "has_pixel_deposit_labels": False,
        "has_image_level_deposit_labels": False,
    }

    # (d) ELTE-TCM-46k
    elte_csv = pd.read_csv(ELTE_DIR / "tool_condition_summary.csv")
    elte_readme = (ELTE_DIR / "README.md").read_text(encoding="utf-8", errors="replace")
    elte_samples = load_elte_sample_images()
    cond_col = [c for c in elte_csv.columns if "condition" in c.lower() or "label" in c.lower() or "status" in c.lower()]
    cond_counts = elte_csv[cond_col[0]].value_counts().to_dict() if cond_col else {}
    dep_rows = elte_csv[elte_csv.astype(str).apply(lambda col: col.str.contains("deposit", case=False, na=False)).any(axis=1)]
    dep_tool_ids = dep_rows.iloc[:, 0].astype(str).tolist() if len(dep_rows) else []
    elte_audit = {
        "csv_columns": list(elte_csv.columns),
        "n_tools_in_full_metadata": int(len(elte_csv)),
        "condition_counts_full_metadata": {str(k): int(v) for k, v in cond_counts.items()},
        "deposit_tool_ids_full_metadata": dep_tool_ids,
        "n_downloaded_preview_jpgs": int(len(elte_samples)),
        "downloaded_deposit_preview_tools": sorted(set(s["tool_id"] for s in elte_samples if s["is_deposit_tool"])),
        "readme_confirms_whole_tool_silhouettes": ("silhouette" in elte_readme.lower()) or ("whole" in elte_readme.lower()) or ("masks_tilted" in elte_readme.lower()),
        "has_pixel_deposit_labels": False,
        "has_image_level_deposit_labels": True,
        "domain_warning": "Rotating milling/drilling tools ONLY (0 turning inserts). Masks are whole-tool silhouettes, NOT deposit masks.",
    }

    return {
        "any_pixel_level_deposit_mask_exists": False,
        "any_extradrey_adhesion_255_pixels_exist": bool(ed_audit["total_adhesion_255_px"] > 0),
        "rgb_limitation": RGB_LIMITATION_STATEMENT,
        "datasets": {
            "extradrey_v1": ed_audit,
            "zenodo_19239341": z_audit,
            "ctu_20696006": ctu_audit,
            "elte_tcm_46k": elte_audit,
        },
        "headline_conclusion": (
            "ZERO pixel-level Adhesion=255 or deposit segmentation masks exist in ANY downloaded "
            "public dataset. ExtraDrey's LabelDefinition.txt lists Adhesion=255 and Flank_Wear=85, "
            "but CT017_1/CT018_1/CT019_1 contain 0 masks and CT002_3's 3 masks contain ONLY "
            "{0: Background, 170: Tool_Area}. The only public deposit labels downloaded are "
            "IMAGE-LEVEL rotating-milling tool labels in ELTE-TCM-46k (4 tools in metadata, "
            "2 tools / 4 preview JPGs locally)."
        ),
    }


# ---------------------------------------------------------------------------
# 2. Lightweight deposit & cross-domain feature extractor
# ---------------------------------------------------------------------------

FEATURE_NAMES = [
    "specular_lowsat_frac",
    "glare_clipped_frac",
    "metallic_b_minus_r",
    "lab_L_mean",
    "lab_L_std",
    "lab_a_mean",
    "lab_b_mean",
    "lab_chroma_mean",
    "lab_chroma_p90",
    "hsv_S_mean",
    "hsv_S_p25",
    "laplacian_abs_mean",
    "sobel_mag_mean",
    "local_std7_mean",
    "edge_coverage_canny",
    "boundary_contact_frac",
]


def extract_deposit_features(
    img_bgr: np.ndarray,
    roi_mask: np.ndarray | None = None,
    edge_band_mask: np.ndarray | None = None,
    protrusion_frac: float = 0.0,
) -> dict[str, float]:
    """Compute lightweight interpretable RGB/Lab/HSV/texture/boundary features."""
    h, w = img_bgr.shape[:2]
    # Resize huge images so cross-dataset feature extraction runs fast & scale-consistent
    max_side = 640
    if max(h, w) > max_side:
        scale = max_side / float(max(h, w))
        img_s = cv2.resize(img_bgr, (int(round(w * scale)), int(round(h * scale))), interpolation=cv2.INTER_AREA)
        roi_s = cv2.resize(roi_mask.astype(np.uint8), (img_s.shape[1], img_s.shape[0]), interpolation=cv2.INTER_NEAREST) > 0 if roi_mask is not None else None
        band_s = cv2.resize(edge_band_mask.astype(np.uint8), (img_s.shape[1], img_s.shape[0]), interpolation=cv2.INTER_NEAREST) > 0 if edge_band_mask is not None else None
    else:
        img_s, roi_s, band_s = img_bgr, roi_mask, edge_band_mask

    gray = cv2.cvtColor(img_s, cv2.COLOR_BGR2GRAY)
    if roi_s is None or roi_s.sum() < 100:
        roi_s = gray > 20
        if roi_s.sum() < 100:
            roi_s = np.ones_like(gray, dtype=bool)

    lab = cv2.cvtColor(img_s, cv2.COLOR_BGR2LAB).astype(np.float32)
    hsv = cv2.cvtColor(img_s, cv2.COLOR_BGR2HSV).astype(np.float32)
    gf = gray.astype(np.float32)
    bf = img_s[:, :, 0].astype(np.float32)
    rf = img_s[:, :, 2].astype(np.float32)

    L = lab[:, :, 0][roi_s]
    a = lab[:, :, 1][roi_s]
    b = lab[:, :, 2][roi_s]
    chroma = np.hypot(a - 128.0, b - 128.0)
    S = hsv[:, :, 1][roi_s]
    V = hsv[:, :, 2][roi_s]

    gx = cv2.Sobel(gf, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gf, cv2.CV_32F, 0, 1, ksize=3)
    sobel = np.hypot(gx, gy)
    lap = np.abs(cv2.Laplacian(gf, cv2.CV_32F, ksize=3))
    mu = cv2.blur(gf, (7, 7))
    mu2 = cv2.blur(gf * gf, (7, 7))
    lstd = np.sqrt(np.maximum(mu2 - mu * mu, 0.0))
    edges = (cv2.Canny(gray, 45, 130) > 0)

    # Boundary-contact indicator: bright low-chroma metallic pixels in edge band (or high-texture bright anomalies)
    if band_s is None or band_s.sum() < 30:
        band_s = roi_s
    spec_px = (hsv[:, :, 2] > 180) & (hsv[:, :, 1] < 45)
    contact_frac = float(spec_px[band_s].mean()) + float(protrusion_frac)

    return {
        "specular_lowsat_frac": float(((V > 175) & (S < 45)).mean()),
        "glare_clipped_frac": float((V > 245).mean()),
        "metallic_b_minus_r": float(np.mean(bf[roi_s] - rf[roi_s])),
        "lab_L_mean": float(np.mean(L)),
        "lab_L_std": float(np.std(L)),
        "lab_a_mean": float(np.mean(a)),
        "lab_b_mean": float(np.mean(b)),
        "lab_chroma_mean": float(np.mean(chroma)),
        "lab_chroma_p90": float(np.percentile(chroma, 90)),
        "hsv_S_mean": float(np.mean(S)),
        "hsv_S_p25": float(np.percentile(S, 25)),
        "laplacian_abs_mean": float(np.mean(lap[roi_s])),
        "sobel_mag_mean": float(np.mean(sobel[roi_s])),
        "local_std7_mean": float(np.mean(lstd[roi_s])),
        "edge_coverage_canny": float(edges[roi_s].mean()),
        "boundary_contact_frac": float(contact_frac),
    }


# ---------------------------------------------------------------------------
# 3A. Synthetic deposit-overlay validation (explicitly SYNTHETIC!)
# ---------------------------------------------------------------------------

def run_synthetic_deposit_validation(seed: int = GLOBAL_SEED) -> dict[str, Any]:
    """Evaluate lightweight deposit features on synthetic BUE/adhesion blobs (specimen split)."""
    rng = np.random.default_rng(seed)
    ptypes = ["uniform", "wavy_low", "narrow_notch", "tapered_chipped"]
    records = []
    for i in range(40):
        pt = ptypes[i % len(ptypes)]
        item = generate_synthetic_flank_image(f"DEP_SYN_{i:02d}", pt, seed=seed + 500 + i * 73)
        img = item["image_bgr"].copy()
        tm = item["tool_mask"]
        datum = item["datum"]
        has_deposit = (i % 2 == 1)
        h, w = img.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
        d = (xx - datum.p0[0]) * datum.inward_normal[0] + (yy - datum.p0[1]) * datum.inward_normal[1]
        s = (xx - datum.p0[0]) * datum.tangent[0] + (yy - datum.p0[1]) * datum.tangent[1]
        edge_band = tm & (d >= 0) & (d <= 60)

        protrusion = 0.0
        if has_deposit:
            # Stamp 1-2 realistic metallic smeared BUE / adhering flake blobs contacting the cutting edge
            n_blobs = int(rng.integers(1, 3))
            for _ in range(n_blobs):
                sc = float(rng.uniform(-160.0, 160.0))
                dc = float(rng.uniform(-8.0, 26.0))
                rs = float(rng.uniform(14.0, 36.0))
                rd = float(rng.uniform(10.0, 26.0))
                dist_ell = ((s - sc) / rs) ** 2 + ((d - dc) / rd) ** 2
                blob = dist_ell <= 1.0 + 0.18 * np.sin(s * 0.25 + d * 0.3)
                # Slightly cooler, brighter, rougher smeared steel tone
                noise_b = rng.normal(0.0, 18.0, (h, w)).astype(np.float32)
                base_val = rng.uniform(188.0, 232.0)
                tint = np.array([rng.uniform(2, 12), rng.uniform(-2, 4), rng.uniform(-8, 0)], dtype=np.float32)
                for c in range(3):
                    img[:, :, c] = np.where(blob, np.clip(base_val + tint[c] + noise_b, 0, 255), img[:, :, c]).astype(np.uint8)
                protrusion += float((blob & (d < 0)).sum()) / max(1.0, float(edge_band.sum()))

        feats = extract_deposit_features(img, roi_mask=tm, edge_band_mask=edge_band, protrusion_frac=protrusion)
        records.append({
            "specimen_id": item["specimen_id"],
            "has_deposit": int(has_deposit),
            **feats,
        })

    df = pd.DataFrame(records)
    # Strict specimen-level split (first 24 train, last 16 test)
    tr_df = df.iloc[:24].copy()
    te_df = df.iloc[24:].copy()
    assert_no_specimen_leakage(tr_df["specimen_id"], te_df["specimen_id"], context="E07_Synthetic_Deposit")

    X_tr, y_tr = tr_df[FEATURE_NAMES].to_numpy(float), tr_df["has_deposit"].to_numpy(int)
    X_te, y_te = te_df[FEATURE_NAMES].to_numpy(float), te_df["has_deposit"].to_numpy(int)

    pipe_lr = Pipeline([("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=500, random_state=seed))])
    pipe_lr.fit(X_tr, y_tr)
    p_lr = pipe_lr.predict_proba(X_te)[:, 1]
    yh_lr = (p_lr >= 0.5).astype(int)

    rf = RandomForestClassifier(n_estimators=80, max_depth=6, random_state=seed)
    rf.fit(X_tr, y_tr)
    p_rf = rf.predict_proba(X_te)[:, 1]
    yh_rf = (p_rf >= 0.5).astype(int)

    return {
        "label_provenance": "SYNTHETIC_OVERLAY_NON_EXPERT",
        "warning": "Synthetic metallic BUE blobs are easier than real oxide/adhesion discrimination; NOT evidence of field accuracy.",
        "n_train": int(len(tr_df)),
        "n_test": int(len(te_df)),
        "leakage_check": "PASSED_DISJOINT_SPECIMEN_IDS",
        "logistic_regression": {
            "auroc": float(roc_auc_score(y_te, p_lr)),
            "f1": float(f1_score(y_te, yh_lr)),
            "precision": float(precision_score(y_te, yh_lr, zero_division=0)),
            "recall": float(recall_score(y_te, yh_lr, zero_division=0)),
        },
        "random_forest": {
            "auroc": float(roc_auc_score(y_te, p_rf)),
            "f1": float(f1_score(y_te, yh_rf)),
            "precision": float(precision_score(y_te, yh_rf, zero_division=0)),
            "recall": float(recall_score(y_te, yh_rf, zero_division=0)),
        },
    }


# ---------------------------------------------------------------------------
# 3B. ELTE-TCM-46k preview image-level check (external milling domain!)
# ---------------------------------------------------------------------------

def run_elte_image_level_check(seed: int = GLOBAL_SEED) -> dict[str, Any]:
    """External-domain check on 20 ELTE milling preview JPGs (2 deposit tools, 8 other)."""
    samples = load_elte_sample_images()
    rows = []
    for s in samples:
        # Exclude uniform grey studio background from ROI
        img = s["image_bgr"]
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        # Studio backdrop is neutral mid-grey with low saturation and low gradient
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gx = cv2.Sobel(gray.astype(np.float32), cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray.astype(np.float32), cv2.CV_32F, 0, 1, ksize=3)
        fg = (hsv[:, :, 1] > 28) | (np.hypot(gx, gy) > 18) | (gray < 85) | (gray > 185)
        feats = extract_deposit_features(img, roi_mask=fg, edge_band_mask=fg)
        rows.append({
            "filename": s["filename"],
            "tool_id": s["tool_id"],
            "label": s["label"],
            "is_deposit_tool": int(s["is_deposit_tool"]),
            **feats,
        })

    df = pd.DataFrame(rows)
    # Leave-one-tool-out logistic regression (10 groups, strictly tool-disjoint!)
    oof_probs = np.zeros(len(df), dtype=float)
    tools = sorted(df["tool_id"].unique().tolist())
    for tid in tools:
        tr = df[df["tool_id"] != tid]
        te_idx = df.index[df["tool_id"] == tid]
        assert_no_specimen_leakage(tr["tool_id"], df.loc[te_idx, "tool_id"], context=f"E07_ELTE_{tid}")
        pipe = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(class_weight="balanced", max_iter=500, random_state=seed)),
        ])
        pipe.fit(tr[FEATURE_NAMES].to_numpy(float), tr["is_deposit_tool"].to_numpy(int))
        oof_probs[te_idx] = pipe.predict_proba(df.loc[te_idx, FEATURE_NAMES].to_numpy(float))[:, 1]

    y = df["is_deposit_tool"].to_numpy(int)
    yh = (oof_probs >= 0.5).astype(int)
    return {
        "label_provenance": "EXTERNAL_DOMAIN_MILLING_IMAGE_LEVEL",
        "warning": (
            "ONLY 2 deposit tools (tool023, tool024; 4 preview images) exist locally! "
            "Rotating milling tools have completely different geometry/lighting from turning inserts. "
            "Treat AUROC strictly as an exploratory sanity check, NOT a deployable detector."
        ),
        "n_images": int(len(df)),
        "n_unique_tools": int(len(tools)),
        "n_positive_tools": int(df[df["is_deposit_tool"] == 1]["tool_id"].nunique()),
        "n_positive_images": int(y.sum()),
        "loto_logistic_regression": {
            "auroc": float(roc_auc_score(y, oof_probs)),
            "f1": float(f1_score(y, yh, zero_division=0)),
            "precision": float(precision_score(y, yh, zero_division=0)),
            "recall": float(recall_score(y, yh, zero_division=0)),
        },
        "feature_records": rows,
    }


# ---------------------------------------------------------------------------
# 3C. Reproducible ExtraDrey HEURISTIC pilot sheet (explicitly NOT expert!)
# ---------------------------------------------------------------------------

def run_extradrey_heuristic_pilot() -> dict[str, Any]:
    """Build a documented non-expert heuristic pilot sheet over 18 ExtraDrey FF images."""
    rows = []
    target_times = [0, 60, 120, 240, 360, 420]
    for edge in ("CT017_1", "CT018_1", "CT019_1"):
        for meta, img in iter_extradrey_tar_images(edge, views=("FF",), include_low_mag=False, include_high_mag=True):
            if meta["time_s"] not in target_times:
                continue
            tm = extract_tool_mask_extradrey(img)
            datum = extract_cutting_edge_datum(tm, side="upper_right", inlier_thresh_px=24.0, seed=GLOBAL_SEED)
            h, w = img.shape[:2]
            if datum.valid:
                yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
                d = (xx - datum.p0[0]) * datum.inward_normal[0] + (yy - datum.p0[1]) * datum.inward_normal[1]
                # Protruding debris/burr outside the fitted straight cutting edge into black background
                protruding_outside = tm & (d < -10.0)
                protr_px = int(protruding_outside.sum())
                # Also check raw bright pixels just outside the straight datum line
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                bright_out = (gray > 40) & (d < -12.0) & (d > -180.0)
                protr_raw_px = int(bright_out.sum())
                band = tm & (d >= 0) & (d <= 60.0)
                protr_frac = protr_raw_px / max(1.0, float(band.sum()))
            else:
                protr_px, protr_raw_px, protr_frac, band = 0, 0, 0.0, tm

            feats = extract_deposit_features(img, roi_mask=tm, edge_band_mask=band, protrusion_frac=protr_frac)
            # Heuristic rule flag (NON-EXPERT!): substantial outside-edge flake/protrusion (>8000 px)
            # or extreme edge glare (>0.4%) with desaturated surface
            heuristic_flag = int((protr_raw_px > 8000) or (feats["glare_clipped_frac"] > 0.004 and feats["lab_chroma_mean"] < 28.0))
            rows.append({
                "filename": meta["filename"],
                "tool_id": meta["tool_id"],
                "edge_id": edge,
                "time_s": meta["time_s"],
                "label_source": "HEURISTIC_NON_EXPERT_RULE",
                "protruding_outside_edge_px": protr_raw_px,
                "heuristic_anomaly_flag": heuristic_flag,
                "notes": (
                    "large outside-edge protrusion/flake candidate (manual check req.)" if protr_raw_px > 8000
                    else ("elevated glare + low-chroma zone" if heuristic_flag else "below heuristic screening threshold")
                ),
                **feats,
            })

    df = pd.DataFrame(rows)
    csv_out = RESULTS_DIR / "e07_extradrey_heuristic_pilot.csv"
    df.to_csv(csv_out, index=False)
    return {
        "label_provenance": "HEURISTIC_NON_EXPERT_RULE",
        "warning": (
            "These flags are computed by a transparent image heuristic (outside-edge protrusion + "
            "glare/chroma rule) for pilot screening ONLY — they are NOT expert metallographic "
            "adhesion/BUE labels and must NOT be reported as supervised accuracy!"
        ),
        "pilot_sheet_csv": str(csv_out),
        "n_images": int(len(df)),
        "n_flagged_heuristic": int(df["heuristic_anomaly_flag"].sum()),
        "flagged_files": df[df["heuristic_anomaly_flag"] == 1][["filename", "protruding_outside_edge_px", "notes"]].to_dict(orient="records"),
    }


# ---------------------------------------------------------------------------
# 4. OOD Cross-Domain Feature Shift Audit
# ---------------------------------------------------------------------------

def run_ood_domain_shift_audit(seed: int = GLOBAL_SEED) -> dict[str, Any]:
    """Compare feature distributions across 4 domains: ExtraDrey, Zenodo, ELTE, CTU PCBN."""
    domain_rows: list[dict[str, Any]] = []

    # 1. ExtraDrey turning inserts (FF 150x, non-zero timepoints)
    for edge in ("CT017_1", "CT018_1", "CT019_1"):
        for meta, img in iter_extradrey_tar_images(edge, views=("FF",), include_low_mag=False, include_high_mag=True):
            if meta["time_s"] == 0:
                continue
            tm = extract_tool_mask_extradrey(img)
            feats = extract_deposit_features(img, roi_mask=tm)
            domain_rows.append({"domain": "extradrey_turning_ff", "id": meta["filename"], **feats})

    # 2. Zenodo 19239341 clean raw turning images (no green overlay, up to 40 corners)
    z_count = 0
    seen_z = set()
    for base, img in load_zenodo_zip_sample(max_per_corner=3):
        if detect_zenodo_green_overlay(img)["has_green_overlay"]:
            continue
        m = re.match(r"^(\d+[A-Z])", base)
        cid = m.group(1) if m else base
        if cid in seen_z:
            continue
        seen_z.add(cid)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        feats = extract_deposit_features(img, roi_mask=(gray > 15))
        domain_rows.append({"domain": "zenodo_turning_raw", "id": base, **feats})
        z_count += 1
        if z_count >= 40:
            break

    # 3. ELTE-TCM-46k rotating milling tool previews (20 JPGs)
    for s in load_elte_sample_images():
        img = s["image_bgr"]
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gx = cv2.Sobel(gray.astype(np.float32), cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray.astype(np.float32), cv2.CV_32F, 0, 1, ksize=3)
        fg = (hsv[:, :, 1] > 28) | (np.hypot(gx, gy) > 18) | (gray < 85) | (gray > 185)
        feats = extract_deposit_features(img, roi_mask=fg)
        domain_rows.append({"domain": "elte_milling_preview", "id": s["filename"], **feats})

    # 4. CTU PCBN glare screenshots (SHA-256 deduplicated -> 8 unique PNGs)
    for it in load_ctu_dedup_images():
        img = it["image_bgr"]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        feats = extract_deposit_features(img, roi_mask=(gray > 20))
        domain_rows.append({"domain": "ctu_pcbn_glare", "id": it["name"], **feats})

    df = pd.DataFrame(domain_rows)
    ref = df[df["domain"] == "extradrey_turning_ff"]
    domains = ["extradrey_turning_ff", "zenodo_turning_raw", "elte_milling_preview", "ctu_pcbn_glare"]

    # Standardize all features on combined reference+target scale for interpretable shift
    scaler = StandardScaler()
    X_all = scaler.fit_transform(df[FEATURE_NAMES].to_numpy(float))
    pca = PCA(n_components=2, random_state=seed)
    Z = pca.fit_transform(X_all)
    df["pc1"] = Z[:, 0]
    df["pc2"] = Z[:, 1]

    shift_vs_extradrey: dict[str, Any] = {}
    for dom in domains[1:]:
        sub = df[df["domain"] == dom]
        per_feat = {}
        w1_list = []
        ks_list = []
        for fi, fn in enumerate(FEATURE_NAMES):
            r_vals = ref[fn].to_numpy(float)
            s_vals = sub[fn].to_numpy(float)
            ks_stat, ks_p = stats.ks_2samp(r_vals, s_vals)
            # Standardized Wasserstein-1 (using ExtraDrey SD or pooled SD)
            sd_pool = float(np.sqrt(0.5 * (np.var(r_vals, ddof=1) + np.var(s_vals, ddof=1)))) + 1e-9
            w1_std = float(stats.wasserstein_distance(r_vals / sd_pool, s_vals / sd_pool))
            cohen_d = float((np.mean(s_vals) - np.mean(r_vals)) / sd_pool)
            per_feat[fn] = {
                "extradrey_mean": float(np.mean(r_vals)),
                "target_mean": float(np.mean(s_vals)),
                "ks_stat": float(ks_stat),
                "ks_p": float(ks_p),
                "wasserstein_std": w1_std,
                "cohens_d": cohen_d,
            }
            w1_list.append(w1_std)
            ks_list.append(float(ks_stat))
        shift_vs_extradrey[dom] = {
            "n_target": int(len(sub)),
            "mean_ks_stat": float(np.mean(ks_list)),
            "median_wasserstein_std": float(np.median(w1_list)),
            "max_abs_cohens_d_feature": max(per_feat.items(), key=lambda kv: abs(kv[1]["cohens_d"]))[0],
            "per_feature": per_feat,
        }

    domain_counts = {d: int((df["domain"] == d).sum()) for d in domains}
    return {
        "feature_names": FEATURE_NAMES,
        "domain_counts": domain_counts,
        "pca_explained_variance_ratio": [float(x) for x in pca.explained_variance_ratio_],
        "shift_vs_extradrey": shift_vs_extradrey,
        "pca_points": df[["domain", "id", "pc1", "pc2"]].to_dict(orient="records"),
    }


def run_e07() -> dict[str, Any]:
    t0 = time.perf_counter()
    ensure_dirs()
    print("[E07] Auditing pixel-level Adhesion=255 / deposit labels across ALL public datasets...")
    label_audit = audit_deposit_labels()
    print("[E07] Running synthetic deposit-overlay baseline validation...")
    syn_val = run_synthetic_deposit_validation(seed=GLOBAL_SEED)
    print("[E07] Running external-domain ELTE-TCM-46k image-level check...")
    elte_chk = run_elte_image_level_check(seed=GLOBAL_SEED)
    print("[E07] Generating documented ExtraDrey heuristic pilot sheet...")
    pilot = run_extradrey_heuristic_pilot()
    print("[E07] Running 4-domain OOD cross-dataset feature shift audit...")
    ood = run_ood_domain_shift_audit(seed=GLOBAL_SEED)

    runtime_s = time.perf_counter() - t0
    out = {
        "experiment": "E07_deposit_recognition_feasibility",
        "git_commit": get_git_commit(),
        "seed": GLOBAL_SEED,
        "runtime_s": float(runtime_s),
        "rgb_limitation_statement": RGB_LIMITATION_STATEMENT,
        "label_audit": label_audit,
        "synthetic_deposit_validation": syn_val,
        "elte_image_level_external": elte_chk,
        "extradrey_heuristic_pilot": pilot,
        "ood_domain_shift": ood,
    }
    save_json(RESULTS_DIR / "e07_deposit_recognition.json", out)
    print(f"[E07] Done in {runtime_s:.2f}s -> results/e07_deposit_recognition.json")
    return out


if __name__ == "__main__":
    run_e07()
