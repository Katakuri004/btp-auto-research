"""Estimate a tool-held-out time baseline from public ExtraDrey documentation."""

import argparse
from collections import Counter
from math import fsum
from pathlib import Path
from urllib.request import urlopen

from extradrey_coverage import WORKBOOK_URL, parents, read_rows


def predict_group(train, test):
    counts = Counter(row["M"] for row in train)
    weighted = [(row["R"], row["AG"] / 1000, 1 / counts[row["M"]]) for row in train]
    total_weight = fsum(weight for _, _, weight in weighted)
    mean_time = fsum(time * weight for time, _, weight in weighted) / total_weight
    mean_wear = fsum(wear * weight for _, wear, weight in weighted) / total_weight
    variance = fsum(weight * (time - mean_time) ** 2 for time, _, weight in weighted)
    covariance = fsum(weight * (time - mean_time) * (wear - mean_wear)
                      for time, wear, weight in weighted)
    slope = max(0, covariance / variance) if variance else 0
    cumulative = 0
    for _, median, weight in sorted(weighted, key=lambda row: row[1]):
        cumulative += weight
        if cumulative >= 0.5 * total_weight:
            break
    mae_median = fsum(abs(row["AG"] / 1000 - median) for row in test) / len(test)
    mae_line = fsum(abs(row["AG"] / 1000 - max(0, mean_wear + slope * (row["R"] - mean_time)))
                   for row in test) / len(test)
    return mae_median, mae_line


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--workbook", type=Path, help="Local copy of the pinned public workbook")
    args = cli.parse_args()
    stream = args.workbook.open("rb") if args.workbook else urlopen(WORKBOOK_URL, timeout=30)
    with stream:
        rows = [row for row in read_rows(stream)
                if ("AG" in row and row["AG"] > 0
                    and (row["G"], row["S"], row["U"], row["T"]) == ("C45", 1.6, 0.25, 230))]

    groups = {
        "nominal single-speed cell": rows,
        "SE005 setup / C2839 batch": [r for r in rows if (r["F"], r["L"]) == ("SE005", "C2839")],
    }
    for name, cohort in groups.items():
        tool_ids = sorted(parents(cohort))
        assert len(tool_ids) > 1
        scores = []
        print(name)
        print("Parent tool | Rows scored | Training median MAE (mm) | Time line MAE (mm)")
        for tool in tool_ids:
            train = [row for row in cohort if row["M"] != tool]
            test = [row for row in cohort if row["M"] == tool]
            assert all(row["M"] != tool for row in train)
            median, line = predict_group(train, test)
            scores.append((median, line))
            print(f"{tool} | {len(test)} | {median:.5f} | {line:.5f}")
        print(f"Macro MAE | {len(cohort)} | {fsum(s[0] for s in scores)/len(scores):.5f} "
              f"| {fsum(s[1] for s in scores)/len(scores):.5f}")


if __name__ == "__main__":
    main()
