"""Descriptive extras computed after the frozen run: t intervals, fair mean width, error by gap width, latency.

None of these change the frozen decision. Usage: .venv/Scripts/python RUN_DIR/extra.py
"""
import json, pickle, sys, time
from pathlib import Path
import cv2, numpy as np, torch
from scipy.stats import t as student

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[3] / "hidden_boundary"))
from evaluate import predict, stations
from model import Net
from data import ROOT
from strip import straighten
from train import OUT

M = json.loads((HERE / "cv.json").read_text())
out = {"t_interval_95": {}}
for k in ("gain_over_photo_linear", "gain_over_photo_krig", "gain_over_linear", "hidden_mae_mid", "coverage90", "mean_width_abs_error"):
    x = np.array([q[k] for q in M["per_insert"].values()])
    h = student.ppf(.975, len(x) - 1) * x.std(ddof=1) / len(x) ** .5
    out["t_interval_95"][k] = [float(x.mean()), float(x.mean() - h), float(x.mean() + h)]

R = pickle.load(open(OUT / "pred-cv.pkl", "rb"))


def by_insert(rows):
    """rows: (insert, photo, values) -> mean over cases, photographs, then inserts."""
    d = {}
    for p, n, v in rows:
        d.setdefault(p, {}).setdefault(n, []).append(v)
    return np.mean([np.mean([np.mean(c, 0) for c in q.values()], 0) for q in d.values()], 0).round(2).tolist()


w, g = [], {k: [] for k in ("under 100", "100-200", "200-300", "over 300")}
for r in R:
    s, h = stations(r), r["h"]
    fair = np.where(h, r["photo_linear"], r["first_pass"])
    w.append((r["parent"], r["name"], [abs((r["mid"] - r["y"])[s].mean()), abs((fair - r["y"])[s].mean())]))
    e = np.flatnonzero(np.diff(np.r_[0, h.astype(int), 0]))
    for a, b in zip(e[::2], e[1::2]):
        L = 2 * (b - a)
        if L < 20:
            continue
        k = "under 100" if L < 100 else "100-200" if L < 200 else "200-300" if L < 300 else "over 300"
        g[k].append((r["parent"], r["name"], [np.abs(r[m] - r["y"])[a:b].mean() for m in ("mid", "photo_linear", "linear")]))
out["mean_width_abs_error_um"] = dict(zip(("network", "photo_only_line"), by_insert(w)))
out["hidden_error_um_by_gap_width"] = {k: {"gaps": len(v), "inserts": len({q[0] for q in v}), **dict(zip(("network", "photo_only_line", "line_with_true_ends"), by_insert(v)))} for k, v in g.items()}
out["hidden_share_of_labelled_points"] = by_insert([(r["parent"], r["name"], [r["h"].sum() / r["ok"].sum()]) for r in R])[0]
an = np.array([(np.abs(r["mid"] - r["y"])[r["h"] & r["ans"]].mean() if (r["h"] & r["ans"]).any() else np.nan) for r in R])
nt = np.array([(np.abs(r["mid"] - r["y"])[r["h"] & ~r["ans"]].mean() if (r["h"] & ~r["ans"]).any() else np.nan) for r in R])
out["cases_with_some_cannot_tell"] = int(np.isfinite(nt).sum())

net = Net(pretrained=False).cuda().eval()
net.load_state_dict(torch.load(OUT / "main-f6-s0.pt", weights_only=False)["model"])
T = []
for f in sorted((ROOT / "extradrey-flank/files").glob("CT013_1_*s_FF.jpg"))[:12] * 3:
    im = cv2.imread(str(f))
    t0 = time.perf_counter()
    s = straighten(im, "FF")["strip"]
    t1 = time.perf_counter()
    predict(net, s)
    torch.cuda.synchronize()
    T.append((t1 - t0, time.perf_counter() - t1))
T = np.median(np.array(T[6:]), 0) * 1e3
out["latency_ms_per_photo"] = {"straighten_cpu": round(float(T[0]), 1), "network_two_passes_gpu": round(float(T[1]), 1)}
out["parameters_million"] = round(sum(p.numel() for p in net.parameters()) / 1e6, 2)
(HERE / "extra.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
