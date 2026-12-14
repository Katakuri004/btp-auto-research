"""Finite equal-reading comparison on normalized synthetic flank profiles."""
import argparse
import csv
from fractions import Fraction
from itertools import product
from pathlib import Path


# Lateral positions in thousandths of a fixed zone. Widths in micrometres.
CENTRES = range(1001)
PITCH = 200
OFFSETS = {"repeat": (100, 100), "stagger": (50, 150), "one_side": (100, 180)}
SHIFTS = (-10, 0, 10)
HEIGHT = 60
ERROR = 2


def grids(name, u, v):
    a, b = OFFSETS[name]
    points = [(a + i + u, b + i + v) for i in range(0, 1000, PITCH)]
    assert len(points) == 5 and all(0 <= x <= 1000 for pair in points for x in pair)
    return points


def surface(h, p):
    """Return height lookup and true mean excess, scaled by 6000 * h**p."""
    scale = 6000 * h**p
    bump = [HEIGHT * 6000 * max(0, h**p - d**p) for d in CENTRES]

    def area(s):
        # Integral from the peak to the closer of the support limit or zone end.
        t = min(h, s)
        return HEIGHT * (6 * t * h**p - (6 // (p+1)) * t**(p+1))

    mean = [area(c) + area(1000-c) for c in CENTRES]
    assert mean[500] * (p+1) * 1000 == 2*h*HEIGHT*p*scale
    assert mean[0] == mean[-1] == mean[500] // 2
    return scale, bump, mean


def profile(name, u, v, h, p, signal):
    scale, bump, mean = signal
    pairs = grids(name, u, v)
    deficits, errors = [], []
    for c in CENTRES:
        levels = [bump[abs(x-c)] for pair in pairs for x in pair]
        assert sum(levels) % 10 == 0
        if name == "repeat":
            peak = max((a+b)//2 for a, b in zip(levels[::2], levels[1::2]))
        else:
            peak = max(levels)
        deficits.append(HEIGHT*scale - peak)
        errors.append(sum(levels)//10 - mean[c])
    worst = max(deficits)
    # Taking every reading at -ERROR attains the negative extreme simultaneously.
    assert min(deficits) >= 0 and worst <= HEIGHT*scale
    return dict(design=name, shift1=u, shift2=v, halfwidth=h, power=p,
                peak_miss_um=Fraction(worst, scale)+ERROR,
                worst_c=deficits.index(worst),
                left_miss_um=Fraction(deficits[0], scale)+ERROR,
                right_miss_um=Fraction(deficits[-1], scale)+ERROR,
                mean_low_um=Fraction(min(errors), scale)-ERROR,
                mean_high_um=Fraction(max(errors), scale)+ERROR)


def flat(name):
    # Endpoints of the bounded noise cube also yield a separate two-point toy law.
    maxima, spreads = [], []
    for signs in product((-ERROR, ERROR), repeat=10):
        values = [(a+b)//2 for a, b in zip(signs[::2], signs[1::2])] if name == "repeat" else signs
        maxima.append(max(values))
        spreads.append(max(values) - Fraction(sum(signs), 10))
    assert min(maxima) == -ERROR and max(maxima) == ERROR
    assert len(maxima) == 1024
    return dict(design=name, max_above_true_um=max(maxima),
                max_above_mean_um=max(spreads), mean_max_um=Fraction(sum(maxima), 1024),
                cases_at_upper=maxima.count(ERROR), total=len(maxima))


def summary(rows, name, h, p):
    group = [r for r in rows if (r["design"], r["halfwidth"], r["power"]) == (name, h, p)]
    assert len(group) == 9
    miss = max(r["peak_miss_um"] for r in group)
    low = min(r["mean_low_um"] for r in group)
    high = max(r["mean_high_um"] for r in group)
    return dict(design=name, halfwidth=h, power=p, worst_miss_um=miss,
                mean_low_um=low, mean_high_um=high)


def write(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def run(out):
    if any((out / f).exists() for f in ("cases.csv", "flat.csv", "bounds.csv")):
        raise FileExistsError("Use a fresh output directory")
    rows, bounds = [], []
    for h, p in product((40, 100, 150, 350), (1, 2)):
        signal = surface(h, p)
        for name, u, v in product(OFFSETS, SHIFTS, SHIFTS):
            rows.append(profile(name, u, v, h, p, signal))
        for name in OFFSETS:
            bounds.append(summary(rows, name, h, p))
    assert len(rows) == 216 and len(bounds) == 24
    controls = [flat(name) for name in OFFSETS]
    out.mkdir(exist_ok=True, parents=True)
    for file, table in (("cases.csv", rows), ("flat.csv", controls), ("bounds.csv", bounds)):
        write(out / file, table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    run(parser.parse_args().out)
