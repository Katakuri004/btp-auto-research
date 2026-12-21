"""Constructed force histories and exact feasible width intervals for q-0008.

The two-channel panel is a separate constant-partition calibration exercise.
All forces and response factors are dimensioned examples, not fitted inputs.
"""
import csv
from itertools import product
from math import isclose, sqrt
from pathlib import Path
import sys

K = 1e-6
H = 15_000.0  # N/mm^2
C = 2.0 * 0.10 / 2  # mm, edge length times wedge slope divided by two
R0 = 0.25
PROFILES = {"flat": (100, 100, 100, 100), "step": (80, 100, 120, 100)}
STARTS = (0.05, 0.15)
LENGTHS = (0, 250, 500, 1000, 2000)  # m
LIMIT = 5.0  # illustrative absolute error budget in micrometres
GUARD = 1e-6  # micrometres


def near(a, b):
    return isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)


def evolve(start, distance, forces, fractions):
    """Piecewise constant pressure resultant, equal travel in each quarter."""
    flank = [f * r for f, r in zip(forces, fractions, strict=True)]
    chip = [f - n for f, n in zip(forces, flank, strict=True)]
    for a, b, total in zip(chip, flank, forces, strict=True):
        assert a >= 0 and b >= 0 and near(a + b, total)
    # Reconstruct the same load from exact chip subtraction as a unit check.
    step = 1000 * distance / len(forces)
    dose = step * sum(flank)
    vol = K * dose / H
    w = sqrt(start**2 + vol / C)
    alt = sqrt(start**2 + sum(K * (f - a) * step / (C * H)
                               for f, a in zip(forces, chip, strict=True)))
    assert near(w, alt) and near(C * (w**2 - start**2), vol)
    assert start - 1e-12 <= w <= 0.30 and (distance or near(w, start))
    return dose, vol, w


def bounds(lo, hi):
    radius = (hi - lo) * 500
    return {"lo_mm": lo, "hi_mm": hi, "span_um": radius * 2,
            "radius_um": radius, "above_5": int(radius > LIMIT + GUARD)}


def single():
    for name, start, dist in product(PROFILES, STARTS, LENGTHS):
        forces = PROFILES[name]
        reference = evolve(start, dist, forces, [R0] * 4)[2]
        for mode, delta in (("unknown", 0.15), ("known", 0.0), ("subtract", 0.0),
                            ("drift", 0.025), ("drift", 0.05), ("drift", 0.10),
                            ("drift", 0.15)):
            spread = [delta * i / 3 if mode == "drift" else delta for i in range(4)]
            low = [R0 - s for s in spread]
            high = [R0 + s for s in spread]
            if mode == "subtract":
                low = high = [(f - 0.75 * f) / f for f in forces]
            if mode == "drift":
                assert low[0] == high[0] == R0
            dl, vl, wl = evolve(start, dist, forces, low)
            dh, vh, wh = evolve(start, dist, forces, high)
            assert wl <= reference + 1e-12 and wh >= reference - 1e-12
            if not delta:
                assert near(wl, wh) and near(wh, reference)
            yield {"profile": name, "start_mm": start, "travel_m": dist,
                   "mode": mode, "delta": delta, "dose_lo_Nmm": dl,
                   "dose_hi_Nmm": dh, "volume_lo_mm3": vl, "volume_hi_mm3": vh,
                   "nominal_mm": reference, **bounds(wl, wh)}


def feasible(g, dg, dh, error):
    """Intersect |g (r-r0)| <= error + dg (1-r) + dh r with physical bounds."""
    lo, hi = 0.10, 0.40
    for sign in (-1, 1):
        m = sign * g + dg - dh
        b = error + dg + sign * g * R0
        if abs(m) <= 1e-14:
            assert b >= -1e-14
        elif m > 0:
            hi = min(hi, b / m)
        else:
            lo = max(lo, b / m)
    assert lo <= R0 + 1e-12 and hi >= R0 - 1e-12
    for r in (lo, hi):
        assert abs(g * (r - R0)) <= error + dg * (1 - r) + dh * r + 1e-12
    if g == 0:
        assert near(lo, 0.10) and near(hi, 0.40)
    elif not (dg or dh or error):
        assert near(lo, R0) and near(hi, R0)
    return lo, hi


def paired():
    # A measured perfectly. One simultaneous, non-damaging proxy B at fixed wear.
    # g is the fractional chip response change, not a programmed speed change.
    for start, g, dg, dh, error in product(
            STARTS, (-0.20, -0.10, -0.05, -0.02, 0, 0.02, 0.05, 0.10, 0.20),
            (0, 0.005, 0.01, 0.02), (0, 0.01, 0.05), (0, 0.002, 0.005, 0.01, 0.02)):
        lo, hi = feasible(g, dg, dh, error)
        wl, wh = [evolve(start, 1000, PROFILES["flat"], [r] * 4)[2] for r in (lo, hi)]
        yield {"start_mm": start, "g": g, "dg": dg, "dh": dh, "error": error,
               "B_over_A": 1 + g * (1 - R0), "r_lo": lo, "r_hi": hi, **bounds(wl, wh)}


def export(path, rows, count):
    rows = list(rows)
    assert len(rows) == count
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: format(v, ".15g") if isinstance(v, float) else v
                             for k, v in row.items()})


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    target = Path(sys.argv[1])
    export(target / "histories.csv", single(), 140)
    export(target / "response.csv", paired(), 1080)
