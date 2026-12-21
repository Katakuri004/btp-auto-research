"""Independent reconstruction for q-0012. Run next to the committed result files.

Numerical convolution of the heat response and lag, normal equations for the
regressions. Do not import the generator. Use the registered random stream.
"""
import csv
from functools import lru_cache
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
NODES, WEIGHTS = np.polynomial.legendre.leggauss(64)
COLS = ["early", "late", "difference", "proxy", "blind_mm", "timed_mm", "gain_mm"]
FLAGS = ["signature", "useful", "poor"]
SCENARIOS = ("cooling", "settling", "no_decay", "wear_only", "idle",
             "shift", "shuffle", "fast", "slow")
TESTS = {"shorter": range(8, 12), "longer": range(12, 16)}
WAITS = [(0.25, 1)] * 8 + [(0.125, 0.75)] * 4 + [(0.5, 2)] * 4


def integrate(func, left, right):
    x = left + (right - left) * (1 + NODES) / 2
    return (right - left) * (WEIGHTS @ func(x)) / 2


@lru_cache(None)
def physical(w, case):
    tau = 0.03 if case == "fast" else 5 if case == "slow" else 0.5
    deficit = -np.expm1(-w / tau)

    def instrument(x):
        state = np.where(x < 0, -np.expm1(-(x + w) / tau), deficit * np.exp(-x / tau))
        return 5 * np.exp(5 * (x - 0.4)) * state

    proxy = integrate(instrument, -w, 0) + integrate(instrument, 0, 0.4)
    assert 0 <= proxy <= 1

    def vibration(x):
        if case == "settling":
            return w * np.exp(-x / 0.6) / (w + 0.35)
        if case == "no_decay":
            return np.full_like(x, deficit)
        if case in ("idle", "wear_only"):
            return np.zeros_like(x)
        return deficit * np.exp(-x / tau)

    return np.array([5 * integrate(vibration, t - 0.1, t + 0.1)
                     for t in (0.2, 0.8)]), proxy


def generate(seed):
    rng = np.random.Generator(np.random.PCG64(seed))

    def uniform(shape, bound):
        return (2 * rng.random(shape) - 1) * bound

    orders, swaps = [(np.argsort(rng.random((16, 6))) < 3) for _ in range(2)]
    assert np.all(orders.sum(1) == 3) and np.all(swaps.sum(1) == 3)
    base = 0.05 + uniform((16, 1), 0.008)
    step = 0.035 + uniform((16, 1), 0.003)
    width = base + np.arange(6) * step
    before, after = [width + uniform((16, 6), 0.001) for _ in range(2)]
    assert np.all(np.diff(width) > 0) and width.min() > 0 and width.max() < 0.25
    assert max(abs(after + d - before).max() for d in (0, 0.001)) <= 0.003
    mount = uniform(16, 0.012)
    vibration = uniform((2, 16, 6, 2), 0.035)
    lag = uniform((16, 6, 2), 0.02)
    return orders, swaps, width, before, mount, vibration, lag


def reconstruct(inputs, case):
    orders, swaps, width, before, mount, vibration, lag = inputs
    inputs = []
    for i in range(16):
        for j in range(6):
            for pos in range(2):
                long = int(orders[i, j]) ^ pos
                reported = long ^ int(case == "shuffle" and swaps[i, j])
                recorded = WAITS[i][reported] + (0.25 if case == "shift" else 0)
                response, instrument = physical(WAITS[i][long], case)
                vb = width[i, j]
                m = mount[i] + 0.3 * response + vibration[:, i, j, pos]
                if case != "idle":
                    m += 2 * vb
                if case == "wear_only":
                    m += 0.001 * (pos + np.array([0.2, 0.8]))
                inputs.append([1, *m, np.exp(-2 * recorded), before[i, j],
                               2 * reported - 1, instrument + lag[i, j, pos]])
    table = np.asarray(inputs)
    for n in (3, 4):
        design = table[:96, :n]
        target = table[:96, 4]
        assert np.linalg.matrix_rank(design) == n
        coef = np.linalg.solve(design.T @ design, design.T @ target)
        err = np.abs(table[:, :n] @ coef - table[:, 4])
        table = np.column_stack([table, err])
    return table.reshape(16, 12, -1)


def scores(data, case):
    sign = data[:, 5]
    assert (sign[::2] == -sign[1::2]).all()
    if case != "shuffle":  # Recorded labels may be unbalanced after deliberate swaps.
        assert (sign[::2] > 0).sum() == 3
    e, l, p = sign @ data[:, [1, 2, 6]] / 6
    b, t = data[:, 7:].mean(0)
    return np.array([e, l, e-l, p, b, t, b-t])


def flags(row):
    e, l, d, p, _, _, gain = row
    return [int(d >= 0.029 and abs(l) <= 0.60 * e - 0.0032 and p >= 0.10),
            int(gain >= 0.007), int(gain <= -0.001)]


def load(name):
    table = {}
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = (int(row["seed"]), row["case"], row["fold"], row.get("insert"))
            assert key not in table
            table[key] = row
    return table


def verify():
    tables = [load("insert.csv"), load("campaign.csv")]
    assert [len(t) for t in tables] == [3456, 864]
    worst = 0.0
    rows = {}
    for seed in range(22001, 22049):
        draws = generate(seed)
        for case in SCENARIOS:
            data = reconstruct(draws, case)
            for name, ids in TESTS.items():
                values = {str(i): scores(data[i], case) for i in ids}
                mean = np.mean(list(values.values()), 0)
                values[None] = mean
                for key, result in values.items():
                    saved = tables[int(key is None)].pop((seed, case, name, key))
                    diff = abs(np.array([float(saved[c]) for c in COLS]) - result)
                    assert np.all(diff < 1e-8)
                    worst = max(worst, diff.max())
                    if key is None:
                        assert flags(result) == [int(saved[k]) for k in FLAGS]
                rows.setdefault((case, name), []).append([*mean, *flags(mean)])
    assert not any(tables)
    print("4320 rows. Maximum absolute discrepancy", worst)
    paired = {}
    for case in SCENARIOS:
        trials = np.array([rows[case, name] for name in TESTS])
        if case == "shift":
            assert np.max(abs(trials - np.array([rows["cooling", name] for name in TESTS]))) < 1e-10
        sig = trials[:, :, 7].all(0)
        paired[case] = sig
        print(case, "both signatures", sig.sum(), "also useful", (sig & trials[:, :, 8].all(0)).sum(),
              "joint cooling", (sig & paired["cooling"]).sum())
        for k, x in zip(TESTS, trials):
            print(k, x[:, :7].mean(0), x[:, 6].min(), x[:, 6].max(), x[:, 7:].sum(0))


if __name__ == "__main__":
    verify()
