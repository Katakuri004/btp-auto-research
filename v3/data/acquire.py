"""Reproducible public dataset acquisition, verification, and deduplication.

Features:
- Configurable output directory (--out-dir, default: data/public)
- Resumable HTTP downloads via Range headers (.part files)
- SHA-256 computation and optional expected MD5/SHA-256 verification
- Archive integrity checks (ZIP testzip / TAR header walk)
- Per-dataset provenance & licence manifest (PROVENANCE.json)
- Exact (SHA-256) and near-duplicate (64-bit dHash via Pillow + NumPy) detection
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import time
import zipfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable, Optional
from urllib.parse import urlparse

import numpy as np
import requests
from PIL import Image, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT_DIR = REPO_ROOT / "data" / "public"
USER_AGENT = "btp-auto-research-data-pipeline/1.0 (+reproducible-public-audit)"
CHUNK_SIZE = 1024 * 1024  # 1 MiB


@dataclass
class FileSpec:
    url: str
    filename: str
    expected_size: Optional[int] = None
    expected_md5: Optional[str] = None
    expected_sha256: Optional[str] = None


@dataclass
class DatasetSpec:
    dataset_id: str
    title: str
    source_url: str
    doi: str
    version: str
    licence: str
    process: str
    notes: str
    files: list[FileSpec] = field(default_factory=list)
    git_repo: Optional[str] = None
    git_commit: Optional[str] = None


def compute_hashes(path: Path, chunk_size: int = CHUNK_SIZE) -> dict[str, str]:
    """Compute SHA-256 and MD5 hex digests for a local file."""
    sha = hashlib.sha256()
    md5 = hashlib.md5()
    size = 0
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            sha.update(chunk)
            md5.update(chunk)
            size += len(chunk)
    return {"sha256": sha.hexdigest(), "md5": md5.hexdigest(), "bytes": size}


def verify_file_integrity(path: Path, spec: FileSpec) -> dict:
    """Verify file size, MD5, SHA-256, and basic archive integrity."""
    if not path.exists():
        raise FileNotFoundError(f"Missing downloaded file: {path}")
    hashes = compute_hashes(path)
    checks: dict = {
        "filename": path.name,
        "bytes": hashes["bytes"],
        "sha256": hashes["sha256"],
        "md5": hashes["md5"],
        "size_ok": True,
        "md5_ok": True,
        "sha256_ok": True,
        "archive_ok": None,
        "archive_members": None,
        "error": None,
    }
    if spec.expected_size is not None and hashes["bytes"] != spec.expected_size:
        checks["size_ok"] = False
        checks["error"] = f"Size mismatch: got {hashes['bytes']}, expected {spec.expected_size}"
    if spec.expected_md5 is not None and hashes["md5"].lower() != spec.expected_md5.lower():
        checks["md5_ok"] = False
        checks["error"] = f"MD5 mismatch: got {hashes['md5']}, expected {spec.expected_md5}"
    if spec.expected_sha256 is not None and hashes["sha256"].lower() != spec.expected_sha256.lower():
        checks["sha256_ok"] = False
        checks["error"] = f"SHA-256 mismatch: got {hashes['sha256']}, expected {spec.expected_sha256}"

    lower = path.name.lower()
    if lower.endswith(".zip"):
        try:
            with zipfile.ZipFile(path, "r") as zf:
                bad = zf.testzip()
                checks["archive_members"] = len(zf.namelist())
                checks["archive_ok"] = bad is None
                if bad is not None:
                    checks["error"] = f"Corrupt ZIP member: {bad}"
        except (zipfile.BadZipFile, OSError) as exc:
            checks["archive_ok"] = False
            checks["error"] = f"ZIP error: {exc}"
    elif lower.endswith((".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tar.xz")):
        try:
            with tarfile.open(path, "r:*") as tf:
                count = sum(1 for _ in tf)
                checks["archive_members"] = count
                checks["archive_ok"] = True
        except (tarfile.TarError, OSError) as exc:
            checks["archive_ok"] = False
            checks["error"] = f"TAR error: {exc}"
    return checks


def _safe_dest_file(dest_dir: Path, filename: str) -> Path:
    if Path(filename).name != filename or filename in ("", ".", ".."):
        raise ValueError(f"Unsafe filename: {filename!r}")
    root = dest_dir.resolve()
    target = (root / filename).resolve()
    if target.parent != root:
        raise ValueError(f"Path escapes dest_dir: {filename!r}")
    return target


def download_resumable(
    spec: FileSpec,
    dest_dir: Path,
    timeout: int = 60,
    max_retries: int = 4,
    session: Optional[requests.Session] = None,
) -> dict:
    """Download a file with HTTP Range resume support and integrity verification."""
    if urlparse(spec.url).scheme != "https":
        raise ValueError(f"Refusing non-HTTPS URL: {spec.url!r}")
    dest_dir.mkdir(parents=True, exist_ok=True)
    final_path = _safe_dest_file(dest_dir, spec.filename)
    part_path = _safe_dest_file(dest_dir, spec.filename + ".part")
    max_bytes = spec.expected_size if spec.expected_size is not None else 2 * 1024**3

    # Skip if already present and verified
    if final_path.exists():
        checks = verify_file_integrity(final_path, spec)
        if checks["size_ok"] and checks["md5_ok"] and checks["sha256_ok"] and checks["archive_ok"] is not False:
            checks["status"] = "cached_verified"
            return checks

    sess = session or requests.Session()
    last_error: Optional[str] = None
    for attempt in range(1, max_retries + 1):
        try:
            existing = part_path.stat().st_size if part_path.exists() else 0
            if spec.expected_size is not None and existing == spec.expected_size:
                part_path.replace(final_path)
                checks = verify_file_integrity(final_path, spec)
                if checks["size_ok"] and checks["md5_ok"] and checks["sha256_ok"] and checks["archive_ok"] is not False:
                    checks["status"] = "promoted_from_part"
                    return checks
                existing = 0
                final_path.unlink(missing_ok=True)

            headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "identity"}
            mode = "wb"
            if existing > 0:
                headers["Range"] = f"bytes={existing}-"
                mode = "ab"

            with sess.get(spec.url, headers=headers, stream=True, timeout=timeout, allow_redirects=True) as resp:
                if urlparse(resp.url).scheme != "https":
                    raise RuntimeError(f"Redirect downgraded scheme for {spec.url}: {resp.url!r}")
                if resp.status_code == 416:
                    # Range not satisfiable: check if already complete or restart
                    part_path.unlink(missing_ok=True)
                    existing = 0
                    continue
                if resp.status_code == 200 and existing > 0:
                    # Server ignored Range; restart cleanly
                    mode = "wb"
                    existing = 0
                elif resp.status_code not in (200, 206):
                    raise RuntimeError(f"HTTP {resp.status_code} for {spec.url}")

                with part_path.open(mode) as fh:
                    downloaded = existing
                    last_print = time.monotonic()
                    for chunk in resp.iter_content(chunk_size=CHUNK_SIZE):
                        if not chunk:
                            continue
                        downloaded += len(chunk)
                        if downloaded > max_bytes:
                            raise RuntimeError(
                                f"Download exceeded byte limit ({max_bytes}) for {spec.filename}"
                            )
                        fh.write(chunk)
                        now = time.monotonic()
                        if now - last_print > 10:
                            total = spec.expected_size or 0
                            pct = f"{100.0 * downloaded / total:.1f}%" if total else f"{downloaded/1e6:.1f} MB"
                            print(f"  [{spec.filename}] {downloaded/1e6:.1f} MB ({pct})", flush=True)
                            last_print = now

            part_path.replace(final_path)
            checks = verify_file_integrity(final_path, spec)
            if not (checks["size_ok"] and checks["md5_ok"] and checks["sha256_ok"] and checks["archive_ok"] is not False):
                raise RuntimeError(f"Verification failed for {spec.filename}: {checks['error']}")
            checks["status"] = "downloaded_verified"
            return checks
        except Exception as exc:
            last_error = str(exc)
            print(f"  [retry {attempt}/{max_retries}] {spec.filename}: {last_error}", file=sys.stderr, flush=True)
            if attempt < max_retries:
                time.sleep(min(2 ** attempt, 15))
    return {
        "filename": spec.filename,
        "status": "failed",
        "error": last_error,
        "bytes": part_path.stat().st_size if part_path.exists() else 0,
    }


def compute_dhash(img_path: Path, hash_size: int = 8) -> Optional[str]:
    """Compute 64-bit difference hash (dHash) using Pillow + NumPy."""
    try:
        with Image.open(img_path) as im:
            im = ImageOps.exif_transpose(im).convert("L")
            im = im.resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
            arr = np.asarray(im, dtype=np.int16)
            diff = arr[:, 1:] > arr[:, :-1]
            bits = diff.flatten()
            value = 0
            for b in bits:
                value = (value << 1) | int(b)
            return f"{value:0{hash_size * hash_size // 4}x}"
    except Exception:
        return None


def hamming_distance_hex(h1: str, h2: str) -> int:
    """Compute Hamming distance between two equal-length hex hashes."""
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def find_duplicates(
    paths: Iterable[Path],
    hamming_threshold: int = 4,
    compute_perceptual: bool = True,
) -> dict:
    """Detect exact SHA-256 duplicates and near-duplicate images by dHash."""
    by_sha: dict[str, list[str]] = {}
    dhashes: list[tuple[str, str]] = []
    image_exts = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}

    for p in sorted(paths):
        if not p.is_file():
            continue
        sha = compute_hashes(p)["sha256"]
        by_sha.setdefault(sha, []).append(str(p))
        if compute_perceptual and p.suffix.lower() in image_exts:
            dh = compute_dhash(p)
            if dh is not None:
                dhashes.append((str(p), dh))

    exact_dups = [v for v in by_sha.values() if len(v) > 1]
    near_dups: list[dict] = []
    if compute_perceptual and len(dhashes) <= 2000:
        for i in range(len(dhashes)):
            p1, h1 = dhashes[i]
            for j in range(i + 1, len(dhashes)):
                p2, h2 = dhashes[j]
                if p1 == p2:
                    continue
                dist = hamming_distance_hex(h1, h2)
                if dist <= hamming_threshold:
                    near_dups.append({"a": p1, "b": p2, "hamming": dist, "dhash_a": h1, "dhash_b": h2})
    return {
        "files_scanned": sum(len(v) for v in by_sha.values()),
        "exact_duplicate_groups": exact_dups,
        "exact_duplicate_count": sum(len(g) - 1 for g in exact_dups),
        "near_duplicate_pairs": near_dups,
        "perceptual_hash_threshold": hamming_threshold,
    }


def write_provenance(ds: DatasetSpec, dest_dir: Path, file_results: list[dict]) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "dataset_id": ds.dataset_id,
        "title": ds.title,
        "source_url": ds.source_url,
        "doi": ds.doi,
        "version": ds.version,
        "licence": ds.licence,
        "process": ds.process,
        "notes": ds.notes,
        "acquired_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "files": file_results,
    }
    if ds.git_repo:
        payload["git_repo"] = ds.git_repo
        payload["git_commit"] = ds.git_commit
    out = dest_dir / "PROVENANCE.json"
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out


# Built-in verified public dataset manifests (sizes & MD5s queried live from official APIs on 2026-12-27)
BUILTIN_SPECS: dict[str, DatasetSpec] = {
    "extradrey-v1": DatasetSpec(
        dataset_id="extradrey-v1",
        title="Tool Wear Experiment Dataset for the Evaluation of Sensor Informativeness in Longitudinal Turning (ExtraDrey)",
        source_url="https://doi.org/10.15480/882.17237",
        doi="10.15480/882.17237",
        version="v1.0 (2026-06-02)",
        licence="CC0 / Public Domain Mark 1.0 (https://creativecommons.org/publicdomain/mark/1.0/)",
        process="turning",
        notes="Selective subset: metadata docs + CT017_1.tar, CT018_1.tar, CT019_1.tar (SE005/C2839/CNMG160608-MM5 cohort). Full release is 194.24 GB across 70 files.",
        files=[
            FileSpec(
                url="https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/adf1b408-a9ed-4136-994c-d9b97bdcbcab/content",
                filename="readme.txt",
                expected_size=3463,
                expected_md5="26acdc78841e7e9e40e4cea97c16ed3d",
            ),
            FileSpec(
                url="https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/c4e2fe83-f7f5-49e3-aefe-c76b4d225b79/content",
                filename="LabelDefinition.txt",
                expected_size=69,
                expected_md5="e063ae8681c73669336548a8e5c27b03",
            ),
            FileSpec(
                url="https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/e57d3e95-a8f7-4794-a306-94ca4af93fcf/content",
                filename="Experiment_Documentation.xlsx",
                expected_size=109333,
                expected_md5="284c69db64212f2446c8ff3953204daa",
            ),
            FileSpec(
                url="https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/d2e51c6f-97d9-43ff-bd5c-29cfc33ab4a4/content",
                filename="CT017_1.tar",
                expected_size=923494400,
                expected_md5="9fb25ee35caec47be98fe4c6732fc2d1",
            ),
            FileSpec(
                url="https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/93a82171-7821-4110-931c-1e6a458ae6a4/content",
                filename="CT018_1.tar",
                expected_size=965416960,
                expected_md5="86efe738f65dd030b9fdf19e198152b0",
            ),
            FileSpec(
                url="https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/3b98e8e5-26eb-423f-916e-5ec4cdb989c1/content",
                filename="CT019_1.tar",
                expected_size=1243432960,
                expected_md5="21d82c73aff15b53ce13d4457bac8b1a",
            ),
        ],
    ),
    "zenodo-19239341": DatasetSpec(
        dataset_id="zenodo-19239341",
        title="Microscopic Dataset of Cutting Tool Flank Wear with Quantitative Measurements and Expert Labels",
        source_url="https://doi.org/10.5281/zenodo.19239342",
        doi="10.5281/zenodo.19239342",
        version="record-19239342 (concept 19239341, 2026-03-26)",
        licence="CC BY 4.0",
        process="turning",
        notes="Concept DOI 10.5281/zenodo.19239341 resolves to version record 19239342.",
        files=[
            FileSpec(
                url="https://zenodo.org/api/records/19239342/files/ReadMe.txt/content",
                filename="ReadMe.txt",
                expected_size=5533,
                expected_md5="f535a51dd9524aa7761d5fcfdb27e35b",
            ),
            FileSpec(
                url="https://zenodo.org/api/records/19239342/files/Measurements%20and%20classification.csv/content",
                filename="Measurements_and_classification.csv",
                expected_size=3780,
                expected_md5="ab55fdf87e99dab3330c4d4d5fcf07f0",
            ),
            FileSpec(
                url="https://zenodo.org/api/records/19239342/files/Measurements%20and%20classification.pdf/content",
                filename="Measurements_and_classification.pdf",
                expected_size=73600,
                expected_md5="b865b1bd10b9b914282415af7d91baa6",
            ),
            FileSpec(
                url="https://zenodo.org/api/records/19239342/files/images.zip/content",
                filename="images.zip",
                expected_size=87283318,
                expected_md5="323f03880bf3ef830418bdfa104fba04",
            ),
        ],
    ),
    "ctu-20696006": DatasetSpec(
        dataset_id="ctu-20696006",
        title="Dataset from cutting tool performance and cutting edge quality testing in relation to machining process parameters",
        source_url="https://doi.org/10.5281/zenodo.20696006",
        doi="10.5281/zenodo.20696006",
        version="v1.0 (2026-06-15)",
        licence="CC BY 4.0",
        process="turning",
        notes="CTU Prague / Rotana dataset covering 8 edge-preparation variants (EDM/REDM/Grinding/Laser x PCBN/PCD).",
        files=[
            FileSpec(
                url="https://zenodo.org/api/records/20696006/files/Experimental_machining_dataset.zip/content",
                filename="Experimental_machining_dataset.zip",
                expected_size=7813122,
                expected_md5="5cfda0605c7034396698d43742ae9798",
            ),
        ],
    ),
    "vicomtech-wear": DatasetSpec(
        dataset_id="vicomtech-wear",
        title="Vicomtech machine-tool wear turning dataset",
        source_url="https://github.com/Vicomtech/dataset-machine-tool-wear",
        doi="N/A (GitHub; parent paper DOI 10.1007/s00170-023-10811-9)",
        version="commit fa7941101847541cdd31339d6481ee61d152d80f",
        licence="CC BY-SA 4.0 (per repo README; GitHub SPDX NOASSERTION)",
        process="turning",
        notes="Multi-sensor turning wear CSV across 13 tool IDs; parent paper describes linear interpolation between optical VB measurements.",
        git_repo="https://github.com/Vicomtech/dataset-machine-tool-wear.git",
        git_commit="fa7941101847541cdd31339d6481ee61d152d80f",
    ),
}


def acquire_git_dataset(ds: DatasetSpec, out_dir: Path) -> Path:
    dest = out_dir / ds.dataset_id
    pinned = ds.git_commit
    if not (dest / ".git").exists():
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "clone", "--", ds.git_repo, str(dest)],
            check=True,
        )
        if pinned:
            subprocess.run(["git", "-C", str(dest), "checkout", "--detach", pinned], check=True)
    commit = subprocess.check_output(["git", "-C", str(dest), "rev-parse", "HEAD"], text=True).strip()
    if pinned and commit != pinned:
        raise RuntimeError(f"Git commit mismatch for {ds.dataset_id}: got {commit}, expected {pinned}")
    file_results = []
    for p in sorted(dest.rglob("*")):
        if ".git" in p.parts or not p.is_file() or p.name == "PROVENANCE.json":
            continue
        h = compute_hashes(p)
        file_results.append({
            "filename": str(p.relative_to(dest)),
            "bytes": h["bytes"],
            "sha256": h["sha256"],
            "md5": h["md5"],
            "status": "cloned_verified",
        })
    return write_provenance(ds, dest, file_results)


def acquire_dataset(ds: DatasetSpec, out_dir: Path, skip_large_mb: Optional[float] = None) -> Path:
    if ds.git_repo:
        return acquire_git_dataset(ds, out_dir)
    dest = out_dir / ds.dataset_id
    dest.mkdir(parents=True, exist_ok=True)
    results = []
    sess = requests.Session()
    for fspec in ds.files:
        if skip_large_mb is not None and fspec.expected_size and fspec.expected_size > skip_large_mb * 1e6:
            print(f"SKIP {ds.dataset_id}/{fspec.filename} ({fspec.expected_size/1e6:.1f} MB > {skip_large_mb} MB limit)", flush=True)
            results.append({"filename": fspec.filename, "status": "skipped_size_limit", "bytes": fspec.expected_size})
            continue
        print(f"ACQUIRE {ds.dataset_id}/{fspec.filename} ({(fspec.expected_size or 0)/1e6:.2f} MB)...", flush=True)
        res = download_resumable(fspec, dest, session=sess)
        print(f"  -> {res.get('status')} | bytes={res.get('bytes')} | sha256={str(res.get('sha256',''))[:16]}...", flush=True)
        results.append(res)
    return write_provenance(ds, dest, results)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Acquire and verify public tool-wear datasets.")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Root directory for downloaded datasets")
    parser.add_argument(
        "--datasets",
        nargs="+",
        default=list(BUILTIN_SPECS.keys()),
        help=f"Dataset IDs to acquire (available: {', '.join(BUILTIN_SPECS.keys())})",
    )
    parser.add_argument("--skip-large-mb", type=float, default=None, help="Skip files larger than this size in MB")
    parser.add_argument("--list", action="store_true", help="List available built-in dataset specs and exit")
    args = parser.parse_args(argv)

    if args.list:
        for k, spec in BUILTIN_SPECS.items():
            total_mb = sum((f.expected_size or 0) for f in spec.files) / 1e6
            print(f"{k:20s} | {total_mb:8.2f} MB | {spec.process:8s} | {spec.licence} | {spec.title}")
        return 0

    for ds_id in args.datasets:
        if ds_id not in BUILTIN_SPECS:
            print(f"Unknown dataset id: {ds_id}", file=sys.stderr)
            return 2
        prov = acquire_dataset(BUILTIN_SPECS[ds_id], args.out_dir, skip_large_mb=args.skip_large_mb)
        print(f"Wrote provenance: {prov}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
