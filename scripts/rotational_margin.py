"""Kinematic feasibility of simultaneous surface-speed and spindle-order limits.

Planning arithmetic only. This code neither chooses nor commands machine speeds.
"""
import argparse
import json
from math import isfinite, pi
from pathlib import Path


def minimum_fraction(d_min, d_max, vc, width):
    """Minimum symmetric fractional Vc tolerance for an RPM range <= width.

    D in mm at the chosen cutting circle, Vc in m/min and width in rev/min.
    A separately chosen constant speed per land is allowed in the ideal model.
    """
    if not all(isfinite(v) for v in (d_min, d_max, vc, width)):
        raise ValueError("Inputs must be finite")
    if not 0 < d_min <= d_max or vc <= 0 or width < 0:
        raise ValueError("Require positive ordered diameters and Vc, and nonnegative span")
    hi = 1000 * vc / (pi * d_min)
    lo = 1000 * vc / (pi * d_max)
    return max(0.0, (hi - lo - width) / (hi + lo))


def screen(d_min, d_max, vc):
    rules = {"fixed_rpm": 0, "1x_1s": 60, "1x_4s": 15, "5x_1s": 12, "5x_4s": 3}
    need = {key: minimum_fraction(d_min, d_max, vc, width)
            for key, width in rules.items()}
    return {"diameter_mm": [d_min, d_max], "vc_m_min": vc,
            "minimum_fraction": need,
            "feasible_at_two_percent": {key: v <= 0.02 for key, v in need.items()}}


def example(panel):
    edges = panel["matched"]["edges"]
    if sorted(edges) != ["CT017/CT017_1", "CT018/CT018_1", "CT019/CT019_1"]:
        raise ValueError("Use the frozen matched cell")
    results = {}
    bounds = []
    for key, values in edges.items():
        if values["diameters_available"] != values["rows"]:
            raise ValueError("Diameter coverage incomplete")
        low, high = (d - 2 * 1.6 for d in values["material_mm"])
        bounds.append((low, high))
        results[key] = screen(low, high, 230)
    results["pooled"] = screen(min(b[0] for b in bounds), max(b[1] for b in bounds), 230)
    results["equal_diameter_control"] = screen(140, 140, 230)
    return results


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    opts = cli.add_mutually_exclusive_group(required=True)
    opts.add_argument("--panel", type=Path, help="Path to the frozen rotation.json")
    opts.add_argument("--geometry", nargs=3, type=float, metavar=("D_MIN", "D_MAX", "VC"),
                      help="Illustrate an approved geometry, in mm, mm and m/min")
    args = cli.parse_args()
    result = example(json.loads(args.panel.read_text(encoding="utf-8"))) if args.panel else screen(*args.geometry)
    print(json.dumps(result, indent=2, allow_nan=False))
