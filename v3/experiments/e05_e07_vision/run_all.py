"""Reproducible CLI runner for Wave 2 Track B (E05, E06, E07 + Figures + Manifest)."""
from __future__ import annotations

import platform
import resource
import sys
import time
from datetime import datetime, timezone

import cv2
import matplotlib
import numpy as np
import pandas as pd
import scipy
import sklearn

try:
    from .common import GLOBAL_SEED, RESULTS_DIR, ensure_dirs, get_git_commit, save_json
    from .deposit_recognition import run_e07
    from .make_figures import generate_all_figures
    from .measurement_engine import run_e05
    from .segmentation import run_e06
except ImportError:
    from common import GLOBAL_SEED, RESULTS_DIR, ensure_dirs, get_git_commit, save_json
    from deposit_recognition import run_e07
    from make_figures import generate_all_figures
    from measurement_engine import run_e05
    from segmentation import run_e06


def main() -> None:
    t0 = time.perf_counter()
    ensure_dirs()

    e05 = run_e05()
    e06, example_vis = run_e06()
    e07 = run_e07()

    print("[FIG] Generating all publication figures...")
    fig_paths = generate_all_figures(e05, e06, e07, example_vis)
    total_s = time.perf_counter() - t0
    # macOS ru_maxrss is in bytes; Linux is KiB
    rss_raw = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    peak_rss_mb = rss_raw / (1024.0 * 1024.0) if sys.platform == "darwin" else rss_raw / 1024.0

    manifest = {
        "track": "Wave 2 Track B: E05, E06, E07",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit": get_git_commit(),
        "global_seed": GLOBAL_SEED,
        "total_runtime_s": float(total_s),
        "peak_rss_mb": float(peak_rss_mb),
        "compute": "CPU-only (NO PyTorch / NO GPU)",
        "software": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "opencv": cv2.__version__,
            "scikit_learn": sklearn.__version__,
            "pandas": pd.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "artifacts": {
            "e05_json": str(RESULTS_DIR / "e05_measurement_engine.json"),
            "e06_json": str(RESULTS_DIR / "e06_segmentation.json"),
            "e07_json": str(RESULTS_DIR / "e07_deposit_recognition.json"),
            "e07_pilot_csv": str(RESULTS_DIR / "e07_extradrey_heuristic_pilot.csv"),
            "figures": fig_paths,
        },
    }
    save_json(RESULTS_DIR / "manifest.json", manifest)
    print(f"[ALL DONE] Total runtime: {total_s:.2f}s | Peak RSS: {peak_rss_mb:.1f} MB")


if __name__ == "__main__":
    main()
