"""What the laboratory pilot could detect under its own planning uncertainty. Simulation, no measurements.

python design.py    needs NumPy and SciPy, takes a few seconds and rewrites design.json
u is the standard uncertainty of one paired change in the reference budget (5.97 um). Real inserts will also differ
from one another, so every detection chance here is an upper guide.
"""
import json
from pathlib import Path
import numpy as np
from scipy import stats

M, U = 40000, 5.97
rng = np.random.default_rng(20261229)
r2 = lambda x: round(float(x), 2)


def detect(shift, n, size=False, noisier=1.0):
    """Share of simulated pilots whose 95% Welch interval excludes zero on the side of an effect."""
    x, y = rng.normal(-shift, U * noisier, (M, n)), rng.normal(0, U, (M, n))
    if size:                                        # the earlier plan compared sizes of change
        x, y = -abs(x), -abs(y)
    v, w = x.var(1, ddof=1) / n, y.var(1, ddof=1) / n
    df = (v + w) ** 2 / (v * v / (n - 1) + w * w / (n - 1))
    return (x.mean(1) - y.mean(1) < -stats.t.ppf(.975, df) * np.sqrt(v + w)).mean()


def smallest(n, chance=.8):
    lo, hi = 0., 40.
    for _ in range(12):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if detect(m, n) < chance else (lo, m)
    return hi


out = {"u_um": U, "signed": {n: {s: r2(detect(s, n)) for s in (3, 5, 10, 17)} for n in (8, 10)}, "size": {8: {s: r2(detect(s, 8, True)) for s in (3, 5, 10, 17)}},
       "false_effect_if_twice_as_noisy": {"signed": r2(detect(0, 8, False, 2)), "size": r2(detect(0, 8, True, 2))},
       "shift_found_8_times_in_10": {n: round(smallest(n), 1) for n in (8, 10)}, "clear_control_passes": {}}
for n in (8, 10):
    x = rng.normal(0, U, (M, n))
    h = stats.t.ppf(.95, n - 1) * x.std(1, ddof=1) / n ** .5
    out["clear_control_passes"][n] = r2(((x.mean(1) - h > -5) & (x.mean(1) + h < 5) & (abs(x) <= 15).all(1)).mean())
x = rng.normal(0, 5, (M, 3, 1)) + rng.normal(0, 3.16, (M, 1, 3))
p = ((x.max((1, 2)) - x.min((1, 2))) <= 15).mean()
out["nine_readings_within_15um"] = {"one_state": r2(p), "both_states": r2(p * p)}
q = stats.binom.sf(7, 10, .8)
out["both_groups_complete"] = {s: r2((stats.binom.cdf(30, 40, s) - stats.binom.cdf(9, 40, s)) * q * q) for s in (.2, .3, .5)}
out["sign_test_two_sided"] = {k: round(2 * .5 ** k, 4) for k in (5, 6, 12)}
(Path(__file__).resolve().parent / "design.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out))
