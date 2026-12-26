"""Replay the frozen proposal evidence from a trusted checkout, with outputs outside it."""
import argparse
import csv
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

BASE = "ea3f25f154ca770dcc01d76ecb0ffd43190013e9"
CACHE = "data/public/extradrey-v1"
REGISTER = "docs/bachelors-proposal/sections/09-register.tex"
COMMANDS = {
    "R01": "@/layers.py OUT",
    "R02": "@/modal.py OUT",
    "R03": "@/modal.py OUT",
    "R04": "scripts/rotational_margin.py --panel @26/rotation.json",
    "R05": "knowledge/reviews/energy_inversion.py",
    "R06": "knowledge/reviews/extradrey_equal_output.py CACHE/workbook.xlsx",
    "R07": "knowledge/reviews/extradrey_coverage.py --workbook CACHE/workbook.xlsx",
    "R08": "knowledge/reviews/extradrey_time_baseline.py --workbook CACHE/workbook.xlsx",
    "R09": "knowledge/reviews/extradrey_archive_audit.py",
    "R10": "knowledge/reviews/extradrey_tar_audit.py",
    "R11": "knowledge/reviews/extradrey_ct017_inspect.py CACHE/CT017_1.tar.part",
    "R12": "knowledge/reviews/extradrey_mat_inventory.py CACHE",
    "R13": "@/loads.py OUT",
    "R14": "@/bands.py OUT",
    "R15": "@/structure.py OUT",
    "R16": "@/thinning.py OUT",
    "R17": "knowledge/reviews/extradrey_ct017_optical.py CACHE/CT017_1.tar.part",
    "R18": "knowledge/reviews/ct017_flank_alignment.py CACHE/CT017_1.tar.part",
    "R19": "knowledge/reviews/ct017_datum_transfer.py CACHE/CT017_1.tar.part",
    "R20": "knowledge/reviews/extradrey_pairing.py CACHE",
    "R21": "knowledge/reviews/extradrey_missing_mate.py CACHE",
    "R22": "scripts/order_mode.py --out OUT",
    "R23": "scripts/paired_gain.py",
    "R24": "@/contrast.py OUT",
    "R25": "@/cooling.py OUT",
    "R26": "knowledge/reviews/extradrey_rotation.py CACHE/workbook.xlsx",
    "R27": "knowledge/reviews/extradrey_diameter.py CACHE/workbook.xlsx",
    "R28": "scripts/probe_order.py",
    "R29": "@/availability.py OUT",
    "R30": "scripts/spectral_window_control.py",
    "R31": "@/flow.py CACHE/workbook.xlsx OUT",
    "R32": "@/history.py OUT",
    "R33": "knowledge/reviews/extradrey_exposure_axis.py CACHE/workbook.xlsx",
    "R34": "knowledge/reviews/public_benchmark.py",
    "R35": "scripts/wear_alarm.py --out OUT",
    "R36": "scripts/wear_grid.py --out OUT",
}
NETWORK = {"R09", "R10", "R17", "R34"}
IMAGES = {"R11", "R17", "R18", "R19", "R20", "R21"}


def register():
    text = subprocess.check_output(["git", "show", f"{BASE}:{REGISTER}"]).decode("utf8")
    runs = dict(re.findall(r"run:(R\d+)\}.*?\\repo\{(experiments/[^}]+)/REPORT.md", text))
    if runs.keys() != COMMANDS.keys():
        raise ValueError("Wrong proposal revision or missing entries")
    return runs


def execute(k, runs, out, image_python, independent):
    dest = out / ("independent" if independent else k)
    dest.mkdir(exist_ok=True)
    if independent:
        checker = Path(runs[k]) / "independent_check.py"
        if not checker.is_file():
            return
        args = [str(checker)]
        if k == "R15":
            args += ["exact", "5000", str(dest / "R15.json")]
    else:
        args = [w.replace("@26", runs["R26"]).replace("@", runs[k])
                .replace("CACHE", CACHE).replace("OUT", str(dest)) for w in COMMANDS[k].split()]
    python = image_python if k in IMAGES and not independent else sys.executable
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               MKL_NUM_THREADS="1", PYTHONUTF8="1")
    proc = subprocess.run([str(python), "-B", *args], capture_output=True, env=env, timeout=1200)
    if independent:
        (dest / (k + ".txt")).write_bytes(proc.stdout + proc.stderr)
        (dest / (k + ".rc")).write_text(str(proc.returncode))
    else:
        (dest / "out.txt").write_bytes(proc.stdout)
        (dest / "err.txt").write_bytes(proc.stderr)
        (dest / "returncode.txt").write_text(str(proc.returncode))
    print(k, "check" if independent else "execution", proc.returncode, flush=True)


def read(path):
    return path.read_text(encoding="utf-8-sig")


def flatten(x, loc=""):
    if isinstance(x, dict):
        yield loc, ("dict", len(x))
        for k, a in sorted(x.items()):
            yield from flatten(a, loc + "/" + k)
    elif isinstance(x, list):
        yield loc, ("list", len(x))
        for i, a in enumerate(x):
            yield from flatten(a, loc + "/" + str(i))
    else:
        yield loc, x


def diff(expected, observed, csv_file):
    def parse(text):
        if csv_file:
            return list(csv.reader(io.StringIO(text)))
        return json.loads(text)
    left, right = dict(flatten(parse(expected))), dict(flatten(parse(observed)))
    for name in sorted(left.keys() | right.keys()):
        a, b = left.get(name), right.get(name)
        if name not in left or name not in right:
            yield name, "structure", str(a), str(b)
        elif a != b or type(a) is not type(b):
            try:
                if isinstance(a, bool) or isinstance(b, bool):
                    raise ValueError
                x, y = float(a), float(b)
                if math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-10):
                    continue
            except (ValueError, TypeError):
                pass
            yield name, "value", str(a), str(b)


def check(k, folder, out):
    dest = out / k
    rc = dest / "returncode.txt"
    if not rc.exists():
        return "not run"
    stderr = read(dest / "err.txt")
    if k == "R02":
        if (read(rc) == "1" and "line 137" in stderr and "AssertionError" in stderr
                and not any(dest.glob("*.csv"))):
            return "expected assertion"
        return "unexpected execution"
    if read(rc) != "0":
        return "execution error"
    output = read(dest / "out.txt")
    displays = {
        "R07": ["Rows 687, numeric wear 627", "Eligible speed pairs []", "Eligible speed triples []"],
        "R08": ["147 | 0.04214 | 0.02492", "49 | 0.03482 | 0.02615"],
        "R34": ["2054 rows, 13 tool IDs", "5-NN | 104.73 | 59.72", "Training median | 79.36 | 77.47",
                "Ridge | 85.59 | 80.38"],
    }
    if k in displays:
        return "display values" if all(s in output for s in displays[k]) else "display mismatch"
    if k == "R30":
        v = json.loads(output)
        ok = (v["cells"] == 144 and v["max_common_contrast"] == 0
              and round(v["max_contrast_increase"], 3) == 10.725)
        return "display values" if ok else "display mismatch"
    result = json.loads(read(Path(folder) / "result.json"))
    changes, files = [], 0
    for f in map(Path, result["artifacts"]):
        if f.suffix not in (".csv", ".json"):
            continue
        actual = read(dest / f.name) if " OUT" in COMMANDS[k] else output
        files += 1
        for item in diff(read(f), actual, f.suffix == ".csv"):
            changes.append((f.name, *item))
    if not files:
        return "no tables"
    if changes:
        with (dest / "differences.csv").open("w", newline="", encoding="utf8") as stream:
            csv.writer(stream).writerows(changes)
        return f"inspect {len(changes)} differences in {files} files"
    return f"match ({files} files)"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="New output folder outside checkout, or existing for comparison")
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--checks", action="store_true", help="Also run the original separate implementations")
    parser.add_argument("--online", action="store_true", help="Enable the four public download scripts")
    parser.add_argument("--images", type=Path, help="Interpreter with OpenCV, NumPy and h5py")
    parser.add_argument("--only", nargs="+", choices=list(COMMANDS))
    args = parser.parse_args()
    out = args.work.resolve()
    if out.is_relative_to(Path.cwd()) or sys.flags.optimize:
        parser.error("Use a directory outside the repository and enable Python assertions")
    runs = register()
    ids = args.only or COMMANDS
    if args.run:
        if out.exists():
            parser.error("Choose a new directory for each replay")
        if subprocess.call(["git", "diff", "--quiet", BASE, "--", "experiments", "scripts", ":(glob)knowledge/reviews/*.py"]):
            parser.error("Use the frozen checkout or restore the frozen computation files first")
        out.mkdir(parents=True)
        for k in ids:
            if k not in NETWORK or args.online:
                execute(k, runs, out, args.images or sys.executable, False)
            if args.checks:
                execute(k, runs, out, args.images or sys.executable, True)
    if not out.is_dir():
        parser.error("No replay directory found")
    failures = []
    for k in ids:
        status = check(k, runs[k], out)
        rc = out / "independent" / (k + ".rc")
        print(k, status, "independent rc=" + read(rc) if rc.exists() else "")
        if not status.startswith(("match", "display values", "expected assertion")) or (rc.exists() and read(rc) != "0"):
            failures.append(k)
    if failures:
        raise SystemExit("Needs review: " + ", ".join(failures))


if __name__ == "__main__":
    main()
