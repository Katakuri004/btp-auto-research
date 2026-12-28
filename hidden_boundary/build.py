"""Straighten every fetched photograph, attach labels and cache them as strips.pkl.

Label sources: `mask` = boundary read from an author mask; `trace` = machine trace (trace.py).
Usage: python hidden_boundary/build.py
"""
import json, pickle, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import strip as S, trace as T

ROOT = Path(__file__).resolve().parents[1] / "data/public/extradrey-flank"
NAME = re.compile(r"(CT\d+)_(\d)_(\d+(?:[.,]\d+)?)s_(FFL?)\.jpg")


def one(f):
    cv2.setNumThreads(1)
    m = NAME.fullmatch(f.name)
    if not m:
        return {"name": f.stem, "drop": "name"}
    base = {"name": f.stem, "parent": m[1], "edge": f"{m[1]}_{m[2]}", "t": float(m[3].replace(",", ".")), "view": m[4]}
    img = cv2.imread(str(f))
    if img is None or img.shape not in ((1536, 2048, 3), (2160, 2880, 3)):
        return {**base, "drop": "size"}
    mf = f.with_name(f.stem + "_mask.png")
    mask = cv2.imread(str(mf), cv2.IMREAD_GRAYSCALE) if mf.exists() else None
    r = S.straighten(img, m[4], mask)
    if r is None:
        return {**base, "drop": "edge not found", "has_mask": mask is not None}
    y, ok = T.trace(r["strip"], r["valid"])
    out = {**base, "strip": r["strip"], "valid": r["valid"], "inlier": r["inlier"], "len_um": r["len_um"],
           "trace_y": y, "trace_ok": ok, "has_mask": mask is not None}
    if mask is not None:
        out["mask_y"], out["mask_ok"], out["mask_adh"] = T.from_mask(r["mask"], r["valid"])
        out["mask_classes"] = {int(k): float((mask == k).mean()) for k in np.unique(mask)}
        out["mask_strip"] = r["mask"]
    return out


if __name__ == "__main__":
    fs = sorted((ROOT / "files").glob("*.jpg"))
    with ProcessPoolExecutor(12) as ex:
        R = list(ex.map(one, fs, chunksize=4))
    pickle.dump(R, open(ROOT / "strips.pkl", "wb"))
    k = [r for r in R if "drop" not in r]
    print(json.dumps({"photos": len(R), "straightened": len(k), "dropped": {d: sum(r.get("drop") == d for r in R) for d in {r.get("drop") for r in R} - {None}},
                      "edges": len({r["edge"] for r in k}), "parents": len({r["parent"] for r in k}),
                      "with_mask": sum(r["has_mask"] for r in k), "low_inlier(<0.4)": sum(r["inlier"] < .4 for r in k)}))
