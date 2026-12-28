"""Compare label maxima with the published VB_Max, and machine traces with human labels. Writes label-check.json."""
import json, pickle, sys
from pathlib import Path
import numpy as np
from data import LOCKED, ROOT, workbook
from strip import UM

vb, H, T, pairs = workbook(), {}, {}, {}
for r in pickle.load(open(ROOT / "extradrey-flank/strips.pkl", "rb")):
    if "drop" in r or not r.get("has_mask") or r["t"] <= 0 or r["inlier"] < .3 or r["parent"] in LOCKED or r["mask_ok"].mean() < .3:
        continue
    c = r["mask_ok"] & r["trace_ok"]
    if c.sum() >= 20:
        T.setdefault(r["parent"], []).append(float(UM * np.abs(r["trace_y"] - r["mask_y"])[c].mean()))
    v = vb.get((r["edge"], round(r["t"])))
    if v and r["view"] == "FF":
        pairs.setdefault(r["parent"], []).append((float(UM * r["mask_y"][r["mask_ok"]].max()), v, r["name"]))
out = {"human_label_max_vs_VB_Max_um": {p: {"photos": len(v), "mean_difference": float(np.mean([a - b for a, b, _ in v])),
                                              "mean_absolute_difference": float(np.mean([abs(a - b) for a, b, _ in v])),
                                              "median_VB_Max": float(np.median([b for _, b, _ in v]))} for p, v in pairs.items()},
       "machine_trace_vs_human_mae_um": {p: {"photos": len(v), "mae": float(np.mean(v))} for p, v in T.items()}}
Path(sys.argv[1]).write_text(json.dumps(out, indent=1)) if len(sys.argv) > 1 else None
print(json.dumps(out, indent=1))
if len(sys.argv) < 2:
    for p, v in pairs.items():
        print(p, [(n, round(a), round(b)) for a, b, n in v][:12])
