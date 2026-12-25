"""Truth-only prediction of signed decision contrasts for offset arms (label SD -> 0).
Uses only the true VB curves and the offset; no label noise, no models, separate seed stream."""
import json, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import structure as S

def signed(lab, vb):
    tc = S.crossing(vb); lc = S.crossing(lab)
    return np.mean(np.sign(lc - tc))

def signed_trunc(lab, vb):
    tc = S.crossing(vb)
    keep = np.arange(S.VISITS)[None, None, :] <= np.minimum(tc, S.VISITS - 1)[..., None]
    lc = S.crossing(lab, valid=keep)
    return np.mean(np.sign(lc - tc))

N = 4000
arms = {"reader_8": ("reader", 8), "reader_16": ("reader", 16), "deposit_-8": ("deposit", -8), "deposit_-16": ("deposit", -16)}
res = {k: {"full": [[], []], "trunc": [[], []]} for k in arms}
for seed in range(N):
    rng = np.random.default_rng([99991225, seed])
    vb = S.truth(rng)
    rs = rng.choice(np.array([-1.0, 1.0]), size=vb.shape)
    for f, held in enumerate(S.FOLDS):
        v = vb[[held]]; r = rs[[held]]
        for name, (kind, b) in arms.items():
            off = b / S.UM
            if kind == "deposit" and held != 0:
                bias = 0.0 * v
            else:
                bias = off + 0.0 * v
            for key, fn in (("full", signed), ("trunc", signed_trunc)):
                res[name][key][f].append(fn(v + bias, v) - fn(v + bias * r, v))
out = {k: {key: {"fold0": float(np.mean(v[key][0])), "fold1": float(np.mean(v[key][1])),
                 "mean_over_folds": float(np.mean(np.array(v[key][0]) + np.array(v[key][1])) / 2)}
           for key in ("full", "trunc")} for k, v in res.items()}
print(json.dumps(out, indent=1))
