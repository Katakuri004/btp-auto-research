"""Whole experiment: seven folds, cross-validated scores, locked-insert scores, label check, figures.

Usage: .venv/Scripts/python hidden_boundary/run.py --steps N --out RUN_DIR
Finished folds are kept, so an interrupted run can be started again.
"""
import argparse, subprocess, sys, time
from pathlib import Path
from data import FOLDS
from train import OUT

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--steps", type=int, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--tag", default="main")
    a = p.parse_args()
    here, out = Path(__file__).parent, Path(a.out)

    def go(script, *args):
        t = time.time()
        print(">", script, *args, flush=True)
        subprocess.run([sys.executable, str(here / script), *map(str, args)], check=True)
        print(f"  {time.time() - t:.0f} s", flush=True)

    for f in range(FOLDS):
        if not (OUT / f"{a.tag}-f{f}-s0.json").exists():
            go("train.py", "--fold", f, "--steps", a.steps, "--tag", a.tag, "--workers", 5)
    go("evaluate.py", "--tag", a.tag, "--out", out / "cv.json")
    go("evaluate.py", "--tag", a.tag, "--locked", "--out", out / "locked.json")
    go("check_labels.py", out / "label-check.json")
    go("figures.py", out / "cv.json", OUT / "pred-cv.pkl", a.tag, out)
