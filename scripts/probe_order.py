"""Finite randomization check for the order-balanced vibration proposal.

Synthetic absolute errors are in micrometres. Enumerate schedules rather than
pretending that a single realized first-period contrast cancels wear drift.
"""
from fractions import Fraction
from itertools import product
import json
from statistics import mean


VISITS = ((14, 12), (15, 11), (18, 16), (22, 21), (26, 23), (32, 29))
MARGIN = 5


def schedule(first):
    # Three adjacent blocks, each assigned AB/BA or BA/AB by one fair bit.
    return tuple(flag for bit in first for flag in (bit, 1-bit))


def score(order, second, after_a, after_b):
    gain, a_first, b_first = [], [], []
    for (a, b), a_leads in zip(VISITS, order, strict=True):
        if a_leads:
            a_first.append(a)
            gain.append(a - (b + second + after_a))
        else:
            b_first.append(b)
            gain.append(a + second + after_b - b)
    return Fraction(sum(gain), 6), Fraction(sum(a_first) - sum(b_first), 3)


def evaluate():
    schedules = [schedule(bits) for bits in product((0, 1), repeat=3)]
    single = Fraction(sum(a-b for a, b in VISITS), 6)
    rows = []
    for p, u, v in product((0, 2, 4), range(0, 11, 2), range(0, 11, 2)):
        values = [score(s, p, u, v) for s in schedules]
        paired, first = zip(*values)
        if any(g != single + Fraction(v-u, 2) for g in paired) or mean(first) != single:
            raise ArithmeticError("Unexpected order identity")
        rows.append({"second": p, "after_a": u, "after_b": v,
                     "paired_gain": float(mean(paired)),
                     "false_pass": single < MARGIN <= mean(paired)})
    first = [score(s, 0, 0, 0)[1] for s in schedules]
    return {
        "unit": "micrometre", "single_gain": float(single), "margin": MARGIN,
        "schedules": ["".join("A" if f else "B" for f in s) for s in schedules],
        "first_gain_exact": list(map(str, first)), "mean_first_gain": float(mean(first)),
        "first_passes": sum(g >= MARGIN for g in first),
        "false_pass_cells": sum(r["false_pass"] for r in rows),
        "equal_penalty_cells": sum(r["after_a"] == r["after_b"] for r in rows),
        "cells": rows,
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
