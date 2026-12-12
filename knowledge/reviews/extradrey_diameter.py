"""Check three explicit diameter conventions against the pinned ExtraDrey workbook."""
import argparse
from collections import defaultdict
from io import BytesIO
import json
from math import isfinite, pi
from pathlib import Path

from extradrey_coverage import read_rows
from extradrey_rotation import diameters


TOL_RPM = 1e-6


def census(rows, diameter):
    summary = {}
    for name, factor in (("material", 0), ("mid_depth", 1), ("after_depth", 2)):
        errors = {}
        for row in rows:
            d = diameter[row["A"]] - factor * row["S"]
            if d <= 0:
                raise ValueError("Infeasible diameter candidate")
            rpm = 1000 * row["T"] / (pi * d)
            errors[row["A"]] = abs(rpm - row["V"])
        failures = sorted(k for k, err in errors.items() if err > TOL_RPM)
        summary[name] = {
            "matches": len(rows) - len(failures),
            "min_error_rpm": min(errors.values()),
            "max_error_rpm": max(errors.values()),
            "first_mismatches_by_id": failures[:5],
        }
    return {"rows": len(rows), "parents": len({r["M"] for r in rows}), "rules": summary}


def audit(data):
    rows = list(read_rows(BytesIO(data)))
    diameter = diameters(data)
    if len(rows) != 687 or len({r["A"] for r in rows}) != 687:
        raise ValueError("Unexpected workbook keys")
    if any(r["A"] not in diameter or not all(isfinite(r[k]) and r[k] > 0 for k in ("S", "T", "V"))
           for r in rows):
        raise ValueError("A required diameter, depth or speed is missing or invalid")
    groups = defaultdict(list)
    for row in rows:
        prior = (row.get("AG", 0) > 0 and
                 (row["G"], row["S"], row["U"], row["T"]) == ("C45", 1.6, 0.25, 230))
        groups["discovery" if prior else "remainder"].append(row)
        groups[f"depth_{row['S']:g}_mm"].append(row)
    if len(groups["discovery"]) != 147 or len(groups["remainder"]) != 540:
        raise ValueError("Changed discovery panel")
    return {"tolerance_rpm": TOL_RPM, "all": census(rows, diameter),
            "strata": {k: census(group, diameter) for k, group in sorted(groups.items())}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("workbook", type=Path)
    print(json.dumps(audit(cli.parse_args().workbook.read_bytes()), indent=2, allow_nan=False))
