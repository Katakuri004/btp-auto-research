"""Exploratory checks on the public ExtraDrey photographs behind the V7 proposal. No laboratory data.

Usage, from a project clone that holds data/public/extradrey-flank (hidden_boundary/fetch.py and build.py):
    .venv/Scripts/python docs/bachelors-proposal-v7/replication/natural.py [CONTACT_SHEET_DIR]

1. candidates  photographs with marked adhesion whose wear border is readable at the same place on the next visit
2. reference   error of a reference built from the visits before and after, where the outline is known
3. earlier     gain from adding the profile of the previous visit to the straight line, on saved predictions
CT011 and CT012 enter part 1 only, through their supplied masks. No model is scored on them here.
"""
import collections, json, pickle, sys, warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np

cv2.setNumThreads(1)
HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "data/public/extradrey-flank"
UM = 2.0                                            # µm per strip pixel
WITHHELD = ("CT011", "CT012")
warnings.simplefilter("ignore", RuntimeWarning)

ALL = [r for r in pickle.load(open(DATA / "strips.pkl", "rb")) if "mask_y" in r and r["view"] == "FF"]


def shift(cur, old, keep=None):
    """Shift (columns, rows) from the current strip to an older or newer one, from surface texture."""
    g = [cv2.GaussianBlur(cv2.cvtColor(q["strip"], cv2.COLOR_BGR2GRAY), (0, 0), 1.5) for q in (cur, old)]
    v = []
    for x in range(40, g[0].shape[1] - 240, 80):
        if keep is not None and not keep[x:x + 200].all():
            continue
        m = cv2.matchTemplate(g[1][10:250], g[0][30:230, x:x + 200], cv2.TM_CCOEFF_NORMED)
        _, q, _, (a, b) = cv2.minMaxLoc(m)
        if q > .35:
            v.append((a - x, b - 20))
    if len(v) < 2:
        return None
    v = np.array(v)
    k = np.abs(v[:, 0] - np.median(v[:, 0])) <= 10
    return np.median(v[k], 0).round().astype(int) if k.sum() >= 2 else None


def bring(y, ok, s, W):
    """Profile of another visit moved into the current frame, in µm."""
    z, i = np.full(W, np.nan), np.arange(W) + s[0]
    g = (i >= 0) & (i < len(y))
    z[g] = np.where(ok[i[g]], y[i[g]], np.nan) - s[1]
    return z * UM


def series(rows):
    d = collections.defaultdict(list)
    for r in rows:
        d[r["edge"]].append(r)
    return [sorted(v, key=lambda r: r["t"]) for v in d.values()]


def by_insert(rows):
    """[(insert, photo, values)] -> per insert means and their equal-weight mean."""
    d = collections.defaultdict(lambda: collections.defaultdict(list))
    for p, n, v in rows:
        d[p][n].append(v)
    t = {p: np.nanmean([np.nanmean(c, 0) for c in q.values()], 0) for p, q in sorted(d.items())}
    return t, np.nanmean(list(t.values()), 0), {p: len(q) for p, q in d.items()}


def lower(r):
    """Columns where the marked adhesion itself forms the lower border of the marked land."""
    m = r["mask_strip"]
    worn = (m == 85) | (m == 255)
    last = m.shape[0] - 1 - worn[::-1].argmax(0)
    return worn.any(0) & (np.take_along_axis(m, last[None], 0)[0] == 255)


def candidates():
    out = []
    for v in series([r for r in ALL if r["parent"] in WITHHELD + ("CT013",)]):
        for i, r in enumerate(v):
            a = r["mask_adh"]
            if a.sum() < 15 or r["t"] == 0:           # an unworn edge has no wear border to hide
                continue
            low = lower(r)
            row = {"photo": r["name"], "insert": r["parent"], "edge": r["edge"], "marked_um": int(a.sum() * UM), "on_border_um": int(low.sum() * UM)}
            for key, j in (("previous", i - 1), ("next", i + 1)):
                o = v[j] if 0 <= j < len(v) else None
                s = shift(r, o) if o is not None else None
                if s is None:
                    row[key] = None
                    continue
                y = bring(o["mask_y"], o["mask_ok"] & ~o["mask_adh"], s, len(a))
                row[key] = {"photo": o["name"], "dt_s": o["t"] - r["t"], "readable_um": int((np.isfinite(y) & a).sum() * UM), "readable_on_border_um": int((np.isfinite(y) & low).sum() * UM), "shift": s.tolist()}
            out.append(row)
    return sorted(out, key=lambda r: (r["insert"], r["photo"]))


def contrast(rows):
    """Change to the next visit in the supplied outlines, marked stretches minus unmarked stretches of the same photograph.

    Upper = first pixel of the tool or worn land (silhouette). Lower = last pixel of the worn land. Positive depth points
    into the flank. Width = lower - upper. Both visits are 24-30 s of cutting apart, and the unmarked stretch carries that change.
    """
    N, out = {r["name"]: r for r in ALL}, []

    def ends(r):
        m = r["mask_strip"]
        worn, tool = (m == 85) | (m == 255), m > 0
        ok = worn.any(0) & tool.any(0)
        up = tool.argmax(0).astype(float)
        lo = m.shape[0] - worn[::-1].argmax(0).astype(float)
        return np.where(ok, up, np.nan), np.where(ok & (lo < m.shape[0] - 6), lo, np.nan)
    def bright(r):
        """Silhouette from the picture alone: first run of 3 pixels brighter than the dark background."""
        k = cv2.GaussianBlur(cv2.cvtColor(r["strip"], cv2.COLOR_BGR2GRAY), (0, 0), 1) > 60
        k = k[:-2] & k[1:-1] & k[2:]
        return np.where(k[:80].any(0), k.argmax(0).astype(float), np.nan)
    for r in rows:
        a, b = N[r["photo"]], N[r["next"]["photo"]]
        (u0, l0), (u1, l1) = ends(a), ends(b)
        p0, p1 = bright(a), bright(b)
        W, i = len(u0), np.arange(len(u0)) + r["next"]["shift"][0]
        g = (i >= 0) & (i < len(u1))
        U, L, adh = np.full(W, np.nan), np.full(W, np.nan), np.ones(W, bool)
        U[g], L[g], adh[g] = u1[i[g]] - r["next"]["shift"][1], l1[i[g]] - r["next"]["shift"][1], b["mask_adh"][i[g]]
        P = np.full(W, np.nan)
        P[g] = p1[i[g]] - r["next"]["shift"][1]
        good = np.isfinite(u0 + l0 + U + L + p0 + P) & ~adh
        on, off = good & a["mask_adh"], good & ~cv2.dilate(a["mask_adh"].astype(np.uint8)[None], np.ones((1, 11), np.uint8))[0].astype(bool)
        if on.sum() < 30 or off.sum() < 60:
            continue
        d = {"upper": U - u0, "lower": L - l0, "width": (L - l0) - (U - u0), "picture": P - p0}
        out.append({"photo": r["photo"], "insert": r["insert"], "marked_um": int(on.sum() * UM), "clear_um": int(off.sum() * UM),
                    **{f"{k}_marked": round(float(v[on].mean() * UM), 1) for k, v in d.items()},
                    **{f"{k}_clear": round(float(v[off].mean() * UM), 1) for k, v in d.items()}})
    res = {"photographs": len(out), "rows": out}
    for k in ("upper", "lower", "width", "picture"):
        e = np.array([q[f"{k}_marked"] - q[f"{k}_clear"] for q in out])
        res[k] = {"mean_um": round(float(e.mean()), 1), "sd_um": round(float(e.std(ddof=1)), 1), "min_um": round(float(e.min()), 1), "max_um": round(float(e.max()), 1),
                  "by_insert_um": {p: round(float(np.mean([v for v, q in zip(e, out) if q["insert"] == p])), 1) for p in sorted({q["insert"] for q in out})}}
    return res


def reference():
    rows = []
    def one(v):
        o = []
        for a, c, b in zip(v, v[1:], v[2:]):
            s, t = shift(c, a), shift(c, b)
            if s is None or t is None:
                continue
            W, y = len(c["mask_y"]), c["mask_y"] * UM
            M = (bring(a["mask_y"], a["mask_ok"], s, W) + bring(b["mask_y"], b["mask_ok"], t, W)) / 2
            k = c["mask_ok"] & np.isfinite(M)
            if k.sum() < 60:
                continue
            fixed, line = [], []
            for q in range(30, W - 130, 50):          # 200 µm gaps
                if not k[q - 25:q + 125].all():
                    continue
                g = np.arange(q, q + 100)
                off = np.interp(g, [q - 12, q + 112], [(y - M)[q - 25:q].mean(), (y - M)[q + 100:q + 125].mean()])
                fixed.append(np.abs(M[g] + off - y[g]).mean())
                line.append(np.abs(np.interp(g, [q - 1, q + 100], [y[q - 1], y[q + 100]]) - y[g]).mean())
            o.append((c["parent"], c["name"], (np.abs(M - y)[k].mean(), np.mean(fixed) if fixed else np.nan, np.mean(line) if line else np.nan)))
        return o
    use = [r for r in ALL if r["parent"] not in WITHHELD and r["t"] > 0 and r["mask_ok"].sum() > 100]
    with ThreadPoolExecutor(6) as p:
        for q in p.map(one, series(use)):
            rows += q
    t, m, n = by_insert(rows)
    k = ("neighbour_mean_um", "neighbour_mean_offset_corrected_um", "line_true_ends_um")
    return {"photos": n, "per_insert": {p: dict(zip(k, v.round(2).tolist())) for p, v in t.items()}, "mean": dict(zip(k, m.round(2).tolist()))}


def earlier():
    R = pickle.load(open(DATA / "runs/pred-cv.pkl", "rb"))
    S = {r["name"]: r for r in ALL if r["parent"] not in WITHHELD}
    read = {}
    for n in {r["name"] for r in R}:                # network reading where the column was not covered
        read[n] = np.nanmedian([np.where(r["h"], np.nan, r["first_pass"]) for r in R if r["name"] == n], 0)
    prev = {b["name"]: a["name"] for v in series(S.values()) for a, b in zip(v, v[1:]) if a["t"] > 0}

    def one(r):
        n, h = r["name"], r["h"]
        o = prev.get(n)
        s = shift(S[n], S[o], ~h) if o in read else None
        if s is None:
            return None
        W, x = len(h), np.arange(len(h))
        p = bring(read[o] / UM, np.isfinite(read[o]), s, W)
        g = np.isfinite(p) & ~h
        if g.sum() < 20:
            return None
        d = cv2.blur(np.interp(x, x[g], (r["first_pass"] - p)[g]).astype(np.float32)[None], (25, 1))[0]
        z = p + np.where(h, np.interp(x, x[g], d[g]), d)
        k = h & np.isfinite(z)
        if k.sum() < 10:
            return None
        e = [np.abs(q - r["y"])[k].mean() for q in (r["photo_linear"], z, (z + r["photo_linear"]) / 2)]
        return r["parent"], n, e
    with ThreadPoolExecutor(6) as p:
        rows = [q for q in p.map(one, R) if q]
    t, m, n = by_insert(rows)
    k = ("line_um", "earlier_profile_um", "equal_mix_um")
    return {"cases": len(rows), "of": len(R), "photos": n, "per_insert": {p: dict(zip(k, v.round(2).tolist())) for p, v in t.items()},
            "mean": dict(zip(k, m.round(2).tolist())), "mean_gain_um": round(float(m[0] - m[2]), 2),
            "inserts_improved": int(sum(v[2] < v[0] for v in t.values()))}


def sheet(rows, folder):
    """Marked photograph above the next visit, aligned. Orange line: outline readable at the next visit."""
    folder.mkdir(parents=True, exist_ok=True)
    N = {r["name"]: r for r in ALL}
    for r in rows:
        a, b = N[r["photo"]], N[r["next"]["photo"]]
        dx, dy = r["next"]["shift"]
        W = len(a["mask_y"])
        M = np.float32([[1, 0, -dx], [0, 1, -dy]])
        B = cv2.warpAffine(b["strip"], M, (W, 256))
        A, y = a["strip"].copy(), bring(b["mask_y"], b["mask_ok"], (dx, dy), W) / UM + 16
        bar = np.zeros((8, W, 3), np.uint8)
        bar[:, a["mask_adh"]] = (0, 140, 255)
        C = B.copy()
        for x in np.where(np.isfinite(y))[0]:
            cv2.circle(C, (int(x), int(y[x])), 0, (0, 140, 255), 2)
        cv2.imwrite(str(folder / f"{r['photo']}.png"), np.vstack([bar, A, bar, B, C]))


if __name__ == "__main__":
    c = candidates()
    good = [r for r in c if r["next"] and r["next"]["readable_um"] >= 100]
    out = {"scale_um_per_px": UM, "photographs_with_marked_adhesion": len(c),
           "marked_um": sum(r["marked_um"] for r in c), "readable_next_um": sum(r["next"]["readable_um"] for r in c if r["next"]),
           "candidates_100um": {p: sum(r["insert"] == p for r in good) for p in ("CT011", "CT012", "CT013")},
           "on_border_um": sum(r["on_border_um"] for r in c), "readable_next_on_border_um": sum(r["next"]["readable_on_border_um"] for r in c if r["next"]),
           "candidates_100um_on_border": {p: sum(r["insert"] == p and r["next"]["readable_on_border_um"] >= 100 for r in good) for p in ("CT011", "CT012", "CT013")},
           "candidate_edges": sorted({r["edge"] for r in good}), "candidates": c, "contrast": contrast(good), "reference": reference(), "earlier": earlier()}
    (HERE / "natural.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "candidates"}))
    if len(sys.argv) > 1:
        sheet(good, Path(sys.argv[1]))
