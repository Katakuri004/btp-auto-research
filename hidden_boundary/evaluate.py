"""Evaluate trained folds on inserts they never saw. Only human-labelled photographs are scored.

For every photograph DRAWS fixed simulated deposits are pasted. Bands are rescaled and the
"cannot tell" limit is set on the calibration inserts of the same fold, never on the test insert.
Usage: python hidden_boundary/evaluate.py --tag main --seed 0 --out results.json
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")      # small solves run faster without a large thread pool
import argparse, csv, json, pickle, zlib
from pathlib import Path
import cv2, numpy as np, torch
import simulate as S
from baselines import kriging, linear
from data import FOLDS, LOCKED, ROWS, folds, load
from model import Net
from strip import PAD, UM
from train import OUT, two_pass

DRAWS, TARGET = 8, 15.0


def draws(r, tex):
    for k in range(DRAWS):
        rng = np.random.default_rng(zlib.crc32(f"{r['name']}|{k}".encode()))
        for _ in range(20):
            im, cov = S.paste(r["strip"], tex, rng)
            h = S.hidden(cov, r["y"], r["ok"])
            if h.sum() >= 10:
                yield k, im, cov, h
                break


@torch.inference_mode()
def predict(net, im):
    W = im.shape[1]
    q = np.pad(im, ((0, 0), (0, -W % 32), (0, 0)))
    with torch.autocast("cuda", torch.float16):
        a, v, first = two_pass(net, torch.from_numpy(q)[None].cuda(), return_first=True)
    c, c1 = a[0, :, :W].float().softmax(0).cumsum(0), first[0, :, :W].float().softmax(0).cumsum(0)
    r = [((z < p).sum(0).float() - PAD).cpu().numpy() for z, p in ((c, .05), (c, .5), (c, .95), (c1, .5))]
    return r, v[0, :W].float().sigmoid().cpu().numpy()


def rows(net, recs, tex, kp, const):
    out = []
    for r in recs:
        for k, im, cov, h in draws(r, tex):
            (lo, mid, hi, one), v = predict(net, im)
            vis = r["ok"] & ~cov[np.clip(np.round(r["y"]).astype(int) + PAD, 0, ROWS - 1), np.arange(len(h))]
            km, ks = kriging(r["y"], vis, *kp, at=h)
            own = (v > .5) & r["valid"][PAD + 10]           # columns the network itself calls visible
            out.append({"name": r["name"], "parent": r["parent"], "draw": k, "y": r["y"] * UM, "ok": r["ok"], "h": h, "vis": vis,
                        "lo": lo * UM, "mid": mid * UM, "hi": hi * UM, "v": v, "linear": linear(r["y"], vis) * UM,
                        "krig": km * UM, "krig_sd": ks * UM, "first_pass": one * UM, "photo_linear": linear(one, own) * UM,
                        "photo_krig": kriging(one, own, *kp, at=h)[0] * UM, "const": np.full(len(h), const)})
    return out


def scale(R, lo, mid, hi, level=.9):
    """Multiplicative band factor giving `level` coverage on hidden calibration columns, inserts weighted equally."""
    s, w = [], []
    n = {}
    for r in R:
        n[r["parent"]] = n.get(r["parent"], 0) + r["h"].sum()
    for r in R:
        h, d = r["h"], r["y"] - mid(r)
        s.append(np.where(d > 0, d / np.maximum(hi(r) - mid(r), 1), -d / np.maximum(mid(r) - lo(r), 1))[h])
        w.append(np.full(h.sum(), 1 / n[r["parent"]]))
    s, w = np.concatenate(s), np.concatenate(w)
    i = s.argsort()
    return float(s[i][np.searchsorted(w[i].cumsum() / w.sum(), level).clip(max=len(s) - 1)])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--tag", default="main")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", required=True)
    p.add_argument("--dev", action="store_true", help="score the calibration inserts instead of the test inserts")
    p.add_argument("--locked", action="store_true", help="score the untouched inserts CT011 and CT012 with every fold model")
    p.add_argument("--folds", type=int, nargs="*", default=list(range(FOLDS)))
    a = p.parse_args()
    cv2.setNumThreads(1)
    R = [r for r in load() if r["human"] and r["view"] == "FF"]      # 150x view only: one photograph per visit
    allr, info = [], []
    for f in a.folds:
        tr, ca, te = folds(load(), f)
        ck = torch.load(OUT / f"{a.tag}-f{f}-s{a.seed}.pt", weights_only=False)
        net = Net(along=ck["along"], pretrained=False).cuda().eval()
        net.load_state_dict(ck["model"])
        if a.dev:
            te = ca
        if a.locked:
            te = LOCKED
        T, C, E = [[r for r in R if r["parent"] in s] for s in (tr, ca, te)]
        const = float(np.mean([np.median(r["y"][r["ok"]]) for r in T]) * UM)
        # kriging parameters: best hidden error on training inserts
        tex = S.bank(T)
        D = [(r, h, r["ok"] & ~h) for r in T for k, _, _, h in draws(r, tex) if k < 2]
        g = {(l, n): np.mean([np.abs(kriging(r["y"], v, l, n, at=h)[0] - r["y"])[h].mean() for r, h, v in D])
             for l in (30, 100, 300, 1000) for n in (.01, .05, .2)}
        kp = min(g, key=g.get)
        tex = S.bank(C + E)                       # textures from inserts the network never saw
        c, e = rows(net, C, tex, kp, const), rows(net, E, tex, kp, const)
        s = scale(c, lambda r: r["lo"], lambda r: r["mid"], lambda r: r["hi"])
        sk = scale(c, lambda r: r["krig"] - r["krig_sd"], lambda r: r["krig"], lambda r: r["krig"] + r["krig_sd"])
        for r in c + e:
            r["lo"], r["hi"] = r["mid"] - s * (r["mid"] - r["lo"]), r["mid"] + s * (r["hi"] - r["mid"])
            r["krig_lo"], r["krig_hi"] = r["krig"] - sk * r["krig_sd"], r["krig"] + sk * r["krig_sd"]
        # widest band for which calibration error stays at the target, calibration inserts weighted equally
        n = {q: sum(r["h"].sum() for r in c if r["parent"] == q) for q in ca}
        b = np.concatenate([(r["hi"] - r["lo"])[r["h"]] for r in c]) / 2
        d = np.concatenate([np.abs(r["mid"] - r["y"])[r["h"]] for r in c])
        w = np.concatenate([np.full(r["h"].sum(), 1 / n[r["parent"]]) for r in c])
        i = b.argsort()
        cw = w[i].cumsum()
        ok = np.where(((d * w)[i].cumsum() / cw <= TARGET) & (cw >= .1 * cw[-1]))[0]
        tau = float(b[i][ok[-1]]) if len(ok) else float(b[i][np.searchsorted(cw, .1 * cw[-1])])
        for r in e:
            r["ans"] = (r["hi"] - r["lo"]) / 2 <= tau
            r["fold"] = f
        allr += e
        info.append({"fold": f, "test": sorted(te), "calibration": sorted(ca), "kriging": kp, "constant_um": const, "band_factor": s, "halfwidth_limit_um": tau})
    M, ph = metrics(allr)
    M["folds"] = info
    Path(a.out).write_text(json.dumps(M, indent=1))
    print(json.dumps({k: v for k, v in M.items() if k not in ("folds", "per_insert")}, indent=1))
    with open(Path(a.out).with_name(Path(a.out).stem + "-cases.csv"), "w", newline="") as fh:      # one row per pasted case
        w = csv.writer(fh)
        k = list(next(iter(next(iter(ph.values())).values()))[0])
        w.writerow(["insert", "photo", "case", *k])
        for q, v in ph.items():
            for n, ds in v.items():
                w.writerows([q, n, i, *(f"{float(d[z]):.4f}" for z in k)] for i, d in enumerate(ds))
    if not a.locked:
        for r in allr:
            r.update({k: v.astype(np.float32) for k, v in r.items() if isinstance(v, np.ndarray) and v.dtype == np.float64})
        pickle.dump(allr, open(OUT / f"pred-{Path(a.out).stem}.pkl", "wb"))


def stations(r, n=11):
    x = np.where(r["ok"])[0]
    return x[np.linspace(0, len(x) - 1, n).round().astype(int)]


def metrics(allr, boot=2000, seed=0):
    """Mean over inserts of each insert's photograph-mean, with a bootstrap over inserts."""
    ph = {}
    for r in allr:
        h, y = r["h"], r["y"]
        vis = r["vis"]
        m = {f"hidden_mae_{k}": np.abs(r[k] - y)[h].mean() for k in ("mid", "first_pass", "linear", "krig", "photo_linear", "photo_krig", "const")}
        m["hidden_bias"] = (r["mid"] - y)[h].mean()
        m["within_15um"] = (np.abs(r["mid"] - y)[h] <= 15).mean()
        m["within_15um_linear"] = (np.abs(r["linear"] - y)[h] <= 15).mean()
        m["visible_mae"] = np.abs(r["mid"] - y)[vis].mean() if vis.any() else np.nan
        m["coverage90"] = ((y >= r["lo"]) & (y <= r["hi"]))[h].mean()
        m["coverage90_krig"] = ((y >= r["krig_lo"]) & (y <= r["krig_hi"]))[h].mean()
        m["halfwidth"] = ((r["hi"] - r["lo"]) / 2)[h].mean()
        m["halfwidth_krig"] = ((r["krig_hi"] - r["krig_lo"]) / 2)[h].mean()
        an = r["ans"][h]
        m["cannot_tell_rate"] = 1 - an.mean()
        m["mae_answered"] = np.abs(r["mid"] - y)[h][an].mean() if an.any() else np.nan
        m["mae_cannot_tell"] = np.abs(r["mid"] - y)[h][~an].mean() if (~an).any() else np.nan
        k = r["ok"] & (h | vis)
        m["visibility_accuracy"] = ((r["v"] > .5) == vis)[k].mean()
        s = stations(r)
        m["mean_width_abs_error"] = abs((r["mid"] - y)[s].mean())
        m["mean_width_bias"] = (r["mid"] - y)[s].mean()
        fill = np.where(h, r["linear"], y)
        m["mean_width_abs_error_linear"] = abs((fill - y)[s].mean())
        ph.setdefault(r["parent"], {}).setdefault(r["name"], []).append(m)
    keys = list(m)
    ins = {p: {k: float(np.nanmean([np.nanmean([d[k] for d in ds]) if not all(np.isnan(d[k]) for d in ds) else np.nan for ds in v.values()])) for k in keys}
           for p, v in ph.items()}
    X = np.array([[ins[p][k] for k in keys] for p in ins])
    base = ("first_pass", "linear", "krig", "photo_linear", "photo_krig", "const")
    X = np.c_[X, np.stack([X[:, keys.index(f"hidden_mae_{b}")] - X[:, keys.index("hidden_mae_mid")] for b in base], 1)]
    keys += [f"gain_over_{b}" for b in base]
    rng = np.random.default_rng(seed)
    B = np.array([np.nanmean(X[rng.integers(0, len(X), len(X))], 0) for _ in range(boot)])
    M = {"inserts": len(ins), "photos": sum(len(v) for v in ph.values()), "pasted_cases": len(allr),
            "hidden_points": int(sum(r["h"].sum() for r in allr)),
            "summary": {k: {"mean": float(np.nanmean(X[:, i])), "ci95": [float(q) for q in np.nanpercentile(B[:, i], [2.5, 97.5])]} for i, k in enumerate(keys)},
            "per_insert": {p: dict(zip(keys, map(float, X[i]))) for i, p in enumerate(ins)},
            "photos_per_insert": {p: len(v) for p, v in ph.items()}}
    return M, ph


if __name__ == "__main__":
    main()
