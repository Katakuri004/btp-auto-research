"""Run all Wave 1 Track 2 experiments (E03, E12, E10) and write manifest.json."""
from __future__ import annotations

import json
import platform
import subprocess
import sys
import time
from pathlib import Path

import matplotlib
import numpy as np
import scipy

import gum_budget
import label_uncertainty
import missingness


def _git_commit() -> str:
    try:
        out = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=Path(__file__).resolve().parents[2])
        return out.decode().strip()
    except Exception:
        return "unknown"


def main() -> None:
    t0 = time.perf_counter()
    here = Path(__file__).resolve().parent
    res_dir = here / "results"
    res_dir.mkdir(parents=True, exist_ok=True)

    r03 = gum_budget.run_e03(here)
    r12 = label_uncertainty.run_e12(here)
    r10 = missingness.run_e10(here)

    total_s = round(time.perf_counter() - t0, 3)
    manifest = {
        "track": "Wave 1 Track 2 — Metrology, Uncertainty Propagation, Label Error & Informative Missingness",
        "blockers_addressed": ["C", "G", "H"],
        "experiments": ["E03", "E10", "E12"],
        "git_commit": _git_commit(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "packages": {
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "seeds": {
            "E03": gum_budget.SEED,
            "E12": label_uncertainty.SEED,
            "E10": missingness.SEED,
        },
        "runtimes_s": {
            "E03": r03["runtime_s"],
            "E12": r12["runtime_s"],
            "E10": r10["runtime_s"],
            "total": total_s,
        },
        "outputs": {
            "e03_json": str(res_dir / "e03_gum_budget.json"),
            "e12_json": str(res_dir / "e12_label_uncertainty.json"),
            "e10_json": str(res_dir / "e10_missingness.json"),
            "figures_count": len(r03["figures"]) + len(r12["figures"]) + len(r10["figures"]),
        },
    }
    (res_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
