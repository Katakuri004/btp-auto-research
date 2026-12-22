"""Recheck the registered results by vectorised visit comparisons.

CPython 3.12 and NumPy. Run this file with no arguments. No input from bands.py.
The replay uses the same seed for replication of the calculation, not new data.
"""
import csv
import json
from math import ceil, isclose, log, sqrt
from pathlib import Path
from random import Random

import numpy as np

ROOT = Path(__file__).resolve().parent
R = 2**16
NS = (6, 8, 9, 18, 19, 39)
D = np.array([-20, -10, -5, 0, 5, 10, 20])
K = [ceil(.9 * (n + 1)) for n in NS]
assert K == [7, 9, 9, 18, 18, 36]
EPS = sqrt(log(11800) / (2 * R))
BATCH = 512


def replay():
    # One stream in campaign-major order. Form actual reference widths before
    # applying bands at each visit. Partition rather than sort the radii.
    rng = Random(2026122209)
    j = np.arange(1, 9)
    forecast = 40 + j * 25
    bits = np.zeros((R, 6, 7), bool)
    radius = np.full((R, 6), np.inf)
    pooled = np.empty(R)
    covered = np.zeros((R, 8), bool)
    for i in range(0, R, BATCH):
        batch = slice(i, i + BATCH)
        count = BATCH * 40 * 9
        seq = np.fromiter((rng.random() for _ in range(count)), float, count=count)
        draws = seq.reshape(BATCH, 40, 9) - .5
        deviations = draws[:, :, 0:1] * 30 + draws[:, :, 1:] * 12
        ref = forecast + deviations[:, -1:, :] + D[:, None] * j / 8
        assert ref.min() > 0 and ref.max() < 300 and (np.diff(ref, axis=2) > 0).all()
        training = np.abs(deviations[:, :-1, :])
        score = training.max(axis=2)
        visits = training[:, :6, :].reshape(BATCH, 48)
        pooled[batch] = np.partition(visits, 44, axis=1)[:, 44]
        covered[batch] = np.abs(deviations[:, -1, :]) <= pooled[batch, None]
        for col, (n, k) in enumerate(zip(NS, K)):
            if k <= n:
                q = np.partition(score[:, :n], k-1, axis=1)[:, k-1]
                assert (q > 0).all() and (q <= 21).all()
                assert not np.any(q == np.abs(deviations[:, -1, :]).max(axis=1))
                radius[batch, col] = q
            half = radius[batch, col, None, None]
            inside = (ref >= forecast - half) & (ref <= forecast + half)
            bits[batch, col] = inside.all(axis=2)
    return bits, radius, pooled, covered


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def compare(row, **values):
    assert set(row) == set(values)
    for field, expected in values.items():
        if expected == "":
            assert row[field] == ""
        else:
            assert isclose(float(row[field]), expected, abs_tol=1e-8, rel_tol=0), (field, expected, row)


def verify():
    hits, radius, pooled, covered = replay()
    grid = read("coverage.csv")
    assert len(grid) == 42
    rows = {(int(x["inserts"]), int(x["terminal_shift_um"])): x for x in grid}
    primary, high = [], []
    for col, (n, k) in enumerate(zip(NS, K)):
        base = hits[:, col, 3]
        infinite = k > n
        assert abs(base.mean() - k/(n+1)) <= EPS
        for index, delta in enumerate(D):
            after = hits[:, col, index]
            change = base.astype(int) - after.astype(int)
            loss = change.mean() * 100
            margin = 200*EPS if delta and not infinite else 0
            if delta and not infinite:
                high.append(loss + margin)
                if n in (9, 19, 39) and abs(delta) == 10:
                    primary.append(loss)
            compare(rows[n, delta], inserts=n, rank=k, terminal_shift_um=delta,
                    matched_exact_pct=100*k/(n+1), unbounded_fraction=int(infinite),
                    matched_hits=base.sum(), lost=(change > 0).sum(), rescued=(change < 0).sum(),
                    shifted_hits=after.sum(), coverage_pct=after.mean()*100,
                    coverage_margin_pp=0 if infinite else 100*EPS, loss_pp=loss,
                    loss_low_pp=loss-margin, loss_high_pp=loss+margin,
                    mean_width_mm=radius[:, col].mean()/500, width_margin_mm="" if infinite else .042*EPS)
    one, = read("pooled.csv")
    full = covered.all(axis=1)
    compare(one, inserts=6, visits_per_insert=8, rank=45, visit_hits=covered.sum(),
            insert_hits=full.sum(), visit_pct=100*covered.mean(), insert_pct=100*full.mean(),
            margin_pp=100*EPS, mean_width_mm=pooled.mean()/500, width_margin_mm=.042*EPS)
    result = json.loads((ROOT / "result.json").read_text(encoding="utf-8"))
    lower = min(primary) - 200*EPS
    values = [R, len(rows), len(primary), np.isinf(radius[0]).sum()*len(D),
              min(primary), max(primary), lower, radius[:, 2].mean()/500,
              100*covered.mean(), 100*full.mean()]
    for metric, expected in zip(result["metrics"], values, strict=True):
        assert isclose(metric["value"], expected, abs_tol=1e-8, rel_tol=0), metric
    assert len(primary) == 6 and len(high) == 24 and lower > 5 and max(high) >= 2
    assert (result["outcome"], result["decision"]) == ("positive", "advance")
    print(f"Checked 42 whole-path rows, one pooled row and 10 metrics. Lower bound {lower:.6f} pp.")


if __name__ == "__main__":
    verify()
