"""Independent result check for label-structure-flip run 2026-12-25-05-structure.

Written by result-review-label-25. It does not import structure.py or the truth-only tool.
The world, arms, controls, metrics and rubric are re-implemented from plan.json text.
Constants that plan.json leaves as "illustrative" without a number were taken from the
pinned code's documented constants, so that common random numbers can be reproduced:
ridge penalty 1e-3 on population-standardised columns with an unpenalised intercept,
visit times k/8 (k = 1..8), the hetero ramp clipped at 1.25 x (VB - 0.03)/0.40, and the
RNG stream layout ([20261225, seed] for truth, mount, zx, zl, signs; [.., seed, 7, fold, role]
and [.., seed, 11, fold] for the SD permutations).

Numerical routes differ from the executor's:
  * ridge: SVD of the centred, standardised training design (shrinkage s/(s^2 + n*lambda)),
    not normal equations; checked against an explicit closed form on seed 0;
  * labels: explicit per-row (bias, sd) tables; shape control = bias * sign + sd[perm] * z,
    Gaussian = RMS(bias^2 + sd^2) * z, per role and fold (truncated: over retained rows);
  * first crossing, rank, transfer and decision metrics written afresh;
  * classify/decide re-implemented from the positive_if / negative_if text.

Modes:
  exact      seeds 0..N-1 on the documented streams; compares every contrast mean, interval and
             per-fold block of summary.json (should agree to floating-point roundoff).
  replicate  independent seed base 7031, signs from integers(), permutations from the seed's own
             generator: an in-distribution replication, compared within combined MC error.
  probe      documented streams plus reviewer-only arms reader_-4, reader_-8, reader_-16 (negative
             train-to-test offsets; not in the frozen plan, never part of the outcome). Used to test
             the report's attribution of the deposit and combined rank effects to the learned slope.
             Per-fold rank contrasts (rank_fold0, rank_fold1) are written in every mode.

Usage: py -3.12 independent_check.py [exact|replicate|probe] [N] [out.json]
"""
import json
import math
import os
import sys

import numpy as np

RUN = os.path.dirname(os.path.abspath(__file__))
MODE = sys.argv[1] if len(sys.argv) > 1 else "exact"
N = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
OUT = sys.argv[3] if len(sys.argv) > 3 else None

UM = 1000.0
SPD = np.array([-1.0, 0.0, 1.0])
NV = 8
TV = np.arange(1, NV + 1) / NV
CRIT = 0.30
LAM = 1e-3
SR = 2.0 / UM          # same-reader repeat SD (plan input_provenance)
S0 = 1.7 / UM          # hetero ramp start (plan)
CONFIGS = [(0.03, 0.15, 0.02), (0.01, 0.15, 0.02), (0.06, 0.15, 0.02),
           (0.03, 0.0, 0.02), (0.03, 0.15, 0.0), (0.03, 0.0, 0.0)]
HELD = (0, 2)

# Structured arms as listed in plan.json comparator.
STRUCT = []
for b in (0, 4, 8, 16):
    STRUCT.append(("reader_%g" % b, dict(kind="reader", b=b / UM)))
for s1 in (6, 12.5, 25):
    STRUCT.append(("hetero_%g" % s1, dict(kind="hetero", s1=s1 / UM, s0=S0)))
for s1 in (12.5, 25):
    STRUCT.append(("hetero_%g_s0_4.8" % s1, dict(kind="hetero", s1=s1 / UM, s0=4.8 / UM)))
for bd in (-4, -8, -16, 4, 8, 16):
    STRUCT.append(("deposit_%+g" % bd, dict(kind="deposit", bd=bd / UM)))
STRUCT.append(("combined", dict(kind="combined", b=-8 / UM, s1=12.5 / UM, bd=-8 / UM)))
STRUCT.append(("combined_opposed", dict(kind="combined", b=8 / UM, s1=12.5 / UM, bd=-8 / UM)))
if MODE == "probe":
    # Reviewer sensitivity only, not in the frozen plan: negative train-to-test reader offsets on
    # the documented streams (no draw depends on the arm list). In fold 0, reader_-16 test and
    # training labels equal deposit_-16's, so its fold-0 contrasts must equal deposit_-16's.
    for b in (-4, -8, -16):
        STRUCT.append(("reader_%g" % b, dict(kind="reader", b=b / UM)))
NS = len(STRUCT)
# column layout: 0 clean, then for each structured arm j: 1+3j structured, 2+3j shape, 3+3j gauss
NA = 1 + 3 * NS


def ramp(vb, s1, s0):
    return s0 + (s1 - s0) * np.clip((vb - 0.03) / 0.40, 0.0, 1.25)


def spec(p, vb, low, role):
    """Per-row bias and SD (mm) for structured spec p on rows vb; low marks low-speed rows."""
    k = p["kind"]
    if k == "reader":
        return np.full_like(vb, p["b"] if role == 1 else 0.0), np.full_like(vb, SR)
    if k == "hetero":
        return np.zeros_like(vb), ramp(vb, p["s1"], p["s0"])
    if k == "deposit":
        return np.where(low, p["bd"], 0.0), np.full_like(vb, SR)
    if k == "combined":
        return (p["b"] if role == 1 else 0.0) + np.where(low, p["bd"], 0.0), ramp(vb, p["s1"], S0)
    raise ValueError(k)


def three_labels(p, vb, low, role, z, sg, order):
    """Structured, shape-matched and Gaussian labels on the given (flat) rows."""
    bias, sd = spec(p, vb, low, role)
    st = vb + bias + sd * z
    sh = vb + bias * sg + sd[order] * z
    ga = vb + math.sqrt(float(np.mean(bias ** 2 + sd ** 2))) * z
    return st, sh, ga, bias, sd


def first_cross(lab2d, valid=None):
    """lab2d: inserts x visits. Index of first visit with label >= CRIT, else NV."""
    out = np.full(lab2d.shape[0], NV)
    for i in range(lab2d.shape[0]):
        for v in range(NV):
            if (valid is None or valid[i, v]) and lab2d[i, v] >= CRIT:
                out[i] = v
                break
    return out


def ridge_svd(Xtr, Ytr, Xte):
    mu = Xtr.mean(0)
    sdv = np.sqrt(((Xtr - mu) ** 2).mean(0))
    Ztr, Zte = (Xtr - mu) / sdv, (Xte - mu) / sdv
    n = Ztr.shape[0]
    yb = Ytr.mean(0)
    U, s, Vt = np.linalg.svd(Ztr, full_matrices=False)
    W = Vt.T @ ((s / (s ** 2 + n * LAM))[:, None] * (U.T @ (Ytr - yb)))
    return yb + Zte @ W


def ridge_closed(Xtr, Ytr, Xte):
    """Explicit minimiser of (1/n)|y - b0 - Zw|^2 + lam |w|^2 via the full (p+1) system."""
    mu = Xtr.mean(0)
    sdv = Xtr.std(0)
    Ztr, Zte = (Xtr - mu) / sdv, (Xte - mu) / sdv
    n, p = Ztr.shape
    A = np.hstack([np.ones((n, 1)), Ztr])
    P = np.diag([0.0] + [n * LAM] * p)
    coef = np.linalg.solve(A.T @ A + P, A.T @ Ytr)
    return np.hstack([np.ones((len(Zte), 1)), Zte]) @ coef


def simulate():
    K = len(CONFIGS)
    mae_obs = np.zeros((N, K, 2, 2, NA))
    mae_true = np.zeros((N, K, 2, 2, NA))
    shift = np.zeros((N, K, 2, 2, NA))
    dec = np.zeros((N, 2, NA, 4))          # decision, signed, trunc, signed_trunc
    energy = np.zeros((N, 2, 3, NA))       # role 0 train, 1 test, 2 truncated test
    crossed = np.zeros((N, 2))
    resid_rms = np.zeros((N, 2))           # clean feature model test residual RMS (config 0), mm
    resid_sign = np.zeros((N, 2))          # mean sign of clean feature residual (pred - truth)
    ridge_dev = 0.0
    for seed in range(N):
        if MODE in ("exact", "probe"):
            g = np.random.default_rng([20261225, seed])
        else:
            g = np.random.default_rng([7031, seed])
        eta = g.normal(0.0, 0.08, size=(3, 3))
        mount = g.normal(0.0, 0.01, size=(3, 3, 1))
        zx = g.standard_normal((3, 3, NV))
        zl = g.standard_normal((3, 3, NV))
        if MODE in ("exact", "probe"):
            sg = g.choice(np.array([-1.0, 1.0]), size=(3, 3, NV))
        else:
            sg = g.integers(0, 2, size=(3, 3, NV)) * 2.0 - 1.0
        L = 0.40 * (1.0 + 0.10 * SPD[:, None]) * np.exp(eta)
        shape_t = 0.55 * (1.0 - np.exp(-TV / 0.12)) + 0.45 * TV ** 3
        vb = 0.03 + L[:, :, None] * shape_t[None, None, :]
        for f, h in enumerate(HELD):
            sp = {0: [k for k in range(3) if k != h], 1: [h]}
            lab = {}
            for role in (0, 1):
                idx = sp[role]
                v = vb[idx].ravel()
                low = np.repeat(np.array(idx) == 0, 3 * NV)
                z, s_ = zl[idx].ravel(), sg[idx].ravel()
                if MODE in ("exact", "probe"):
                    order = np.random.default_rng([20261225, seed, 7, f, role]).permutation(v.size)
                else:
                    order = g.permutation(v.size)
                Y = np.zeros((v.size, NA))
                Y[:, 0] = v
                for j, (nm, p) in enumerate(STRUCT):
                    st, sh, ga, _, _ = three_labels(p, v, low, role, z, s_, order)
                    Y[:, 1 + 3 * j], Y[:, 2 + 3 * j], Y[:, 3 + 3 * j] = st, sh, ga
                energy[seed, f, role] = ((Y - v[:, None]) ** 2).mean(0)
                lab[role] = Y
            # decisions on held-out rows (3 inserts x 8 visits)
            vte = vb[h]
            tc = first_cross(vte)
            crossed[seed, f] = np.mean(tc < NV)
            keep = np.arange(NV)[None, :] <= np.minimum(tc, NV - 1)[:, None]
            kidx = np.nonzero(keep.ravel())[0]
            if MODE in ("exact", "probe"):
                order_t = np.random.default_rng([20261225, seed, 11, f]).permutation(kidx.size)
            else:
                order_t = g.permutation(kidx.size)
            vflat = vte.ravel()
            zt, st_ = zl[h].ravel()[kidx], sg[h].ravel()[kidx]
            lowt = np.full(kidx.size, h == 0)
            Yt = np.zeros((NV * 3, NA))
            Yt[:, 0] = vflat
            for j, (nm, p) in enumerate(STRUCT):
                Yt[:, 1 + 3 * j] = lab[1][:, 1 + 3 * j]
                _, sh, ga, _, _ = three_labels(p, vflat[kidx], lowt, 1, zt, st_, order_t)
                Yt[:, 2 + 3 * j] = lab[1][:, 2 + 3 * j]
                Yt[:, 3 + 3 * j] = lab[1][:, 3 + 3 * j]
                Yt[kidx, 2 + 3 * j] = sh
                Yt[kidx, 3 + 3 * j] = ga
            energy[seed, f, 2] = ((Yt[kidx] - vflat[kidx, None]) ** 2).mean(0)
            for a in range(NA):
                lc = first_cross(lab[1][:, a].reshape(3, NV))
                lct = first_cross(Yt[:, a].reshape(3, NV), valid=keep)
                dec[seed, f, a] = [np.mean(lc != tc), np.mean(np.sign(lc - tc)),
                                   np.mean(lct != tc), np.mean(np.sign(lct - tc))]
            # models
            ttr = np.tile(TV, 3 * len(sp[0]))
            tte = np.tile(TV, 3)
            str_ = np.repeat(SPD[sp[0]], 3 * NV)
            ste = np.repeat(SPD[[h]], 3 * NV)
            for k, (sx, gain, off) in enumerate(CONFIGS):
                x = (1.0 + gain * SPD[:, None, None]) * vb + off * SPD[:, None, None] + mount + sx * zx
                xtr, xte = x[sp[0]].ravel(), x[[h]].ravel()
                for m in (0, 1):
                    ctr = [ttr, ttr ** 3, str_] + ([xtr] if m == 1 else [])
                    cte = [tte, tte ** 3, ste] + ([xte] if m == 1 else [])
                    Xtr, Xte = np.column_stack(ctr), np.column_stack(cte)
                    P = ridge_svd(Xtr, lab[0], Xte)
                    if seed == 0:
                        ridge_dev = max(ridge_dev, float(np.abs(P - ridge_closed(Xtr, lab[0], Xte)).max()))
                    mae_obs[seed, k, f, m] = np.abs(P - lab[1]).mean(0)
                    mae_true[seed, k, f, m] = np.abs(P - vflat[:, None]).mean(0)
                    shift[seed, k, f, m] = (P - P[:, [0]]).mean(0)
                    if k == 0 and m == 1:
                        r = P[:, 0] - vflat
                        resid_rms[seed, f] = np.sqrt(np.mean(r ** 2))
                        resid_sign[seed, f] = np.mean(np.sign(r))
    return mae_obs, mae_true, shift, dec, energy, crossed, resid_rms, resid_sign, ridge_dev


THRESH = {"rank": 0.10, "transfer_um": 5.0, "decision": 0.10, "decision_signed": 0.10,
          "decision_trunc": 0.10, "decision_signed_trunc": 0.10}
HARM = {"rank": "up", "transfer_um": "both", "decision": "up", "decision_signed": "both",
        "decision_trunc": "up", "decision_signed_trunc": "both"}
DKEYS = ["decision", "decision_signed", "decision_trunc", "decision_signed_trunc"]
ANCHOR = ["reader_8", "hetero_12.5", "deposit_-8", "combined"]
DOUBLE = ["reader_16", "hetero_25", "deposit_-16"]


def rubric(name):
    # plan.json metric: reader/deposit rank+transfer; combined arms rank, transfer, decision,
    # decision_trunc; hetero arms all six.
    if name.startswith("reader") or name.startswith("deposit"):
        return ["rank", "transfer_um"]
    if name.startswith("combined"):
        return ["rank", "transfer_um", "decision", "decision_trunc"]
    return list(THRESH)


def call(e, m):
    t, h = THRESH[m], HARM[m]
    if e["lo"] >= t:                      # whole interval above +threshold
        return "harm"                     # every metric is harm-up or harm-both
    if e["hi"] <= -t:                     # whole interval below -threshold
        return "harm" if h == "both" else "milder"
    if abs(e["mean"]) < t / 2 and e["lo"] > -t and e["hi"] < t:
        return "small"
    return "unresolved"


def decide(table):
    calls = {n: {m: call(table[n][m], m) for m in rubric(n)} for n in ANCHOR + DOUBLE}
    harm = [(n, m) for n in ANCHOR for m in calls[n] if calls[n][m] == "harm"]
    if harm:
        return "positive", calls
    if all(c == "small" for n in calls for c in calls[n].values()):
        return "negative", calls
    return "inconclusive", calls


def ci(d):
    d = np.asarray(d, float)
    mu = float(d.mean())
    hw = float(1.96 * d.std(ddof=1) / math.sqrt(len(d)))
    return {"mean": mu, "lo": mu - hw, "hi": mu + hw, "hw": hw}


def metrics(mae_obs, mae_true, dec, k, a):
    gap_clean = mae_true[:, k, :, 0, 0] - mae_true[:, k, :, 1, 0]
    gap = mae_obs[:, k, :, 0, a] - mae_obs[:, k, :, 1, a]
    flip = (np.sign(gap) != np.sign(gap_clean)).astype(float)
    out = {"rank": flip.mean(1),
           "rank_fold0": flip[:, 0], "rank_fold1": flip[:, 1],
           "transfer_um": UM * ((mae_obs[:, k, 0, 1, a] - mae_obs[:, k, 1, 1, a])
                                - (mae_true[:, k, 0, 1, 0] - mae_true[:, k, 1, 1, 0]))}
    for i, key in enumerate(DKEYS):
        out[key] = dec[:, :, a, i].mean(1)
    return out


def main():
    import time
    t0 = time.time()
    mae_obs, mae_true, shift, dec, energy, crossed, rrms, rsign, ridge_dev = simulate()
    res = {"mode": MODE, "seeds": N, "runtime_s": round(time.time() - t0, 1)}
    names = [nm for nm, _ in STRUCT]
    col = {nm: 1 + 3 * j for j, nm in enumerate(names)}
    # validity
    rel = []
    for nm in names:
        s = col[nm]
        for c in (s + 1, s + 2):
            for f in range(2):
                for r in range(3):
                    es, ec = energy[:, f, r, s].mean(), energy[:, f, r, c].mean()
                    if es > 0:
                        rel.append(abs(ec - es) / es)
    r0 = col["reader_0"]
    res["validity"] = {
        "clean_obs_equals_true_max_abs": float(np.abs(mae_obs[..., 0] - mae_true[..., 0]).max()),
        "ridge_svd_vs_closed_form_max_abs_mm_seed0": ridge_dev,
        "reader_0_mae_vs_controls_max_abs": float(max(np.abs(mae_obs[..., r0] - mae_obs[..., r0 + i]).max() for i in (1, 2))),
        "reader_0_decisions_vs_controls_max_abs": float(max(np.abs(dec[:, :, r0] - dec[:, :, r0 + i]).max() for i in (1, 2))),
        "true_cross_fraction": float(crossed.mean()),
        "energy_match_max_rel": float(max(rel)),
        "nan": int(np.isnan(mae_obs).sum()),
        "offset_trunc_equals_full_max_abs": float(max(
            max(np.abs(dec[:, :, col[nm] + i, 2] - dec[:, :, col[nm] + i, 0]).max(),
                np.abs(dec[:, :, col[nm] + i, 3] - dec[:, :, col[nm] + i, 1]).max())
            for nm in names if nm.startswith(("reader", "deposit")) for i in range(3))),
        "deposit_fold1_contrast_max_abs": float(max(
            np.abs(dec[:, 1, col[nm]] - dec[:, 1, col[nm] + i]).max()
            for nm in names if nm.startswith("deposit") for i in (1, 2))),
    }
    res["clean_feature_resid_rms_um"] = {"fold0": float(rrms[:, 0].mean() * UM), "fold1": float(rrms[:, 1].mean() * UM)}
    res["clean_feature_resid_sign_mean"] = {"fold0": float(rsign[:, 0].mean()), "fold1": float(rsign[:, 1].mean())}
    tables = {}
    for k in range(len(CONFIGS)):
        tab = {}
        for nm in names:
            s = col[nm]
            vs = metrics(mae_obs, mae_true, dec, k, s)
            row = {}
            for ci_name, off in (("shape", 1), ("gauss", 2)):
                vc = metrics(mae_obs, mae_true, dec, k, s + off)
                row["delta_vs_" + ci_name] = {m: ci(vs[m] - vc[m]) for m in vs}
                row["per_fold_delta_vs_" + ci_name] = {
                    key: {fn: ci(dec[:, fi, s, i] - dec[:, fi, s + off, i]) for fi, fn in enumerate(("fold0_low", "fold1_high"))}
                    for i, key in enumerate(DKEYS)}
            row["per_fold_mae_delta_vs_shape_um"] = {
                "%s_%s" % (fn, mn): ci(UM * (mae_obs[:, k, fi, mi, s] - mae_obs[:, k, fi, mi, s + 1]))
                for fi, fn in enumerate(("low", "high")) for mi, mn in enumerate(("exposure", "feature"))}
            row["learned_shift_um"] = {
                "%s_%s" % (fn, mn): float(UM * shift[:, k, fi, mi, s].mean())
                for fi, fn in enumerate(("low", "high")) for mi, mn in enumerate(("exposure", "feature"))}
            tab[nm] = row
        tables["config_%d" % k] = tab
        g = np.abs(mae_true[:, k, :, 0, 0] - mae_true[:, k, :, 1, 0]) * UM
        tab["_clean_gap"] = {"mean_abs_um": float(g.mean()), "frac_below_5um": float((g < 5).mean()),
                             "frac_below_10um": float((g < 10).mean())}
    res["tables"] = tables
    prim = {nm: tables["config_0"][nm]["delta_vs_shape"] for nm in ANCHOR + DOUBLE}
    outcome, calls = decide(prim)
    res["own_outcome"], res["own_calls"] = outcome, calls
    print(json.dumps({"mode": MODE, "seeds": N, "outcome": outcome, "calls": calls,
                      "validity": res["validity"], "runtime_s": res["runtime_s"]}, indent=1))
    if OUT:
        with open(OUT, "w") as fh:
            json.dump(res, fh)


if __name__ == "__main__":
    main()
