"""Coupon layer compliance, bar mode and schedule screen for the geometry-aware turning proposal.

Analytic design check. Units: mm, N, tonne, s. E in N/mm^2, density in t/mm^3.
Usage: python layers.py <output-folder>
"""
import csv
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np

E = 210_000.0
RHO = 7.85e-9
LENGTH = 80.0
SHOULDER_END = 40.0
NOMINAL = 30.0
PROFILES = {"P": 36.0, "Q": 32.0}
LANDS = {"near": (44.0, 58.0), "far": (62.0, 76.0)}
CONTACTS = {"near": 51.0, "far": 69.0}
DEPTHS = (0.25, 0.5, 1.0)
PRIMARY_DEPTH = 0.5
LAYERS = (1, 2, 3, 4)
KTHETA = (1e5, 3e5, 1e6, 1e7, math.inf)  # N m/rad
PRIMARY_KTHETA = (math.inf, 1e6)
CAMERA_DIAMETER = 0.10
CAMERA_AXIAL = 0.50
BAND_HZ = 5000.0
ELEMENTS = 320
COUPON_PRICE_INR = 450
HISTORIES = 9


def land_diameter(depth, layer):
    return NOMINAL - 2.0 * depth * (layer - 1)


def sections(profile, depth, layer, variant):
    """Return (start, end, diameter) segments from the support datum to the free end."""
    shoulder = PROFILES[profile]
    land = land_diameter(depth, layer)
    if variant == "span":
        return [(0.0, SHOULDER_END, shoulder), (SHOULDER_END, LENGTH, land)]
    near, far = LANDS["near"], LANDS["far"]
    return [
        (0.0, SHOULDER_END, shoulder),
        (SHOULDER_END, near[0], NOMINAL),
        (near[0], near[1], land),
        (near[1], far[0], NOMINAL),
        (far[0], far[1], land),
        (far[1], LENGTH, NOMINAL),
    ]


def inertia(d):
    return math.pi * d ** 4 / 64.0


def compliance(segs, x, ktheta, dd=0.0):
    """Static compliance in mm/N at contact x for a unit transverse load."""
    total = 0.0
    for a, b, d in segs:
        if a >= x:
            continue
        b = min(b, x)
        total += ((x - a) ** 3 - (x - b) ** 3) / (3.0 * E * inertia(d + dd))
    if math.isfinite(ktheta):
        total += x ** 2 / (ktheta * 1e3)
    return total


def compliance_numeric(segs, x, step=0.001):
    z = np.linspace(0.0, x, int(round(x / step)) + 1)
    mid = (z[:-1] + z[1:]) / 2.0
    d = np.empty_like(mid)
    for a, b, dia in segs:
        d[(mid >= a) & (mid < b)] = dia
    f = (x - mid) ** 2 / (E * np.pi * d ** 4 / 64.0)
    return float(np.sum(f * np.diff(z)))


def diameter_at(segs, z):
    for a, b, d in segs:
        if a <= z < b:
            return d
    return segs[-1][2]


def first_mode(segs, ktheta, elements=ELEMENTS):
    """First bending frequency in Hz for an Euler-Bernoulli cantilever with a rotational root spring."""
    h = LENGTH / elements
    n = 2 * (elements + 1)
    k = np.zeros((n, n))
    m = np.zeros((n, n))
    ke = np.array([[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h],
                   [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]])
    me = np.array([[156, 22 * h, 54, -13 * h], [22 * h, 4 * h * h, 13 * h, -3 * h * h],
                   [54, 13 * h, 156, -22 * h], [-13 * h, -3 * h * h, -22 * h, 4 * h * h]])
    for e in range(elements):
        d = diameter_at(segs, (e + 0.5) * h)
        area = math.pi * d * d / 4.0
        idx = slice(2 * e, 2 * e + 4)
        k[idx, idx] += E * inertia(d) / h ** 3 * ke
        m[idx, idx] += RHO * area * h / 420.0 * me
    keep = list(range(1, n))  # root translation fixed
    if math.isfinite(ktheta):
        k[1, 1] += ktheta * 1e3
    else:
        keep = list(range(2, n))
    k, m = k[np.ix_(keep, keep)], m[np.ix_(keep, keep)]
    lower = np.linalg.cholesky(m)
    inv = np.linalg.inv(lower)
    eig = np.linalg.eigvalsh(inv @ k @ inv.T)
    return math.sqrt(eig[0]) / (2.0 * math.pi)


def analytic_uniform_mode(d):
    area = math.pi * d * d / 4.0
    return 1.8751040687 ** 2 / (2.0 * math.pi * LENGTH ** 2) * math.sqrt(E * inertia(d) / (RHO * area))


def feasible(order, coupons):
    """Each coupon holds consecutive layers and its layers must be visited in increasing order."""
    blocks = []
    for cut in itertools.combinations(range(1, 4), coupons - 1):
        edges = (0,) + cut + (4,)
        blocks.append([list(range(edges[i] + 1, edges[i + 1] + 1)) for i in range(coupons)])
    for split in blocks:
        if all([layer for layer in order if layer in block] == block for block in split):
            return True
    return False


def pearson(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    x, y = x - x.mean(), y - y.mean()
    denom = math.sqrt(float(x @ x) * float(y @ y))
    return 0.0 if denom == 0 else float(x @ y) / denom


def fmt(v):
    return "inf" if v == math.inf else repr(v)


def main(out):
    out = Path(out)
    rows, modes, sens, sched = [], [], [], []
    checks = {}

    # Validity: worked example from the proposal (span variant, contact 80, rigid support).
    worked = {p: compliance(sections(p, 0.0, 1, "span"), LENGTH, math.inf) * 1e3 for p in PROFILES}
    checks["worked_P_um_per_N"] = worked["P"]
    checks["worked_Q_um_per_N"] = worked["Q"]
    checks["worked_match"] = round(worked["P"], 5) == 0.01118 and round(worked["Q"], 5) == 0.01637
    rel = []
    for p in PROFILES:
        for depth in DEPTHS:
            for layer in LAYERS:
                for c, x in CONTACTS.items():
                    segs = sections(p, depth, layer, "lands")
                    closed = compliance(segs, x, math.inf)
                    rel.append(abs(compliance_numeric(segs, x) - closed) / closed)
    checks["max_numeric_rel_error"] = max(rel)
    uni = [(0.0, LENGTH, NOMINAL)]
    fe = first_mode(uni, math.inf)
    an = analytic_uniform_mode(NOMINAL)
    checks["uniform_mode_fe_hz"] = fe
    checks["uniform_mode_analytic_hz"] = an
    checks["uniform_mode_rel_error"] = abs(fe - an) / an
    coarse = first_mode(sections("Q", PRIMARY_DEPTH, 4, "lands"), 1e6, ELEMENTS // 2)
    fine = first_mode(sections("Q", PRIMARY_DEPTH, 4, "lands"), 1e6, ELEMENTS)
    checks["mesh_rel_change"] = abs(coarse - fine) / fine

    # Compliance table.
    table = {}
    for variant, contacts in (("lands", CONTACTS), ("span", {"end": LENGTH})):
        for p in PROFILES:
            for depth in DEPTHS:
                for layer in LAYERS:
                    for kt in KTHETA:
                        for c, x in contacts.items():
                            val = compliance(sections(p, depth, layer, variant), x, kt)
                            table[(variant, p, depth, layer, kt, c)] = val
                            rows.append({"variant": variant, "profile": p, "radial_depth_mm": depth,
                                         "layer": layer, "land_diameter_mm": land_diameter(depth, layer),
                                         "ktheta_Nm_per_rad": fmt(kt), "contact": c, "x_mm": x,
                                         "compliance_um_per_N": val * 1e3})

    ratios = []
    for variant, contacts in (("lands", CONTACTS), ("span", {"end": LENGTH})):
        for depth in DEPTHS:
            for kt in KTHETA:
                for c in contacts:
                    contrast = math.log(table[(variant, "Q", depth, 1, kt, c)]) - math.log(table[(variant, "P", depth, 1, kt, c)])
                    for p in PROFILES:
                        span = math.log(table[(variant, p, depth, 4, kt, c)]) - math.log(table[(variant, p, depth, 1, kt, c)])
                        ratios.append({"variant": variant, "radial_depth_mm": depth, "ktheta_Nm_per_rad": fmt(kt),
                                       "contact": c, "profile": p, "pq_log_contrast": contrast,
                                       "layer_log_span": span, "ratio": span / contrast})

    # Camera error sensitivity at layer 1, rigid and 1e6 support.
    for p in PROFILES:
        for kt in PRIMARY_KTHETA:
            for c, x in CONTACTS.items():
                segs = sections(p, PRIMARY_DEPTH, 1, "lands")
                base = compliance(segs, x, kt)
                contrast = math.log(compliance(sections("Q", PRIMARY_DEPTH, 1, "lands"), x, kt)) - \
                    math.log(compliance(sections("P", PRIMARY_DEPTH, 1, "lands"), x, kt))
                for name, val in (("diameter +0.10 mm", compliance(segs, x, kt, CAMERA_DIAMETER)),
                                  ("diameter -0.10 mm", compliance(segs, x, kt, -CAMERA_DIAMETER)),
                                  ("contact +0.50 mm", compliance(segs, x + CAMERA_AXIAL, kt)),
                                  ("contact -0.50 mm", compliance(segs, x - CAMERA_AXIAL, kt))):
                    d = math.log(val) - math.log(base)
                    sens.append({"profile": p, "ktheta_Nm_per_rad": fmt(kt), "contact": c, "error": name,
                                 "log_change": d, "fraction_of_pq_contrast": abs(d) / contrast})

    # First bending mode.
    for p in PROFILES:
        for depth in DEPTHS:
            for layer in LAYERS:
                for kt in KTHETA:
                    f = first_mode(sections(p, depth, layer, "lands"), kt)
                    modes.append({"profile": p, "radial_depth_mm": depth, "layer": layer,
                                  "ktheta_Nm_per_rad": fmt(kt), "f1_hz": f, "below_band": f < BAND_HZ})
    mode = {(r["profile"], r["radial_depth_mm"], r["layer"], r["ktheta_Nm_per_rad"]): r["f1_hz"] for r in modes}
    mode_ratio = []
    for depth in DEPTHS:
        for kt in KTHETA:
            contrast = mode[("P", depth, 1, fmt(kt))] - mode[("Q", depth, 1, fmt(kt))]
            for p in PROFILES:
                shift = mode[(p, depth, 1, fmt(kt))] - mode[(p, depth, 4, fmt(kt))]
                mode_ratio.append({"radial_depth_mm": depth, "ktheta_Nm_per_rad": fmt(kt), "profile": p,
                                   "pq_contrast_hz": contrast, "layer_shift_hz": shift, "ratio": shift / contrast})

    # Schedules: four visits per profile per history.
    best = {}
    for coupons in (1, 2, 4):
        for order in itertools.permutations(LAYERS):
            if feasible(list(order), coupons):
                r = pearson([1, 2, 3, 4], order)
                sched.append({"coupons_per_profile": coupons, "layer_order": "-".join(map(str, order)), "pearson_r": r})
                best[coupons] = min(best.get(coupons, 2.0), abs(r))
    # Pooled history correlation of log compliance with visit, P and Q alternating, far contact, primary depth.
    def history_r(order, kt):
        visits, logc = [], []
        for i, layer in enumerate(order):
            for j, p in enumerate(("P", "Q")):
                visits.append(2 * i + j + 1)
                logc.append(math.log(table[("lands", p, PRIMARY_DEPTH, layer, kt, "far")]))
        return pearson(visits, logc)

    zero = [s["layer_order"] for s in sched if s["coupons_per_profile"] == 2 and abs(s["pearson_r"]) < 1e-12]
    checks["two_coupon_zero_orders"] = zero
    summary = {
        "checks": checks,
        "primary": [r for r in ratios if r["variant"] == "lands" and r["radial_depth_mm"] == PRIMARY_DEPTH
                    and r["ktheta_Nm_per_rad"] in {fmt(k) for k in PRIMARY_KTHETA}],
        "best_abs_r_by_coupons": {str(k): v for k, v in best.items()},
        "history_r_sequential": {fmt(kt): history_r((1, 2, 3, 4), kt) for kt in PRIMARY_KTHETA},
        "history_r_two_coupon": {fmt(kt): history_r(tuple(int(v) for v in zero[0].split("-")), kt)
                                 for kt in PRIMARY_KTHETA} if zero else None,
        "coupon_cost_inr": {str(k): HISTORIES * 2 * k * COUPON_PRICE_INR for k in (1, 2, 4)},
        "modes_below_band": sum(r["below_band"] for r in modes),
        "modes_total": len(modes),
        "mode_range_hz": [min(r["f1_hz"] for r in modes), max(r["f1_hz"] for r in modes)],
    }

    for name, data in (("compliance.csv", rows), ("ratios.csv", ratios), ("camera.csv", sens),
                       ("modes.csv", modes), ("mode_ratios.csv", mode_ratio), ("schedules.csv", sched)):
        with open(out / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
