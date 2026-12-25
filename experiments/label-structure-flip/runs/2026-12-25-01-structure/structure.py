"""Frozen synthetic screen: structured versus equal-energy iid flank-wear label error.

Everything is constructed. No measured wear, no fitted machine parameters.
Truth, the sensor proxy and every label error share common random numbers within a
seed, so each structured arm is compared with its energy-matched iid arm on the same
world.

Usage: py -3.12 structure.py OUTDIR [--seeds N]
"""
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

SEEDS = 5000
SPEEDS = np.array([-1, 0, 1])
INSERTS = 3
VISITS = 8
T = np.arange(1, VISITS + 1) / VISITS
SIGMA_X = (0.01, 0.03, 0.06)  # feature noise, mm-equivalent
PRIMARY_SX = 1                # index of 0.03
SIGMA_R = 0.002               # same-reader repeat SD, mm
SIGMA_0 = 0.0017              # heteroscedastic SD at the fresh-edge end, mm (C45 low endpoint)
CRIT = 0.30                   # replacement criterion, mm
LAMBDA = 1e-3
UM = 1000.0
FOLDS = (0, 2)                # held-out speed index: low, high
MODELS = ("exposure", "feature")
THRESH = {"rank": 0.10, "transfer_um": 5.0, "decision": 0.10}


def build_arms():
    arms = [{"name": "clean", "kind": "clean"}]
    structured = []
    for b in (0.0, 4.0, 8.0, 16.0):
        structured.append({"name": f"reader_{b:g}", "kind": "reader", "b": b / UM})
    for s1 in (6.0, 12.5, 25.0):
        structured.append({"name": f"hetero_{s1:g}", "kind": "hetero", "s1": s1 / UM})
    for bd in (-4.0, -8.0, -16.0, 4.0, 8.0, 16.0):
        structured.append({"name": f"deposit_{bd:+g}", "kind": "deposit", "bd": bd / UM})
    structured.append({"name": "combined", "kind": "combined", "b": 8.0 / UM, "s1": 12.5 / UM,
                       "bd": -8.0 / UM})
    for arm in structured:
        arms.append(arm)
        arms.append({"name": f"match_{arm['name']}", "kind": "match", "parent": arm})
    return arms


ARMS = build_arms()
NAMES = [a["name"] for a in ARMS]
INDEX = {n: i for i, n in enumerate(NAMES)}
ANCHOR = ["reader_8", "hetero_12.5", "deposit_-8", "combined"]
DOUBLE = ["reader_16", "hetero_25", "deposit_-16"]


def truth(rng):
    eta = rng.normal(0.0, 0.08, size=(3, INSERTS))
    level = 0.40 * (1 + 0.10 * SPEEDS[:, None]) * np.exp(eta)
    g = 0.55 * (1 - np.exp(-T / 0.12)) + 0.45 * T ** 3
    return 0.03 + level[..., None] * g  # mm, shape (speed, insert, visit)


def hetero_sd(vb, s1):
    frac = np.clip((vb - 0.03) / 0.40, 0.0, 1.25)
    return SIGMA_0 + (s1 - SIGMA_0) * frac


def spec(arm, vb, speed_idx, role):
    """Return (bias, sd) arrays shaped like vb for one role of one fold."""
    kind = arm["kind"]
    zero = np.zeros_like(vb)
    low = (speed_idx == 0)[:, None, None] * np.ones_like(vb)
    if kind == "clean":
        return zero, zero
    if kind == "reader":
        return zero + (arm["b"] if role == "test" else 0.0), zero + SIGMA_R
    if kind == "hetero":
        return zero, hetero_sd(vb, arm["s1"])
    if kind == "deposit":
        return arm["bd"] * low, zero + SIGMA_R
    if kind == "combined":
        bias = (arm["b"] if role == "test" else 0.0) + arm["bd"] * low
        return bias, hetero_sd(vb, arm["s1"])
    if kind == "match":
        bias, sd = spec(arm["parent"], vb, speed_idx, role)
        energy = float(np.mean(bias ** 2 + sd ** 2))
        return zero, zero + np.sqrt(energy)
    raise ValueError(kind)


def crossing(values):
    hit = values >= CRIT
    first = np.argmax(hit, axis=-1)
    return np.where(hit.any(axis=-1), first, VISITS)


def design(speed_idx, t, x, model):
    s = SPEEDS[speed_idx][:, None, None] * np.ones_like(t)
    cols = [t, t ** 3, s] + ([x] if model == "feature" else [])
    return np.stack([c.reshape(-1) for c in cols], axis=1)


def ridge_predict(xtr, ytr, xte):
    mu, sd = xtr.mean(axis=0), xtr.std(axis=0)
    assert np.all(sd > 0)
    ztr, zte = (xtr - mu) / sd, (xte - mu) / sd
    n = len(ztr)
    ybar = ytr.mean(axis=0)
    gram = ztr.T @ ztr / n + LAMBDA * np.eye(ztr.shape[1])
    w = np.linalg.solve(gram, ztr.T @ (ytr - ybar) / n)
    return ybar + zte @ w


def ridge_reference(xtr, ytr, xte):
    """Independent augmented least-squares form for the validity check."""
    mu, sd = xtr.mean(axis=0), xtr.std(axis=0)
    ztr, zte = (xtr - mu) / sd, (xte - mu) / sd
    n, p = ztr.shape
    a = np.hstack([np.ones((n, 1)), ztr])
    pen = np.sqrt(n * LAMBDA) * np.hstack([np.zeros((p, 1)), np.eye(p)])
    coef = np.linalg.lstsq(np.vstack([a, pen]), np.vstack([ytr, np.zeros((p, ytr.shape[1]))]),
                           rcond=None)[0]
    return np.hstack([np.ones((len(zte), 1)), zte]) @ coef


def run(seeds):
    shape = (seeds, len(SIGMA_X), len(FOLDS), len(MODELS), len(ARMS))
    mae_true = np.zeros(shape)
    mae_obs = np.zeros(shape)
    model_dec = np.zeros((seeds, len(SIGMA_X), len(FOLDS), len(ARMS)))
    label_dec = np.zeros((seeds, len(FOLDS), len(ARMS)))
    energy = np.zeros((seeds, len(FOLDS), 2, len(ARMS)))   # realised label MSE, train/test
    crossed = np.zeros((seeds, len(FOLDS)))
    ridge_err = 0.0
    for seed in range(seeds):
        rng = np.random.default_rng([20261225, seed])
        vb = truth(rng)
        mount = rng.normal(0.0, 0.01, size=(3, INSERTS, 1))
        zx = rng.standard_normal(vb.shape)
        zl = rng.standard_normal(vb.shape)
        tgrid = np.broadcast_to(T, vb.shape)
        base_x = (1 + 0.15 * SPEEDS[:, None, None]) * vb + 0.02 * SPEEDS[:, None, None] + mount
        for f, held in enumerate(FOLDS):
            tr = np.array([k for k in range(3) if k != held])
            te = np.array([held])
            labels = {}
            for role, idx in (("train", tr), ("test", te)):
                cols = []
                for a, arm in enumerate(ARMS):
                    bias, sd = spec(arm, vb[idx], idx, role)
                    lab = vb[idx] + bias + sd * zl[idx]
                    energy[seed, f, 0 if role == "train" else 1, a] = np.mean((lab - vb[idx]) ** 2)
                    cols.append(lab.reshape(-1))
                labels[role] = np.stack(cols, axis=1)
            vb_te = vb[te].reshape(-1)
            l_te = labels["test"]
            true_cross = crossing(vb[te])
            crossed[seed, f] = np.mean(true_cross < VISITS)
            for a in range(len(ARMS)):
                lc = crossing(l_te[:, a].reshape(vb[te].shape))
                label_dec[seed, f, a] = np.mean(lc != true_cross)
            for k, sx in enumerate(SIGMA_X):
                x = base_x + sx * zx
                for m, model in enumerate(MODELS):
                    xtr = design(tr, tgrid[tr], x[tr], model)
                    xte = design(te, tgrid[te], x[te], model)
                    pred = ridge_predict(xtr, labels["train"], xte)
                    if seed == 0:
                        ref = ridge_reference(xtr, labels["train"], xte)
                        ridge_err = max(ridge_err, float(np.max(np.abs(pred - ref))))
                    mae_true[seed, k, f, m] = np.mean(np.abs(pred - vb_te[:, None]), axis=0)
                    mae_obs[seed, k, f, m] = np.mean(np.abs(pred - l_te), axis=0)
                    if model == "feature":
                        for a in range(len(ARMS)):
                            pc = crossing(pred[:, a].reshape(vb[te].shape))
                            model_dec[seed, k, f, a] = np.mean(pc != true_cross)
    return mae_true, mae_obs, model_dec, label_dec, energy, crossed, ridge_err


def ci(d):
    d = np.asarray(d, dtype=float)
    m = float(d.mean())
    h = float(1.96 * d.std(ddof=1) / np.sqrt(len(d)))
    return {"mean": m, "lo": m - h, "hi": m + h}


def contrasts(mae_true, mae_obs, model_dec, label_dec, k):
    c = INDEX["clean"]
    ex, ft = 0, 1
    clean_gap = mae_true[:, k, :, ex, c] - mae_true[:, k, :, ft, c]          # (seed, fold)
    out = {}
    for arm in ARMS:
        if arm["kind"] in ("clean", "match"):
            continue
        s, i = INDEX[arm["name"]], INDEX["match_" + arm["name"]]
        rows = {}
        rev = {}
        dist = {}
        for a in (s, i):
            gap = mae_obs[:, k, :, ex, a] - mae_obs[:, k, :, ft, a]
            rev[a] = (np.sign(gap) != np.sign(clean_gap)).mean(axis=1)
            dist[a] = ((mae_obs[:, k, 0, ft, a] - mae_obs[:, k, 1, ft, a])
                       - (mae_true[:, k, 0, ft, c] - mae_true[:, k, 1, ft, c])) * UM
        rows["rank_reversal_structured"] = float(rev[s].mean())
        rows["rank_reversal_iid"] = float(rev[i].mean())
        rows["delta_rank"] = ci(rev[s] - rev[i])
        rows["transfer_distortion_structured_um"] = float(dist[s].mean())
        rows["transfer_distortion_iid_um"] = float(dist[i].mean())
        rows["delta_transfer_um"] = ci(dist[s] - dist[i])
        lds, ldi = label_dec[:, :, s].mean(axis=1), label_dec[:, :, i].mean(axis=1)
        rows["label_decision_error_structured"] = float(lds.mean())
        rows["label_decision_error_iid"] = float(ldi.mean())
        rows["delta_decision"] = ci(lds - ldi)
        mds, mdi = model_dec[:, k, :, s].mean(axis=1), model_dec[:, k, :, i].mean(axis=1)
        rows["model_decision_error_structured"] = float(mds.mean())
        rows["model_decision_error_iid"] = float(mdi.mean())
        rows["model_decision_error_clean"] = float(model_dec[:, k, :, c].mean())
        rows["delta_model_decision"] = ci(mds - mdi)
        for fold_i, fold in enumerate(("low", "high")):
            rows[f"mae_obs_feature_{fold}_um_structured"] = float(mae_obs[:, k, fold_i, ft, s].mean() * UM)
            rows[f"mae_obs_feature_{fold}_um_iid"] = float(mae_obs[:, k, fold_i, ft, i].mean() * UM)
            rows[f"mae_true_feature_{fold}_um_structured"] = float(mae_true[:, k, fold_i, ft, s].mean() * UM)
            rows[f"mae_true_feature_{fold}_um_clean"] = float(mae_true[:, k, fold_i, ft, c].mean() * UM)
        out[arm["name"]] = rows
    return out


def crosses(entry, key, thr):
    e = entry[key]
    return abs(e["mean"]) >= thr and (e["lo"] > 0 or e["hi"] < 0)


def small(entry, key, thr):
    e = entry[key]
    return abs(e["mean"]) < thr / 2 and e["lo"] > -thr and e["hi"] < thr


def decide(primary):
    keys = (("delta_rank", THRESH["rank"]), ("delta_transfer_um", THRESH["transfer_um"]),
            ("delta_decision", THRESH["decision"]))
    hits = [(n, k) for n in ANCHOR for k, t in keys if crosses(primary[n], k, t)]
    if hits:
        return "positive", hits
    if all(small(primary[n], k, t) for n in ANCHOR + DOUBLE for k, t in keys):
        return "negative", []
    return "inconclusive", []


def main():
    out = Path(sys.argv[1])
    seeds = int(sys.argv[sys.argv.index("--seeds") + 1]) if "--seeds" in sys.argv else SEEDS
    out.mkdir(parents=True, exist_ok=True)
    start = time.time()
    mae_true, mae_obs, model_dec, label_dec, energy, crossed, ridge_err = run(seeds)
    c = INDEX["clean"]
    validity = {
        "clean_obs_equals_true_max_abs": float(np.max(np.abs(mae_obs[..., c] - mae_true[..., c]))),
        "ridge_vs_reference_max_abs_mm": ridge_err,
        "reader_0_equals_match_max_abs": float(np.max(np.abs(
            mae_obs[..., INDEX["reader_0"]] - mae_obs[..., INDEX["match_reader_0"]]))),
        "true_crossing_within_visits_fraction": float(crossed.mean()),
        "energy_match_max_rel": 0.0,
        "nan_count": int(np.isnan(mae_obs).sum() + np.isnan(mae_true).sum()),
        "seeds": seeds,
    }
    rel = []
    for arm in ARMS:
        if arm["kind"] in ("clean", "match"):
            continue
        s, i = INDEX[arm["name"]], INDEX["match_" + arm["name"]]
        for f in range(len(FOLDS)):
            for r in range(2):
                es, ei = energy[:, f, r, s].mean(), energy[:, f, r, i].mean()
                if es > 0:
                    rel.append(abs(ei - es) / es)
    validity["energy_match_max_rel"] = float(max(rel))
    validity["valid"] = bool(
        validity["clean_obs_equals_true_max_abs"] < 1e-12
        and validity["ridge_vs_reference_max_abs_mm"] < 1e-10
        and validity["reader_0_equals_match_max_abs"] < 1e-12
        and validity["true_crossing_within_visits_fraction"] >= 0.9
        and validity["energy_match_max_rel"] < 0.03
        and validity["nan_count"] == 0
        and seeds == SEEDS)
    tables = {f"sigma_x_{sx:g}": contrasts(mae_true, mae_obs, model_dec, label_dec, k)
              for k, sx in enumerate(SIGMA_X)}
    primary = tables[f"sigma_x_{SIGMA_X[PRIMARY_SX]:g}"]
    outcome, hits = decide(primary) if validity["valid"] else ("invalid", [])
    clean_gap = (mae_true[:, PRIMARY_SX, :, 0, c] - mae_true[:, PRIMARY_SX, :, 1, c]) * UM
    summary = {
        "outcome": outcome,
        "threshold_hits": hits,
        "thresholds": THRESH,
        "anchor_arms": ANCHOR,
        "double_arms": DOUBLE,
        "primary_sigma_x_mm": SIGMA_X[PRIMARY_SX],
        "clean_exposure_minus_feature_mae_um": {"low": ci(clean_gap[:, 0]), "high": ci(clean_gap[:, 1])},
        "validity": validity,
        "contrasts": tables,
        "runtime_s": round(time.time() - start, 1),
        "numpy": np.__version__,
        "python": sys.version.split()[0],
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    with open(out / "contrasts.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["sigma_x_mm", "arm", "metric", "mean", "lo", "hi"])
        for key, tab in tables.items():
            for name, rows in tab.items():
                for metric, v in rows.items():
                    if isinstance(v, dict):
                        w.writerow([key[8:], name, metric, v["mean"], v["lo"], v["hi"]])
                    else:
                        w.writerow([key[8:], name, metric, v, "", ""])
    print(json.dumps({"outcome": outcome, "hits": hits, "valid": validity["valid"],
                      "runtime_s": summary["runtime_s"]}))


if __name__ == "__main__":
    main()
