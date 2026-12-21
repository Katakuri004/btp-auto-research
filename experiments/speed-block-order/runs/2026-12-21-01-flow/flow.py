"""Exact speed-block flows and a transfer check on the pinned public turning workbook."""
import csv
import math
from pathlib import Path
import sys
from itertools import product
from statistics import fmean

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "knowledge" / "reviews"))
from extradrey_coverage import read_rows

REF = 0.15  # mm
SHAPES = (0.0, -0.5, -0.25, 0.25, 0.5, 0.75, 1.0)
SPEEDS = (130, 300)
EDGES = (("CT011_4", "CT012_1"), ("CT014_4", "CT015_1"))
SIZES = ((21, 36), (6, 7))
METHODS = ("hold", "add", "shared", "free", "kernel", "hybrid")


def rate(g, r):
    # dW/dx = a + b W, W in mm and nominal travel x in km.
    return r * (1 - g), r * g / REF


def length_factor(b, x):
    return x if b == 0 else math.expm1(b * x) / b


def step(w, law, x):
    a, b = law
    return w + (a + b * w) * length_factor(b, x)


def reverse(w, low, high, x, y):
    lh = step(step(w, low, x), high, y)
    hl = step(step(w, high, y), low, x)
    a, b = low
    c, d = high
    exact = (a * d - c * b) * length_factor(b, x) * length_factor(d, y)
    assert abs(lh - hl - exact) < 1e-12
    return lh, hl, exact


def screen():
    lengths = [(x, x) for x in (0.5, 1, 1.5, 2, 2.5)] + [(0, 1), (1, 0), (1, 2), (2, 1)]
    for w, (x, y), g, h, rh in product((0.10, 0.15), lengths, SHAPES, SHAPES, (0.01825, 0.012)):
        low, high = rate(g, 0.012), rate(h, rh)
        lh, hl, delta = reverse(w, low, high, x, y)
        valid = max(lh, hl) <= 0.30
        if g == h or x * y == 0:
            assert abs(delta) < 1e-12
        else:
            assert (h - g) * delta > 0
        # At the mean cutting diameter, ideal removed volume (cm^3) = 1000 f ap x_km.
        yield [w, x, y, g, h, rh, 1000*x/300 + 1000*y/400, 100*(x+y),
               lh, hl, delta, int(valid)] + [int(valid and 1000*abs(delta) > m+1e-6)
                                            for m in (2, 5, 10, 20)]


def load(path):
    with path.open("rb") as source:
        rows = list(read_rows(source))
    assert len({r["A"] for r in rows}) == len(rows) == 687
    data = {}
    for k, i in product(range(2), repeat=2):
        edge = EDGES[k][i]
        group = sorted((r for r in rows if r["N"] == edge), key=lambda r: r["Q"])
        assert len(group) == SIZES[k][i]
        for j, r in enumerate(group):
            assert tuple(r[z] for z in ("G", "U", "S", "F", "L", "K", "T", "M")) == (
                "C45", 0.25, 1.6, "SE004", "C2839", "CNMG160608-MM5", SPEEDS[k], edge.split("_")[0])
            assert (r["Q"], r["R"]) == (30*j, 30*(j+1)) and 0 < r["AG"] < 350
        # Distance since a single observed calibration width. Q and R give identical differences.
        data[edge] = (np.array([(r["R"] - group[0]["R"])*SPEEDS[k]/60000 for r in group]),
                      np.array([r["AG"]/1000 for r in group]))
    return data


def predict(x, w, law):
    return np.array([step(w, law, t) for t in x])


def fit(x, y, g):
    # Straight line fit in the monotone wear coordinate, anchored at the first reading.
    z = y - y[0]
    if g:
        z = (REF/g) * np.log1p((g/REF)*z / (1 + g*(y[0]/REF - 1)))
    r = max(0.0, float(x @ z / (x @ x)))
    law = rate(g, r)
    mse = float(np.mean((y[1:] - predict(x[1:], y[0], law))**2))
    return r, mse, law


def kernel(x, y):
    # Gaussian kernel projected to zero at the calibration point.
    def radial(d):
        return np.exp(-0.5*(d/0.5)**2)
    return radial(x[:, None]-y) - radial(x[:, None]) - radial(y) + 1


def correction(x, error, test):
    weights = np.linalg.solve(kernel(x, x) + 0.1*np.eye(len(x)), error)
    return kernel(test, x) @ weights


def benchmark(data):
    models, scores, orders = [], [], []
    for i, j in product(range(2), repeat=2):
        train = [EDGES[0][i], EDGES[1][j]]
        test = [EDGES[0][1-i], EDGES[1][1-j]]
        fold = str(i) + "-" + str(j)
        curves = [{g: fit(*data[name], g) for g in SHAPES} for name in train]
        shared = min(SHAPES, key=lambda g: sum(tab[g][1] for tab in curves))
        best = [min(SHAPES, key=lambda g: tab[g][1]) for tab in curves]
        for k, tab in enumerate(curves):
            x, y = data[train[k]]
            u, v = data[test[k]]
            for g, (r, mse, law) in tab.items():
                models.append([fold, train[k], g, r, math.sqrt(mse), int(g == shared), int(g == best[k])])
            u, v = u[1:], v[1:]
            anchor = data[test[k]][1][0]
            for name, g in zip(METHODS, (None, 0, shared, best[k], None, best[k]), strict=True):
                law = (0, 0) if g is None else tab[g][2]
                pred = predict(u, anchor, law)
                if name in ("kernel", "hybrid"):
                    residual = y[1:] - predict(x[1:], y[0], law)
                    pred += correction(x[1:], residual, u)
                assert np.all(np.isfinite(pred))
                scores.append([fold, train[k], test[k], SPEEDS[k], name, len(v), int(sum(u>x[-1])),
                               float(np.mean(abs(v-pred))), float(pred[-1]-v[-1]),
                               int(sum(np.diff(np.r_[anchor, pred]) < -1e-12)),
                               int(sum((pred <= 0) | (pred > 0.35)))])
        lower = max(min(data[n][1]) for n in train)
        upper = min(max(data[n][1]) for n in train)
        for g, h, length in product(SHAPES, SHAPES, (0.01, 0.05, 0.1)):
            low, high = curves[0][g], curves[1][h]
            near = all(math.sqrt(t[c][1]) <= math.sqrt(t[b][1]) + 0.005 + 1e-12
                       for t, b, c in zip(curves, best, (g, h), strict=True))
            lh, hl, delta = reverse(lower, low[2], high[2], length, length)
            supported = max(lh, hl) <= upper and lower < upper
            orders.append([fold, length, g, h, int([g, h] == best), int(near), lower, upper,
                           lh, hl, delta, int(supported)])
    return models, scores, orders


def save(folder, file, header, rows):
    with (folder / file).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)
    print(file, len(rows))


def main(workbook, out):
    data = load(workbook)
    models, scores, orders = benchmark(data)
    save(out, "screen.csv", "start_mm L_km H_km g_L g_H r_H_mm_km time_min volume_cm3 LH_mm HL_mm "
         "gap_mm in_range gt2 gt5 gt10 gt20", list(screen()))
    save(out, "fits.csv", "fold training g r_mm_km rmse_mm shared_best free_best", models)
    save(out, "held.csv", "fold train_at_speed test speed model n beyond_train mae_mm last_error_mm "
         "decreases out_of_band", scores)
    save(out, "reversals.csv", "fold km_each g_L g_H free_best near lower_mm upper_mm LH_mm HL_mm "
         "gap_mm supported", orders)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
