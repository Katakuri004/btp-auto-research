"""Score the JavaScript engine's own output against the dataset authors' masks and against the Python reference.

Usage: .venv/Scripts/python wear_outline_app/tests/score.py <photos.jsonl> [--write]
--write saves tests/engine-photos.json.
"""
import json, sys
from pathlib import Path
import cv2, numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from reference import DATA, INSERTS, NAME, S, T, scale, summary


def normals(e, b):
    """Unit normals along the edge, pointing to the border side."""
    t = np.gradient(e, axis=0)
    n = np.c_[-t[:, 1], t[:, 0]] / np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    return n if np.median(((b - e) * n).sum(1)) >= 0 else -n


def read_mask(mask, e, n, px):
    """Author mask along the engine's own columns: from_mask result and first tool row, as in reference.py."""
    d = (np.arange(S.DEPTH + S.PAD) - S.PAD) * px * S.UM
    X, Y = [(e[None, :, i] + d[:, None] * n[None, :, i]).astype(np.float32) for i in (0, 1)]
    h, w = mask.shape
    y0, x0 = S._label_zone(h, w)
    valid = (X >= 0) & (X < w - 1) & (Y >= 0) & (Y < h - 1) & ~((Y > y0) & (X > x0))
    m = cv2.remap(mask, X, Y, cv2.INTER_NEAREST)
    m[~valid] = 0
    return m, valid


def row(j, ref):
    m = NAME.fullmatch(j["name"] + ".jpg")
    px = scale(m[1], m[4])
    r = {"name": j["name"], "insert": m[1], "t": float(m[3]), "view": m[4], "found": bool(j.get("edge")), "status": j.get("status"), "reasons": j.get("reasons"),
         "error": j.get("error")}
    if not r["found"]:
        return r
    e, b, seen = np.array(j["edge"]), np.array(j["border"]), np.array(j["seen"], bool)
    n = normals(e, b)
    w = np.array(j["widthUm"])
    r["geometry_um"] = round(float(np.abs(((b - e) * n).sum(1) / px - w).max()), 2)      # drawn band against reported width
    mask = cv2.imread(str(DATA / "files" / f"{j['name']}_mask.png"), 0)
    M, valid = read_mask(mask, e, n, px)
    y, ok, adh = T.from_mask(M, valid)
    k, y = ok & seen, y * S.UM
    r |= {"seen_share": round(float(seen.mean()), 3), "mean_um": j["stats"]["meanUm"], "max_um": j["stats"]["maxUm"], "scored": int(k.sum()), "inlier": round(j["stats"]["inlier"], 3),
          "ms": round(j["ms"]["total"])}
    top = (M > 0).argmax(0) - S.PAD
    q = (M > 0).any(0) & (M[0] == 0) & valid[0]
    r["edge_signed_um"] = round(float(np.median(top[q])) * S.UM, 1) if q.sum() > 20 else None
    if k.sum():
        d = w[k] - y[k]
        r |= {"mae_um": round(float(np.abs(d).mean()), 2), "median_um": round(float(np.median(np.abs(d))), 2), "mean_width_error_um": round(float(d.mean()), 2),
              "max_width_error_um": round(float(w[k].max() - y[k].max()), 2)}
        # what the page really shows (all seen columns) against the authors' marked wear
        r["shown_mean_minus_author_um"] = round(float(w[seen].mean() - y[k].mean()), 1)
        r["shown_max_minus_author_um"] = round(float(w[seen].max() - y[k].max()), 1)
    p = ref.get(j["name"])
    if p and p["found"]:
        r["python"] = {"mean_diff_um": round(j["stats"]["meanUm"] - p["net_mean_um"], 2), "max_diff_um": round(j["stats"]["maxUm"] - p["net_max_um"], 2),
                       "columns_diff": len(w) - p["columns"], "mae_diff_um": round(r["mae_um"] - p["mae_um"], 2) if "mae_um" in r and "mae_um" in p else None}
    return r


if __name__ == "__main__":
    ref = {r["name"]: r for r in json.load(open(HERE / "reference.json"))["rows"]}
    R = [row(json.loads(l), ref) for l in open(sys.argv[1])]
    worn = [r for r in R if r["t"] > 0]
    out = {"worn": summary(worn), "errors": [r["name"] for r in R if r["error"]]}
    P = [r["python"] for r in R if "python" in r]
    a = lambda k: np.array([abs(p[k]) for p in P if p[k] is not None])
    out["against_python"] = {k: {"median": round(float(np.median(a(k))), 2), "p95": round(float(np.percentile(a(k), 95)), 2), "max": round(float(a(k).max()), 2)} for k in ("mean_diff_um", "max_diff_um", "columns_diff", "mae_diff_um")}
    out["status_worn"] = {p: {s: sum(r["insert"] == p and r["status"] == s for r in worn) for s in ("good", "doubtful", "refused")} for p in INSERTS}
    out["status_unworn"] = {r["name"]: [r["status"], r["reasons"], r.get("mean_um") and round(r["mean_um"], 1), r.get("max_um") and round(r["max_um"], 1)] for r in R if r["t"] == 0}
    out["shown_minus_author"] = {p: {k: round(float(np.mean([r[k] for r in worn if r["insert"] == p and k in r])), 1) for k in ("shown_mean_minus_author_um", "shown_max_minus_author_um")} for p in INSERTS}
    out["geometry_um_max"] = max(r.get("geometry_um", 0) for r in R)
    out["ms_median"] = float(np.median([r["ms"] for r in R if "ms" in r]))
    print(json.dumps(out, indent=1))
    for r in sorted((r for r in R if "python" in r), key=lambda r: -abs(r["python"]["mean_diff_um"]))[:8]:
        print(r["name"], r["status"], r["python"], "mae", r.get("mae_um"), "edge", r["edge_signed_um"], "inlier", r["inlier"])
    if "--write" in sys.argv:
        (HERE / "engine-photos.json").write_text(json.dumps(out | {"rows": R}, separators=(",", ":")).replace("},{\"name", "},\n{\"name"))
