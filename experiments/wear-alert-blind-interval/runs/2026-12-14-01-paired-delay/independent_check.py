"""Independent exact audit of q-0002. Run this file with Python 3.12."""
from bisect import bisect_left
import csv
from fractions import Fraction
from itertools import pairwise
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIMARY = (108, 110, 112)
LEVELS = (90, *PRIMARY, 130)
IDS = range(125)


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def forecast(model):
    # Digits in base five index the three knots. All widths use half-micrometres.
    knots = [8 * (model // place % 5 - 2) for place in (25, 5, 1)]
    values = [80 + 2 * knots[0]]
    for a, b in pairwise(knots):
        for _ in range(4):
            values.append(values[-1] + 40 + (b - a) // 2)
    return knots, values


def history(c):
    # First differences of the quadratic follow an arithmetic progression.
    values = [80]
    for i in range(8):
        values.append(values[-1] + 40 + c // 2 * (7 - 2*i))
    return values


def observe(labels, pred, threshold):
    r = bisect_left(labels, threshold)
    a = bisect_left(pred, threshold)
    alarm = None if a == len(pred) else a
    if r == len(labels):
        return alarm, "right-censored", None, None, None
    if alarm is None:
        return None, "no-alert", None, None, None
    if a < r:
        return a, "early", 0, 0, 0
    # At confirmation, linear delay is the overshoot fraction of the last step.
    extra = Fraction(labels[r] - threshold, labels[r] - labels[r-1])
    gap = a - r
    check(0 <= extra < 1, "linear crossing outside bracket")
    return a, "at-confirmation" if gap == 0 else "missed-at-confirmation", gap, gap+1, gap+extra


def audit():
    predictions = [forecast(i) for i in IDS]
    check(len({tuple(p) for _, p in predictions}) == 125, "duplicate forecasts")
    curves = {c: history(c) for c in (-2, 0, 2)}
    for values in [*curves.values(), *(v for _, v in predictions)]:
        check(len(values) == 9 and 0 < values[0] and sorted(set(values)) == values, "bad path")

    pairs = {(i, j) for i in IDS for j in IDS if i != j}
    losses = {c: [sum(abs(u-v) for u, v in zip(y, p, strict=True)) for _, p in predictions]
              for c, y in curves.items()}
    # A 2 micrometre MAE difference over nine anchors equals 36 half-micrometres.
    gains = {(i, j): min(loss[j] - loss[i] for loss in losses.values()) for i, j in pairs}
    passing = {h: {k for k in pairs if gains[k] >= 36} for h in LEVELS}
    gaps = {k: 9 for k in pairs}
    cells = []
    exact = censored = rows = 0
    with (HERE / "scores.csv").open(newline="", encoding="utf-8-sig") as stream:
        saved = csv.reader(stream)
        next(saved)
        for c, y in curves.items():
            for h in (*LEVELS, 190):
                r = bisect_left(y, 2*h)
                check(0 < r < len(y), "unbracketed full history")
                counts = dict.fromkeys(("early", "at-confirmation", "missed-at-confirmation", "no-alert"), 0)
                eligible = {}
                for i, (knots, p) in enumerate(predictions):
                    alarm, status, low, high, point = observe(y, p, 2*h)
                    counts[status] += 1
                    fields = [c, h, i, *knots, 500*losses[c][i], len(y), alarm, r-1, r, status, low, high, point]
                    check(next(saved) == ["" if v is None else str(v) for v in fields], (c, h, i))
                    rows += 1
                    if alarm is not None and alarm >= r:
                        eligible[i] = alarm
                    if c == 0 and h == 110:
                        check(point == max(0, Fraction(2*alarm-7, 2)), "known crossing")
                        exact += 1
                    if h == 190:
                        check(observe(y[:-1], p, 2*h) == (alarm, "right-censored", None, None, None),
                              "missing label")
                        censored += 1
                cells.append(dict(curve=c, level_um=h, right=r, **counts))
                if h in LEVELS:
                    # Both alarms >= R, so the same unknown crossing cancels exactly.
                    later = {(i, j) for i, a in eligible.items() for j, b in eligible.items() if a > b}
                    passing[h].intersection_update(later)
                    if h in PRIMARY:
                        for k in passing[h]:
                            i, j = k
                            gaps[k] = min(gaps[k], eligible[i] - eligible[j])
        check(next(saved, None) is None and (rows, exact, censored) == (2250, 125, 375), "coverage")

    primary = set.intersection(*(passing[h] for h in PRIMARY))
    extended = set.intersection(*passing.values())
    ranked = sorted(primary, key=lambda k: (-gains[k], -gaps[k], k))
    winners = [dict(lower_mae_id=k[0], earlier_id=k[1], min_total_gain_nm=500*gains[k],
                    min_paired_delay=gaps[k]) for k in ranked]
    with (HERE / "pairs.csv").open(newline="", encoding="utf-8-sig") as stream:
        check([{k: int(v) for k, v in row.items()} for row in csv.DictReader(stream)] == winners, "pairs")
    summary = dict(pairs=len(primary), witness=winners[0] if winners else None,
                   single_level_pairs={str(h): len(s) for h, s in passing.items()},
                   extended_pairs=len(extended), exact_checks=exact, right_censored_checks=censored, cells=cells)
    check(json.loads((HERE / "summary.json").read_text(encoding="utf-8-sig")) == summary, "summary")
    print("Verified scores, ordered pairs, exact and censored controls", rows, len(pairs), exact, censored)
    print("Primary, extended, single levels", len(primary), len(extended), summary["single_level_pairs"])
    print("Witness", summary["witness"])
    if ranked:
        for c, y in curves.items():
            for i in ranked[0]:
                _, p = predictions[i]
                print("Curve, ID, MAE (mm), alarm and delay at 110 um", c, i,
                      Fraction(losses[c][i], 18000), observe(y, p, 220))


if __name__ == "__main__":
    audit()
