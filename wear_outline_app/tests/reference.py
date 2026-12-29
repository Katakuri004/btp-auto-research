"""Reference numbers from the project's own Python code, on photographs the network never saw.

Usage: .venv/Scripts/python wear_outline_app/tests/reference.py
Reads  data/public/extradrey-flank (photographs, masks, checkpoint). Writes tests/reference.json and, for the
JavaScript comparison, tests/truth.json (human border per photograph, in photograph pixels).
"""
import json, os, re, sys
from pathlib import Path
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import cv2, numpy as np, torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hidden_boundary"))
import strip as S, trace as T
from evaluate import predict
from model import Net

HERE, DATA = Path(__file__).resolve().parent, ROOT / "data/public/extradrey-flank"
NAME = re.compile(r"(CT\d+)_(\d)_(\d+(?:[.,]\d+)?)s_(FFL?)\.jpg")
INSERTS = ("CT002", "CT011", "CT012")
# Pixels per um. The burned-in 100 um bar (tests/scale_bar.py) agrees with strip.PX_UM for CT002 and CT012 in both
# picture sizes. In all 32 CT011 photographs it is 10 to 11 % shorter (89.27 against 99.31 px, 59.05 against 66.69 px).
BAR = {"CT011": {"FF": .99055 * 89.27 / 99.31, "FFL": .66124 * 59.05 / 66.69}}
PROJECT = dict(S.PX_UM)


def scale(insert, view, project=False):
    return PROJECT[view] if project else BAR.get(insert, PROJECT)[view]


def network():
    ck = torch.load(DATA / "runs/main-f1-s0.pt", weights_only=False)
    net = Net(along=ck["along"], pretrained=False).cuda().eval()
    net.load_state_dict(ck["model"])
    return net


def curve(d, px):
    """Edge points C and unit normals N per strip column, photograph pixels (same formula as strip.straighten)."""
    o, t, c, _, (a, b) = d
    n = np.array([-t[1], t[0]])
    us = np.arange(a, b, px * S.UM)
    dv = np.polyval(np.polyder(c), us)
    N = (-dv[:, None] * t + n) / np.sqrt(1 + dv ** 2)[:, None]
    return o + us[:, None] * t + np.polyval(c, us)[:, None] * n, N


def one(net, f, project=False):
    m = NAME.fullmatch(f.name)
    img = cv2.imread(str(f))
    mf = f.with_name(f.stem + "_mask.png")
    mask = cv2.imread(str(mf), cv2.IMREAD_GRAYSCALE) if mf.exists() else None
    r = {"name": f.stem, "insert": m[1], "t": float(m[3].replace(",", ".")), "view": m[4], "size": list(img.shape[1::-1]),
         "mask": mask is not None, "found": False}
    px = scale(m[1], m[4], project)
    S.PX_UM[m[4]] = px
    s = S.straighten(img, m[4], mask)
    if s is None:
        return r, None
    (lo, mid, hi, first), v = predict(net, s["strip"])
    C, N = curve(S.edge_datum(img), px)
    seen = (v > .5) & s["valid"][S.PAD + 10]
    w = mid * S.UM
    r |= {"found": True, "px_um": round(px, 5), "inlier": round(s["inlier"], 3), "columns": len(w), "seen_share": round(float(seen.mean()), 3),
          "net_mean_um": round(float(w[seen].mean()), 2) if seen.any() else None,
          "net_max_um": round(float(w[seen].max()), 2) if seen.any() else None}
    aux = {"C": C, "N": N, "mid": mid, "v": v, "seen": seen, "strip": s, "img": img, "px": px}
    if mask is not None:
        y, ok, adh = T.from_mask(s["mask"], s["valid"])
        aux |= {"y": y, "ok": ok, "adh": adh, "mask": mask}
        k = ok & seen
        top = (s["mask"] > 0).argmax(0) - S.PAD                   # first tool row of the mask, 0 = on the fitted edge
        q = (s["mask"] > 0).any(0) & (s["mask"][0] == 0) & s["valid"][0]
        r["edge_offset_um"] = round(float(np.median(np.abs(top[q]))) * S.UM, 1) if q.sum() > 20 else None
        r["edge_off_15um_share"] = round(float((np.abs(top[q]) * S.UM > 15).mean()), 3) if q.sum() > 20 else None
        none = q & ~(s["mask"] == 85).any(0) & ~adh & seen         # tool there, but the authors marked no wear and no metal
        r["no_wear_share"] = round(float(none.mean()), 3)
        r["false_width_um"] = round(float(w[none].mean()), 1) if none.any() else None
        r["edge_signed_um"] = round(float(np.median(top[q])) * S.UM, 1) if q.sum() > 20 else None   # + = fitted edge lies outside the tool
        if (ok & q & seen).sum() >= 20:                              # width from each reader's own edge, same columns
            z = ok & q & seen
            r["own_edge_mean_diff_um"] = round(float((w[z] - (y - top)[z] * S.UM).mean()), 1)
        if ok.any():
            r["mae_all_usable_um"] = round(float(np.abs(w - y * S.UM)[ok].mean()), 2)
        r |= {"usable_share": round(float(ok.mean()), 3), "adhesion_share": round(float(adh.mean()), 3), "scored": int(k.sum())}
        if k.any():
            e = w[k] - y[k] * S.UM
            r |= {"mae_um": round(float(np.abs(e).mean()), 2), "median_um": round(float(np.median(np.abs(e))), 2),
                  "bias_um": round(float(e.mean()), 2), "human_mean_um": round(float(y[k].mean() * S.UM), 2),
                  "human_max_um": round(float(y[k].max() * S.UM), 2),
                  "mean_width_error_um": round(float(e.mean()), 2),
                  "max_width_error_um": round(float(w[k].max() - y[k].max() * S.UM), 2)}
    return r, aux


def summary(rows):
    """Photograph means inside each insert, then equal weight per insert."""
    out = {}
    for p in INSERTS:
        q = [r for r in rows if r["insert"] == p]
        k = [r for r in q if r.get("scored", 0) >= 20]
        if q:
            a = lambda f: round(float(np.mean([f(r) for r in k])), 2) if k else None
            out[p] = {"photographs": len(q), "found_share": round(np.mean([r["found"] for r in q]), 3), "scored_photographs": len(k),
                      "border_mean_abs_um": a(lambda r: r["mae_um"]), "border_median_abs_um": a(lambda r: r["median_um"]),
                      "mean_width_abs_um": a(lambda r: abs(r["mean_width_error_um"])), "mean_width_bias_um": a(lambda r: r["mean_width_error_um"]),
                      "max_width_abs_um": a(lambda r: abs(r["max_width_error_um"])), "max_width_bias_um": a(lambda r: r["max_width_error_um"])}
    keys = [k for k in next(iter(out.values())) if k not in ("photographs", "scored_photographs")]
    out["equal_weight"] = {k: round(float(np.mean([v[k] for v in out.values() if v[k] is not None])), 3) for k in keys}
    return out


if __name__ == "__main__":
    net, rows, truth = network(), [], {}
    for f in sorted((DATA / "files").glob("*.jpg")):
        if f.name[:5] not in INSERTS:
            continue
        r, a = one(net, f)
        rows.append(r)
        if a is not None and "ok" in a and a["ok"].any():
            q = a["C"] + (a["y"] * a["px"] * S.UM)[:, None] * a["N"]
            truth[r["name"]] = {"columns_ok": np.flatnonzero(a["ok"]).tolist(), "border": np.round(q[a["ok"]], 1).tolist()}
    worn = [r for r in rows if r["t"] > 0 and r["mask"]]
    res = {"checkpoint": "main-f1-s0", "code": "hidden_boundary (Python)", "min_columns_scored": 20,
           "worn": summary(worn), "worn_150x": summary([r for r in worn if r["view"] == "FF"]),
           "worn_100x": summary([r for r in worn if r["view"] == "FFL"]),
           "worn_at_project_scale": summary([one(net, DATA / "files" / f"{r['name']}.jpg", True)[0] for r in worn if r["insert"] == "CT011"]),
           "own_edge_mean_diff_um": {p: round(float(np.mean([r["own_edge_mean_diff_um"] for r in worn if r["insert"] == p and "own_edge_mean_diff_um" in r])), 1) for p in INSERTS},
           "columns_without_marked_wear": {p: {"share": round(float(np.mean([r["no_wear_share"] for r in worn if r["insert"] == p])), 3),
                                               "network_width_um": round(float(np.mean([r["false_width_um"] for r in worn if r["insert"] == p and r["false_width_um"] is not None])), 1)} for p in INSERTS},
           "unworn_0s": [{k: r.get(k) for k in ("name", "seen_share", "net_mean_um", "net_max_um", "edge_offset_um")} for r in rows if r["t"] == 0],
           "no_mask": [r["name"] for r in rows if not r["mask"]], "rows": rows}
    (HERE / "reference.json").write_text(json.dumps(res, separators=(",", ":")).replace("},{", "},\n{"))
    json.dump(truth, open(sys.argv[1], "w")) if len(sys.argv) > 1 else None
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))
    for r in rows:
        if r["t"] == 0 or not r["found"]:
            print(r)
