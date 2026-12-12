"""Compare two one-feature exposure axes on a previously screened C45 panel."""
import argparse
from collections import Counter
import json
from math import isfinite
from pathlib import Path
from statistics import mean

from extradrey_coverage import read_rows
from extradrey_time_baseline import predict_group


SPEEDS = {
    130: {"CT011": 21, "CT012": 36},
    230: {"CT013": 25},
    300: {"CT014": 6, "CT015": 7},
}


def select(rows):
    if len(rows) != 687 or len({r["A"] for r in rows}) != 687:
        raise ValueError("Workbook keys changed")
    panel = [r for r in rows if r.get("AG", 0) > 0 and
             (r["G"], r["U"], r["S"], r["F"], r["L"], r["K"]) ==
             ("C45", 0.25, 1.6, "SE004", "C2839", "CNMG160608-MM5")]
    if {r["T"] for r in panel} != set(SPEEDS):
        raise ValueError("Unexpected speed")
    for speed, expected in SPEEDS.items():
        if Counter(r["M"] for r in panel if r["T"] == speed) != expected:
            raise ValueError("Unexpected parent group")
    for r in panel:
        if not (all(isfinite(r[k]) for k in ("Q", "R", "T", "AG"))
                and 0 <= r["Q"] < r["R"]):
            raise ValueError("Invalid interval")
    if {r["N"] for r in panel if r["M"] == "CT013"} != {"CT013_2", "CT013_3"}:
        raise ValueError("Unexpected middle-speed edges")
    return panel


def evaluate(panel, speed, clock):
    train = [r for r in panel if r["T"] != speed]
    test = [r for r in panel if r["T"] == speed]
    if {r["M"] for r in train} & {r["M"] for r in test}:
        raise ValueError("Shared parent across fold")
    rows = {parent: {"visits": size} for parent, size in SPEEDS[speed].items()}
    bounds = {}
    for key, by_distance in (("time_s", False), ("distance_m", True)):
        def convert(row):
            x = row[clock] * (row["T"] / 60 if by_distance else 1)
            return dict(row, R=x)

        training = [convert(r) for r in train]
        xs = [r["R"] for r in training]
        low, high = min(xs), max(xs)
        if high <= low:
            raise ValueError("No exposure variation in training")
        bounds[key] = [low, high]
        for parent, result in rows.items():
            subset = [convert(r) for r in test if r["M"] == parent]
            median, error = predict_group(training, subset)
            if median != result.setdefault("median_mae_mm", median):
                raise ValueError("The same targets must give the same training median")
            result[key] = {"mae_mm": error,
                           "outside": sum(not low <= r["R"] <= high for r in subset)}
    for r in rows.values():
        r["gain_mm"] = r["time_s"]["mae_mm"] - r["distance_m"]["mae_mm"]
    return {"train_bounds": bounds, "by_parent": rows,
            "macro_gain_mm": mean(r["gain_mm"] for r in rows.values())}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("workbook", type=Path)
    with cli.parse_args().workbook.open("rb") as source:
        panel = select(list(read_rows(source)))
    output = {clock: {speed: evaluate(panel, speed, clock) for speed in (130, 300)}
              for clock in ("R", "Q")}
    print(json.dumps(output, indent=2, allow_nan=False))
