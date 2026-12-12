"""Is a nominal cutting speed a common rotational reference? Offline ExtraDrey audit."""
import argparse
from collections import Counter, defaultdict
from io import BytesIO
import json
from math import fsum, isfinite, pi
from pathlib import Path
from statistics import mean
from xml.etree import ElementTree
from zipfile import ZipFile

from extradrey_coverage import read_rows
from extradrey_time_baseline import predict_group


def diameters(data):
    # Optional, strictly numerical material diameters from I. Avoid inferring
    # a local cutting diameter from this field without a closure check.
    with ZipFile(BytesIO(data)) as book:
        rows = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
    output = {}
    for row in rows.findall(".//{*}row"):
        cells = {c.attrib["r"].rstrip("0123456789"): c for c in row.findall("{*}c")}
        if "A" not in cells or "I" not in cells:
            continue
        name = "".join(t.text or "" for t in cells["A"].findall(".//{*}t")).strip()
        cell = cells["I"]
        if cell.get("t", "n") == "n" and cell.find("{*}f") is None and cell.findtext("{*}v"):
            value = float(cell.findtext("{*}v"))
            if isfinite(value) and value > 0:
                output[name] = value
    return output


def speed_models(train, test):
    # Weighted least squares with intercept, equal total weight per training parent.
    counts = Counter(r["M"] for r in train)
    weights = [1 / counts[r["M"]] for r in train]

    def dot(x, y):
        return fsum(w * a * b for w, a, b in zip(weights, x, y, strict=True))

    def centered(col):
        values = [r[col] for r in train]
        center = dot(values, [1] * len(train)) / fsum(weights)
        return center, [v - center for v in values]

    mt, t = centered("R")
    mn, n = centered("V")
    my, y = centered("AG")
    tt, nn, tn = dot(t, t), dot(n, n), dot(t, n)
    ty, ny = dot(t, y), dot(n, y)

    def error(b_t, b_n):
        return mean(abs(max(0, my + b_t * (r["R"] - mt) + b_n * (r["V"] - mn))
                        - r["AG"]) for r in test) / 1000

    det = tt * nn - tn * tn
    rpm = error(0, ny / nn) if nn else None
    both = None
    if det > 1e-10 * tt * nn:
        both = error((ty * nn - ny * tn) / det, (ny * tt - ty * tn) / det)
    return {"rpm": rpm, "time_ols": error(ty / tt, 0) if tt else None, "time_rpm": both}


def cohort(rows, diameter):
    groups = defaultdict(list)
    for r in rows:
        groups[r["M"], r["N"]].append(r)
    edges = {}
    for (parent, edge), visits in sorted(groups.items()):
        speeds = [r["V"] for r in visits]
        material = [diameter[r["A"]] for r in visits if r["A"] in diameter]
        closure = [abs(pi * diameter[r["A"]] * r["V"] / 1000 - r["T"]) / r["T"]
                   for r in visits if r["A"] in diameter]
        spread = max(speeds) - min(speeds)
        edges[f"{parent}/{edge}"] = {
            "rows": len(visits), "rpm": [min(speeds), max(speeds)],
            "one_x_span_hz": spread / 60, "bins_4s": spread / 15, "bins_1s": spread / 60,
            "diameters_available": len(material),
            "material_mm": [min(material), max(material)] if material else None,
            "max_relative_kinematic_discrepancy": max(closure, default=None),
        }
    scores = {}
    for parent in sorted({r["M"] for r in rows}):
        test = [r for r in rows if r["M"] == parent]
        train = [r for r in rows if r["M"] != parent]
        median, time = predict_group(train, test)
        scores[parent] = {"rows": len(test), "median": median, "time": time,
                          **speed_models(train, test)}
    macro = {}
    for k in ("median", "time", "rpm", "time_ols", "time_rpm"):
        values = [v[k] for v in scores.values()]
        macro[k] = mean(values) if None not in values else None
    return {"edges": edges, "mae_mm": scores, "macro_mm": macro}


def audit(data):
    rows = list(read_rows(BytesIO(data)))
    if len(rows) != 687 or len({r["A"] for r in rows}) != 687:
        raise ValueError("Unexpected release inventory")
    cell = [r for r in rows if r.get("AG", 0) > 0
            and (r["G"], r["S"], r["U"], r["T"]) == ("C45", 1.6, 0.25, 230)]
    matched = [r for r in cell if (r["F"], r["L"]) == ("SE005", "C2839")]
    if (len(cell), len(matched)) != (147, 49):
        raise ValueError("Unexpected scored coverage")
    if any(not all(isfinite(r[k]) and r[k] > 0 for k in ("V", "X", "AG", "R"))
           or abs(60 * r["Y"] / (r["V"] * r["X"]) - r["U"]) > 1e-9 for r in cell):
        raise ValueError("Check units, feed, duration and recorded speed")
    diameter = diameters(data)
    return {"matched": cohort(matched, diameter), "overall": cohort(cell, diameter)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("workbook", type=Path)
    print(json.dumps(audit(cli.parse_args().workbook.read_bytes()), indent=2, allow_nan=False))
