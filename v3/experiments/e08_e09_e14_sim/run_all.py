"""Run E08, E09, and E14 sequentially and write a reproducibility manifest."""

from __future__ import annotations

import json
import platform
import subprocess
import sys
import time
from pathlib import Path

import cv2
import matplotlib
import numpy as np
import pandas as pd
import scipy
import sklearn

from interference_sim import DEFAULT_SEED, RESULTS_DIR, run_e08
from morphology_sensitivity import run_e09
from label_corruption_e14 import run_e14

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]


def _git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, text=True).strip()
    except Exception:
        return "unknown"


def main() -> None:
    t0 = time.perf_counter()
    print("[1/3] Running E08: Physics-informed geometric & optical deposit interference sim...")
    r08 = run_e08(seed=DEFAULT_SEED)
    print(f"      Done in {r08['runtime_s']:.2f}s | analytic_pass={r08['analytic_rectangle_validation']['all_continuous_pass']} | draws={r08['stress_grid_summary']['n_synthetic_draws']}")

    print("[2/3] Running E09: Mechanical morphology sensitivity & signed cancellation...")
    r09 = run_e09(seed=DEFAULT_SEED)
    sc = r09["signed_cancellation"]
    print(f"      Done in {r09['runtime_s']:.2f}s | cancel mean={sc['mean_delta_w_obs_um']:+.2f} um | |dW|>15um={sc['frac_abs_gt_15um']*100:.1f}%")

    print("[3/3] Running E14: Vicomtech downstream label-corruption study (LOTO CV)...")
    r14 = run_e14(seed=DEFAULT_SEED)
    print(f"      Done in {r14['runtime_s']:.2f}s | rows={r14['dataset']['n_rows']} | tools={r14['dataset']['n_tools']}")

    total_s = time.perf_counter() - t0
    manifest = {
        "track": "Wave 2 Track C (E08, E09, E14)",
        "git_commit": _git_commit(),
        "seed": DEFAULT_SEED,
        "total_runtime_s": round(total_s, 3),
        "experiment_runtimes_s": {
            "e08": r08["runtime_s"],
            "e09": r09["runtime_s"],
            "e14": r14["runtime_s"],
        },
        "software": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__,
            "opencv": cv2.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "outputs": {
            "e08_json": "results/e08_interference_sim.json",
            "e08_csv": "results/e08_synthetic_draws.csv",
            "e09_json": "results/e09_morphology_sensitivity.json",
            "e09_equal_area_csv": "results/e09_equal_area.csv",
            "e09_cancel_sweep_csv": "results/e09_cancellation_sweep.csv",
            "e14_json": "results/e14_label_corruption.json",
            "e14_sweep_csv": "results/e14_severity_sweep.csv",
            "figures": [
                "figures/e08_deposit_gallery.png",
                "figures/e08_stress_grid_heatmap.png",
                "figures/e09_equal_area_and_importance.png",
                "figures/e09_signed_cancellation.png",
                "figures/e14_label_corruption_curves.png",
            ],
        },
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"All complete in {total_s:.2f}s. Manifest saved to results/manifest.json")


if __name__ == "__main__":
    main()
