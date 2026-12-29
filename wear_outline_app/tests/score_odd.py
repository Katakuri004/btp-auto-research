"""Summary for the unrelated, other-tool, changed and limit pictures. For changed photographs the border error is the median and mean
distance from the authors' border points to the engine's border line, in um, so that every version is measured in the same way.

Usage: .venv/Scripts/python wear_outline_app/tests/score_odd.py <results.jsonl> <picture folder> [--write]
"""
import collections, json, sys
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
J = {j["name"]: j for j in map(json.loads, open(sys.argv[1]))}
L = json.load(open(Path(sys.argv[2]) / "list.json"))
HUMAN = {s["id"]: np.array(s["human"]) for s in json.load(open(HERE.parent / "samples/samples.json", encoding="utf-8")) if s["human"]}


def to_line(p, q, use):
    """Distance from each point p to the polyline q, only its segments with both ends in `use`."""
    k = np.flatnonzero(use[:-1] & use[1:])
    if not len(k):
        return np.full(len(p), np.inf)
    a, d = q[k], q[k + 1] - q[k]
    t = np.clip(((p[:, None] - a) * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
    return np.hypot(*np.moveaxis(p[:, None] - (a + t[..., None] * d), 2, 0)).min(1)


T, out = collections.defaultdict(collections.Counter), []
for e in L:
    n = e["file"].rsplit(".", 1)[0]
    j = J.get(n)
    if j is None:
        continue
    s = "error" if "error" in j else j["status"]
    T[e["group"]][s] += 1
    st = j.get("stats") or {}
    r = {"name": n, "group": e["group"], "status": s, "reasons": j.get("reasons"), "error": (j.get("error") or "")[:200] or None, "seen": st.get("seenShare") and round(st["seenShare"], 2),
         "inlier": st.get("inlier") and round(st["inlier"], 2), "mean_um": st.get("meanUm") and round(st["meanUm"], 1), "ms": round((j.get("ms") or {}).get("total", 0))}
    if e["base"]:
        H = np.array(e["H"])
        p = cv2.perspectiveTransform(HUMAN[e["base"]][None], H)[0]
        im = cv2.imread(str(Path(sys.argv[2]) / e["file"]))
        p = p[(p[:, 0] > 2) & (p[:, 1] > 2) & (p[:, 0] < im.shape[1] - 3) & (p[:, 1] < im.shape[0] - 3)]
        if j.get("border"):
            d = to_line(p, np.array(j["border"]), np.array(j["seen"], bool)) / e["pxPerUm"]
            r["dist_mean_um"], r["dist_median_um"] = (round(float(v), 1) if np.isfinite(v) else None for v in (d.mean(), np.median(d)))
    out.append(r)
print({k: dict(v) for k, v in T.items()})
for g in ("unrelated", "other-tool", "limit"):
    print("--", g)
    for r in (r for r in out if r["group"] == g):
        print(f"{r['name']:24} {r['status']:9} {','.join(r['reasons'] or [])} seen {r['seen']} inlier {r['inlier']} mean {r['mean_um']} {r['ms']} ms {r['error'] or ''}")
print("-- changed: mean distance um [status], one column per base photograph")
V = list(dict.fromkeys(r["name"].split("--")[1] for r in out if r["group"] == "changed"))
B = list(dict.fromkeys(r["name"].split("--")[0] for r in out if r["group"] == "changed"))
D = {r["name"]: r for r in out}
print(" " * 14, *(f"{b:>24}" for b in B))
for v in V:
    c = []
    for b in B:
        r = D.get(f"{b}--{v}")
        c.append(f"{(r.get('dist_mean_um'))} [{r['status']}{':' + ','.join(r['reasons']) if r['reasons'] else ''}] m{r['mean_um'] and round(r['mean_um'])}" if r else "")
    print(f"{v:14}", *(f"{x:>24}" for x in c))
if "--write" in sys.argv:
    (HERE / "engine-odd.json").write_text(json.dumps({"counts": {k: dict(v) for k, v in T.items()}, "rows": out}, separators=(",", ":")).replace("},{", "},\n{"))
