"""Same-speed synthetic waits. Run the command in plan.json after preflight."""
import csv
from pathlib import Path
import sys
import time

import numpy as np

# One duration T, with x measured from re-entry. All times are fractions of T.
WINDOWS = ((0.10, 0.30), (0.70, 0.90))
WAITS = np.repeat([[0.25, 1.0], [0.125, 0.75], [0.5, 2.0]], [8, 4, 4], axis=0)
FOLDS = {"shorter": slice(8, 12), "longer": slice(12, 16)}
CASES = ("cooling", "settling", "no_decay", "wear_only", "idle", "shift", "shuffle", "fast", "slow")
N = 48


def average_decay(tau, a, b):
    return tau * (np.exp(-a / tau) - np.exp(-b / tau)) / (b - a)


def proxy(wait, tau, lag=0.2, t=0.4):
    """One independent instrument tracking normalized heat deficit with lag."""
    initial = 1 - (tau * np.exp(-wait / tau) - lag * np.exp(-wait / lag)) / (tau - lag)
    return (initial * np.exp(-t / lag) + (1 - np.exp(-wait / tau)) * tau
            / (tau - lag) * (np.exp(-t / tau) - np.exp(-t / lag)))


def campaign(seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    shape = (16, 6, 2)  # insert, stage, chronological position

    def balanced():
        return np.argsort(rng.random(shape[:2]), axis=1) < 3

    first = balanced()
    swap = balanced()
    is_long = np.stack([first, ~first], axis=2)
    wait = WAITS[np.arange(16)[:, None, None], is_long.astype(int)]
    assert (is_long.sum(axis=1) == 3).all() and (is_long.sum(axis=2) == 1).all()

    def noise(limit, dims):
        return rng.uniform(-limit, limit, size=dims)

    width = (0.05 + noise(0.008, (16, 1, 1))
             + (0.035 + noise(0.003, (16, 1, 1))) * np.arange(6)[None, :, None])
    before = width + noise(0.001, width.shape)
    after = width + noise(0.001, width.shape)
    mount = noise(0.012, (16, 1, 1))
    errors = noise(0.035, (2, *shape))
    probe_error = noise(0.02, shape)
    assert (np.diff(width, axis=1) > 0).all() and (width > 0).all() and (width < 0.25).all()
    return width, before, after, mount, errors, probe_error, wait, is_long, swap


def observe(data, case):
    width, before, after, mount, errors, probe_error, wait, is_long, swap = data
    drift = 0.001 if case == "wear_only" else 0.0
    assert np.max(np.abs(after + drift - before)) <= 0.003
    tau = {"fast": 0.03, "slow": 5.0}.get(case, 0.5)
    clock = wait + 0.25 if case == "shift" else wait
    if case == "shuffle":
        clock = np.where(swap[:, :, None], wait[:, :, ::-1], wait)
        is_long = is_long ^ swap[:, :, None]
    trace = []
    for j, (a, b) in enumerate(WINDOWS):
        response = (1 - np.exp(-wait / tau)) * average_decay(tau, a, b)
        if case == "settling":
            response = wait / (wait + 0.35) * average_decay(0.6, a, b)
        elif case == "no_decay":
            response = 1 - np.exp(-wait / tau)
        elif case in {"wear_only", "idle"}:
            response = np.zeros_like(wait)
        assert (response >= 0).all() and (response <= 1).all()
        current = width + drift * (np.arange(2) + (a + b) / 2) / 2
        signal = 0 if case == "idle" else 2 * current
        trace.append(signal + mount + 0.30 * response + errors[j])
    instrument = proxy(wait, tau)
    assert (instrument >= 0).all() and (instrument <= 1).all()
    return trace, clock, is_long, instrument + probe_error, np.broadcast_to(before, wait.shape)


def predict(trace, clock, train_width):
    cols = [np.ones_like(clock), *trace]
    answers = []
    for timed in [False, True]:
        if timed:
            cols.append(1 - np.exp(-clock / 0.5))
        x = np.stack(cols, axis=-1).reshape(16, 12, -1)
        beta, _, rank, _ = np.linalg.lstsq(x[:8].reshape(96, -1), train_width.ravel(), rcond=None)
        assert rank == len(cols)
        answers.append((x @ beta).reshape(clock.shape))
    return answers


def score(data, case):
    trace, clock, is_long, instrument, target = observe(data, case)
    blind, timed = predict(trace, clock, target[:8])
    rows = {}
    for fold, group in FOLDS.items():
        sign = 2 * is_long[group].astype(int) - 1

        def effect(y):
            return (sign * y[group]).sum(axis=2).mean(axis=1)

        early, late, lagged = map(effect, (*trace, instrument))

        def mae(pred):
            return np.abs(target[group] - pred[group]).mean(axis=(1, 2))

        left, right = mae(blind), mae(timed)
        rows[fold] = np.column_stack((early, late, early - late, lagged, left, right, left - right))
        assert rows[fold].shape == (4, 7) and np.isfinite(rows[fold]).all()
    return rows


def signature(row):
    e, l, d, p = row[:4]
    return d - 0.004 >= 0.025 and abs(l) + 0.002 <= 0.6 * (e - 0.002) and p >= 0.10


def run(out):
    start = time.perf_counter()
    out.mkdir(exist_ok=True, parents=True)
    header = ["seed", "case", "fold"]
    cols = ["early", "late", "difference", "proxy", "blind_mm", "timed_mm", "gain_mm"]
    records = []
    with (out / "insert.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow([*header, "insert", *cols])
        for seed in range(22001, 22001 + N):
            data = campaign(seed)
            for case in CASES:
                scores = score(data, case)
                if case == "cooling":
                    reference = scores
                for fold, values in scores.items():
                    if case == "shift":
                        assert np.max(abs(values - reference[fold])) < 1e-10
                    for i, row in enumerate(values, start=FOLDS[fold].start):
                        writer.writerow([seed, case, fold, i, *row.tolist()])
                    mean = values.mean(axis=0)
                    records.append([seed, case, fold, *mean.tolist(), int(signature(mean)),
                                    int(mean[-1] - 0.002 >= 0.005), int(mean[-1] + 0.002 <= 0.001)])
    assert len(records) == N * len(CASES) * len(FOLDS)
    with (out / "campaign.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow([*header, *cols, "signature", "useful", "poor"])
        writer.writerows(records)
    print(f"{len(records)} campaign summaries, {4*len(records)} insert scores in {time.perf_counter()-start:.3f} s")
    for name in CASES:
        blocks = np.array([row[3:] for row in records if row[1] == name]).reshape(N, 2, -1)
        both = (blocks[:, :, 7] == 1).all(axis=1)
        print(name, "both signatures", both.sum(), "also both useful", (both & blocks[:, :, 8].all(axis=1)).sum())
        for index, fold in enumerate(FOLDS):
            x = blocks[:, index, :]
            print(fold, "means", x[:, :7].mean(axis=0), "gain range", x[:, 6].min(), x[:, 6].max(),
                  "signature, useful, poor counts", x[:, 7:].sum(axis=0))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
