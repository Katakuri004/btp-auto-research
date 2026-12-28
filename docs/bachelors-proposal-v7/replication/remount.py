"""Check one insert's remount worksheet. No treatment or safety verdict."""
import csv
import math
from pathlib import Path
from statistics import mean
import sys

FIELDS = ["dx_um", "dy_um", "reader1_um", "reader2_um", "reader3_um"]


def measure(rows):
    seen = {}
    for row in rows:
        key = (int(row["mount"]), int(row["station"]))
        if key in seen:
            raise ValueError(f"duplicate mounting/station {key}")
        for field in FIELDS:
            if not row.get(field):
                raise ValueError(f"missing {field} at {key}")
        dx, dy, *widths = [float(row[f]) for f in FIELDS]
        if not all(math.isfinite(v) for v in (dx, dy, *widths)) or min(widths) < 0:
            raise ValueError(f"invalid measurements at {key}")
        seen[key] = (math.hypot(dx, dy), widths)
    if set(seen) != {(m, j) for m in range(1, 4) for j in range(11)}:
        raise ValueError("expected stations 0 to 10 once each on mounts 1 to 3")
    errors = [max(seen[m, j][0] for m in range(1, 4)) for j in range(11)]
    means = [mean(seen[m, j][1][r] for j in range(11))
             for m in range(1, 4) for r in range(3)]
    mounts = [mean(means[i:i+3]) for i in (0, 3, 6)]
    return dict(max_error_by_station=errors, aligned=max(errors) <= 5,
                max_reader_gap=max(max(w)-min(w) for _, w in seen.values()),
                range_um=max(means)-min(means), repeatable=max(means)-min(means) <= 15,
                mount_means=mounts, W=mean(means), R=mounts[0]-mounts[1])


def main(paths):
    if len(paths) not in (1, 2):
        raise SystemExit("Usage: python remount.py before.csv [after.csv]")
    results = []
    for path in paths:
        try:
            with Path(path).open(encoding="utf-8-sig", newline="") as f:
                result = measure(csv.DictReader(f))
        except (ValueError, KeyError, TypeError) as error:
            raise SystemExit(f"{path}: unverified, {error}") from error
        print(path, result)
        results.append(result)
    if len(results) == 2:
        if all(x["aligned"] for x in results):
            delta = results[0]["W"] - results[1]["W"]
            print("Descriptive delta and magnitude (um):", delta, abs(delta))
        else:
            print("Alignment failed. Exclude from the aligned comparison.")
    print("Check identity, timing, damage and clearance separately.")


if __name__ == "__main__":
    main(sys.argv[1:])
