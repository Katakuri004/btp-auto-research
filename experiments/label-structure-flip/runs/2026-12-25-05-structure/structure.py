"""Frozen synthetic screen (attempt 5): structured versus shape-matched and energy-matched
flank-wear label error.

Everything is constructed. No measured wear, no fitted machine parameters.
Within a seed, truth, the sensor proxy, the Gaussian label draws, the random signs and
the SD permutations are common random numbers shared by every arm.

Revisions after design review 2026-12-25-01 (status revise):
  R1 aligned-sign combined anchor, opposed version kept as secondary;
  R2 shape-matched control (random offset sign per row, SDs permuted within role and fold)
     is the structural comparator; the Gaussian energy-matched arm is the textbook reference;
     signed decision metric added;
  R3 truncated-history decision variant (held-out labels end at the first true crossing);
  R4 whole interval beyond threshold, direction recorded;
  recommendations: proxy constant sweep, clean-gap distribution, identical-arm check.
Revisions after design review 2026-12-25-02 (status revise):
  R1 for offset-bearing arms the two signed decision metrics leave the rubric and become a
     pre-registered positive control with a frozen truth-only prediction and band;
  R2/R3 disclosures in plan.json; reader_0 check extended to decision arrays; milder calls
     recorded for doubled arms; per-fold decision contrasts reported.
Revisions after design review 2026-12-25-03 (status revise):
  R1 for reader and deposit arms all decision metrics leave the rubric (rubric = rank and
     transfer) and join the positive control; combined arms keep unsigned decision metrics;
  R2 exact checks that truncated equals full decision metrics for reader and deposit arms and
     that deposit fold-1 decision contrasts are zero; band tightened to 0.02 (16000 draws).
Revisions after design review 2026-12-25-04 (status revise): text corrections in plan.json;
  reporting only: per-fold MAE of both controls and per-fold MAE contrasts, the learned
  prediction shift of every arm against clean, and two reported-only hetero arms whose ramp
  starts at 4.8 um (C45's first value). World, anchor and doubled arms, RNG streams, rubric,
  thresholds and positive-control values are unchanged.

Usage: py -3.12 structure.py OUTDIR [--seeds N]
"""
import csv
import json
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np

SEEDS = 5000
SPEEDS = np.array([-1, 0, 1])
INSERTS = 3
VISITS = 8
T = np.arange(1, VISITS + 1) / VISITS
# Feature configurations: (sigma_x mm, proxy speed gain, proxy speed offset mm). Index 0 is primary.
CONFIGS = ((0.03, 0.15, 0.02), (0.01, 0.15, 0.02), (0.06, 0.15, 0.02),
           (0.03, 0.0, 0.02), (0.03, 0.15, 0.0), (0.03, 0.0, 0.0))
SIGMA_R = 0.002               # same-reader repeat SD, mm (assumption)
SIGMA_0 = 0.0017              # constructed SD at VB 0.03 mm for the hetero ramp (not an early-life value)
CRIT = 0.30                   # replacement criterion, mm
LAMBDA = 1e-3
UM = 1000.0
FOLDS = (0, 2)                # held-out speed index: low, high
MODELS = ("exposure", "feature")
THRESH = {"rank": 0.10, "transfer_um": 5.0, "decision": 0.10, "decision_signed": 0.10,
          "decision_trunc": 0.10, "decision_signed_trunc": 0.10}
# Direction in which a crossing supports the harm premise of S-A.
HARM = {"rank": "up", "transfer_um": "both", "decision": "up", "decision_signed": "both",
        "decision_trunc": "up", "decision_signed_trunc": "both"}
# Arm pairs whose training AND test labels are identical in fold 0 (low speed held out),
# by construction: opposed offsets cancel, and a low-speed deposit acts only on test rows there.
SIGNED = ("decision_signed", "decision_signed_trunc")
DECISIONS = ("decision", "decision_signed", "decision_trunc", "decision_signed_trunc")
PURE_OFFSET_KINDS = ("reader", "deposit")
OFFSET_KINDS = ("reader", "deposit", "combined")
# Truth-only predictions from tools/truth_only_prediction.py (self-contained, 16000 separate
# truth draws, seed stream 99991225, label SD 2 um), computed before this attempt ran:
# structured minus shape control, mean over folds. Truncated metrics equal these exactly.
POSITIVE_CONTROL = {("reader_8", "decision"): 0.0082, ("reader_8", "decision_signed"): -0.2699,
                    ("reader_16", "decision"): 0.0656, ("reader_16", "decision_signed"): -0.5056,
                    ("deposit_-8", "decision"): -0.0042, ("deposit_-8", "decision_signed"): 0.1129,
                    ("deposit_-16", "decision"): -0.0112, ("deposit_-16", "decision_signed"): 0.2331}
POSITIVE_BAND = 0.02
DECLARED_IDENTICAL = {("combined_opposed", "hetero_12.5"), ("deposit_+4", "reader_4"),
                      ("deposit_+8", "reader_8"), ("deposit_+16", "reader_16")}


def build_arms():
    structured = []
    for b in (0.0, 4.0, 8.0, 16.0):
        structured.append({"name": f"reader_{b:g}", "kind": "reader", "b": b / UM})
    for s1 in (6.0, 12.5, 25.0):
        structured.append({"name": f"hetero_{s1:g}", "kind": "hetero", "s1": s1 / UM})
    for s1 in (12.5, 25.0):  # reported only: ramp start at C45's first value
        structured.append({"name": f"hetero_{s1:g}_s0_4.8", "kind": "hetero", "s1": s1 / UM,
                           "s0": 4.8 / UM})
    for bd in (-4.0, -8.0, -16.0, 4.0, 8.0, 16.0):
        structured.append({"name": f"deposit_{bd:+g}", "kind": "deposit", "bd": bd / UM})
    structured.append({"name": "combined", "kind": "combined", "b": -8.0 / UM, "s1": 12.5 / UM,
                       "bd": -8.0 / UM})
    structured.append({"name": "combined_opposed", "kind": "combined", "b": 8.0 / UM,
                       "s1": 12.5 / UM, "bd": -8.0 / UM})
    arms = [{"name": "clean", "kind": "clean"}]
    for arm in structured:
        arms.append(arm)
        arms.append({"name": f"shape_{arm['name']}", "kind": "shape", "parent": arm})
        arms.append({"name": f"gauss_{arm['name']}", "kind": "gauss", "parent": arm})
    return arms, structured


ARMS, STRUCTURED = build_arms()
NAMES = [a["name"] for a in ARMS]
INDEX = {n: i for i, n in enumerate(NAMES)}
ANCHOR = ["reader_8", "hetero_12.5", "deposit_-8", "combined"]
DOUBLE = ["reader_16", "hetero_25", "deposit_-16"]


def truth(rng):
    eta = rng.normal(0.0, 0.08, size=(3, INSERTS))
    level = 0.40 * (1 + 0.10 * SPEEDS[:, None]) * np.exp(eta)
    g = 0.55 * (1 - np.exp(-T / 0.12)) + 0.45 * T ** 3
    return 0.03 + level[..., None] * g  # mm, shape (speed, insert, visit)


def hetero_sd(vb, s1, s0=SIGMA_0):
    frac = np.clip((vb - 0.03) / 0.40, 0.0, 1.25)
    return s0 + (s1 - s0) * frac


def base_spec(arm, vb, speed_idx, role):
    """(bias, sd) arrays shaped like vb for a structured or clean arm."""
    kind = arm["kind"]
    zero = np.zeros_like(vb)
    low = (speed_idx == 0)[:, None, None] * np.ones_like(vb)
    if kind == "clean":
        return zero, zero
    if kind == "reader":
        return zero + (arm["b"] if role == "test" else 0.0), zero + SIGMA_R
    if kind == "hetero":
        return zero, hetero_sd(vb, arm["s1"], arm.get("s0", SIGMA_0))
    if kind == "deposit":
        return arm["bd"] * low, zero + SIGMA_R
    if kind == "combined":
        bias = (arm["b"] if role == "test" else 0.0) + arm["bd"] * low
        return bias, hetero_sd(vb, arm["s1"])
    raise ValueError(kind)


def arm_labels(arm, vb, speed_idx, role, zl, rsign, perm, mask=None):
    """Labels for one arm on the given rows. mask selects rows used for energy and
    permutation (truncated variant); rows outside the mask are returned unchanged from
    the structured parent and are never scored."""
    kind = arm["kind"]
    if kind in ("shape", "gauss"):
        bias, sd = base_spec(arm["parent"], vb, speed_idx, role)
    else:
        bias, sd = base_spec(arm, vb, speed_idx, role)
    if kind in ("clean", "reader", "hetero", "deposit", "combined"):
        return vb + bias + sd * zl
    m = np.ones(vb.shape, bool) if mask is None else mask
    b, s = bias[m], sd[m]
    if kind == "gauss":
        e = np.sqrt(np.mean(b ** 2 + s ** 2)) * zl[m]
    else:
        e = b * rsign[m] + s[perm(len(s))] * zl[m]
    out = vb + bias + sd * zl
    out[m] = vb[m] + e
    return out


def crossing(values, valid=None):
    hit = values >= CRIT
    if valid is not None:
        hit = hit & valid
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
    A = len(ARMS)
    shape = (seeds, len(CONFIGS), len(FOLDS), len(MODELS), A)
    mae_true, mae_obs = np.zeros(shape), np.zeros(shape)
    pred_shift = np.zeros(shape)  # mean test prediction minus clean-arm prediction, mm
    dec = {k: np.zeros((seeds, len(FOLDS), A)) for k in
           ("decision", "decision_signed", "decision_trunc", "decision_signed_trunc")}
    energy = np.zeros((seeds, len(FOLDS), 2, A))
    energy_trunc = np.zeros((seeds, len(FOLDS), A))
    crossed = np.zeros((seeds, len(FOLDS)))
    identical = []
    ridge_err = 0.0
    for seed in range(seeds):
        rng = np.random.default_rng([20261225, seed])
        vb = truth(rng)
        mount = rng.normal(0.0, 0.01, size=(3, INSERTS, 1))
        zx = rng.standard_normal(vb.shape)
        zl = rng.standard_normal(vb.shape)
        rsign = rng.choice(np.array([-1.0, 1.0]), size=vb.shape)
        tgrid = np.broadcast_to(T, vb.shape)
        for f, held in enumerate(FOLDS):
            tr = np.array([k for k in range(3) if k != held])
            te = np.array([held])
            labels = {}
            for r, (role, idx) in enumerate((("train", tr), ("test", te))):
                prng = np.random.default_rng([20261225, seed, 7, f, r])
                order = prng.permutation(vb[idx].size)

                def perm(n, order=order):
                    assert n == len(order)
                    return order
                cols = []
                for a, arm in enumerate(ARMS):
                    lab = arm_labels(arm, vb[idx], idx, role, zl[idx], rsign[idx], perm)
                    energy[seed, f, r, a] = np.mean((lab - vb[idx]) ** 2)
                    cols.append(lab)
                labels[role] = cols
            if seed < 50:
                for (i, ai), (j, aj) in combinations(
                        [(INDEX[s["name"]], s["name"]) for s in STRUCTURED], 2):
                    same = all(np.array_equal(labels[role][i], labels[role][j])
                               for role in ("train", "test"))
                    pair = tuple(sorted((ai, aj)))
                    declared = any(tuple(sorted(d)) == pair for d in DECLARED_IDENTICAL)
                    if same and not (declared and f == 0):
                        identical.append([seed, f, ai, aj])
                    if declared and f == 0 and not same:
                        identical.append([seed, f, ai, aj, "declared_but_different"])
            vte = vb[te]
            true_cross = crossing(vte)
            crossed[seed, f] = np.mean(true_cross < VISITS)
            # Truncated variant: held-out rows up to and including the first true crossing.
            vis = np.arange(VISITS)
            keep = vis[None, None, :] <= np.minimum(true_cross, VISITS - 1)[..., None]
            prng_t = np.random.default_rng([20261225, seed, 11, f])
            order_t = prng_t.permutation(int(keep.sum()))

            def perm_t(n, order=order_t):
                assert n == len(order)
                return order
            for a, arm in enumerate(ARMS):
                lab = labels["test"][a]
                lc = crossing(lab)
                dec["decision"][seed, f, a] = np.mean(lc != true_cross)
                dec["decision_signed"][seed, f, a] = np.mean(np.sign(lc - true_cross))
                lab_t = arm_labels(arm, vte, te, "test", zl[te], rsign[te], perm_t, mask=keep)
                energy_trunc[seed, f, a] = np.mean((lab_t - vte)[keep] ** 2)
                lct = crossing(lab_t, valid=keep)
                dec["decision_trunc"][seed, f, a] = np.mean(lct != true_cross)
                dec["decision_signed_trunc"][seed, f, a] = np.mean(np.sign(lct - true_cross))
            ytr = np.stack([c.reshape(-1) for c in labels["train"]], axis=1)
            yte = np.stack([c.reshape(-1) for c in labels["test"]], axis=1)
            vb_te = vte.reshape(-1)
            for k, (sx, gain, off) in enumerate(CONFIGS):
                x = ((1 + gain * SPEEDS[:, None, None]) * vb + off * SPEEDS[:, None, None]
                     + mount + sx * zx)
                for m, model in enumerate(MODELS):
                    xtr = design(tr, tgrid[tr], x[tr], model)
                    xte = design(te, tgrid[te], x[te], model)
                    pred = ridge_predict(xtr, ytr, xte)
                    if seed == 0:
                        ref = ridge_reference(xtr, ytr, xte)
                        ridge_err = max(ridge_err, float(np.max(np.abs(pred - ref))))
                    mae_true[seed, k, f, m] = np.mean(np.abs(pred - vb_te[:, None]), axis=0)
                    mae_obs[seed, k, f, m] = np.mean(np.abs(pred - yte), axis=0)
                    pred_shift[seed, k, f, m] = np.mean(pred - pred[:, [INDEX["clean"]]], axis=0)
    return mae_true, mae_obs, dec, energy, energy_trunc, crossed, identical, ridge_err, pred_shift


def ci(d):
    d = np.asarray(d, dtype=float)
    m = float(d.mean())
    h = float(1.96 * d.std(ddof=1) / np.sqrt(len(d)))
    return {"mean": m, "lo": m - h, "hi": m + h}


def per_seed(mae_true, mae_obs, dec, k, a):
    """Per-seed metric values for arm a at feature configuration k."""
    c = INDEX["clean"]
    clean_gap = mae_true[:, k, :, 0, c] - mae_true[:, k, :, 1, c]
    gap = mae_obs[:, k, :, 0, a] - mae_obs[:, k, :, 1, a]
    out = {
        "rank": (np.sign(gap) != np.sign(clean_gap)).mean(axis=1),
        "transfer_um": ((mae_obs[:, k, 0, 1, a] - mae_obs[:, k, 1, 1, a])
                        - (mae_true[:, k, 0, 1, c] - mae_true[:, k, 1, 1, c])) * UM,
    }
    for key in ("decision", "decision_signed", "decision_trunc", "decision_signed_trunc"):
        out[key] = dec[key][:, :, a].mean(axis=1)
    return out


def contrasts(mae_true, mae_obs, dec, k, pred_shift):
    out = {}
    for arm in STRUCTURED:
        s = INDEX[arm["name"]]
        vs = per_seed(mae_true, mae_obs, dec, k, s)
        rows = {"structured": {m: float(v.mean()) for m, v in vs.items()}}
        for ctrl in ("shape", "gauss"):
            vc = per_seed(mae_true, mae_obs, dec, k, INDEX[f"{ctrl}_{arm['name']}"])
            rows[ctrl] = {m: float(v.mean()) for m, v in vc.items()}
            rows[f"delta_vs_{ctrl}"] = {m: ci(vs[m] - vc[m]) for m in vs}
        for ctrl in ("shape", "gauss"):
            i = INDEX[f"{ctrl}_{arm['name']}"]
            rows[f"per_fold_delta_vs_{ctrl}"] = {
                key: {fold: ci(dec[key][:, fi, s] - dec[key][:, fi, i])
                      for fi, fold in enumerate(("fold0_low", "fold1_high"))}
                for key in ("decision", "decision_signed", "decision_trunc", "decision_signed_trunc")}
        for fold_i, fold in enumerate(("low", "high")):
            rows[f"mae_obs_feature_{fold}_um"] = float(mae_obs[:, k, fold_i, 1, s].mean() * UM)
            rows[f"mae_true_feature_{fold}_um"] = float(mae_true[:, k, fold_i, 1, s].mean() * UM)
        # Reporting only (review 04): per-fold MAE of both controls, per-fold MAE contrasts,
        # and the learned prediction shift against clean, so transfer can be decomposed.
        rows["per_fold_mae_obs_um"] = {
            nm: {f"{fold}_{model}": float(mae_obs[:, k, fi, mi, INDEX[nm]].mean() * UM)
                 for fi, fold in enumerate(("low", "high")) for mi, model in enumerate(MODELS)}
            for nm in (arm["name"], f"shape_{arm['name']}", f"gauss_{arm['name']}")}
        rows["per_fold_mae_delta_vs_shape_um"] = {
            f"{fold}_{model}": ci((mae_obs[:, k, fi, mi, s]
                                   - mae_obs[:, k, fi, mi, INDEX[f"shape_{arm['name']}"]]) * UM)
            for fi, fold in enumerate(("low", "high")) for mi, model in enumerate(MODELS)}
        rows["learned_shift_vs_clean_um"] = {
            nm: {f"{fold}_{model}": float(pred_shift[:, k, fi, mi, INDEX[nm]].mean() * UM)
                 for fi, fold in enumerate(("low", "high")) for mi, model in enumerate(MODELS)}
            for nm in (arm["name"], f"shape_{arm['name']}")}
        out[arm["name"]] = rows
    return out


def rubric_metrics(name):
    kind = next(a["kind"] for a in STRUCTURED if a["name"] == name)
    if kind in PURE_OFFSET_KINDS:
        return ["rank", "transfer_um"]
    return [m for m in THRESH if not (kind in OFFSET_KINDS and m in SIGNED)]


def classify(e, metric):
    t, h = THRESH[metric], HARM[metric]
    if e["lo"] >= t:
        return "harm" if h in ("up", "both") else "milder"
    if e["hi"] <= -t:
        return "harm" if h == "both" else "milder"
    if abs(e["mean"]) < t / 2 and e["lo"] > -t and e["hi"] < t:
        return "small"
    return "unresolved"


def decide(primary):
    calls = {n: {m: classify(primary[n]["delta_vs_shape"][m], m) for m in rubric_metrics(n)}
             for n in ANCHOR + DOUBLE}
    harm = [(n, m) for n in ANCHOR for m in calls[n] if calls[n][m] == "harm"]
    milder = [(n, m) for n in ANCHOR + DOUBLE for m in calls[n] if calls[n][m] == "milder"]
    if harm:
        outcome = "positive"
    elif all(calls[n][m] == "small" for n in ANCHOR + DOUBLE for m in calls[n]):
        outcome = "negative"
    else:
        outcome = "inconclusive"
    return outcome, harm, milder, calls


def main():
    out = Path(sys.argv[1])
    seeds = int(sys.argv[sys.argv.index("--seeds") + 1]) if "--seeds" in sys.argv else SEEDS
    out.mkdir(parents=True, exist_ok=True)
    start = time.time()
    mae_true, mae_obs, dec, energy, energy_trunc, crossed, identical, ridge_err, pred_shift = run(seeds)
    c = INDEX["clean"]
    rel = []
    for arm in STRUCTURED:
        s = INDEX[arm["name"]]
        for ctrl in ("shape", "gauss"):
            i = INDEX[f"{ctrl}_{arm['name']}"]
            for f in range(len(FOLDS)):
                for r in range(2):
                    es, ei = energy[:, f, r, s].mean(), energy[:, f, r, i].mean()
                    if es > 0:
                        rel.append(abs(ei - es) / es)
                es, ei = energy_trunc[:, f, s].mean(), energy_trunc[:, f, i].mean()
                if es > 0:
                    rel.append(abs(ei - es) / es)
    validity = {
        "clean_obs_equals_true_max_abs": float(np.max(np.abs(mae_obs[..., c] - mae_true[..., c]))),
        "ridge_vs_reference_max_abs_mm": ridge_err,
        "reader_0_equals_controls_max_abs": float(max(
            np.max(np.abs(mae_obs[..., INDEX["reader_0"]] - mae_obs[..., INDEX[f"{x}_reader_0"]]))
            for x in ("shape", "gauss"))),
        "reader_0_decisions_equal_controls_max_abs": float(max(
            np.max(np.abs(dec[k][:, :, INDEX["reader_0"]] - dec[k][:, :, INDEX[f"{x}_reader_0"]]))
            for k in dec for x in ("shape", "gauss"))),
        "true_crossing_within_visits_fraction": float(crossed.mean()),
        "energy_match_max_rel": float(max(rel)),
        "undeclared_identical_structured_arms": identical[:20],
        "nan_count": int(np.isnan(mae_obs).sum() + np.isnan(mae_true).sum()),
        "seeds": seeds,
    }
    validity["valid"] = bool(
        validity["clean_obs_equals_true_max_abs"] < 1e-12
        and validity["ridge_vs_reference_max_abs_mm"] < 1e-10
        and validity["reader_0_equals_controls_max_abs"] < 1e-12
        and validity["reader_0_decisions_equal_controls_max_abs"] < 1e-12
        and validity["true_crossing_within_visits_fraction"] >= 0.9
        and validity["energy_match_max_rel"] < 0.03
        and not identical
        and validity["nan_count"] == 0
        and seeds == SEEDS)
    tables = {f"config_{k}": contrasts(mae_true, mae_obs, dec, k, pred_shift) for k in range(len(CONFIGS))}
    pc = {}
    for (name, key), pred in POSITIVE_CONTROL.items():
        got = tables["config_0"][name]["delta_vs_shape"][key]["mean"]
        pc[f"{name}:{key}"] = {"predicted": pred, "realised": got,
                               "within_band": abs(got - pred) <= POSITIVE_BAND}
    # Exact identities claimed in plan.json method_basis.
    pure = [a for a in STRUCTURED if a["kind"] in PURE_OFFSET_KINDS]
    trunc_gap = 0.0
    for a in pure:
        for nm in (a["name"], f"shape_{a['name']}", f"gauss_{a['name']}"):
            i = INDEX[nm]
            trunc_gap = max(trunc_gap,
                            float(np.max(np.abs(dec["decision_trunc"][:, :, i] - dec["decision"][:, :, i]))),
                            float(np.max(np.abs(dec["decision_signed_trunc"][:, :, i]
                                                - dec["decision_signed"][:, :, i]))))
    dep_gap = 0.0
    for a in pure:
        if a["kind"] != "deposit":
            continue
        s_i = INDEX[a["name"]]
        for ctrl in ("shape", "gauss"):
            c_i = INDEX[f"{ctrl}_{a['name']}"]
            for key in DECISIONS:
                dep_gap = max(dep_gap, float(np.max(np.abs(dec[key][:, 1, s_i] - dec[key][:, 1, c_i]))))
    validity["offset_trunc_equals_full_max_abs"] = trunc_gap
    validity["deposit_fold1_decision_contrast_max_abs"] = dep_gap
    validity["valid"] = bool(validity["valid"] and trunc_gap < 1e-12 and dep_gap < 1e-12)
    validity["positive_control"] = pc
    validity["positive_control_pass"] = all(v["within_band"] for v in pc.values())
    validity["valid"] = bool(validity["valid"] and validity["positive_control_pass"])
    if validity["valid"]:
        outcome, harm, milder, calls = decide(tables["config_0"])
    else:
        outcome, harm, milder, calls = "invalid", [], [], {}
    gaps = {}
    for k in range(len(CONFIGS)):
        g = np.abs(mae_true[:, k, :, 0, c] - mae_true[:, k, :, 1, c]) * UM
        gaps[f"config_{k}"] = {"mean_abs_um": float(g.mean()), "frac_below_5um": float((g < 5).mean()),
                               "frac_below_10um": float((g < 10).mean())}
    summary = {
        "outcome": outcome,
        "harm_hits": harm,
        "milder_hits": milder,
        "calls_vs_shape": calls,
        "thresholds": THRESH,
        "rubric_metrics": {n: rubric_metrics(n) for n in ANCHOR + DOUBLE},
        "positive_control_band": POSITIVE_BAND,
        "harm_direction": HARM,
        "configs": [{"sigma_x_mm": a, "proxy_gain": b, "proxy_offset_mm": cc} for a, b, cc in CONFIGS],
        "anchor_arms": ANCHOR,
        "double_arms": DOUBLE,
        "clean_gap_distribution": gaps,
        "validity": validity,
        "contrasts": tables,
        "runtime_s": round(time.time() - start, 1),
        "numpy": np.__version__,
        "python": sys.version.split()[0],
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    with open(out / "contrasts.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["config", "arm", "block", "metric", "mean", "lo", "hi"])
        def emit(prefix, v):
            if len(prefix) == 3 and not isinstance(v, dict):
                prefix = prefix + [""]
            if isinstance(v, dict) and set(v) == {"mean", "lo", "hi"}:
                w.writerow(prefix + [v["mean"], v["lo"], v["hi"]])
            elif isinstance(v, dict):
                for kk, vv in v.items():
                    emit(prefix + [kk] if len(prefix) < 4 else prefix[:3] + [f"{prefix[3]}:{kk}"], vv)
            else:
                w.writerow(prefix + [v, "", ""])
        for key, tab in tables.items():
            for name, rows in tab.items():
                for block, v in rows.items():
                    emit([key, name, block], v)
    print(json.dumps({"outcome": outcome, "valid": validity["valid"], "runtime_s": summary["runtime_s"]}))


if __name__ == "__main__":
    main()
