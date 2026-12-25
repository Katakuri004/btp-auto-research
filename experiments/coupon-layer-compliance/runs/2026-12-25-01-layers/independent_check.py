"""Independent result check for coupon-layer-compliance run 2026-12-25-01-layers.

Written by result-review-25 from plan.json text only. It does not import or read
layers.py. Numerical routes differ from the executor's:
  * compliance: exact rational integration of the unit-load virtual-work integrand
    (x-z)^2 per segment (fractions.Fraction), cross-checked by 3-point
    Gauss-Legendre quadrature per segment, then divided by E*I in floating point;
  * first bending mode: exact continuous Euler-Bernoulli transfer matrices
    (Krylov functions) for each uniform segment, with the characteristic
    determinant root found by scan + bisection (no finite elements);
  * the transfer-matrix route is also used at zero frequency with a tip load to
    confirm the rotational-spring sign and the x^2/k_theta term.

Usage: python independent_check.py [run_dir]
"""
import csv
import itertools
import json
import math
import os
import sys
from fractions import Fraction

import numpy as np

RUN = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
E = 210000.0           # N/mm^2
RHO = 7.85e-9          # t/mm^3
L = 80.0
SHOULDER = {"P": 36.0, "Q": 32.0}
CONTACT = {"near": 51.0, "far": 69.0}
KS = ["100000.0", "300000.0", "1000000.0", "10000000.0", "inf"]
DEPTHS = [0.25, 0.5, 1.0]
BAND = 5000.0

fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" :: " + detail if detail else ""))
    if not ok:
        fails.append(name)


def kval(ks):
    return math.inf if ks == "inf" else float(ks) * 1e3  # N mm/rad


def geometry(profile, land_d, variant, d_offset=0.0):
    """List of (a, b, D) in mm."""
    s = SHOULDER[profile] + d_offset
    if variant == "lands":
        segs = [(0, 40, s), (40, 44, 30.0), (44, 58, land_d), (58, 62, 30.0),
                (62, 76, land_d), (76, 80, 30.0)]
        segs = [(a, b, D if (a, b) in ((0, 40),) else D + d_offset) for a, b, D in segs]
    else:  # span variant: whole 40-80 at land diameter
        segs = [(0, 40, s), (40, 80, land_d + d_offset)]
    return segs


def inertia(D):
    return math.pi * D ** 4 / 64.0


def compliance_exact(segs, x, ks):
    """mm/N. Exact rational integral of (x-z)^2 over each clipped segment."""
    xf = Fraction(x).limit_denominator(10 ** 9)
    total = 0.0
    for a, b, D in segs:
        a_, b_ = Fraction(a).limit_denominator(10 ** 9), min(Fraction(b).limit_denominator(10 ** 9), xf)
        if b_ <= a_:
            continue
        integral = ((xf - a_) ** 3 - (xf - b_) ** 3) / 3
        total += float(integral) / (E * inertia(D))
    k = kval(ks)
    if math.isfinite(k):
        total += x * x / k
    return total


GL_X, GL_W = np.polynomial.legendre.leggauss(3)


def compliance_gauss(segs, x, ks):
    total = 0.0
    for a, b, D in segs:
        b2 = min(b, x)
        if b2 <= a:
            continue
        mid, half = (a + b2) / 2, (b2 - a) / 2
        z = mid + half * GL_X
        total += half * np.sum(GL_W * (x - z) ** 2) / (E * inertia(D))
    k = kval(ks)
    if math.isfinite(k):
        total += x * x / k
    return total


def land_d(depth, layer):
    return 30.0 - 2.0 * depth * (layer - 1)


# ---------------------------------------------------------------- compliance
def read_csv(name):
    with open(os.path.join(RUN, name), newline="") as f:
        return list(csv.DictReader(f))


comp_rows = read_csv("compliance.csv")
max_abs_um = 0.0
max_gauss_rel = 0.0
for r in comp_rows:
    segs = geometry(r["profile"], float(r["land_diameter_mm"]), r["variant"])
    x = float(r["x_mm"])
    c = compliance_exact(segs, x, r["ktheta_Nm_per_rad"]) * 1e3
    cg = compliance_gauss(segs, x, r["ktheta_Nm_per_rad"]) * 1e3
    assert abs(float(r["land_diameter_mm"]) - land_d(float(r["radial_depth_mm"]), int(r["layer"]))) < 1e-12
    max_abs_um = max(max_abs_um, abs(c - float(r["compliance_um_per_N"])))
    max_gauss_rel = max(max_gauss_rel, abs(c - cg) / c)
check("compliance.csv all %d rows reproduced" % len(comp_rows), max_abs_um < 1e-12,
      "max abs diff %.3e um/N" % max_abs_um)
check("Gauss quadrature vs exact rational integral", max_gauss_rel < 1e-12, "max rel %.3e" % max_gauss_rel)

# worked example: span variant, contact 80, rigid, layer 1
wp = compliance_exact(geometry("P", 30.0, "span"), 80.0, "inf") * 1e3
wq = compliance_exact(geometry("Q", 30.0, "span"), 80.0, "inf") * 1e3
check("worked example P 0.01118 / Q 0.01637 um/N", round(wp, 5) == 0.01118 and round(wq, 5) == 0.01637,
      "P %.8f Q %.8f" % (wp, wq))


def C(variant, profile, depth, layer, ks, contact):
    x = 80.0 if variant == "span" else CONTACT[contact]
    return compliance_exact(geometry(profile, land_d(depth, layer), variant), x, ks)


def ratio_cell(variant, depth, ks, contact, profile):
    contrast = math.log(C(variant, "Q", depth, 1, ks, contact)) - math.log(C(variant, "P", depth, 1, ks, contact))
    span = math.log(C(variant, profile, depth, 4, ks, contact)) - math.log(C(variant, profile, depth, 1, ks, contact))
    return contrast, span, span / contrast


rat_rows = read_csv("ratios.csv")
max_r_diff = 0.0
for r in rat_rows:
    contact = r["contact"] if r["variant"] == "lands" else "tip"
    con, sp, R = ratio_cell(r["variant"], float(r["radial_depth_mm"]), r["ktheta_Nm_per_rad"], contact, r["profile"])
    max_r_diff = max(max_r_diff, abs(R - float(r["ratio"])), abs(con - float(r["pq_log_contrast"])),
                     abs(sp - float(r["layer_log_span"])))
check("ratios.csv all %d rows within 1e-9 abs" % len(rat_rows), max_r_diff < 1e-9, "max abs %.3e" % max_r_diff)

result = json.load(open(os.path.join(RUN, "result.json")))
summary = json.load(open(os.path.join(RUN, "summary.json")))
metrics = {m["name"]: m["value"] for m in result["metrics"]}

primary = {}
for ks in ["inf", "1000000.0"]:
    for contact in ["near", "far"]:
        for prof in ["P", "Q"]:
            primary[(ks, contact, prof)] = ratio_cell("lands", 0.5, ks, contact, prof)[2]
print("Primary R (ap 0.5):")
for k, v in sorted(primary.items()):
    print("   ", k, "%.12f" % v)
sp = {(p["ktheta_Nm_per_rad"], p["contact"], p["profile"]): p["ratio"] for p in summary["primary"]}
d = max(abs(primary[k] - sp[k]) for k in primary)
check("8 primary R vs summary.json within 1e-9 abs", len(sp) == 8 and d < 1e-9, "max abs %.3e" % d)
n_le = sum(v <= 0.25 for v in primary.values())
n_ge = sum(v >= 1.0 for v in primary.values())
outcome = "negative" if n_le == 8 else ("positive" if n_ge == 8 else "inconclusive")
check("rubric outcome equals result.json outcome", outcome == result["outcome"], "%s, %d/8 <= 0.25" % (outcome, n_le))
check("metric max/min primary R", abs(max(primary.values()) - metrics["Maximum primary R"]) < 1e-9
      and abs(min(primary.values()) - metrics["Minimum primary R"]) < 1e-9 and metrics["Primary cells at or below 0.25"] == n_le)

lands10 = max(ratio_cell("lands", 1.0, ks, c, p)[2] for ks in KS for c in CONTACT for p in "PQ")
span05 = max(ratio_cell("span", 0.5, ks, "tip", p)[2] for ks in KS for p in "PQ")
check("metric max R ap1.0 lands", abs(lands10 - metrics["Maximum R at ap 1.0 mm lands"]) < 1e-9, "%.6f" % lands10)
check("metric max R span ap0.5", abs(span05 - metrics["Maximum R span variant ap 0.5 mm"]) < 1e-9, "%.6f" % span05)
c_r = ratio_cell("lands", 0.5, "inf", "far", "P")[0]
c_5 = ratio_cell("lands", 0.5, "100000.0", "far", "P")[0]
check("metric far contrasts rigid / 1e5", abs(c_r - metrics["P/Q log contrast far contact rigid"]) < 1e-9
      and abs(c_5 - metrics["P/Q log contrast far contact 1e5 N m/rad"]) < 1e-9, "%.6f %.6f" % (c_r, c_5))
check("metric worked example values", abs(wp - metrics["Worked example P"]) < 1e-12 and abs(wq - metrics["Worked example Q"]) < 1e-12)

# report-level maxima across supports by depth and variant
rep = {}
for var in ["lands", "span"]:
    for dp in DEPTHS:
        cs = CONTACT if var == "lands" else {"tip": 80.0}
        rep[(var, dp)] = max(ratio_cell(var, dp, ks, c, p)[2] for ks in KS for c in cs for p in "PQ")
print("Max R over supports:", {"%s %.2f" % k: round(v, 4) for k, v in rep.items()})
crossing = [(var, dp, ks, c, p, round(ratio_cell(var, dp, ks, c, p)[2], 4)) for var in ["lands"] for dp in [1.0]
            for ks in KS for c in CONTACT for p in "PQ" if ratio_cell(var, dp, ks, c, p)[2] > 0.25]
print("ap 1.0 lands cells above 0.25:", crossing)

# ---------------------------------------------------------------- camera
cam_rows = read_csv("camera.csv")
max_cam = 0.0
for r in cam_rows:
    prof, ks, contact = r["profile"], r["ktheta_Nm_per_rad"], r["contact"]
    x0 = CONTACT[contact]
    base = compliance_exact(geometry(prof, 30.0, "lands"), x0, ks)
    kind, sign = r["error"].split()[0], (1 if "+" in r["error"] else -1)
    if kind == "diameter":
        pert = compliance_exact(geometry(prof, 30.0, "lands", d_offset=sign * 0.10), x0, ks)
    else:
        pert = compliance_exact(geometry(prof, 30.0, "lands"), x0 + sign * 0.5, ks)
    lc = math.log(pert) - math.log(base)
    contrast = math.log(compliance_exact(geometry("Q", 30.0, "lands"), x0, ks)) - math.log(base if prof == "P" else compliance_exact(geometry("P", 30.0, "lands"), x0, ks))
    max_cam = max(max_cam, abs(lc - float(r["log_change"])), abs(abs(lc) / contrast - float(r["fraction_of_pq_contrast"])))
check("camera.csv all %d rows" % len(cam_rows), max_cam < 1e-9, "max abs %.3e" % max_cam)
fr = [float(r["fraction_of_pq_contrast"]) for r in cam_rows]
dfr = [float(r["fraction_of_pq_contrast"]) for r in cam_rows if r["error"].startswith("diameter")]
cfr = [float(r["fraction_of_pq_contrast"]) for r in cam_rows if r["error"].startswith("contact")]
print("camera diameter fraction range %.4f-%.4f, contact %.4f-%.4f" % (min(dfr), max(dfr), min(cfr), max(cfr)))


# ---------------------------------------------------------------- modes (transfer matrix)
def seg_matrix(h, EI, mA, omega):
    """Exact transfer of state [w, theta, M, V] over a uniform segment of length h,
    with M = EI w'', V = EI w''' (V' = mA omega^2 w)."""
    if omega == 0.0:
        # static polynomial solution
        T = np.array([[1, h, h * h / 2, h ** 3 / 6],
                      [0, 1, h, h * h / 2],
                      [0, 0, 1, h],
                      [0, 0, 0, 1]], dtype=float)
    else:
        beta = (mA * omega ** 2 / EI) ** 0.25
        u = beta * h
        S = (math.cosh(u) + math.cos(u)) / 2
        Tk = (math.sinh(u) + math.sin(u)) / 2
        U = (math.cosh(u) - math.cos(u)) / 2
        V = (math.sinh(u) - math.sin(u)) / 2
        b = beta
        # in derivative coordinates [w, w', w'', w''']
        T = np.array([[S, Tk / b, U / b ** 2, V / b ** 3],
                      [b * V, S, Tk / b, U / b ** 2],
                      [b ** 2 * U, b * V, S, Tk / b],
                      [b ** 3 * Tk, b ** 2 * U, b * V, S]])
    Dm = np.diag([1, 1, EI, EI])
    return Dm @ T @ np.linalg.inv(Dm)


def chain(segs, omega):
    Tt = np.eye(4)
    for a, b, D in segs:
        A = math.pi * D * D / 4
        Tt = seg_matrix(b - a, E * inertia(D), RHO * A, omega) @ Tt
    return Tt


def init_cols(k):
    # root: w = 0; moment balance with rotational spring M(0) = k * theta(0)
    if math.isinf(k):
        return np.array([[0, 0], [0, 0], [1, 0], [0, 1]], dtype=float)
    return np.array([[0, 0], [1, 0], [k, 0], [0, 1]], dtype=float)


def char_det(segs, k, omega):
    Y = chain(segs, omega) @ init_cols(k)
    return np.linalg.det(Y[2:4, :])  # free end: M = V = 0


def static_tip(segs, k):
    """Tip deflection per unit tip load via the zero-frequency transfer matrix."""
    Y = chain(segs, 0.0) @ init_cols(k)
    # need M(L) = 0, V(L) = 1 (shear jump from unit load)
    coef = np.linalg.solve(Y[2:4, :], np.array([0.0, 1.0]))
    return abs((Y[0, :] @ coef))


# sign / spring-term check against the compliance formula
for ks in ["inf", "1000000.0", "100000.0"]:
    segs = geometry("Q", 28.5, "span")
    tm = static_tip(segs, kval(ks))
    cf = compliance_exact(segs, 80.0, ks)
    check("static transfer tip = compliance formula, k=%s" % ks, abs(tm - cf) / cf < 1e-10, "rel %.2e" % (abs(tm - cf) / cf))


def first_mode(segs, k):
    f_lo, step = 50.0, 25.0
    w = lambda f: char_det(segs, k, 2 * math.pi * f)
    g0 = w(f_lo)
    f = f_lo
    while True:
        f2 = f + step
        g1 = w(f2)
        if np.sign(g1) != np.sign(g0):
            break
        f, g0 = f2, g1
        if f > 20000:
            raise RuntimeError("no root")
    lo, hi, glo = f, f2, g0
    for _ in range(80):
        mid = (lo + hi) / 2
        gm = w(mid)
        if np.sign(gm) == np.sign(glo):
            lo, glo = mid, gm
        else:
            hi = mid
    return (lo + hi) / 2


uni = first_mode([(0, 80, 30.0)], math.inf)
I30, A30 = inertia(30.0), math.pi * 900 / 4
analytic = 1.875104068711961 ** 2 / (2 * math.pi * L * L) * math.sqrt(E * I30 / (RHO * A30))
check("transfer-matrix uniform mode vs analytic", abs(uni - analytic) / analytic < 1e-9, "%.6f vs %.6f Hz" % (uni, analytic))

mode_rows = read_csv("modes.csv")
modes = {}
max_mode_rel = 0.0
mode_diffs = []
for r in mode_rows:
    prof, dp, ly, ks = r["profile"], float(r["radial_depth_mm"]), int(r["layer"]), r["ktheta_Nm_per_rad"]
    f = first_mode(geometry(prof, land_d(dp, ly), "lands"), kval(ks))
    modes[(prof, dp, ly, ks)] = f
    max_mode_rel = max(max_mode_rel, abs(f - float(r["f1_hz"])) / f)
    assert (f < BAND) == (r["below_band"] == "True"), r
    mode_diffs.append((abs(f - float(r["f1_hz"])) / f, (prof, dp, ly, ks), f, float(r["f1_hz"])))
mode_diffs.sort(reverse=True)
print("largest TMM-vs-FE mode differences (rel, case, TMM Hz, FE Hz):")
for m in mode_diffs[:6]:
    print("   %.3e %s %.4f %.4f" % m)
print("   smallest: %.3e %s" % mode_diffs[-1][:2])


def fe_inverse_iteration(segs, k, n):
    """Reviewer's own Hermite FE (n elements, consistent mass), smallest eigenvalue
    by inverse iteration + Rayleigh quotient (avoids forming L^-1 K L^-T)."""
    h = L / n
    N = 2 * (n + 1)
    K = np.zeros((N, N))
    M = np.zeros((N, N))
    ke0 = np.array([[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h],
                    [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]]) / h ** 3
    me0 = np.array([[156, 22 * h, 54, -13 * h], [22 * h, 4 * h * h, 13 * h, -3 * h * h],
                    [54, 13 * h, 156, -22 * h], [-13 * h, -3 * h * h, -22 * h, 4 * h * h]]) * h / 420
    for e in range(n):
        zm = (e + 0.5) * h
        D = next(D for a, b, D in segs if a <= zm < b)
        idx = slice(2 * e, 2 * e + 4)
        K[idx, idx] += E * inertia(D) * ke0
        M[idx, idx] += RHO * math.pi * D * D / 4 * me0
    if math.isinf(k):
        keep = list(range(2, N))
    else:
        K[1, 1] += k
        keep = list(range(1, N))
    K, M = K[np.ix_(keep, keep)], M[np.ix_(keep, keep)]
    x = np.ones(len(keep))
    lam = 0.0
    for _ in range(200):
        y = np.linalg.solve(K, M @ x)
        x = y / math.sqrt(y @ M @ y)
        new = (x @ K @ x) / (x @ M @ x)
        if abs(new - lam) < 1e-15 * new:
            break
        lam = new
    return math.sqrt(new) / (2 * math.pi)


print("third route, reviewer FE + inverse iteration, on the worst cases:")
for m in mode_diffs[:3] + [mode_diffs[-1]]:
    prof, dp, ly, ks = m[1]
    f320 = fe_inverse_iteration(geometry(prof, land_d(dp, ly), "lands"), kval(ks), 320)
    f160 = fe_inverse_iteration(geometry(prof, land_d(dp, ly), "lands"), kval(ks), 160)
    print("   %s TMM %.6f  FE320-invit %.6f  FE160-invit %.6f  executor %.6f" % (m[1], m[2], f320, f160, m[3]))
check("modes.csv all %d first modes within 1e-4 relative (continuous TMM vs 320-element FE; executor dense-eigensolver roundoff is up to ~5e-5)" % len(mode_rows),
      len(mode_rows) == 120 and max_mode_rel < 1e-4, "max rel %.3e" % max_mode_rel)
nb = sum(f < BAND for f in modes.values())
check("modes below 5 kHz count", nb == metrics["First modes below 5 kHz"] == summary["modes_below_band"], "%d/120" % nb)
check("mode range", abs(min(modes.values()) - metrics["Minimum first mode"]) < 0.05
      and abs(max(modes.values()) - metrics["Maximum first mode"]) < 0.05,
      "%.3f-%.3f Hz" % (min(modes.values()), max(modes.values())))
above = [k for k, f in modes.items() if f >= BAND]
print("modes at/above 5 kHz:", above)

mr_rows = read_csv("mode_ratios.csv")
max_mr = 0.0
for r in mr_rows:
    dp, ks, prof = float(r["radial_depth_mm"]), r["ktheta_Nm_per_rad"], r["profile"]
    con = modes[("P", dp, 1, ks)] - modes[("Q", dp, 1, ks)]
    shift = modes[(prof, dp, 1, ks)] - modes[(prof, dp, 4, ks)]
    rel = abs(shift / con - float(r["ratio"])) / abs(shift / con)
    if rel > 1e-4:
        print("   mode ratio diff ap %.2f k %s %s: TMM %.5f vs %.5f (contrast %.3f Hz)" % (dp, ks, prof, shift / con, float(r["ratio"]), con))
    max_mr = max(max_mr, rel)
check("mode_ratios.csv all %d rows within 1e-2 relative (small 1e5 contrasts amplify mode roundoff)" % len(mr_rows), max_mr < 1e-2, "max rel %.3e" % max_mr)

# ---------------------------------------------------------------- schedules
def feasible(order, ncoup):
    """order[v] = layer at visit v. Feasible if layers 1-4 split into <= ncoup
    contiguous blocks, each visited in increasing layer order."""
    pos = {layer: i for i, layer in enumerate(order)}
    for cuts in itertools.product([0, 1], repeat=3):
        if sum(cuts) + 1 > ncoup:
            continue
        blocks, cur = [], [1]
        for layer, c in zip([2, 3, 4], cuts):
            if c:
                blocks.append(cur)
                cur = [layer]
            else:
                cur.append(layer)
        blocks.append(cur)
        if all(all(pos[b[i]] < pos[b[i + 1]] for i in range(len(b) - 1)) for b in blocks):
            return True
    return False


def pearson(a, b):
    return float(np.corrcoef(np.asarray(a, float), np.asarray(b, float))[0, 1])


sched = read_csv("schedules.csv")
listed = {(int(r["coupons_per_profile"]), r["layer_order"]): float(r["pearson_r"]) for r in sched}
mine = {}
for nc in (1, 2, 4):
    for order in itertools.permutations([1, 2, 3, 4]):
        if feasible(order, nc):
            mine[(nc, "-".join(map(str, order)))] = pearson([1, 2, 3, 4], order)
same_keys = set(mine) == set(listed)
maxd = max(abs(mine[k] - listed[k]) for k in mine) if same_keys else float("nan")
check("schedule enumeration matches (orders and r)", same_keys and maxd < 1e-12,
      "counts 1/2/4 = %s; max r diff %s" % ([sum(1 for k in mine if k[0] == n) for n in (1, 2, 4)], maxd))
best = {n: min(abs(v) for k, v in mine.items() if k[0] == n) for n in (1, 2, 4)}
check("best |r| by coupons 1/2/4", all(abs(best[n] - summary["best_abs_r_by_coupons"][str(n)]) < 1e-12 for n in best),
      str(best))
zero2 = sorted(k[1] for k, v in mine.items() if k[0] == 2 and abs(v) < 1e-12)
check("two-coupon zero-r orders", zero2 == summary["checks"]["two_coupon_zero_orders"], str(zero2))
zero4 = sorted(k[1] for k, v in mine.items() if k[0] == 4 and abs(v) < 1e-12)
print("four-coupon zero-r orders:", zero4)
check("coupon cost 9 histories x 2 profiles x n x INR 450",
      all(summary["coupon_cost_inr"][str(n)] == 9 * 2 * n * 450 for n in (1, 2, 4)))

# pooled history r (secondary, definition inferred: far contact, ap 0.5, P at odd visits, Q at even)
for ks in ["inf", "1000000.0"]:
    for label, order in (("sequential", [1, 2, 3, 4]), ("two_coupon", [3, 1, 4, 2])):
        for first in ("P", "Q"):
            second = "Q" if first == "P" else "P"
            y = []
            for v in range(4):
                y.append(math.log(C("lands", first, 0.5, order[v], ks, "far")))
                y.append(math.log(C("lands", second, 0.5, order[v], ks, "far")))
            r = pearson(range(1, 9), y)
            key = "history_r_sequential" if label == "sequential" else "history_r_two_coupon"
            print("history r %s k=%s %s-first: %.6f (summary %.6f)" % (label, ks, first, r, summary[key][ks]))

print()
print("FAILURES:", fails if fails else "none")
sys.exit(1 if fails else 0)
