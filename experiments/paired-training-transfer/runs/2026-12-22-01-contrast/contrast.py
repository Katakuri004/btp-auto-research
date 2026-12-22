"""Grouped synthetic test of paired training for single-trace turning inference."""
import csv
import sys
import time
from pathlib import Path

import numpy as np

N = 192
SPEED = np.repeat([120, 180, 270], 3)
CASES = ("linear", "curved", "shift", "independent", "common", "flat")
MODELS = ("paired", "unpaired", "rotate1", "rotate2", "covariance", "restricted",
          "A", "exposure", "travel", "time", "median")
HOLD = (120, 270)
GROUPS = ("all", "first")


def require(ok, message):
    if not np.all(ok):
        raise AssertionError(message)


def campaign(seed):
    rng = np.random.Generator(np.random.PCG64(seed))

    def draw(radius, columns=8):
        return rng.uniform(-radius, radius, (9, columns))

    s = SPEED[:, None] / 180
    j = np.arange(8)
    travel = np.tile(.20 + .25*j, (9, 1))
    extra = (travel - .004*j) * (s - 1)
    minutes = (travel - .004*j) / (.18*s) + .004*j / .18
    W = .025 + draw(.005, 1) + (.095 + draw(.028, 1))*(travel + .45*extra)
    label = W + draw(.001)
    order = rng.choice([-1., 1.], (9, 4))
    z = np.stack((order, -order), axis=-1).reshape(9, 8)/2
    mount, visit = draw(2, 1), draw(4)
    noise_a, noise_b = draw(2), draw(2)
    other = draw(2, 1) + draw(4)
    require((label > 0) & (label < .35), "optical range")
    require(np.diff(W) > 0, "latent growth")
    require((z < 0).sum(axis=1) == 4, "balanced first cuts")
    x = np.broadcast_to(1/s-1, W.shape)
    return travel, extra, minutes, W, label, z, x, mount+visit, noise_a, noise_b, other


def features(x, z, label):
    w = (label-.15)/.1
    return np.stack((np.ones_like(x), x, z, w, x*w), axis=-1)


def design(x, *rest):
    return np.stack((np.ones_like(x), x, *rest), axis=-1)


def dot(X, coef):
    return np.einsum("nijp,np->nij", X, coef)


def fit(X, y, penalty=0., mate=None, rho=0.):
    """Batched normal equations. Unit diagonal row weights for every two-row fit."""
    n, k = len(y), X.shape[-1]
    X, y = X.reshape(n, -1, k), y.reshape(n, -1, 1)
    if mate is None:
        lhs, rhs = X, y
    else:
        B, d = mate[0].reshape(X.shape), mate[1].reshape(y.shape)
        r = np.asarray(rho).reshape(-1, 1, 1)
        lhs = np.concatenate((X-r*B, B-r*X), axis=1)
        rhs = np.concatenate((y-r*d, d-r*y), axis=1)
        X = np.concatenate((X, B), axis=1)
    xt = X.swapaxes(-1, -2)
    gram = xt @ lhs / X.shape[1] + penalty*np.diag([0.] + [1.]*(k-1))
    return np.linalg.solve(gram, xt @ rhs / X.shape[1])[..., 0]


def rotated(rows, step):
    chunks = rows.reshape(len(rows), 2, 3, 8, *rows.shape[3:])
    return np.roll(chunks, step, axis=2).reshape(rows.shape)


def scales(history, width, X, A):
    """Estimate single-trace and history residual scales without a held insert."""
    ew, ed = [], []
    for j in range(6):
        keep = np.arange(6) != j
        h = fit(history[:, keep], width[:, keep])
        a = fit(X[:, keep], A[:, keep], .002)
        ew.append(width[:, j:j+1] - dot(history[:, j:j+1], h))
        ed.append(A[:, j:j+1] - dot(X[:, j:j+1], a))
    return [np.mean(np.square(r), axis=(0, 2, 3))[:, None, None] for r in (ew, ed)]


def predict(t, held, label, A, B, travel, extra, minutes, x, z):
    """Training reads only t labels and mates. The test signal is A."""
    width, a, b = label[:, t], A[:, t], B[:, t]
    X = features(x[:, t], z[:, t], width)
    Y = features(np.zeros_like(x[:, t]), -z[:, t], width)
    tr, tm = design(travel), design(minutes)
    h = design(travel, extra)
    vW, vd = scales(h[:, t], width, X, a)
    require((vW > 0) & (vd > 0), "inner scale")
    prior = dot(h[:, held], fit(h[:, t], width))
    out = {"exposure": prior, "travel": dot(tr[:, held], fit(tr[:, t], width)),
           "time": dot(tm[:, held], fit(tm[:, t], width)),
           "median": np.broadcast_to(np.median(width, axis=(1, 2))[:, None, None], prior.shape)}
    coef = {"A": fit(X, a, .002), "unpaired": fit(X, a, .002, (Y, b)),
            "paired": fit(X, a, .002, (Y, b), .8)}
    # A two-row covariance fit uses only train residuals and equal marginal variances.
    ea = a-dot(X, coef["unpaired"])
    eb = b-dot(Y, coef["unpaired"])
    rho = (2*ea*eb).sum((1, 2)) / (ea**2+eb**2).sum((1, 2))
    coef["covariance"] = fit(X, a, .002, (Y, b), rho.clip(0, .95))
    restricted = fit(X[..., :4], a, .002, (Y[..., :4], b), .8)
    coef["restricted"] = np.pad(restricted, ((0, 0), (0, 1)))
    for step in (1, 2):
        coef[f"rotate{step}"] = fit(X, a, .002, (rotated(Y, step), rotated(b, step)), .8)
    # Verify the paired loss in its independent common/difference coordinates.
    c = np.concatenate((np.sqrt(.1)*(X+Y), np.sqrt(.9)*(X-Y)), axis=1)
    d = np.concatenate((np.sqrt(.1)*(a+b), np.sqrt(.9)*(a-b)), axis=1)
    require(abs(fit(c, d, .002) - coef["paired"]) < 1e-9, "covariance equivalence")
    for model, co in coef.items():
        p, q, r, u, v = co.T[:, :, None, None]
        slope = (u+v*x[:, held])/.1
        response = p+q*x[:, held]+r*z[:, held]+slope*(prior-.15)
        out[model] = prior + slope*vW/(vd+slope**2*vW)*(A[:, held]-response)
    pred = np.stack([out[m] for m in MODELS], axis=-1)
    require(np.isfinite(pred), "finite predictions")
    return pred.clip(0, .35), rho.clip(0, .95), coef["paired"][:, 4], coef["unpaired"][:, 4]


def evaluate(draws, case, speed):
    travel, extra, minutes, W, label, z, x, shared, na, nb, other = draws
    t, held = SPEED != speed, SPEED == speed
    require(t.sum() == 6 and held.sum() == 3, "whole inserts")
    ids = np.broadcast_to(np.flatnonzero(t)[None, :, None], (1, 6, 8))
    for step in (1, 2):
        partner = rotated(ids, step)
        require((partner != ids) & (SPEED[partner] == SPEED[ids]), "matched shuffle")
    w = (W-.15)/.1
    main = 0 if case == "flat" else 8
    inter = 0 if case in ("flat", "common") else 8
    curve = 16 if case == "curved" else 0
    A = 36 + 12*x + 1.5*z + (main+inter*x+curve*x*x)*w + shared + na
    B = 36 - 1.5*z + main*w + (other if case == "independent" else shared) + nb
    if case == "shift":
        A[:, held] += 4.
    args = (travel, extra, minutes, x, z)
    pred, rho, vp, vu = predict(t, held, label, A, B, *args)
    hidden, mates = label.copy(), B.copy()
    hidden[:, held] += 1000.
    mates[:, held] -= 1000.
    changed = predict(t, held, hidden, A, mates, *args)[0]
    require(pred == changed, "prediction used unavailable observations")
    error = abs(pred-label[:, held, :, None])
    all_visits = error.mean(axis=2)
    first = (error*(z[:, held, :, None] < 0)).sum(axis=2)/4
    return np.stack((all_visits, first), axis=2), np.column_stack((rho, vp, vu))


def interval(g):
    radius = 3*g.std(ddof=1)/np.sqrt(len(g))
    return g.mean(), g.mean()-radius, g.mean()+radius


def summarize(case, speed, grouped, diag):
    means = grouped.mean(axis=1)
    loss = dict(zip(MODELS, means.transpose(2, 0, 1)))
    loss["rotated"] = (loss["rotate1"] + loss["rotate2"])/2
    gains = {m: loss[m]-loss["paired"] for m in loss}
    passed = (gains["unpaired"][:, 0] >= .005) & (gains["rotated"][:, 0] >= .005)
    rows = []
    for i, group in enumerate(GROUPS):
        for model, g in gains.items():
            rows.append((case, speed, group, model, loss[model][:, i].mean(),
                         *interval(g[:, i]), (g[:, i] > 0).sum()))
    details = [(case, speed, seed, *d, int(ok)) for seed, d, ok in zip(SEEDS, diag, passed)]
    return rows, details, passed


SEEDS = range(221001, 221001 + N)


def write(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def run(directory):
    start = time.perf_counter()
    draws = tuple(np.stack(x) for x in zip(*(campaign(s) for s in SEEDS)))
    inserts, results, fits = [], [], []
    for case in CASES:
        flags = []
        for speed in HOLD:
            grouped, diag = evaluate(draws, case, speed)
            for n, seed in enumerate(SEEDS):
                for j, tool in enumerate(np.flatnonzero(SPEED == speed)):
                    inserts.append((case, speed, seed, tool, *grouped[n, j].ravel()))
            rows, details, passed = summarize(case, speed, grouped, diag)
            results.extend(rows)
            fits.extend(details)
            flags.append(passed)
        print(case, "both speeds", int((flags[0] & flags[1]).sum()), "/", N)
    require(len(inserts) == N*6*len(CASES) and len(fits) == N*2*len(CASES), "coverage")
    fields = " ".join(group+"_"+model for group in GROUPS for model in MODELS)
    write(directory/"insert.csv", "case speed seed insert "+fields, inserts)
    write(directory/"fits.csv", "case speed seed rho paired_interaction unpaired_interaction pass5", fits)
    write(directory/"grid.csv", "case speed group model mae_mm gain_mm low_mm high_mm wins", results)
    print("wall seconds", round(time.perf_counter()-start, 3))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
