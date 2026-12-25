"""Truth-only predictions for the offset arms' decision contrasts against the shape control.

Self-contained: re-implements the truth curves and the first-crossing rule from plan.json
(it imports nothing from structure.py). Structured label = VB + b (+ sd z); shape control =
VB + b * s (+ sd z) with s = +/-1 independently per row and the same z. Separate seed stream
99991225, N truth draws. Run: py -3.12 truth_only_prediction.py [N]
"""
import json, sys
import numpy as np

SPEEDS = np.array([-1, 0, 1]); INSERTS = 3; VISITS = 8
T = np.arange(1, VISITS + 1) / VISITS; CRIT = 0.30; UM = 1000.0; FOLDS = (0, 2)

def truth(rng):
    eta = rng.normal(0.0, 0.08, size=(3, INSERTS))
    level = 0.40 * (1 + 0.10 * SPEEDS[:, None]) * np.exp(eta)
    g = 0.55 * (1 - np.exp(-T / 0.12)) + 0.45 * T ** 3
    return 0.03 + level[..., None] * g

def crossing(v):
    hit = v >= CRIT
    return np.where(hit.any(-1), np.argmax(hit, -1), VISITS)

def metrics(lab, vb):
    lc, tc = crossing(lab), crossing(vb)
    return np.mean(lc != tc), np.mean(np.sign(lc - tc))

# offsets (um) on the held-out test labels per fold: (fold0_low, fold1_high)
ARMS = {"reader_8": (8, 8), "reader_16": (16, 16), "deposit_-8": (-8, 0), "deposit_-16": (-16, 0),
        "combined_offset_only": (-16, -8)}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 16000
out = {}
for sd_um in (0.0, 2.0):
    acc = {a: np.zeros((2, 2, N)) for a in ARMS}  # metric, fold, draw
    for seed in range(N):
        rng = np.random.default_rng([99991225, seed])
        vb = truth(rng)
        s = rng.choice(np.array([-1.0, 1.0]), size=vb.shape)
        z = rng.standard_normal(vb.shape)
        for f, held in enumerate(FOLDS):
            v, sv, zv = vb[[held]], s[[held]], z[[held]]
            for a, offs in ARMS.items():
                b = offs[f] / UM
                st = metrics(v + b + sd_um / UM * zv, v)
                sh = metrics(v + b * sv + sd_um / UM * zv, v)
                acc[a][0, f, seed] = st[0] - sh[0]
                acc[a][1, f, seed] = st[1] - sh[1]
    out[f"sd_{sd_um:g}um"] = {a: {m: {"fold0": round(float(x[i, 0].mean()), 4),
                                      "fold1": round(float(x[i, 1].mean()), 4),
                                      "mean_over_folds": round(float(x[i].mean()), 4),
                                      "mc_halfwidth": round(float(1.96 * x[i].mean(0).std() / np.sqrt(N)), 4)}
                                  for i, m in enumerate(("decision", "decision_signed"))}
                              for a, x in acc.items()}
print(json.dumps({"draws": N, "seed_stream": 99991225, "results": out}, indent=1))
