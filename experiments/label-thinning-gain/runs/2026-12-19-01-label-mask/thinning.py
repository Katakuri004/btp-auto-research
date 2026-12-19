"""Frozen synthetic label-thinning comparison. No fitted machine parameters."""
import csv
from itertools import product
from math import isclose, sqrt
from pathlib import Path
from random import Random
from statistics import mean, median
import sys
import time

TOOLS = list(product((-1, 0, 1), (-1, 0, 1)))
CURVES = [(1, 0), (4, .5), (4, 1), (8, .5), (8, 1)]
NOISE = [(0, 0)] + list(product((.04, .12), (101, 202, 303, 404)))
SHIFTS = (-.35, -.2, 0, .2, .35)
MASKS = {'even': {1, 2, 4, 6, 8}, 'odd': {1, 3, 5, 7, 8}}
EPS = 1e-10


def tool_rows(power, fraction, amplitude, seed, beta):
    rng = Random(seed)
    rows = {}
    for s, j in TOOLS:
        points = []
        for i in range(1, 9):
            t = i / 8
            z = (1 + .15*s + .05*j) * ((1 - fraction)*t + fraction*t**power)
            e = amplitude * rng.uniform(-1, 1)
            # Two sensor proxies share the disturbance to isolate condition sensitivity.
            features = (t, s, (1 + beta*s)*z + e, z + e)
            points.append((i, features, .02 + .18*z))
        rows[s, j] = points
    return rows


def label(points, arm):
    if arm == 'dense':
        return points
    rule, phase = arm.split('_')
    keep = MASKS[phase]
    anchors = {i: y for i, _, y in points if i in keep}
    assert set(anchors) == keep and 1 in keep and 8 in keep
    if rule == 'retain':
        return [row for row in points if row[0] in keep]
    assert rule == 'interp'
    # Every masked visit on this equal-time grid is bracketed by two adjacent anchors.
    return [(i, x, anchors[i] if i in keep else (anchors[i-1]+anchors[i+1])/2)
            for i, x, _ in points]


def solve(matrix, rhs):
    # Partial pivot elimination on the small training-only system.
    aug = [row + [y] for row, y in zip(matrix, rhs)]
    n = len(rhs)
    for i in range(n):
        k = max(range(i, n), key=lambda j: abs(aug[j][i]))
        aug[k], aug[i] = aug[i], aug[k]
        assert abs(aug[i][i]) > 1e-12
        aug[i] = [v/aug[i][i] for v in aug[i]]
        for j in range(n):
            if j != i:
                aug[j] = [x - aug[j][i]*y for x, y in zip(aug[j], aug[i])]
    return [row[-1] for row in aug]


def ridge(train, cols):
    x = [[v[i] for i in cols] for _, v, _ in train]
    y = [w for _, _, w in train]
    center = [mean(col) for col in zip(*x)]
    sd = [sqrt(mean((v-m)**2 for v in col)) for col, m in zip(zip(*x), center)]
    assert min(sd) > 0

    def standard(v):
        return [(v[i]-m)/s for i, m, s in zip(cols, center, sd)]

    columns = list(zip(*(standard(v) for _, v, _ in train)))
    mu = mean(y)
    gram = [[sum(xi*xj for xi, xj in zip(a, b))/len(y) + .01*(i == j)
             for j, b in enumerate(columns)] for i, a in enumerate(columns)]
    rhs = [sum(xi*(yi-mu) for xi, yi in zip(col, y))/len(y) for col in columns]
    coeff = solve(gram, rhs)
    return lambda v: mu + sum(a*b for a, b in zip(coeff, standard(v)))


def compare(rows, hold):
    training = {k: v for k, v in rows.items() if k[0] != hold}
    test = {k: v for k, v in rows.items() if k[0] == hold}
    assert not training.keys() & test.keys() and len(training) == 6 and len(test) == 3
    reference = [r for points in training.values() for r in points]
    scores = {}
    for arm in ('dense', 'retain_even', 'interp_even', 'retain_odd', 'interp_odd'):
        train = [r for points in training.values() for r in label(points, arm)]
        assert len(train) == (30 if arm.startswith('retain') else 48)
        level = median(y for _, _, y in train)
        models = [ridge(train, cols) for cols in [(0, 1, 2), (0, 1, 3), (0, 1)]]
        models.append(lambda v: level)
        errors = [[mean(abs(model(v)-y) for _, v, y in points)
                   for points in test.values()] for model in models]
        gains = [a-b for a, b in zip(*errors[:2])]
        a, b, exposure, med = [mean(col) for col in errors]
        gain = mean(gains)
        assert isclose(gain, a-b, abs_tol=EPS)
        if arm.startswith('interp'):
            assert all(x[1] == z[1] and x[2] >= z[2]-EPS for x, z in zip(train, reference))
        scores[arm] = (gain, a, b, exposure, med, *gains)
    return scores


def main(out):
    start = time.perf_counter()
    results = []
    for (p, f), (amp, seed), beta, hold in product(CURVES, NOISE, SHIFTS, (-1, 1)):
        scores = compare(tool_rows(p, f, amp, seed, beta), hold)
        full = scores['dense']
        for arm, values in scores.items():
            if p == 1 and arm.startswith('interp'):
                assert max(abs(a-b) for a, b in zip(full, values)) < EPS
            if beta == 0:
                assert abs(values[0]) < EPS
            shift = values[0] - full[0]
            flip = (values[0] >= .005) != (full[0] >= .005)
            robust = (flip and min(abs(values[0]-.005), abs(full[0]-.005)) >= .0005 + EPS
                      and abs(shift) >= .003 + EPS)
            results.append((p, f, amp, seed, beta, hold, arm, *values, shift, int(flip), int(robust)))
    assert len(results) == len({x[:7] for x in results}) == 2250
    out.mkdir(parents=True, exist_ok=True)
    with (out/'scores.csv').open('w', newline='', encoding='ascii') as fd:
        w = csv.writer(fd, lineterminator='\n')
        w.writerow(('power fraction amplitude seed beta hold arm gain mae_a mae_b exposure median '
                    'gain_minus gain_middle gain_plus delta_gain flip guarded_flip').split())
        for r in results:
            w.writerow([*r[:7], *(f'{v:.12f}' for v in r[7:-2]), *r[-2:]])
    for arm in ('interp_even', 'interp_odd', 'retain_even', 'retain_odd'):
        subset = [r for r in results if r[6] == arm and r[0] != 1]
        print(arm, len(subset), 'flips', sum(r[-2] for r in subset), 'guarded',
              sum(r[-1] for r in subset), 'max abs shift', max(abs(r[-3]) for r in subset))
    print(f'elapsed_s={time.perf_counter()-start:.3f}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    main(Path(sys.argv[1]))
