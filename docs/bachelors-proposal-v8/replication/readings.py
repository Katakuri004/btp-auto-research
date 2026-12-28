"""Effect of marked metal on a whole wear reading, with control tests. Public ExtraDrey masks and workbook only.

Usage, from a project clone that holds data/public/extradrey-flank and data/public/extradrey-v1/workbook.xlsx:
    .venv/Scripts/python docs/bachelors-proposal-v8/replication/readings.py

data      cutting conditions of the three edges, from the dataset workbook
whole     mean and largest width of each photograph, from the visible edge and from an edge line fitted to clear stretches
sham      the same calculation with the metal pattern of one photograph laid over a photograph without metal
pairs     change between two visits where metal goes, comes or stays, by the rule used for the 22 natural pairs
placebo   the 22 pairs again with a random clear stretch in place of the marked one
repeat    the same reading taken from the outlines drawn at 150x and at 100x
published VB_Max in the workbook, compared with the masks
All of this is exploratory and uses outlines drawn by the dataset's authors.
"""
import collections, json, pickle, re, zipfile
import xml.etree.ElementTree as T
import cv2, numpy as np
import natural as N

UM, EDGES = N.UM, ("CT011_1", "CT012_4", "CT013_2")
rng = np.random.default_rng(20261229)
r1 = lambda x: round(float(x), 1)
grow = lambda a: cv2.dilate(a.astype(np.uint8)[None], np.ones((1, 11), np.uint8))[0].astype(bool)
STRIPS = [r for r in pickle.load(open(N.DATA / "strips.pkl", "rb")) if "mask_y" in r]


def ends(r):
    """Visible edge and wear border in strip rows. NaN where either is missing."""
    m = r["mask_strip"]
    worn, tool = (m == 85) | (m == 255), m > 0
    ok = worn.any(0) & tool.any(0)
    lo = m.shape[0] - worn[::-1].argmax(0).astype(float)
    ok &= lo < m.shape[0] - 6
    return np.where(ok, tool.argmax(0).astype(float), np.nan), np.where(ok, lo, np.nan)


def edge_line(u, clear, degree=1):
    x, k = np.arange(len(u)), clear & np.isfinite(u)
    if k.sum() < 60:
        return None
    for _ in range(3):
        p = np.polyfit(x[k], u[k], degree)
        e = u - np.polyval(p, x)
        k = k & (np.abs(e) <= 4 * max(np.median(np.abs(e[k])), 1))
    return np.polyval(p, x)


def reading(r, metal, degree=1, smooth=1):
    """Mean and largest width from both edges. Metal is a boolean pattern along the edge."""
    u, l = ends(r)
    g = np.isfinite(u)
    f = edge_line(u, g & ~grow(metal), degree)
    if f is None or (metal & g).sum() < 15:
        return None
    a, b = (l - u) * UM, np.where(metal, l - f, l - u) * UM
    if smooth > 1:                                  # running mean over readable positions
        s = lambda w: np.convolve(w[g], np.ones(smooth) / smooth, "valid")
        A, B = s(a).max(), s(b).max()
    else:
        A, B = a[g].max(), b[g].max()
    i = np.flatnonzero(g)[a[g].argmax()]
    return {"photo": r["name"], "edge": r["edge"], "t": r["t"], "marked": round(float(metal[g].mean()), 3), "mean_seen": a[g].mean(), "mean_fit": b[g].mean(),
            "max_seen": A, "max_fit": B, "stands_out": float((f - u)[metal & g].mean() * UM), "widest_on_metal": bool(metal[max(0, i - 3):i + 4].any())}


def effect(rows):
    if not rows:
        return None
    m, x = (np.array([q[k + "_seen"] - q[k + "_fit"] for q in rows]) for k in ("mean", "max"))
    d = lambda e: {"mean": r1(e.mean()), "min": r1(e.min()), "max": r1(e.max()), "over_15": int((e > 15).sum())}
    return {"n": len(rows), "land_mean": r1(np.mean([q["mean_seen"] for q in rows])), "largest_mean": r1(np.mean([q["max_seen"] for q in rows])), "marked_median": round(float(np.median([q["marked"] for q in rows])), 2),
            "stands_out": r1(np.mean([q["stands_out"] for q in rows])), "on_mean": d(m), "on_max": d(x), "widest_on_metal": sum(q["widest_on_metal"] for q in rows)}


def by_edge(rows):
    return {e: effect([q for q in rows if q["edge"] == e]) for e in EDGES}


def change(a, b, s, on_rule):
    """Marked minus clear change between two visits, by the rule of natural.contrast. Returns values and working columns."""
    (u0, l0), (u1, l1), W = ends(a), ends(b), len(a["mask_y"])
    i = np.arange(W) + s[0]
    g = (i >= 0) & (i < len(u1))
    U, L, n = np.full(W, np.nan), np.full(W, np.nan), np.ones(W, bool)
    U[g], L[g], n[g] = u1[i[g]] - s[1], l1[i[g]] - s[1], b["mask_adh"][i[g]]
    ok = np.isfinite(u0 + U) & g
    on, off = ok & on_rule(a["mask_adh"], n), ok & ~grow(a["mask_adh"]) & ~n
    if on.sum() * UM < 100 or off.sum() < 60:
        return None
    d = lambda v, k, c: float((v[k].mean() - v[c].mean()) * UM)
    w = (L - l0) - (U - u0)
    return {"edge": a["edge"], "first": a["name"], "t": a["t"], "upper": d(U - u0, on, off), "lower": d(L - l0, on, off), "width": d(w, on, off), "clear_width": float(w[off].mean() * UM), "n_on": int(on.sum())}, w, off


def spread(v):
    v = np.asarray(v, float)
    return {"n": len(v), "mean": r1(v.mean()), "sd": r1(v.std(ddof=1)) if len(v) > 1 else None, "negative": int((v < 0).sum())}


def workbook():
    m = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(N.DATA.parent / "extradrey-v1/workbook.xlsx")
    out = []
    for r in T.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(m + "row"):
        d = {re.sub(r"\d", "", c.get("r") or ""): "".join(q.text or "" for q in c.iter() if q.tag in (m + "v", m + "t")) for c in r}
        if d.get("N", "").startswith("CT") and d.get("R"):
            out.append(d)
    return out


def main():
    FF = [r for r in STRIPS if r["view"] == "FF"]
    three = [r for r in FF if r["edge"] in EDGES and r["t"] > 0]
    metal = [r for r in three if r["mask_adh"].sum() >= 15]
    none = [r for r in three if not r["mask_adh"].any()]
    book, out = workbook(), {}

    # conditions, one value per edge or the build fails
    out["data"] = {}
    for e in EDGES:
        q = [d for d in book if d["N"] == e]
        one = lambda k: (lambda s: s.pop() if len(s) == 1 else sorted(s))({d.get(k) for d in q})
        out["data"][e] = {"steel": one("G"), "insert": one("K"), "vc": one("T"), "ap": one("S"), "f": one("U"), "visits": len(q), "last_s": max(int(float(d["R"])) for d in q),
                          "outlined": sum(r["edge"] == e for r in three), "with_metal": sum(r["edge"] == e for r in metal)}

    # one photograph at a time
    rows = [q for q in (reading(r, r["mask_adh"]) for r in metal) if q]
    out["whole"] = {"all": effect(rows), "by_edge": by_edge(rows), "rows": [{k: (r1(v) if isinstance(v, float) and k != "marked" else v) for k, v in q.items()} for q in rows]}
    out["whole"]["curved_edge_line"] = effect([q for q in (reading(r, r["mask_adh"], 2) for r in metal) if q])
    out["whole"]["max_over_20um"] = effect([q for q in (reading(r, r["mask_adh"], 1, 10) for r in metal) if q])

    # sham metal on photographs without metal, same edge
    sham = []
    for r in none:
        for o in [o for o in metal if o["edge"] == r["edge"]]:
            a = np.zeros(len(r["mask_y"]), bool)
            k = min(len(a), len(o["mask_adh"]))
            a[:k] = o["mask_adh"][:k]
            q = reading(r, np.roll(a, int(rng.integers(len(a)))))
            if q:
                sham.append(q)
    out["sham"] = {**effect(sham), "photographs": len({q["photo"] for q in sham})}

    # the second outline of the same visits, drawn at 100x
    L = {(r["edge"], r["t"]): r for r in STRIPS if r["view"] == "FFL"}
    low = [q for q in (reading(r, r["mask_adh"]) for k, r in L.items() if k[0] in EDGES and k[1] > 0 and r["mask_adh"].sum() >= 15) if q]
    out["whole_100x"] = {"all": effect(low), "by_edge": by_edge(low)}
    rep = []
    for r in FF:
        o = L.get((r["edge"], r["t"]))
        s = N.shift(r, o) if o is not None and r["t"] > 0 else None
        if s is None:
            continue
        (u0, l0), (u1, l1) = ends(r), ends(o)
        i = np.arange(len(u0)) + s[0]
        g = (i >= 0) & (i < len(u1))
        w0, w1 = (l0 - u0)[g] * UM, (l1 - u1)[i[g]] * UM
        k = np.isfinite(w0 + w1)
        if k.sum() >= 100:
            rep.append((r["parent"], r["edge"], w0[k].mean() - w1[k].mean(), w0[k].max() - w1[k].max(), np.abs(w0 - w1)[k].mean()))
    say = lambda q: {"visits": len(q), "mean_width": r1(np.mean([abs(x[2]) for x in q])), "largest_width": r1(np.mean([abs(x[3]) for x in q])), "one_position": r1(np.mean([x[4] for x in q])),
                     "signed_mean_width": r1(np.mean([x[2] for x in q])), "signed_largest_width": r1(np.mean([x[3] for x in q]))}
    out["repeat"] = {"all": say(rep), "inserts": len({q[0] for q in rep}), "three_edges": say([q for q in rep if q[1] in EDGES])}

    # pairs of visits
    keep = {c["photo"]: c["next"] for c in N.candidates() if c["next"] and c["next"]["readable_um"] >= 100}
    name = {r["name"]: r for r in FF}
    gone = [(change(name[p], name[q["photo"]], q["shift"], lambda a, b: a & ~b)) for p, q in keep.items()]
    steps = [(a, b) for v in N.series(three) for a, b in zip(v, v[1:])]
    sh = {(a["name"], b["name"]): N.shift(a, b) for a, b in steps}
    stay = [q for q in (change(a, b, sh[a["name"], b["name"]], lambda x, y: x & y) for a, b in steps if sh[a["name"], b["name"]] is not None) if q]
    back = {(a["name"], b["name"]): N.shift(b, a) for a, b in steps}
    come = [q for q in (change(b, a, back[a["name"], b["name"]], lambda x, y: x & ~y) for a, b in steps if back[a["name"], b["name"]] is not None) if q]
    P = {}
    for k, v, sign in (("goes", gone, 1), ("stays", stay, 1), ("comes", come, -1)):
        P[k] = {m: spread([sign * q[0][m] for q in v]) for m in ("upper", "lower", "width")}
        P[k]["by_edge"] = {e: spread([sign * q[0]["width"] for q in v if q[0]["edge"] == e]) for e in EDGES if any(q[0]["edge"] == e for q in v)}
        P[k]["values"] = [[q[0]["edge"], int(q[0]["t"]), r1(sign * q[0]["width"])] for q in v]
    w = np.array([q[0]["width"] for q in gone])
    c = np.array([q[0]["clear_width"] for q in gone])
    P["edges_equal_weight"] = r1(np.mean([np.mean([q[0]["width"] for q in gone if q[0]["edge"] == e]) for e in EDGES]))
    P["clear_stretch"] = {"mean": r1(c.mean()), "sd": r1(c.std(ddof=1)), "falls": int((c < 0).sum()), "largest_fall": r1(c.min()), "at": gone[int(c.argmin())][0]["first"]}
    P["without_that_pair"] = r1(np.delete(w, c.argmin()).mean())
    P["leave_one_out"] = [r1(np.delete(w, i).mean()) for i in (w.argmin(), w.argmax())]
    fake, one = [], []
    for _ in range(2000):
        e = []
        for q, v, off in gone:
            x = np.flatnonzero(off)
            n = min(q["n_on"], len(x) - 60)
            if n < 30:
                continue
            i = rng.integers(0, len(x) - n + 1)
            k = np.zeros(len(x), bool)
            k[i:i + n] = True
            e.append((v[x[k]].mean() - v[x[~k]].mean()) * UM)
        fake.append(np.mean(e))
        one += e
    P["placebo"] = {"pairs": len(e), "repeats": len(fake), "mean": r1(np.mean(fake)), "low": r1(np.percentile(fake, 2.5)), "high": r1(np.percentile(fake, 97.5)), "lowest": r1(min(fake)),
                    "one_pair_sd": r1(np.std(one)), "as_low": int(sum(f <= w.mean() for f in fake))}
    P["comes_sharing_a_photograph_with_goes"] = len({(q[0]["edge"], q[0]["t"]) for q in come} & {(q[0]["edge"], q[0]["t"]) for q in gone})
    out["pairs"] = P

    # marked stretches of the twelve pairs chosen for reading, µm along the straightened first view, and metal left elsewhere in the second
    CHOSEN = {"CT011_1": (90, 330, 420), "CT012_4": (30, 150, 300, 360, 510, 600, 720, 780), "CT013_2": (210,)}
    out["chosen"] = []
    for p, q in keep.items():
        a, b = name[p], name[q["photo"]]
        if int(a["t"]) not in CHOSEN[a["edge"]]:
            continue
        (u0, l0), (u1, l1), W = ends(a), ends(b), len(a["mask_y"])
        i = np.arange(W) + q["shift"][0]
        g = (i >= 0) & (i < len(u1))
        on = np.zeros(W, bool)
        on[g] = a["mask_adh"][g] & ~b["mask_adh"][i[g]] & np.isfinite((u0 + l0)[g] + (u1 + l1)[i[g]])
        x = np.flatnonzero(on)
        cut = [c for c in np.split(x, np.flatnonzero(np.diff(x) > 10) + 1) if (c[-1] + 1 - c[0]) * UM >= 20]
        out["chosen"].append({"edge": a["edge"], "first": int(a["t"]), "second": int(b["t"]), "listed_um": int(sum(on[c].sum() for c in cut) * UM), "metal_in_second_um": int(b["mask_adh"].sum() * UM),
                              "stretches_um": [[int(c[0] * UM), int((c[-1] + 1) * UM)] for c in cut]})
    out["chosen"].sort(key=lambda q: (q["edge"], q["first"]))

    # published values
    VB = {(d["N"], round(float(d["R"]))): float(d["AG"]) for d in book if d.get("AG")}
    v = collections.defaultdict(list)
    for (e, t), x in sorted(VB.items()):
        v[e].append(x)
    first_last = {e: sorted((t, x) for (k, t), x in VB.items() if k == e and t > 0) for e in EDGES}
    rate = {e: round((q[-1][1] - q[0][1]) / (q[-1][0] - q[0][0]), 3) for e, q in first_last.items()}
    st = [b - a for q in v.values() for a, b in zip(q, q[1:])]
    big = collections.defaultdict(list)
    for r in sorted(three + [r for r in FF if r["edge"] == "CT013_1" and r["t"] > 0], key=lambda r: (r["edge"], r["t"])):
        u, l = ends(r)
        big[r["edge"]].append(float(np.nanmax(l - u)) * UM)
    ms = [b - a for q in big.values() for a, b in zip(q, q[1:])]
    gap = lambda q, k: {e: {"n": len(z), "over": r1(np.mean(z))} for e in EDGES if (z := [x[k] - VB[x["edge"], round(x["t"])] for x in q if x["edge"] == e and (e, round(x["t"])) in VB])}
    plain = [{"edge": r["edge"], "t": r["t"], "max_seen": float(np.nanmax(np.subtract(*ends(r)[::-1]))) * UM} for r in none]
    out["published"] = {"values": len(VB), "edges": len(v), "steps": len(st), "falls": sum(x < 0 for x in st), "flat": sum(abs(x) < 1e-6 for x in st), "mask_steps": len(ms), "mask_falls": sum(x < 0 for x in ms), "mask_falls_over_10": sum(x < -10 for x in ms),
                        "growth_um_per_s": rate, "with_metal": gap(rows, "max_seen"), "without_metal": gap(plain, "max_seen")}
    (N.HERE / "readings.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    out["whole"].pop("rows")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
