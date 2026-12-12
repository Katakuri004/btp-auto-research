"""Sensitivity of a paired absolute-error gain to uncertain flank width.

All inputs to gain_bounds use one common unit. Use integer micrometres for
the exact synthetic grid. Positive gain favours the reference-speed cut B.
"""
from itertools import product
import json
import math


def gain_bounds(a, b, lower, upper, change):
    """Extrema over x,y in [lower,upper] with |x-y| <= change.

    Split the square at x=a and y=b. The gain is affine on each clipped
    rectangle. Vertices occur at grid intersections or where a grid line
    meets y=x +/- change. Include the degenerate single-label case.
    """
    if not all(math.isfinite(v) for v in (a, b, lower, upper, change)):
        raise ValueError("Use finite inputs in one unit")
    if lower < 0 or upper < lower or change < 0:
        raise ValueError("Require 0 <= lower <= upper and nonnegative change")
    # Keep candidate coordinates on the closed interval. No grid rounding.
    def clip(q):
        return max(lower, min(q, upper))

    xs, ys = {lower, clip(a), upper}, {lower, clip(b), upper}
    points = {(x, y) for x, y in product(xs, ys) if abs(x-y) <= change}
    for sign in (-1, 1):
        points.update((x, clip(x+sign*change)) for x in xs)
        points.update((clip(y+sign*change), y) for y in ys)
    gains = [abs(a-x) - abs(b-y) for x, y in points]
    return min(gains), max(gains)


def grid():
    low, high, center = 95, 105, 100
    caps = (0, 3, 10)
    margin = 5
    examples = {(112, 106), (112, 94), (118, 100), (100, 100)}
    summary = {c: {"robust": 0, "reversible": 0, "below_margin": 0} for c in caps}
    rows = []
    nominal = total = lost = 0
    for a, b in product(range(80, 121), repeat=2):
        total += 1
        gain = abs(a-center) - abs(b-center)
        bounds = {c: gain_bounds(a, b, low, high, c) for c in caps}
        if (a, b) in examples:
            rows.append({"a": a, "b": b, "center_gain": gain, "bounds": bounds})
        if gain < margin:
            continue
        nominal += 1
        if bounds[0][0] >= margin > bounds[3][0]:
            lost += 1
        for c, (minimum, maximum) in bounds.items():
            if not minimum <= gain <= maximum:
                raise ArithmeticError("Nominal score outside its interval")
            kind = "robust" if minimum >= margin else "reversible" if minimum < 0 else "below_margin"
            summary[c][kind] += 1
    return {"unit": "micrometre", "interval": [low, high], "center": center,
            "margin": margin, "total_pairs": total, "nominal_pass": nominal,
            "lost_with_three": lost, "among_nominal": summary, "examples": rows}


if __name__ == "__main__":
    print(json.dumps(grid(), indent=2))
