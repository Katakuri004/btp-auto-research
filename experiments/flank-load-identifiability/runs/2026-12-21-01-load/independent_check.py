"""Independent check of the q-0008 tables, decision, report and illustration.

Use rational loads, volume increments and response corners. Decimal square roots
are the only approximation before comparison with the published rounded fields.
Run from any directory with Python 3.12. No executor imports or file writes.
"""
import csv
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from functools import cache
from itertools import product
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

if not __debug__:
    raise RuntimeError("Verification requires assertions")
getcontext().prec = 48
HERE = Path(__file__).resolve().parent
STARTS = (F(1, 20), F(3, 20))
TRACES = {"flat": [100] * 4, "step": [80, 100, 120, 100]}
TRAVEL = (0, 250, 500, 1000, 2000)
DRIFT = tuple(F(x, 1000) for x in (25, 50, 100, 150))
G = (0, 20, 50, 100, 200)  # all response parameters below in thousandths
DG, DH, E = (0, 5, 10, 20), (0, 10, 50), (0, 2, 5, 10, 20)
GUARD = D("1e-6")
MARGIN = D(5)
Q = F(1, 4)
R_MIN, R_MAX = F(1, 10), F(2, 5)


def dec(x):
    return D(x.numerator) / x.denominator if isinstance(x, F) else D(x)


@cache
def accumulate(profile, start, distance, initial, final):
    """Split each quarter into seven strips and add lost volumes to the wedge."""
    area_factor = F(2) * F(1, 10) / 2
    volume = start**2 * area_factor
    dose = 0
    strip = F(distance * 1000, 28)
    for j, reaction in enumerate(TRACES[profile]):
        ratio = ((3 - j) * initial + j * final) / 3
        chip = (1 - ratio) * reaction
        flank = reaction - chip
        assert 0 <= chip and flank >= 0 and chip + flank == reaction
        for _ in range(7):
            dose += strip * flank
            volume += strip * flank / 15_000 / 1_000_000
    increment = volume - start**2 * area_factor
    assert dose == increment * 15_000_000_000
    width = dec(volume / area_factor).sqrt()
    assert dec(start) <= width <= D("0.30")
    if distance == 0:
        assert width == dec(start) and dose == increment == 0
    return dec(dose), dec(increment), width


def width_fields(lo, hi):
    assert hi >= lo
    span = 1000 * (hi - lo)
    radius = span / 2
    return dict(lo_mm=lo, hi_mm=hi, span_um=span, radius_um=radius,
                above_5=int(radius > MARGIN + GUARD))


def histories():
    for profile, start, distance in product(TRACES, STARTS, TRAVEL):
        key = profile, start, distance
        known = accumulate(*key, Q, Q)
        for mode, delta in [("known", 0), ("subtract", 0), ("unknown", F(3, 20)),
                            *(("drift", x) for x in DRIFT)]:
            lower, upper = Q - delta, Q + delta
            if mode == "subtract":
                shares = {(a - 3 * F(a, 4)) / a for a in TRACES[profile]}
                assert shares == {Q}
                lower = upper = shares.pop()
            a, b = (accumulate(*key, Q if mode == "drift" else r, r)
                    for r in (lower, upper))
            if mode in ("known", "subtract"):
                assert a == b == known
            assert a[2] <= known[2] <= b[2]
            yield (*key, mode, delta), dict(
                dose_lo_Nmm=a[0], dose_hi_Nmm=b[0], volume_lo_mm3=a[1],
                volume_hi_mm3=b[1], nominal_mm=known[2], **width_fields(a[2], b[2]))


@cache
def response(g, dg, dh, e):
    """Enumerate where a response corner touches either measurement limit."""
    obs = 1 + (1 - Q) * g
    low, high = obs - e, obs + e
    corners = list(product((g - dg, g + dg), (-dh, dh)))
    candidates = {R_MIN, R_MAX, Q}
    for chip, flank in corners:
        if chip != flank:
            candidates.update((edge - 1 - chip) / (flank - chip) for edge in (low, high))

    def fits(r):
        values = [1 + (1 - r) * chip + r * flank for chip, flank in corners]
        return min(values) <= high and max(values) >= low

    feasible = sorted(r for r in candidates if R_MIN <= r <= R_MAX and fits(r))
    lo, hi = feasible[0], feasible[-1]
    assert lo <= Q <= hi
    if g == 0:
        assert (lo, hi) == (R_MIN, R_MAX)
    elif e == dg == dh == 0:
        assert lo == hi == Q
    return obs, lo, hi


def responses():
    for start, signed, u, v, err in product(STARTS, (*G, *(-x for x in G[1:])), DG, DH, E):
        args = tuple(F(x, 1000) for x in (signed, u, v, err))
        obs, lo, hi = response(*args)
        assert response(-args[0], *args[1:])[1:] == (lo, hi)
        for i, grid in enumerate((DG, DH, E), start=1):
            for larger in grid:
                if F(larger, 1000) > args[i]:
                    _, left, right = response(*args[:i], F(larger, 1000), *args[i+1:])
                    assert left <= lo <= hi <= right
        ends = [accumulate("flat", start, 1000, r, r)[2] for r in (lo, hi)]
        yield (start, *args), dict(B_over_A=obs, r_lo=lo, r_hi=hi, **width_fields(*ends))


def compare(filename, n_keys, expected_rows, n_rows):
    rows = dict(expected_rows)
    assert len(rows) == n_rows
    seen = set()
    worst = {}
    dose_relative = D(0)
    with (HERE / filename).open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        labels = reader.fieldnames[:n_keys]
        for record in reader:
            key = tuple(record[k] if k in ("mode", "profile") else F(record[k]) for k in labels)
            assert key in rows and key not in seen, key
            seen.add(key)
            assert reader.fieldnames == labels + list(rows[key])
            for name, value in rows[key].items():
                if name == "above_5":
                    assert record[name] == str(value)
                target = dec(value)
                diff = abs(D(record[name]) - target)
                assert diff <= max(D("1e-8"), D("1e-11") * abs(target)), (key, name, diff)
                if name.startswith("dose_") and target:
                    dose_relative = max(dose_relative, diff / abs(target))
                worst[name] = max(worst.get(name, 0), diff)
    assert seen == rows.keys()
    print(filename, n_rows, "maximum absolute errors", {k: f"{v:.3g}" for k, v in worst.items()})
    if dose_relative:
        print("largest relative dose discrepancy", f"{dose_relative:.4g}")
    return rows


def check_summaries(single, paired):
    def drift(profile, start, distance, amount=DRIFT[2]):
        return single[profile, start, distance, "drift", amount]

    def pair(start, g, dg=0, dh=0, e=5):
        return paired[start, *(F(v, 1000) for v in (g, dg, dh, e))]

    primary = {s: [drift(p, w, s)["radius_um"] for p, w in product(TRACES, STARTS)]
               for s in TRAVEL[1:]}
    radii = sum(primary.values(), [])
    minima = {}
    for u, v in product(DG, DH):
        minima[u, v] = next((g for g in G[1:] if all(
            pair(w, g, u, v)["radius_um"] < MARGIN - GUARD for w in STARTS)), None)
    counts = {c: sum(r > c + GUARD for r in radii) for c in (2, 5, 10)}
    ties = sum(abs(r - c) <= GUARD for r, c in product(radii, counts))
    ties += sum(abs(pair(w, g, u, v)["radius_um"] - MARGIN) <= GUARD
                for w, g, u, v in product(STARTS, G[1:], DG, DH))
    assert ties == 0
    all_four = [s for s, row in primary.items() if min(row) > MARGIN + GUARD]
    adjacent = any(a in all_four and b in all_four for a, b in zip(TRAVEL[1:], TRAVEL[2:]))
    outcome = ("positive" if adjacent else
               "negative" if max(radii) < MARGIN - GUARD else "inconclusive")
    print("guard ties", ties, "counts", counts, "passing distances", all_four, outcome)
    print("first passing positive sensitivity (thousandths)", minima)

    example = drift("flat", STARTS[0], 1000)
    exact = pair(STARTS[0], 200)
    uncertain = pair(STARTS[0], 200, 10, 10)
    metrics = {
        "Single history rows": (len(single), "rows"),
        "Calibration rows": (len(paired), "rows"),
        "Primary positive lengths": (len(radii), "cases"),
        **{f"Radius above {c} um": (counts[c], "cases") for c in counts},
        "Lengths passing all four combinations": (len(all_four), "lengths"),
        "Flat 1 km start 0.05 drift 0.10 radius": (example["radius_um"], "um"),
        "Exact response g0 0.20 e 0.005 start 0.05 radius": (exact["radius_um"], "um"),
        "Both sensitivities uncertain by 0.01 g0 0.20 e 0.005 start 0.05 radius":
            (uncertain["radius_um"], "um"),
        "Uncertainty settings with any positive g0 passing both starts at e 0.005":
            (sum(x is not None for x in minima.values()), "settings"),
    }
    result = json.loads((HERE / "result.json").read_text(encoding="utf-8"), parse_float=D)
    assert result["outcome"] == outcome == "positive" and result["decision"] == "advance"
    assert len(metrics) == len(result["metrics"])
    for item in result["metrics"]:
        expected, unit = metrics.pop(item["name"])
        assert item["unit"] == unit and abs(expected - item["value"]) <= D("1e-8")
        if unit != "um":
            assert item["value"] == expected
    assert not metrics

    report = (HERE / "REPORT.md").read_text(encoding="utf-8")
    for distance, values in primary.items():
        assert f"| {distance:,} | " + " | ".join(f"{x:.2f}" for x in values) + " |" in report
    for g, label in ((0, "0"), (100, "0.10"), (200, "0.20")):
        cells = [" / ".join(f"{pair(w, g, u, u)['radius_um']:.2f}" for w in STARTS)
                 for u in (0, 10)]
        assert f"| {label} | " + " | ".join(cells) + " |" in report
    assert all_four == [1000, 2000] and counts == {2: 16, 5: 13, 10: 6}
    assert len(minima) == 12 and not any(minima.values())
    for key in ("lo", "hi"):
        assert f"{example['volume_'+key+'_mm3']:.6f}" in report
        assert f"{example[key+'_mm']:.6f}" in report
        assert f"{example['dose_'+key+'_Nmm']/1000000:.0f}" in report
        for row in (exact, uncertain):
            assert f"{dec(row['r_'+key]):.3f}" in report
    for amount in DRIFT:
        assert f"{drift('flat', STARTS[0], 1000, amount)['radius_um']:.2f}" in report
    assert " / ".join(f"{pair(w, 100, e=2)['radius_um']:.2f}" for w in STARTS) in report
    assert f"{example['span_um']:.2f}" in report

    svg = ET.parse(HERE / "partition.svg")
    labels = " ".join(n.text for n in svg.iterfind(".//{*}text"))
    for value in (example["lo_mm"] * 1000, example["hi_mm"] * 1000,
                  example["span_um"], example["radius_um"]):
        assert f"{value:.2f}" in labels
    paths = [p.attrib["d"] for p in svg.iterfind(".//{*}path")]
    assert "M82 250H182" in paths
    for direction in (-1, 1):
        ordinates = [int(250 - F(51, 10) * direction * F(10 * j, 3)) for j in (1, 2, 3)]
        assert any([int(v) for v in re.findall(r"V(\d+)", path)] == ordinates for path in paths)
    print("All 11 metrics, report values and diagram agree.")


if __name__ == "__main__":
    check_summaries(compare("histories.csv", 5, histories(), 140),
                    compare("response.csv", 5, responses(), 1080))
