#!/usr/bin/env python3
"""Automated integrity & artifact verifier for the V3 research package.

Checks performed:
  1. Every JSON file inside `v3/` parses cleanly.
  2. Every file/figure path referenced in `v3/experiment_manifest.json` exists.
  3. Every `file://` link and local relative Markdown link in V3 top-level docs
     (`v3/README.md`, `v3/RESULTS_SUMMARY.md`, `v3/CHANGELOG.md`,
      `v3/RESEARCH_INTEGRITY.md`, `v3/protocol/track_comparison_framework.md`)
     points to an existing file on disk.
  4. `v3/design/issue_tracker.md` and `v3/design/issue_tracker.json` have exact
     ID, severity, status, and summary-count parity.
  5. `v3/data/dataset_registry.csv` and `v3/data/dataset_registry.json` have exact
     row-count, ID, and field parity.
  6. Zero raw datasets are tracked under `git ls-files data/public`.
  7. Zero hardcoded secrets / API tokens / private keys across `v3/` text files.

Exit code 0 = PASS (warnings allowed unless --strict), non-zero = FAIL.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
V3_DIR = REPO_ROOT / "v3"

TOP_LEVEL_MDS = [
    V3_DIR / "README.md",
    V3_DIR / "RESULTS_SUMMARY.md",
    V3_DIR / "CHANGELOG.md",
    V3_DIR / "RESEARCH_INTEGRITY.md",
    V3_DIR / "protocol" / "track_comparison_framework.md",
]

SECRET_PATTERNS = [
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_pat", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{30,}\b")),
    ("openai_key", re.compile(r"\bsk-[A-Za-z0-9_-]{24,}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{16,}\b")),
    ("hf_token", re.compile(r"\bhf_[A-Za-z0-9]{24,}\b")),
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
]

MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
TEXT_SUFFIXES = {
    ".md", ".json", ".csv", ".py", ".sh", ".txt", ".mmd", ".yml", ".yaml", ".toml",
}


def check_json_files(errors: list[str]) -> int:
    count = 0
    for path in sorted(V3_DIR.rglob("*.json")):
        try:
            with path.open("r", encoding="utf-8") as f:
                json.load(f)
            count += 1
        except Exception as exc:
            errors.append(f"JSON parse failed: {path.relative_to(REPO_ROOT)} -> {exc}")
    return count


def check_manifest_paths(errors: list[str]) -> int:
    manifest_path = V3_DIR / "experiment_manifest.json"
    if not manifest_path.exists():
        errors.append("Missing v3/experiment_manifest.json")
        return 0
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    checked = 0
    for exp in data.get("experiments", []):
        exp_id = exp.get("experiment_id", "?")
        for key in ("path", "report_path", "test_file"):
            val = exp.get(key)
            if val:
                full = REPO_ROOT / val
                checked += 1
                if not full.exists():
                    errors.append(f"Manifest {exp_id} missing {key}: {val}")
        for out in exp.get("output_files", []):
            full = REPO_ROOT / out
            checked += 1
            if not full.exists():
                errors.append(f"Manifest {exp_id} missing output_file: {out}")
        for fig in exp.get("figure_files", []):
            full = REPO_ROOT / fig
            checked += 1
            if not full.exists():
                errors.append(f"Manifest {exp_id} missing figure_file: {fig}")
    return checked


def check_markdown_links(errors: list[str], warnings: list[str]) -> int:
    checked = 0
    for md in TOP_LEVEL_MDS:
        if not md.exists():
            errors.append(f"Missing doc: {md.relative_to(REPO_ROOT)}")
            continue
        text = md.read_text(encoding="utf-8")
        for m in MD_LINK_RE.finditer(text):
            raw_target = m.group(1).strip()
            if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_no_frag = raw_target.split("#", 1)[0]
            if not target_no_frag:
                continue
            if target_no_frag.startswith("file://"):
                parsed = urlparse(target_no_frag)
                resolved = Path(unquote(parsed.path))
                # Strip optional :line suffixes if any
                if not resolved.exists() and ":" in resolved.name:
                    candidate = resolved.with_name(resolved.name.split(":", 1)[0])
                    resolved = candidate
            else:
                resolved = (md.parent / unquote(target_no_frag)).resolve()
            checked += 1
            if not resolved.exists():
                errors.append(
                    f"Broken link in {md.relative_to(REPO_ROOT)}: {raw_target} -> {resolved}"
                )
    return checked


def check_issue_tracker_parity(errors: list[str]) -> dict[str, int]:
    md_path = V3_DIR / "design" / "issue_tracker.md"
    json_path = V3_DIR / "design" / "issue_tracker.json"
    jdata = json.loads(json_path.read_text(encoding="utf-8"))
    j_issues = jdata["issues"]
    j_map = {row["id"]: (row["severity"], row["status"]) for row in j_issues}

    # Verify JSON summary matches JSON issues
    calc_sev: dict[str, int] = {}
    calc_sta: dict[str, int] = {}
    for row in j_issues:
        calc_sev[row["severity"]] = calc_sev.get(row["severity"], 0) + 1
        calc_sta[row["status"]] = calc_sta.get(row["status"], 0) + 1
    if jdata["summary"]["total_issues"] != len(j_issues):
        errors.append(
            f"issue_tracker.json total_issues={jdata['summary']['total_issues']} != len={len(j_issues)}"
        )
    for k, v in jdata["summary"]["by_severity"].items():
        if calc_sev.get(k, 0) != v:
            errors.append(f"issue_tracker.json by_severity[{k}]={v} != {calc_sev.get(k, 0)}")
    for k, v in jdata["summary"]["by_status"].items():
        if calc_sta.get(k, 0) != v:
            errors.append(f"issue_tracker.json by_status[{k}]={v} != {calc_sta.get(k, 0)}")

    # Parse Markdown table rows: | **ID** | SEV | ... | `status` |
    md_map: dict[str, tuple[str, str]] = {}
    row_re = re.compile(r"^\|\s*\*\*([A-Z]+-\w+)\*\*\s*\|\s*(P[0-3])\s*\|.*\|\s*`([a-z_]+)`\s*\|\s*$")
    for line in md_path.read_text(encoding="utf-8").splitlines():
        m = row_re.match(line.strip())
        if m:
            iid, sev, status = m.group(1), m.group(2), m.group(3)
            if iid in md_map:
                errors.append(f"Duplicate issue ID in issue_tracker.md: {iid}")
            md_map[iid] = (sev, status)

    if set(md_map.keys()) != set(j_map.keys()):
        only_md = sorted(set(md_map.keys()) - set(j_map.keys()))
        only_js = sorted(set(j_map.keys()) - set(md_map.keys()))
        errors.append(f"issue_tracker ID mismatch: only_md={only_md}, only_json={only_js}")
    for iid in sorted(set(md_map.keys()) & set(j_map.keys())):
        if md_map[iid] != j_map[iid]:
            errors.append(
                f"issue_tracker mismatch for {iid}: md={md_map[iid]} vs json={j_map[iid]}"
            )
    return calc_sta


def check_dataset_registry_parity(errors: list[str]) -> int:
    csv_path = V3_DIR / "data" / "dataset_registry.csv"
    json_path = V3_DIR / "data" / "dataset_registry.json"
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        crows = list(csv.DictReader(f))
    jrows = json.loads(json_path.read_text(encoding="utf-8"))
    if len(crows) != len(jrows):
        errors.append(f"dataset_registry row mismatch: csv={len(crows)} vs json={len(jrows)}")
        return len(crows)
    c_ids = [r["dataset_id"] for r in crows]
    j_ids = [r["dataset_id"] for r in jrows]
    if c_ids != j_ids:
        errors.append(f"dataset_registry ID order mismatch: csv={c_ids} vs json={j_ids}")
    for cr, jr in zip(crows, jrows):
        for k in cr:
            cv = "" if cr[k] is None else str(cr[k])
            jv = "" if jr.get(k) is None else str(jr.get(k))
            if cv != jv:
                errors.append(
                    f"dataset_registry field mismatch for {cr['dataset_id']}.{k}: "
                    f"csv={cv!r} vs json={jv!r}"
                )
    return len(crows)


def check_git_tracked_raw_data(errors: list[str]) -> int:
    proc = subprocess.run(
        ["git", "ls-files", "data/public"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    tracked = [line for line in proc.stdout.splitlines() if line.strip()]
    if tracked:
        errors.append(f"Raw datasets tracked in git data/public: {tracked[:10]}")
    return len(tracked)


def check_secrets(errors: list[str], warnings: list[str]) -> int:
    scanned = 0
    for path in sorted(V3_DIR.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if "__pycache__" in path.parts or ".pytest_cache" in path.parts:
            continue
        if path.resolve() == Path(__file__).resolve():
            continue  # Skip regex definitions in this verifier itself
        scanned += 1
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception as exc:
            warnings.append(f"Could not read {path.relative_to(REPO_ROOT)}: {exc}")
            continue
        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                errors.append(f"Potential secret ({label}) in {path.relative_to(REPO_ROOT)}")
    return scanned


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify V3 artifact integrity.")
    parser.add_argument("--strict", action="store_true", help="Fail on warnings too.")
    args = parser.parse_args()

    errors: list[str] = []
    warnings: list[str] = []

    n_json = check_json_files(errors)
    n_manifest_paths = check_manifest_paths(errors)
    n_links = check_markdown_links(errors, warnings)
    issue_counts = check_issue_tracker_parity(errors)
    n_datasets = check_dataset_registry_parity(errors)
    n_tracked_raw = check_git_tracked_raw_data(errors)
    n_secret_scanned = check_secrets(errors, warnings)

    print("=== V3 ARTIFACT VERIFICATION REPORT ===")
    print(f"JSON files parsed cleanly:        {n_json}")
    print(f"Manifest paths verified:          {n_manifest_paths}")
    print(f"Markdown links verified:          {n_links}")
    print(f"Issue tracker parity (statuses):  {issue_counts}")
    print(f"Dataset registry parity (rows):   {n_datasets}")
    print(f"Tracked files in data/public:     {n_tracked_raw}")
    print(f"Text files scanned for secrets:   {n_secret_scanned}")
    print(f"Warnings:                         {len(warnings)}")
    for w in warnings:
        print(f"  [WARN] {w}")
    print(f"Errors:                           {len(errors)}")
    for e in errors:
        print(f"  [ERR]  {e}")

    if errors or (args.strict and warnings):
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
