"""Exact synthetic check of checkpoint errors and late wear alerts.

Work in nanometres for width and inspection intervals for time. No clock,
threshold or error here is a setting for a real machine.
"""
import argparse
import csv
from fractions import Fraction
from itertools import permutations, product
import json
from pathlib import Path

VISITS = tuple(range(9))
LEVELS = (108, 110, 112)  # micrometres, illustrative
CURVES = (-2, 0, 2)
OFFSETS = (-16, -8, 0, 8, 16)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def truth(c):
    return [1000 * (40 + 20 * i) + 250 * c * i * (8 - i) for i in VISITS]


def forecasts(offset):
    a, b, d = offset
    return [1000 * (40 + 20 * i) +
            250 * ((4 - i) * a + i * b if i <= 4 else (8 - i) * b + (i - 4) * d)
            for i in VISITS]


def first(values, level):
    return next((i for i, v in enumerate(values) if v >= 1000 * level), None)


def delay(t, crossing):
    return max(0, t - crossing)


def score(y, pred, level):
    """Both decisions and labels scheduled at integer visits, endpoints exact."""
    t = first(pred, level)
    right = first(y, level)
    loss = sum(abs(p - z) for p, z in zip(pred, y))
    result = dict(abs_sum_nm=loss, n=len(y), alarm=t)
    if right is None:
        # No crossing observed. Neither a miss nor a delay can be scored.
        return dict(**result, left=len(y)-1, right=None, status="right-censored",
                    min_delay=None, max_delay=None, linear_delay=None)
    require(right > 0, "unexpected left censoring")
    left = right - 1
    if t is None:
        return dict(**result, left=left, right=right, status="no-alert",
                    min_delay=None, max_delay=None, linear_delay=None)
    linear = left + Fraction(1000 * level - y[left], y[right] - y[left])
    low, high = delay(t, right), delay(t, left)
    point = delay(t, linear)
    require(low <= point <= high, "interpolation outside bounds")
    status = "early" if t < right else "missed-at-confirmation" if t > right else "at-confirmation"
    return dict(**result, left=left, right=right, status=status,
                min_delay=low, max_delay=high, linear_delay=str(point))


def paired(rows, levels):
    """A pair must meet every curve and threshold on the SAME unknown crossing."""
    cells = list(product(CURVES, levels))
    out = []
    for x, y in permutations(range(125), 2):
        advantages, penalties = [], []
        for c, level in cells:
            a, b = rows[c, level, x], rows[c, level, y]
            # At least 0.002 mm smaller MAE over identical scheduled labels.
            advantage = b["abs_sum_nm"] - a["abs_sum_nm"]
            if advantage < 2000 * len(VISITS):
                break
            if a["status"] in ("early", "no-alert") or b["status"] in ("early", "no-alert"):
                break
            # Difference of positive-part losses is monotone in the shared crossing.
            worst = min(delay(a["alarm"], t) - delay(b["alarm"], t)
                        for t in (a["left"], a["right"]))
            if worst < 1:
                break
            require(a["alarm"] - b["alarm"] == worst, "paired cancellation")
            advantages.append(advantage)
            penalties.append(worst)
        else:
            out.append(dict(lower_mae_id=x, earlier_id=y, min_total_gain_nm=min(advantages),
                            min_paired_delay=min(penalties)))
    return sorted(out, key=lambda p: (-p["min_total_gain_nm"], -p["min_paired_delay"],
                                     p["lower_mae_id"], p["earlier_id"]))


def evaluate():
    offsets = list(product(OFFSETS, repeat=3))
    preds = list(map(forecasts, offsets))
    require(len(set(map(tuple, preds))) == 125, "duplicate outputs")
    for series in preds + [truth(c) for c in CURVES]:
        require(min(series) > 0 and all(a < b for a, b in zip(series, series[1:])), "invalid widths")
    rows = {}
    summaries = []
    for c, level in product(CURVES, (90, *LEVELS, 130, 190)):
        y = truth(c)
        cell = [score(y, p, level) for p in preds]
        for i, row in enumerate(cell):
            rows[c, level, i] = row
        summaries.append(dict(curve=c, level_um=level, right=cell[0]["right"],
                              **{status: sum(row["status"] == status for row in cell)
                                 for status in ("early", "at-confirmation", "missed-at-confirmation", "no-alert")}))
    require(len(rows) == 2250, "incomplete enumeration")
    winners = paired(rows, LEVELS)
    # Positive control with independently specified exact event time on a linear path.
    exact = Fraction(7, 2)
    require(truth(0)[3] + truth(0)[4] == 220000, "exact crossing failed")
    for i, p in enumerate(preds):
        s = rows[0, 110, i]
        require(Fraction(s["linear_delay"]) == delay(s["alarm"], exact), "exact delay")
        for c in CURVES:
            missing = score(truth(c)[:-1], p, 190)
            require(missing["alarm"] == rows[c, 190, i]["alarm"] and missing["right"] is None
                    and missing["n"] == 8 and missing["max_delay"] is None
                    and missing["status"] == "right-censored", "missing final label")
    detail = [dict(curve=c, level_um=h, model=i, e0_um=offsets[i][0], e4_um=offsets[i][1],
                   e8_um=offsets[i][2], **s) for (c, h, i), s in rows.items()]
    return detail, winners, dict(pairs=len(winners), witness=winners[0] if winners else None,
                                 single_level_pairs={l: len(paired(rows, (l,))) for l in (90, *LEVELS, 130)},
                                 extended_pairs=len(paired(rows, (90, *LEVELS, 130))),
                                 exact_checks=len(preds), right_censored_checks=len(preds)*3, cells=summaries)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    folder = parser.parse_args().out
    detail, winners, counts = evaluate()
    folder.mkdir(parents=True, exist_ok=True)
    for filename, records, columns in [
        ("scores.csv", detail, list(detail[0])),
        ("pairs.csv", winners, ["lower_mae_id", "earlier_id", "min_total_gain_nm", "min_paired_delay"]),
    ]:
        with (folder / filename).open("x", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
    with (folder / "summary.json").open("x", newline="\n", encoding="utf-8") as stream:
        stream.write(json.dumps(counts, indent=2) + "\n")
