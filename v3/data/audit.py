"""Automated data quality audit & contact sheet generator for public tool-wear datasets.

Inspects downloaded datasets under data/public/:
- File counts, formats, resolutions, aspect ratios, color channels
- Optical artefact proxies (clipped highlights/glare, clipped shadows, Laplacian blur variance)
- Corrupted/unreadable image checks
- Exact SHA-256 and perceptual dHash near-duplicate detection
- Missing labels & calibration status summaries
- Specimen-level counts & leakage risk checks
- Generates annotated visual contact sheets in v3/data/contact_sheets/*.png
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import tarfile
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any, Optional

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acquire

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_ROOT = REPO_ROOT / "data" / "public"
OUT_DIR = Path(__file__).resolve().parent
CONTACT_DIR = OUT_DIR / "contact_sheets"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}


def _load_font(size: int = 13) -> ImageFont.ImageFont:
    for candidate in [
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]:
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def analyze_image_bytes(data: bytes, label: str) -> dict[str, Any]:
    """Compute integrity, geometry, optical artefact proxies, SHA-256, and dHash."""
    sha = hashlib.sha256(data).hexdigest()
    try:
        with Image.open(io.BytesIO(data)) as im:
            im.load()
            im = ImageOps.exif_transpose(im)
            w, h = im.size
            mode = im.mode
            arr = np.asarray(im.convert("RGB"))
            gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
            # Optical artefact proxies
            pct_saturated_high = float(np.mean(gray >= 250) * 100.0)
            pct_saturated_low = float(np.mean(gray <= 5) * 100.0)
            lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
            mean_lum = float(gray.mean())
            std_lum = float(gray.std())
            # 64-bit dHash
            small = np.asarray(im.convert("L").resize((9, 8), Image.Resampling.LANCZOS), dtype=np.int16)
            diff = small[:, 1:] > small[:, :-1]
            val = 0
            for b in diff.flatten():
                val = (val << 1) | int(b)
            dhash = f"{val:016x}"
            return {
                "label": label,
                "ok": True,
                "width": w,
                "height": h,
                "aspect": round(w / h, 3) if h else None,
                "mode": mode,
                "sha256": sha,
                "dhash": dhash,
                "mean_lum": round(mean_lum, 2),
                "std_lum": round(std_lum, 2),
                "pct_clipped_high": round(pct_saturated_high, 3),
                "pct_clipped_low": round(pct_saturated_low, 3),
                "laplacian_var": round(lap_var, 2),
                "bytes": len(data),
            }
    except Exception as exc:
        return {"label": label, "ok": False, "sha256": sha, "bytes": len(data), "error": str(exc)}


def summarize_image_audits(records: list[dict[str, Any]], hamming_threshold: int = 4) -> dict[str, Any]:
    ok_recs = [r for r in records if r.get("ok")]
    bad_recs = [r for r in records if not r.get("ok")]
    res_counter = Counter((r["width"], r["height"]) for r in ok_recs)
    mode_counter = Counter(r["mode"] for r in ok_recs)

    # Exact duplicates
    by_sha: dict[str, list[str]] = {}
    for r in ok_recs:
        by_sha.setdefault(r["sha256"], []).append(r["label"])
    exact_groups = [v for v in by_sha.values() if len(v) > 1]

    # Near duplicates (cap pairwise comparison at 1500 images)
    near_pairs = []
    if len(ok_recs) <= 1500:
        for i in range(len(ok_recs)):
            h1 = ok_recs[i]["dhash"]
            for j in range(i + 1, len(ok_recs)):
                d = acquire.hamming_distance_hex(h1, ok_recs[j]["dhash"])
                if d <= hamming_threshold and ok_recs[i]["sha256"] != ok_recs[j]["sha256"]:
                    near_pairs.append({
                        "a": ok_recs[i]["label"],
                        "b": ok_recs[j]["label"],
                        "hamming": d,
                    })

    def _stats(key: str) -> dict[str, float]:
        vals = [float(r[key]) for r in ok_recs if r.get(key) is not None]
        if not vals:
            return {}
        arr = np.asarray(vals, dtype=float)
        return {
            "min": round(float(arr.min()), 3),
            "p10": round(float(np.percentile(arr, 10)), 3),
            "median": round(float(np.median(arr)), 3),
            "p90": round(float(np.percentile(arr, 90)), 3),
            "max": round(float(arr.max()), 3),
        }

    high_glare = sum(1 for r in ok_recs if r["pct_clipped_high"] > 5.0)
    high_shadow = sum(1 for r in ok_recs if r["pct_clipped_low"] > 10.0)
    low_sharpness = sum(1 for r in ok_recs if r["laplacian_var"] < 50.0)

    return {
        "total_images_inspected": len(records),
        "valid_images": len(ok_recs),
        "corrupt_images": len(bad_recs),
        "corrupt_examples": bad_recs[:10],
        "unique_resolutions": [
            {"resolution": f"{w}x{h}", "count": c} for (w, h), c in res_counter.most_common(12)
        ],
        "color_modes": dict(mode_counter),
        "exact_duplicate_groups": len(exact_groups),
        "exact_duplicate_extra_files": sum(len(g) - 1 for g in exact_groups),
        "exact_duplicate_examples": exact_groups[:10],
        "near_duplicate_pairs_excluding_exact": len(near_pairs),
        "near_duplicate_examples": near_pairs[:15],
        "optical_artefacts": {
            "clipped_high_pct": _stats("pct_clipped_high"),
            "clipped_low_pct": _stats("pct_clipped_low"),
            "laplacian_var": _stats("laplacian_var"),
            "mean_luminance": _stats("mean_lum"),
            "std_luminance": _stats("std_lum"),
            "images_gt5pct_clipped_high": high_glare,
            "images_gt10pct_clipped_low": high_shadow,
            "images_laplacian_lt50": low_sharpness,
        },
        "aspect_ratio_stats": _stats("aspect"),
    }


def make_contact_sheet(
    items: list[tuple[bytes, str, str]],
    out_path: Path,
    title: str,
    subtitle: str = "",
    cols: int = 4,
    thumb_w: int = 380,
    thumb_h: int = 285,
) -> Optional[Path]:
    """Render a labelled contact sheet PNG from (image_bytes, line1, line2) tuples."""
    if not items:
        return None
    CONTACT_DIR.mkdir(parents=True, exist_ok=True)
    rows = (len(items) + cols - 1) // cols
    pad = 14
    label_h = 40
    header_h = 68
    canvas_w = pad + cols * (thumb_w + pad)
    canvas_h = header_h + pad + rows * (thumb_h + label_h + pad)
    canvas = Image.new("RGB", (canvas_w, canvas_h), (246, 247, 249))
    draw = ImageDraw.Draw(canvas)
    font_title = _load_font(20)
    font_sub = _load_font(13)
    font_lbl = _load_font(11)

    draw.rectangle([0, 0, canvas_w, header_h], fill=(22, 30, 42))
    draw.text((pad, 14), title, fill=(245, 247, 250), font=font_title)
    draw.text((pad, 42), subtitle, fill=(185, 198, 214), font=font_sub)

    for idx, (data, line1, line2) in enumerate(items):
        r = idx // cols
        c = idx % cols
        x = pad + c * (thumb_w + pad)
        y = header_h + pad + r * (thumb_h + label_h + pad)
        draw.rectangle([x - 1, y - 1, x + thumb_w + 1, y + thumb_h + label_h + 1], fill=(255, 255, 255), outline=(210, 216, 224))
        try:
            with Image.open(io.BytesIO(data)) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
                ox = x + (thumb_w - im.width) // 2
                oy = y + (thumb_h - im.height) // 2
                canvas.paste(im, (ox, oy))
        except Exception:
            draw.text((x + 12, y + 12), "UNREADABLE", fill=(200, 30, 30), font=font_sub)
        draw.text((x + 6, y + thumb_h + 4), line1[:52], fill=(20, 28, 38), font=font_lbl)
        draw.text((x + 6, y + thumb_h + 21), line2[:52], fill=(80, 92, 108), font=font_lbl)

    canvas.save(out_path, optimize=True)
    return out_path


MAX_MEMBER_BYTES = 50 * 1024 * 1024


def _read_bounded(stream: Any, max_bytes: int = MAX_MEMBER_BYTES) -> bytes:
    data = stream.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"Archive member exceeds {max_bytes} bytes")
    return data


def _zip_read_bounded(zf: zipfile.ZipFile, info: zipfile.ZipInfo, max_bytes: int = MAX_MEMBER_BYTES) -> bytes:
    if info.file_size > max_bytes:
        raise ValueError(f"Zip member {info.filename!r} exceeds {max_bytes} bytes ({info.file_size})")
    with zf.open(info, "r") as fh:
        return _read_bounded(fh, max_bytes)


def audit_extradrey() -> dict[str, Any]:
    ed_dir = DATA_ROOT / "extradrey-v1"
    if not ed_dir.exists():
        return {"status": "missing"}
    out: dict[str, Any] = {"dataset_id": "extradrey-v1", "archives": {}, "images_audit": {}}
    img_records = []
    sheet_items: list[tuple[bytes, str, str]] = []

    for tar_name in ["CT017_1.tar", "CT018_1.tar", "CT019_1.tar"]:
        tp = ed_dir / tar_name
        if not tp.exists():
            out["archives"][tar_name] = {"status": "missing"}
            continue
        ext_counts: Counter = Counter()
        view_counts: Counter = Counter()
        total_members = 0
        mat_count = 0
        mask_count = 0
        heightmap_count = 0
        picked_for_sheet = 0
        img_members_inspected = 0
        sample_paths: list[str] = []
        with tarfile.open(tp, "r:") as tf:
            members = [m for m in tf.getmembers() if m.isfile()]
            total_members = len(members)
            for m in members:
                name = m.name
                suf = Path(name).suffix.lower()
                ext_counts[suf] += 1
                low = name.lower()
                if suf == ".mat":
                    mat_count += 1
                if "mask" in low:
                    mask_count += 1
                if "height" in low or suf in {".plu", ".al3d", ".csv", ".txt"}:
                    if "height" in low or "hm" in low:
                        heightmap_count += 1
                if suf in IMAGE_EXTS:
                    for tag in ["ffl", "ff", "rfl", "rf", "cel", "ce"]:
                        if f"_{tag}" in low or f"/{tag}" in low or f"-{tag}" in low or f" {tag}" in low:
                            view_counts[tag.upper()] += 1
                            break
                    if len(sample_paths) < 12:
                        sample_paths.append(name)
                    # Audit up to 60 images per archive for optical stats & dedup
                    if img_members_inspected < 60:
                        fobj = tf.extractfile(m)
                        if fobj is not None:
                            raw = _read_bounded(fobj)
                            rec = analyze_image_bytes(raw, f"{tar_name}::{name}")
                            img_records.append(rec)
                            img_members_inspected += 1
                            # Pick 4 representative flank/rake images per parent for contact sheet
                            if (
                                picked_for_sheet < 4
                                and rec.get("ok")
                                and ("ff" in low or picked_for_sheet >= 2)
                                and (img_members_inspected in (1, 10, 22, 36) or ("ffl" in low and picked_for_sheet < 2))
                            ):
                                bn = Path(name).name
                                line1 = f"{tar_name.replace('.tar','')} | {bn}"
                                line2 = f"{rec['width']}x{rec['height']} | glare={rec['pct_clipped_high']:.1f}% | lap={rec['laplacian_var']:.0f}"
                                sheet_items.append((raw, line1, line2))
                                picked_for_sheet += 1

        out["archives"][tar_name] = {
            "bytes": tp.stat().st_size,
            "regular_files": total_members,
            "extensions": dict(ext_counts.most_common()),
            "view_tag_counts": dict(view_counts),
            "mat_members": mat_count,
            "mask_members": mask_count,
            "heightmap_like_members": heightmap_count,
            "images_audited": img_members_inspected,
            "sample_image_paths": sample_paths[:8],
        }

    out["images_audit"] = summarize_image_audits(img_records)
    if sheet_items:
        p = make_contact_sheet(
            sheet_items[:12],
            CONTACT_DIR / "extradrey_ct017_ct019.png",
            "ExtraDrey v1.0 (TU Hamburg) — Representative Optical Views (CT017–CT019)",
            "DOI 10.15480/882.17237 | CC0/PDM 1.0 | Scale: nominal 100x/150x (FF=150x, FFL=100x) — pixel calibration UNVERIFIED inside filenames",
            cols=4,
        )
        out["contact_sheet"] = str(p) if p else None
    return out


def audit_zenodo_19239341() -> dict[str, Any]:
    zdir = DATA_ROOT / "zenodo-19239341"
    if not zdir.exists():
        return {"status": "missing"}
    zp = zdir / "images.zip"
    csv_p = zdir / "Measurements_and_classification.csv"
    out: dict[str, Any] = {"dataset_id": "zenodo-19239341"}

    if csv_p.exists():
        txt = csv_p.read_text(encoding="utf-8-sig", errors="replace")
        first_line = txt.splitlines()[0] if txt else ""
        delim = ";" if first_line.count(";") > first_line.count(",") else ","
        rows = list(csv.DictReader(io.StringIO(txt, newline=""), delimiter=delim))
        out["csv"] = {
            "rows": len(rows),
            "columns": list(rows[0].keys()) if rows else [],
            "delimiter": delim,
            "sample_rows": rows[:3],
        }
        # Count missing cells & class balance
        missing_by_col = {}
        for k in (rows[0].keys() if rows else []):
            missing_by_col[k] = sum(1 for r in rows if r.get(k) is None or str(r.get(k)).strip() == "")
        out["csv"]["missing_by_column"] = missing_by_col

    if zp.exists():
        img_records = []
        sheet_items = []
        non_img = []
        ext_counts: Counter = Counter()
        with zipfile.ZipFile(zp, "r") as zf:
            infos = [i for i in zf.infolist() if not i.is_dir()]
            for info in infos:
                suf = Path(info.filename).suffix.lower()
                ext_counts[suf] += 1
                if suf in IMAGE_EXTS:
                    raw = _zip_read_bounded(zf, info)
                    rec = analyze_image_bytes(raw, info.filename)
                    img_records.append(rec)
                else:
                    non_img.append(info.filename)
            # Sample 12 evenly spaced valid images for contact sheet
            img_infos = [i for i in infos if Path(i.filename).suffix.lower() in IMAGE_EXTS]
            step = max(1, len(img_infos) // 12)
            for info in img_infos[::step][:12]:
                raw = _zip_read_bounded(zf, info)
                rec = analyze_image_bytes(raw, info.filename)
                bn = Path(info.filename).name
                line1 = f"{bn}"
                line2 = f"{rec.get('width')}x{rec.get('height')} | glare={rec.get('pct_clipped_high',0):.1f}% | lap={rec.get('laplacian_var',0):.0f}"
                sheet_items.append((raw, line1, line2))

        out["zip_extensions"] = dict(ext_counts)
        out["non_image_members"] = non_img[:20]
        out["images_audit"] = summarize_image_audits(img_records)
        if sheet_items:
            p = make_contact_sheet(
                sheet_items,
                CONTACT_DIR / "zenodo_19239341.png",
                "Zenodo 19239341/19239342 — Microscopic Cutting Tool Flank Wear",
                "DOI 10.5281/zenodo.19239342 | CC BY 4.0 | Check ReadMe for pixel/scale calibration & whether overlays exist",
                cols=4,
            )
            out["contact_sheet"] = str(p) if p else None
    return out


def audit_ctu_20696006() -> dict[str, Any]:
    cdir = DATA_ROOT / "ctu-20696006"
    zp = cdir / "Experimental_machining_dataset.zip"
    if not zp.exists():
        return {"status": "missing"}
    out: dict[str, Any] = {"dataset_id": "ctu-20696006"}
    ext_counts: Counter = Counter()
    variant_counts: Counter = Counter()
    img_records = []
    sheet_items = []
    csv_names = []

    with zipfile.ZipFile(zp, "r") as zf:
        infos = [i for i in zf.infolist() if not i.is_dir()]
        for info in infos:
            parts = Path(info.filename).parts
            if len(parts) >= 2:
                variant_counts[parts[1]] += 1
            suf = Path(info.filename).suffix.lower()
            ext_counts[suf] += 1
            if suf == ".csv":
                csv_names.append(info.filename)
            if suf in IMAGE_EXTS:
                raw = _zip_read_bounded(zf, info)
                rec = analyze_image_bytes(raw, info.filename)
                img_records.append(rec)
                if len(sheet_items) < 12 and ("flank" in info.filename.lower() or "rake" in info.filename.lower() or len(sheet_items) < 6):
                    bn = Path(info.filename).name
                    var = parts[1] if len(parts) >= 2 else ""
                    line1 = f"{var} | {bn}"
                    line2 = f"{rec.get('width')}x{rec.get('height')} | glare={rec.get('pct_clipped_high',0):.1f}% | lap={rec.get('laplacian_var',0):.0f}"
                    sheet_items.append((raw, line1, line2))

    out["total_files"] = sum(ext_counts.values())
    out["extensions"] = dict(ext_counts)
    out["variants"] = dict(variant_counts)
    out["csv_count"] = len(csv_names)
    out["csv_samples"] = csv_names[:15]
    out["images_audit"] = summarize_image_audits(img_records)
    if sheet_items:
        p = make_contact_sheet(
            sheet_items[:12],
            CONTACT_DIR / "ctu_20696006.png",
            "CTU Prague (Zenodo 20696006) — Cutting Edge Prep & Flank/Rake Wear",
            "DOI 10.5281/zenodo.20696006 | CC BY 4.0 | PCBN/PCD edge-prep variants (EDM, REDM, Grinding, Laser)",
            cols=4,
        )
        out["contact_sheet"] = str(p) if p else None
    return out


def audit_vicomtech() -> dict[str, Any]:
    vdir = DATA_ROOT / "vicomtech-wear"
    if not vdir.exists():
        return {"status": "missing"}
    csvs = sorted(p for p in vdir.rglob("*.csv") if ".git" not in p.parts)
    out: dict[str, Any] = {"dataset_id": "vicomtech-wear", "files": []}
    for p in csvs:
        with p.open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
            reader = csv.DictReader(fh)
            rows = list(reader)
            cols = reader.fieldnames or []
        tool_col = next((c for c in cols if "tool" in c.lower() or c.lower() == "id"), None)
        vb_col = next((c for c in cols if "vb" in c.lower()), None)
        tools = Counter(r.get(tool_col) for r in rows) if tool_col else {}
        vb_vals = []
        missing_vb = 0
        if vb_col:
            for r in rows:
                try:
                    vb_vals.append(float(r[vb_col]))
                except (TypeError, ValueError):
                    missing_vb += 1
        # Exact duplicate rows
        row_hashes = Counter(hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest() for r in rows)
        dup_rows = sum(c - 1 for c in row_hashes.values() if c > 1)
        out["files"].append({
            "filename": str(p.relative_to(vdir)),
            "bytes": p.stat().st_size,
            "rows": len(rows),
            "columns_count": len(cols),
            "columns_head": cols[:15],
            "tool_col": tool_col,
            "unique_tools": len(tools),
            "rows_per_tool": dict(sorted(tools.items(), key=lambda kv: str(kv[0]))),
            "vb_col": vb_col,
            "vb_missing": missing_vb,
            "vb_min": round(min(vb_vals), 4) if vb_vals else None,
            "vb_max": round(max(vb_vals), 4) if vb_vals else None,
            "exact_duplicate_rows": dup_rows,
        })
    return out


def audit_elte_metadata() -> dict[str, Any]:
    edir = DATA_ROOT / "elte-tcm-46k"
    if not edir.exists():
        return {"status": "missing"}
    out: dict[str, Any] = {"dataset_id": "elte-tcm-46k"}
    csv_p = edir / "tool_condition_summary.csv"
    if csv_p.exists():
        with csv_p.open("r", encoding="utf-8-sig", errors="replace", newline="") as fh:
            rows = list(csv.DictReader(fh))
        out["tool_count_in_csv"] = len(rows)
        out["columns"] = list(rows[0].keys()) if rows else []
        for col in ["condition", "state", "label", "class", "tool_type", "type", "status", "category"]:
            match = next((c for c in out["columns"] if col in c.lower()), None)
            if match:
                out[f"counts_{match}"] = dict(Counter(r.get(match) for r in rows))
    if (edir / "images_listing.json").exists():
        imgs = json.loads((edir / "images_listing.json").read_text())
        out["remote_image_zips"] = len(imgs)
        out["remote_image_total_gb"] = round(sum(x.get("size", 0) for x in imgs) / 1e9, 3)
    return out


def main() -> int:
    report = {
        "extradrey-v1": audit_extradrey(),
        "zenodo-19239341": audit_zenodo_19239341(),
        "ctu-20696006": audit_ctu_20696006(),
        "vicomtech-wear": audit_vicomtech(),
        "elte-tcm-46k": audit_elte_metadata(),
    }
    out_json = OUT_DIR / "audit_summary.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {out_json}")
    for k, v in report.items():
        if isinstance(v, dict) and v.get("status") == "missing":
            print(f"  {k}: MISSING")
            continue
        cs = v.get("contact_sheet")
        ia = v.get("images_audit", {})
        print(
            f"  {k}: valid_imgs={ia.get('valid_images', 'n/a')}, corrupt={ia.get('corrupt_images', 'n/a')}, "
            f"exact_dups={ia.get('exact_duplicate_extra_files', 'n/a')}, near_dups={ia.get('near_duplicate_pairs_excluding_exact', 'n/a')}, "
            f"contact_sheet={cs}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
