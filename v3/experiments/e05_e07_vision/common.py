"""Shared utilities for Wave 2 Track B (E05-E07 vision & metrology experiments).

Strictly read-only on `data/public/`. All outputs stay under `v3/experiments/e05_e07_vision/`.
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import subprocess
import tarfile
import zipfile
from pathlib import Path
from typing import Any, Iterator

import cv2
import numpy as np
import pandas as pd

EXP_DIR = Path(__file__).resolve().parent
REPO_ROOT = EXP_DIR.parents[2]
DATA_PUBLIC_ROOT = REPO_ROOT / "data" / "public"
EXTRADREY_DIR = DATA_PUBLIC_ROOT / "extradrey-v1"
ZENODO_DIR = DATA_PUBLIC_ROOT / "zenodo-19239341"
CTU_DIR = DATA_PUBLIC_ROOT / "ctu-20696006"
ELTE_DIR = DATA_PUBLIC_ROOT / "elte-tcm-46k"

RESULTS_DIR = EXP_DIR / "results"
FIGURES_DIR = EXP_DIR / "figures"

GLOBAL_SEED = 20261227


def ensure_dirs() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def get_git_commit() -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return out.strip()
    except Exception:
        return "unknown"


def _json_default(obj: Any) -> Any:
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        val = float(obj)
        return None if (np.isnan(val) or np.isinf(val)) else val
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, Path):
        return str(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def save_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=_json_default)
    return path


def assert_no_specimen_leakage(
    train_specimens: set[str] | list[str],
    test_specimens: set[str] | list[str],
    context: str = "",
) -> None:
    """Fail loudly if any physical specimen/tool/insert appears in both train and test."""
    overlap = sorted(set(map(str, train_specimens)) & set(map(str, test_specimens)))
    if overlap:
        prefix = f"[{context}] " if context else ""
        raise AssertionError(
            f"{prefix}Specimen-level leakage detected! Overlapping IDs: {overlap}"
        )


def zenodo_insert_prefix(corner_or_filename: str) -> str:
    """Extract numeric physical insert prefix (e.g., '11A (1).jpg' -> '11')."""
    base = Path(corner_or_filename).name
    m = re.match(r"^(\d+)", base)
    if not m:
        raise ValueError(f"Cannot extract Zenodo insert prefix from {corner_or_filename!r}")
    return m.group(1)


def extradrey_parent_tool(edge_or_filename: str) -> str:
    """Extract parent physical tool ID (e.g., 'CT017_1_180s_FF.jpg' -> 'CT017')."""
    base = Path(edge_or_filename).name
    m = re.match(r"^(CT\d+)", base)
    if not m:
        raise ValueError(f"Cannot extract ExtraDrey tool ID from {edge_or_filename!r}")
    return m.group(1)


def parse_extradrey_filename(filename: str) -> dict[str, Any]:
    """Parse ExtraDrey image filename, e.g. 'CT017_1_180s_FFL.jpg'."""
    base = Path(filename).name
    m = re.match(r"^(CT\d+)_(\d+)_(\d+)s_([A-Z]+?)(L?)(?:_mask)?\.(jpg|png)$", base)
    if not m:
        return {"filename": base, "parsed": False}
    tool_id, edge_num, time_s, view_code, low_mag_flag, ext = m.groups()
    return {
        "filename": base,
        "parsed": True,
        "tool_id": tool_id,
        "edge_id": f"{tool_id}_{edge_num}",
        "time_s": int(time_s),
        "view": view_code,
        "low_mag": low_mag_flag == "L",
        "nominal_mag_x": 100 if low_mag_flag == "L" else 150,
        "ext": ext,
    }


def load_extradrey_metadata() -> pd.DataFrame:
    """Load and clean Experiment_Documentation.xlsx from extradrey-v1."""
    xlsx = EXTRADREY_DIR / "Experiment_Documentation.xlsx"
    raw = pd.read_excel(xlsx, header=None)
    headers = [str(c).strip() if pd.notna(c) else f"col_{i}" for i, c in enumerate(raw.iloc[4])]
    df = raw.iloc[5:].copy()
    df.columns = headers
    df = df.dropna(subset=["Cutting edge"]).copy()
    df["edge_id"] = df["Cutting edge"].astype(str).str.strip()
    df["tool_id"] = df["Tool ID"].astype(str).str.strip()
    df["time_s"] = pd.to_numeric(df["Cutting Time End [s]"], errors="coerce")
    df["vb_max_um"] = pd.to_numeric(df["VB_Max"], errors="coerce")
    df["material"] = df["Material"].astype(str).str.strip()
    df["vc_m_min"] = pd.to_numeric(df["vc [m/min]"], errors="coerce")
    df["f_mm"] = pd.to_numeric(df["f [mm]"], errors="coerce")
    df["ap_mm"] = pd.to_numeric(df["ap [mm]"], errors="coerce")
    df["check_flag"] = df["Check"].astype(str).str.strip()
    df["remarks"] = df["Remarks"].fillna("").astype(str).str.strip()
    return df.reset_index(drop=True)


def iter_extradrey_tar_images(
    edge_id: str,
    views: tuple[str, ...] | None = ("FF",),
    include_low_mag: bool = True,
    include_high_mag: bool = True,
) -> Iterator[tuple[dict[str, Any], np.ndarray]]:
    """Stream BGR images directly from an ExtraDrey .tar archive without extracting to disk."""
    tar_path = EXTRADREY_DIR / f"{edge_id}.tar"
    if not tar_path.exists():
        raise FileNotFoundError(f"Missing archive: {tar_path}")
    with tarfile.open(tar_path, "r") as tf:
        members = [m for m in tf.getmembers() if m.isfile() and m.name.lower().endswith(".jpg")]
        members.sort(key=lambda m: os.path.basename(m.name))
        for m in members:
            meta = parse_extradrey_filename(m.name)
            if not meta.get("parsed"):
                continue
            if views is not None and meta["view"] not in views:
                continue
            if meta["low_mag"] and not include_low_mag:
                continue
            if (not meta["low_mag"]) and not include_high_mag:
                continue
            fobj = tf.extractfile(m)
            if fobj is None:
                continue
            raw = fobj.read(50 * 1024 * 1024 + 1)
            if len(raw) > 50 * 1024 * 1024:
                raise ValueError(f"Archive member exceeds 50 MB: {m.name}")
            img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                continue
            yield meta, img


def load_ct002_3_pairs() -> list[dict[str, Any]]:
    """Load all image + real PNG mask pairs from CT002_3.tar."""
    tar_path = EXTRADREY_DIR / "CT002_3.tar"
    pairs: list[dict[str, Any]] = []
    with tarfile.open(tar_path, "r") as tf:
        members = {os.path.basename(m.name): m for m in tf.getmembers() if m.isfile()}
        mask_names = sorted(n for n in members if n.endswith("_mask.png"))
        for mn in mask_names:
            jn = mn.replace("_mask.png", ".jpg")
            if jn not in members:
                continue
            mf = tf.extractfile(members[mn])
            jf = tf.extractfile(members[jn])
            if mf is None or jf is None:
                continue
            m_raw = mf.read(50 * 1024 * 1024 + 1)
            j_raw = jf.read(50 * 1024 * 1024 + 1)
            if len(m_raw) > 50 * 1024 * 1024 or len(j_raw) > 50 * 1024 * 1024:
                raise ValueError(f"Archive member exceeds 50 MB: {mn} / {jn}")
            mask = cv2.imdecode(np.frombuffer(m_raw, np.uint8), cv2.IMREAD_UNCHANGED)
            img = cv2.imdecode(np.frombuffer(j_raw, np.uint8), cv2.IMREAD_COLOR)
            if mask is None or img is None:
                continue
            pairs.append({
                "meta": parse_extradrey_filename(jn),
                "image_name": jn,
                "mask_name": mn,
                "image_bgr": img,
                "mask": mask,
            })
    return pairs


def load_zenodo_csv() -> pd.DataFrame:
    """Parse Measurements_and_classification.csv (semicolon + European decimal commas)."""
    csv_path = ZENODO_DIR / "Measurements_and_classification.csv"
    rows = []
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=";")
        header = next(reader)
        for r in reader:
            if not r or not any(cell.strip() for cell in r):
                continue
            while len(r) < len(header):
                r.append("")
            corner = r[0].strip()
            vb_raw = r[1].strip()
            area_raw = r[2].strip()
            comment = r[3].strip()
            opinion = r[4].strip()

            def _eu_float(s: str) -> float | None:
                if not s or s == "/":
                    return None
                try:
                    return float(s.replace(",", "."))
                except ValueError:
                    return None

            rows.append({
                "corner_id": corner,
                "insert_prefix": zenodo_insert_prefix(corner) if re.match(r"^\d+", corner) else "",
                "vbmax_mm_raw": vb_raw,
                "vbmax_mm": _eu_float(vb_raw),
                "area_mm2_raw": area_raw,
                "area_mm2": _eu_float(area_raw),
                "comment": comment,
                "expert_opinion": opinion,
            })
    return pd.DataFrame(rows)


def detect_zenodo_green_overlay(img_bgr: np.ndarray) -> dict[str, Any]:
    """Detect burned-in bright green annotation overlays (L:/C:/A: text & lines) in Zenodo JPGs."""
    b, g, r = cv2.split(img_bgr.astype(np.int16))
    # Bright pure green lines/text used in Zenodo overlay annotations
    green_mask = (g > 150) & (g - r > 70) & (g - b > 70)
    green_px = int(green_mask.sum())
    frac = green_px / float(img_bgr.shape[0] * img_bgr.shape[1])
    return {
        "has_green_overlay": bool(green_px >= 120),
        "green_px": green_px,
        "green_frac": float(frac),
    }


def load_zenodo_zip_sample(max_per_corner: int = 3) -> Iterator[tuple[str, np.ndarray]]:
    """Stream JPG images from zenodo-19239341/images.zip."""
    zip_path = ZENODO_DIR / "images.zip"
    seen: dict[str, int] = {}
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = sorted(n for n in zf.namelist() if n.lower().endswith((".jpg", ".jpeg", ".png")))
        for n in names:
            base = os.path.basename(n)
            m = re.match(r"^(\d+[A-Z])", base)
            cid = m.group(1) if m else base
            cnt = seen.get(cid, 0)
            if cnt >= max_per_corner:
                continue
            seen[cid] = cnt + 1
            raw = zf.read(n)
            img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            if img is not None:
                yield base, img


def load_ctu_dedup_images() -> list[dict[str, Any]]:
    """Load SHA-256 deduplicated PNG screenshots from ctu-20696006."""
    import hashlib
    zip_path = CTU_DIR / "Experimental_machining_dataset.zip"
    seen_hashes: set[str] = set()
    out: list[dict[str, Any]] = []
    n_total = 0
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = sorted(n for n in zf.namelist() if n.lower().endswith(".png"))
        for n in names:
            n_total += 1
            raw = zf.read(n)
            h = hashlib.sha256(raw).hexdigest()
            if h in seen_hashes:
                continue
            seen_hashes.add(h)
            img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            if img is None:
                continue
            parts = n.split("/")
            variant = parts[1] if len(parts) > 1 else "unknown"
            view = "flank" if "Flank" in n else ("rake" if "Rake" in n else "other")
            out.append({
                "path": n,
                "name": f"{variant}_{os.path.basename(n)}",
                "variant": variant,
                "view": view,
                "sha256": h,
                "image_bgr": img,
                "n_archive_total_pngs": n_total,
            })
    return out


def load_elte_sample_images() -> list[dict[str, Any]]:
    """Load the 20 preview JPGs from elte-tcm-46k/samples/."""
    samples_dir = ELTE_DIR / "samples"
    out: list[dict[str, Any]] = []
    if not samples_dir.exists():
        return out
    for p in sorted(samples_dir.glob("*.jpg")):
        img = cv2.imread(str(p), cv2.IMREAD_COLOR)
        if img is None:
            continue
        m = re.match(r"^([a-z]+)_(tool\d+)_([\d.]+)_degrees", p.name)
        label = m.group(1) if m else "unknown"
        tool_id = m.group(2) if m else p.stem
        angle = float(m.group(3)) if m else 0.0
        out.append({
            "filename": p.name,
            "label": label,
            "tool_id": tool_id,
            "angle_deg": angle,
            "is_deposit_tool": label == "deposit",
            "image_bgr": img,
        })
    return out
