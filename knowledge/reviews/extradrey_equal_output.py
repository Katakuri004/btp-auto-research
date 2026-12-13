"""Compare additional maximum flank wear over a common stock interval, offline."""
import argparse
from bisect import bisect_left
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from math import isfinite, pi
from pathlib import Path
from statistics import mean

from extradrey_coverage import read_rows
from extradrey_rotation import diameters


LOW = ("CT011_4", "CT012_1")
HIGH = ("CT014_4", "CT015_1")
COUNTS = dict(zip(LOW + HIGH, [21, 36, 6, 7], strict=True))
TARGETS = (120, 300)  # cm³
V_TOL = 1e-9
W_TOL = 1e-10
STRESS = 0.005  # mm per width, illustrative only


def trajectories(data):
    rows = list(read_rows(BytesIO(data)))  # checks SHA-256
    if len(rows) != 687 or len({r["A"] for r in rows}) != 687:
        raise ValueError("Unexpected workbook keys")
    diameter = diameters(data)
    batch = ("C45", 0.25, 1.6, "SE004", "C2839", "CNMG160608-MM5")
    cell = [r for r in rows if r["T"] in (130, 300)
            and tuple(r[k] for k in ("G", "U", "S", "F", "L", "K")) == batch]
    if Counter(r["N"] for r in cell) != COUNTS:
        raise ValueError("Changed cohort")
    for edge in COUNTS:
        history = sorted((r for r in rows if r["N"] == edge), key=lambda r: r["Q"])
        if len(history) != COUNTS[edge]:
            raise ValueError("Incomplete edge in cohort")
        for i, r in enumerate(history):
            if (r["M"] != edge.split("_")[0] or r["T"] != (130 if edge in LOW else 300)
                    or (r["Q"], r["R"], r["X"]) != (30*i, 30*i + 30, 30)
                    or not all(isfinite(r[k]) and r[k] > 0 for k in ("AG", "V", "Y"))):
                raise ValueError("Parent, interval or measurement mismatch")
            d = diameter[r["A"]]
            if (d <= 2*r["S"] or abs(1000*r["T"]/(pi*(d - 2*r["S"])) - r["V"]) > 1e-6
                    or abs(60*r["Y"]/(r["V"]*r["X"]) - r["U"]) > 1e-9):
                raise ValueError("Diameter, spindle speed or travel mismatch")
            r["shell"] = pi*r["S"]*(d - r["S"])*r["Y"]/1000
        yield edge, history


def sample(xs, ys, target):
    """Return point, lower and upper (mm) under local no overshoot."""
    for x, y in zip(xs, ys, strict=True):
        if abs(x - target) <= V_TOL:
            return [y, y, y]
    j = bisect_left(xs, target)
    if not 0 < j < len(xs):
        raise ValueError("No support for checkpoint")
    a, b = ys[j-1:j+1]
    t = (target - xs[j-1]) / (xs[j] - xs[j-1])
    return [a + t*(b-a), min(a, b), max(a, b)]


def difference(a, b):
    return [a[0] - b[0], a[1] - b[2], a[2] - b[1]]


def wear(history, method, clock):
    coords, widths = [], []
    cumulative = 0.0
    for r in history:
        start = cumulative
        cumulative += r["shell"]
        shell = cumulative if clock == "R" else start
        nominal = r[clock]*r["T"]*r["U"]*r["S"]/60
        coords.append(nominal if method == "nominal" else shell)
        widths.append(r["AG"]/1000)
    first, last = [sample(coords, widths, t) for t in TARGETS]
    return {"early": first, "late": last, "growth": difference(last, first)}


def describe(triples):
    return {"mean": mean(x[0] for x in triples),
            "min_point": min(x[0] for x in triples), "max_point": max(x[0] for x in triples),
            "lower": min(x[1] for x in triples), "upper": max(x[2] for x in triples)}


def classify(summary, margin):
    if summary["lower"] > margin + W_TOL:
        return "positive"
    if summary["upper"] < -margin - W_TOL:
        return "negative"
    return "inconclusive"


def analyze(data):
    panel = dict(trajectories(data))
    cases = {}
    pooled = {key: [] for key in ("early", "late", "growth")}
    for method in ("nominal", "shell"):
        for clock in ("R", "Q"):
            edges = {e: wear(h, method, clock) for e, h in panel.items()}
            pairs = {high + "-" + low: {k: difference(edges[high][k], edges[low][k])
                                       for k in pooled} for high in HIGH for low in LOW}
            summaries = {}
            for k, all_pairs in pooled.items():
                triples = [p[k] for p in pairs.values()]
                summaries[k] = describe(triples)
                all_pairs.extend(triples)
            cases[method + "_" + clock] = dict(edges=edges, pairs=pairs, summaries=summaries)
    decisions = {}
    for k, triples in pooled.items():
        bounds = describe(triples)
        margin = STRESS * (4 if k == "growth" else 2)
        decisions[k] = dict(lower=bounds["lower"], upper=bounds["upper"],
                            sign_only=classify(bounds, 0), stress_margin=margin,
                            decision=classify(bounds, margin))
    return dict(workbook_sha256=sha256(data).hexdigest(), edge_counts=COUNTS,
                targets_cm3=TARGETS, order_mm=["linear", "lower", "upper"],
                cases=cases, decisions=decisions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    print(json.dumps(analyze(parser.parse_args().workbook.read_bytes()), indent=2, allow_nan=False))
