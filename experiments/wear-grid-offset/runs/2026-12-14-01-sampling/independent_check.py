"""Audit q-0003 from the frozen specifications using the adjacent CSV and JSON files."""
import csv
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
STARTS = {"repeat": (100, 100), "stagger": (50, 150), "one_side": (100, 180)}
SHIFTS = (-10, 0, 10)


def check_csv(name, expected):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.reader(stream))[1:]
    actual = [(design, *map(F, numbers)) for design, *numbers in rows]
    assert len(actual) == len(expected), name
    for saved, calculated in zip(sorted(actual), sorted(expected)):
        assert saved == calculated, (name, saved, calculated)


def reference(h, p):
    # Work in deficits below 160 µm. Index j is twice the distance from the peak.
    scale = (2 * h) ** p
    loss = [60 * min(scale, j**p) for j in range(2001)]
    # Simpson panels of unit length are exact since all knots are integers.
    area = [0]
    for j in range(0, 2000, 2):
        area.append(area[-1] + loss[j] + 4 * loss[j + 1] + loss[j + 2])
    means = [F(a + b, 6000 * scale) for a, b in zip(area, reversed(area))]
    assert 2 * (60 - means[0]) == 60 - means[500] and means[0] == means[-1]
    return scale, loss[::2], means


def evaluate(design, u, v, ref):
    scale, loss, true_deficit = ref
    first, second = STARTS[design]
    xs = [x + shift for start, shift in ((first, u), (second, v)) for x in range(start, 1000, 200)]
    assert len(xs) == 10 and 0 <= min(xs) <= max(xs) <= 1000
    if design == "stagger" and u == v:
        assert sorted(xs) == list(range(50 + u, 1000, 100))

    misses, errors = [], []
    for c, target in enumerate(true_deficit):
        sampled = [loss[abs(c - x)] for x in xs]
        errors.append(target - F(sum(sampled), 10 * scale))
        if design == "repeat":
            misses.append(min(sampled[i] + sampled[i + 5] for i in range(5)))
        else:
            misses.append(2 * min(sampled))

    def adverse(value):
        return 2 + F(value, 2 * scale)

    if u == v == 0 and design != "one_side":
        assert misses == misses[::-1] and errors == errors[::-1]
    worst = max(misses)
    return (adverse(worst), misses.index(worst), adverse(misses[0]), adverse(misses[-1]),
            min(errors) - 2, max(errors) + 2)


def flat(design):
    # One group is a single reading or a station pair. Only all-negative signs
    # give -2. Any group with all positives gives +2. Remaining cases give 0.
    size = 2 if design == "repeat" else 1
    total = 2**10
    upper = total - (2**size - 1)**(10 // size)
    # The greatest contrast has one high group and all others low.
    contrast = 4 * (1 - F(size, 10))
    expected = 2, contrast, F(2 * (upper - 1), total), upper, total

    def score(readings):
        peak = max(sum(readings[i::(10 // size)]) for i in range(10 // size))
        return F(peak, size) - 100, F(peak, size) - F(sum(readings), 10)

    assert score([100] * 10) == (0, 0)
    scores = [score([102 if mask & (1 << i) else 98 for i in range(10)]) for mask in range(total)]
    maxima, spreads = zip(*scores)
    assert (max(maxima), max(spreads), sum(maxima) / total, maxima.count(2), len(scores)) == expected
    return expected


def verify():
    cases, bounds, gains, mean_errors = [], {}, [], []
    for h, p in product((40, 100, 150, 350), (1, 2)):
        ref = reference(h, p)
        for design, starts in STARTS.items():
            rows = {(u, v): evaluate(design, u, v, ref) for u, v in product(SHIFTS, repeat=2)}
            cases.extend((design, u, v, h, p, *row) for (u, v), row in rows.items())
            miss, _, _, _, low, high = zip(*rows.values())
            bounds[design, h, p] = max(miss), min(low), max(high)
            # Independent covering radius and left-boundary witness for each layout.
            xs = sorted({x for start in starts for x in range(start, 1000, 200)})
            radius = max(xs[0], 1000 - xs[-1], max(F(b - a, 2) for a, b in zip(xs, xs[1:])))
            assert rows[0, 0][0] == 2 + 60 * min(1, F(radius, h)**p)
            assert max(miss) == rows[10, 10][2] == 2 + 60 * min(1, F(radius + 10, h)**p)
        repeated = bounds["repeat", h, p][0]
        staggered, lo, hi = bounds["stagger", h, p]
        assert bounds["one_side", h, p][0] == repeated
        gain = repeated - staggered
        error = max(abs(lo), abs(hi))
        print(f"h={h} p={p} gain={gain} um, stagger mean error [{lo}, {hi}] um")
        if h in (100, 150):
            gains.append(gain)
            mean_errors.append(error)
        elif h == 40:
            assert repeated == staggered == 62 and error > 5
        else:
            assert gain < 10

    controls = {name: flat(name) for name in STARTS}
    check_csv("cases.csv", cases)
    check_csv("bounds.csv", [(*k, *v) for k, v in bounds.items()])
    check_csv("flat.csv", [(k, *v) for k, v in controls.items()])
    over_true, over_mean, _, upper, _ = controls["stagger"]
    assert len(gains) == 4 and min(gains) >= 10 and max(mean_errors) <= 5
    assert over_true <= 2 and over_mean <= 4
    result = json.loads((HERE / "result.json").read_text(encoding="utf-8"), parse_float=F)
    metrics = {m["name"]: (m["value"], m["unit"]) for m in result["metrics"]}
    assert len(metrics) == len(result["metrics"])
    assert metrics == {
        "minimum_primary_gain": (min(gains) / 1000, "mm"),
        "maximum_primary_gain": (max(gains) / 1000, "mm"),
        "max_absolute_primary_stagger_mean_error": (max(mean_errors) / 1000, "mm"),
        "stagger_flat_excess_truth": (F(over_true, 1000), "mm"),
        "stagger_flat_excess_mean": (over_mean / 1000, "mm"),
        "stagger_upper_flat_count": (upper, "sign combinations"),
        "repeat_upper_flat_count": (controls["repeat"][3], "sign combinations"),
        "narrow_stagger_worst_miss": (bounds["stagger", 40, 1][0] / 1000, "mm"),
    }
    assert (result["outcome"], result["decision"], result["ready"]) == ("positive", "advance", False)
    print(f"Verified {len(cases)} cases, {len(bounds)} bounds, {len(controls)} flat controls and {len(metrics)} metrics.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without Python optimization so checks are active.")
    verify()
