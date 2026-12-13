"""Independent Rayleigh-Ritz audit of the order screen. Run with Python 3.12 and NumPy."""
import csv
import json
import math
from itertools import product
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import Legendre, leggauss

HERE = Path(__file__).resolve().parent
PANEL = HERE.parents[2] / "reference-speed-rpm/runs/2026-12-12-01-rotation/rotation.json"
SPRINGS = (0, 100000, 600000, 1400000)
PAIRS = list(product(SPRINGS, range(1, 49)))
TOL = 1e-6


def require(test, why):
    if not test:
        raise ValueError(why)


def ranges():
    panels = {"equal": 1.0, "wide": 12 / 22}
    edges = json.loads(PANEL.read_text(encoding="utf-8-sig"))["matched"]["edges"]
    for edge, count in (("CT017", 14), ("CT018", 15), ("CT019", 20)):
        data = edges[f"{edge}/{edge}_1"]
        require(data["rows"] == data["diameters_available"] == count, edge)
        rpm = sorted(data["rpm"])
        expected = sorted(230000 / math.pi / (d - 3.2) for d in data["material_mm"])
        require(len(rpm) == len(expected) == 2 and
                max(abs(x - y) for x, y in zip(expected, rpm)) < 1e-8, edge)
        panels[edge] = rpm[0] / rpm[1]  # Infer the diameter ratio from the RPM ratio.
    return panels


def frequencies(panels, size):
    # Curvatures are shifted Legendre polynomials in t = x/L. Integrating
    # twice from 0 enforces the clamp. Gauss quadrature is exact up to
    # degree 2*size + 3, covering every product of displacement polynomials.
    shapes = [Legendre.basis(i, domain=[0, 1]).integ(2, lbnd=0) for i in range(size)]
    t, w = leggauss(size + 2)
    weighted = np.array([p((t + 1) / 2) for p in shapes]) * np.sqrt(w / 2)
    tip = np.array([p(1) for p in shapes])
    bend = np.diag(1 / (2 * np.arange(size) + 1))
    span = 0.215
    values = {}
    for panel, r in panels.items():
        diameter = 0.022 * r
        rigidity = 200e9 * math.pi * diameter**4 / 64
        mass = 7850 * math.pi * diameter**2 / 4 * span
        for spring in SPRINGS:
            stiffness = rigidity / span**3 * bend + spring * np.outer(tip, tip)
            # Largest eigenvalue of the mass matrix in stiffness-normalized
            # coordinates is the reciprocal of the smallest squared frequency.
            u = np.linalg.solve(np.linalg.cholesky(stiffness), weighted)
            inverse = np.linalg.eigvalsh(mass * (u @ u.T))[-1]
            values[panel, spring] = 1 / (2 * math.pi * math.sqrt(inverse))
    return values


def tracks(panels, modes):
    for panel, r in panels.items():
        for spring, order in PAIRS:
            start, end = modes["equal", spring], modes[panel, spring]
            q = order * 18 / start
            right = np.array([q / r, order * 18 / r / end, q / r**2])
            require(q - 1e-12 <= right[1] <= right[2] + 1e-12, "ratio bound")
            distance = abs(np.clip(1.0, q, right) - 1.0)
            yield (panel, spring, order), [r, start, end, q, *distance]


def scores(data, band):
    def margin(p, s, k):
        fixed, moving = data[p, s, k][4:6]
        return min(fixed - band, band - moving)
    return {pair: min(margin(p, *pair) for p in ("CT017", "CT018")) for pair in PAIRS}


def audit():
    panels = ranges()
    coarse, fine = [frequencies(panels, n) for n in (8, 12)]
    refinement = max(abs(fine[k] - v) for k, v in coarse.items())
    print("Max change 8 to 12 terms (Hz)", refinement)
    require(refinement <= TOL, "basis refinement")
    model = dict(tracks(panels, fine))
    fields = "ratio initial_Hz final_Hz start_ratio fixed_min moving_min envelope_min".split()
    with (HERE / "clearance.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    table = {(x["panel"], int(x["spring_N_m"]), int(x["order"])):
             [float(x[name]) for name in fields] for x in rows}
    require(len(rows) == len(table) == 960 and table.keys() == model.keys(), "coverage")
    error = np.max([np.abs(np.subtract(v, table[k])) for k, v in model.items()], axis=0)
    print("Max absolute differences", dict(zip(fields, error.tolist())))
    require(error[0] < 1e-12 and max(error) <= TOL, "endpoint or detuning mismatch")
    print("Minimum moving detuning through order 5",
          min(v[5] for (_, _, order), v in model.items() if order <= 5))
    summary = json.loads((HERE / "summary.json").read_text(encoding="utf-8-sig"))
    require([s["band"] for s in summary] == [0.01, 0.02, 0.05], "bands")
    for report in summary:
        b = report["band"]
        a, ref = scores(model, b), scores(table, b)
        diff = max(abs(a[k] - ref[k]) for k in PAIRS)
        winners = [k for k in PAIRS if a[k] >= 0.005]
        best = max(a, key=a.get)
        print("Band, best pair, margin, max paired error, buffered", b, best, a[best], diff, winners)
        require(diff <= TOL and abs(a[best] - report["best_shared_margin"]) <= TOL, "score")
        require(best == (report["best_spring_N_m"], report["best_order"]), "best pair")
        require(winners == [tuple(x) for x in report["shared_buffered"]], "buffered pairs")
        require(all((a[k] >= limit) == (ref[k] >= limit) for k in PAIRS
                    for limit in (0, 0.005)), "paired threshold")
        hits = {k: np.array(v[4:]) <= b for k, v in model.items()}
        require(all(np.array_equal(hits[k], np.array(v[4:]) <= b) for k, v in table.items()),
                "classification")
        require(all(not moving or envelope for _, moving, envelope in hits.values()), "envelope")
        print("Nearest band edge", min((abs(d - b), k) for k, v in model.items() for d in v[4:]))
        if b == 0.02:
            value = report["best_shared_margin"]
            print("Primary sensitivity interval", value - TOL, value + TOL)
            for p in ("CT017", "CT018"):
                print(p, "best pair fixed and moving detuning", model[p, *best][4:6])
        for p in panels:
            f, m, e = np.array([hits[p, *k] for k in PAIRS]).T
            buffered = [model[p, *k][4] - b >= 0.005 and b - model[p, *k][5] >= 0.005
                        for k in PAIRS]
            counts = dict(fixed=f.sum(), moving=m.sum(), added=(m & ~f).sum(),
                          removed=(f & ~m).sum(), buffered_added=sum(buffered),
                          envelope=e.sum(), low_order_hits=m.reshape(4, 48)[:, :5].sum())
            require(counts == report["per_panel"][p], f"counts for {p} at {b}")
            if b == 0.02:
                print(p, "added by support", (m & ~f).reshape(4, 48).sum(axis=1),
                      "removed", (f & ~m).reshape(4, 48).sum(axis=1),
                      "extra envelope flags", (e & ~m).sum(), "low orders", counts["low_order_hits"])


if __name__ == "__main__":
    audit()
