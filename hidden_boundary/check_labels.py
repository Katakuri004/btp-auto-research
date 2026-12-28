"""Compare label maxima with the published VB_Max, and machine traces with human labels. Writes label-check.json."""
import json, pickle, sys
from pathlib import Path
import cv2, numpy as np
from data import LOCKED, ROOT, workbook
from strip import UM



def two_views(a, b):
    """Difference (µm) between the human outlines of one visit at 150x and 100x after picture-based alignment."""
    g = [cv2.GaussianBlur(cv2.cvtColor(r["strip"], cv2.COLOR_BGR2GRAY), (0, 0), 1.5) for r in (a, b)]
    W, best = a["strip"].shape[1], []
    for x in range(100, W - 300, 100):                      # local windows, so small differences in edge fit do not matter
        t = g[0][30:200, x:x + 200]
        m = cv2.matchTemplate(g[1][10:220], t, cv2.TM_CCOEFF_NORMED)
        _, q, _, (dx, dy) = cv2.minMaxLoc(m)
        if q < .6:
            continue
        dy -= 20
        i, j = np.arange(x, x + 200), np.arange(dx, dx + 200)
        k = a["mask_ok"][i] & b["mask_ok"][j]
        if k.sum() > 60:
            best.append(np.abs(a["mask_y"][i] + dy - b["mask_y"][j])[k].mean() * UM)
    return best


vb, V, T, pairs = workbook(), {}, {}, {}
ALL = pickle.load(open(ROOT / "extradrey-flank/strips.pkl", "rb"))
for r in ALL:
    if "drop" in r or not r.get("has_mask") or r["t"] <= 0 or r["inlier"] < .3 or r["parent"] in LOCKED or r["mask_ok"].mean() < .3:
        continue
    V.setdefault((r["edge"], r["t"]), {})[r["view"]] = r
    c = r["mask_ok"] & r["trace_ok"]
    if c.sum() >= 20:
        T.setdefault(r["parent"], []).append(float(UM * np.abs(r["trace_y"] - r["mask_y"])[c].mean()))
    v = vb.get((r["edge"], round(r["t"])))
    if v and r["view"] == "FF":
        pairs.setdefault(r["parent"], []).append((float(UM * r["mask_y"][r["mask_ok"]].max()), v, r["name"]))
two = {}
for (e, t), v in V.items():
    if len(v) == 2:
        q = two_views(v["FF"], v["FFL"])
        if q:
            two.setdefault(e[:5], []).append(float(np.mean(q)))
out = {"human_label_150x_vs_100x_mae_um": {p: {"visits": len(v), "mae": float(np.mean(v))} for p, v in two.items()},
       "human_label_max_vs_VB_Max_um": {p: {"photos": len(v), "mean_difference": float(np.mean([a - b for a, b, _ in v])),
                                              "mean_absolute_difference": float(np.mean([abs(a - b) for a, b, _ in v])),
                                              "median_VB_Max": float(np.median([b for _, b, _ in v]))} for p, v in pairs.items()},
       "machine_trace_vs_human_mae_um": {p: {"photos": len(v), "mae": float(np.mean(v))} for p, v in T.items()}}
Path(sys.argv[1]).write_text(json.dumps(out, indent=1)) if len(sys.argv) > 1 else None
print(json.dumps(out, indent=1))
if len(sys.argv) < 2:
    for p, v in pairs.items():
        print(p, [(n, round(a), round(b)) for a, b, n in v][:12])
