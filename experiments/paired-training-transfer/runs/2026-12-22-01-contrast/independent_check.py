"""Reconstruct the frozen training simulation with whitened least squares.

Run with Python and NumPy from any directory. The script compares the committed
tables and result in this directory. It does not read or run contrast.py.
"""
import csv
import json
from collections import defaultdict
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import fmean, stdev

import numpy as np


ROOT = Path(__file__).resolve().parent
SCENARIOS = ('linear', 'curved', 'shift', 'independent', 'common', 'flat')
EXTREMES = (120, 270)
SEEDS = range(221001, 221193)
TOOL, STAGE = np.divmod(np.arange(72), 8)
SPEED = np.array([120, 180, 270])[TOOL // 3]
REL = 180 / SPEED - 1
LA = .2 + .246*STAGE
LB = .004*STAGE
LENGTH = LA + LB
EXCESS = LA*(SPEED / 180 - 1)
TIME = 1000*(LA / SPEED + LB / 180)
ONE = np.ones(72)
HISTORY = np.column_stack((ONE, LENGTH, EXCESS))
ROWS = np.arange(72)


def sample(seed):
    # Draw in the same stream order, expanding insert effects by ID.
    rng = np.random.Generator(np.random.PCG64(seed))

    def centered(radius, tool=False):
        values = 2*radius*rng.random(9 if tool else 72) - radius
        return values[TOOL] if tool else values

    intercept = .025 + centered(.005, True)
    wear_rate = .095 + centered(.028, True)
    latent = intercept + wear_rate*(LENGTH + .45*EXCESS)
    label = latent + centered(.001)
    directions = rng.integers(2, size=36) - .5
    order = np.repeat(directions, 2) * (1 - 2*(STAGE % 2))
    shared = centered(2, True) + centered(4)
    a_noise, b_noise = centered(2), centered(2)
    redraw = centered(2, True) + centered(4)
    assert (np.diff(latent.reshape(9, 8), axis=1) > 0).all()
    assert ((label > 0) & (label < .35)).all()
    assert (order[::2] + order[1::2] == 0).all()
    return latent, label, order, shared, a_noise, b_noise, redraw


def response(sampled, case, held):
    latent, label, order, shared, a_noise, b_noise, redraw = sampled
    width = 10*latent - 1.5
    a = 36 + 12*REL + 1.5*order + shared + a_noise
    b = 36 - 1.5*order + (redraw if case == 'independent' else shared) + b_noise
    if case != 'flat':
        a += 8*width
        b += 8*width
    if case not in ('flat', 'common'):
        a += 8*REL*width
    if case == 'curved':
        a += 16*REL**2*width
    if case == 'shift':
        a[held] += 4
    return a, b, label, order


def solve(rows, response, ridge=False):
    """Solve by SVD on augmented rows with no penalty on the intercept."""
    if ridge:
        extra = np.eye(rows.shape[1])[1:] * sqrt(.002*len(rows))
        response = np.r_[response, np.zeros(len(extra))]
        rows = np.vstack((rows, extra))
    coef, _, rank, _ = np.linalg.lstsq(rows, response, rcond=None)
    assert rank == rows.shape[1]
    return coef


def omission_scales(train, label, rows, signal):
    prior_error, response_error = [], []
    for tool in np.unique(TOOL[train]):
        inner = train[TOOL[train] != tool]
        omit = train[TOOL[train] == tool]
        assert (len(inner), len(omit)) == (40, 8)
        base = solve(HISTORY[inner], label[inner])
        fit = solve(rows[inner], signal[inner], True)
        prior_error.extend(HISTORY[omit] @ base - label[omit])
        response_error.extend(rows[omit] @ fit - signal[omit])
    v, d = (np.dot(r, r)/48 for r in (prior_error, response_error))
    assert min(v, d) > 0
    return v, d


def estimate(train, held, a, b, label, z):
    # Build both response rows from the optical training labels, not true VB.
    w = 10*label - 1.5
    zero = np.zeros_like(ONE)
    first = np.column_stack((ONE, REL, z, w, w*REL))
    mate = np.column_stack((ONE, zero, -z, w, zero))
    v, d = omission_scales(train, label, first, a)

    def paired(rho, rotate=0, k=5):
        alt = train.copy()
        if rotate:
            groups, position = np.divmod(TOOL[train], 3)
            new_tool = 3*groups + (position - rotate) % 3
            alt = new_tool*8 + STAGE[train]
            assert np.array_equal(np.sort(alt), train)
            assert (TOOL[alt] != TOOL[train]).all()
            assert (SPEED[alt] == SPEED[train]).all()
            assert (STAGE[alt] == STAGE[train]).all()
        # Squared residuals (A - rho*B)^2 + (1-rho^2)*B^2.
        left, right = first[train, :k], mate[alt, :k]
        weight = sqrt(1-rho*rho)
        x = np.vstack((left - rho*right, weight*right))
        y = np.r_[a[train] - rho*b[alt], weight*b[alt]]
        return solve(x, y, True)

    fit = {'unpaired': paired(0), 'paired': paired(.8)}
    difference = first[train] - mate[train]
    common = first[train] + mate[train]
    combined = solve(np.vstack((sqrt(.9)*difference, sqrt(.1)*common)),
                     np.r_[sqrt(.9)*(a[train] - b[train]),
                           sqrt(.1)*(a[train] + b[train])], True)
    assert abs(combined - fit['paired']).max() < 1e-9
    ea = first[train] @ fit['unpaired'] - a[train]
    eb = mate[train] @ fit['unpaired'] - b[train]
    rho = np.clip(2*(ea @ eb)/(ea @ ea + eb @ eb), 0, .95)
    fit['covariance'] = paired(rho)
    fit['restricted'] = np.r_[paired(.8, k=4), 0]
    fit['A'] = solve(first[train], a[train], True)
    for move in (1, 2):
        fit[f'rotate{move}'] = paired(.8, rotate=move)

    prior = HISTORY[held] @ solve(HISTORY[train], label[train])
    forecasts = {'exposure': prior, 'median': np.full(len(held), np.median(label[train]))}
    for name, covariate in (('travel', LENGTH), ('time', TIME)):
        rows = np.column_stack((ONE, covariate))
        forecasts[name] = rows[held] @ solve(rows[train], label[train])
    for name, (intercept, speed, position, main, interaction) in fit.items():
        # Minimize squared prior and single-signal residuals in physical width.
        slope = 10*(main + interaction*REL[held])
        offset = intercept + speed*REL[held] + position*z[held] - .15*slope
        rhs = prior/v + slope*(a[held] - offset)/d
        forecasts[name] = rhs / (1/v + slope**2/d)
    assert all(np.isfinite(y).all() for y in forecasts.values())
    clipped = {name: np.clip(y, 0, .35) for name, y in forecasts.items()}
    return clipped, rho, fit['paired'][-1], fit['unpaired'][-1]


def reconstruct():
    inserts, fits, grid = {}, {}, {}
    grouped = defaultdict(list)
    achieved = defaultdict(set)
    interaction = defaultdict(list)
    for seed in SEEDS:
        draws = sample(seed)
        for case, speed in product(SCENARIOS, EXTREMES):
            held = ROWS[SPEED == speed]
            train = ROWS[SPEED != speed]
            assert len(held) == 24 and len(train) == 48
            assert set(TOOL[train]).isdisjoint(TOOL[held])
            a, b, label, z = response(draws, case, held)
            forecast, rho, v_p, v_u = estimate(train, held, a, b, label, z)
            hidden, mates = label.copy(), b.copy()
            hidden[held] += 1000
            mates[held] -= 1000
            corrupt = estimate(train, held, a, mates, hidden, z)[0]
            assert all(np.array_equal(y, corrupt[m]) for m, y in forecast.items())
            held_tools = np.unique(TOOL[held])
            for tool in held_tools:
                inserts[case, speed, seed, tool] = {}
            campaign = {}
            for group in ('all', 'first'):
                keep = np.ones(len(held), dtype=bool) if group == 'all' else z[held] < 0
                for model, pred in forecast.items():
                    residual = abs(pred - label[held])
                    losses = []
                    for tool in held_tools:
                        mask = keep & (TOOL[held] == tool)
                        assert mask.sum() == (8 if group == 'all' else 4)
                        loss = fmean(residual[mask])
                        inserts[case, speed, seed, tool][group + '_' + model] = loss
                        losses.append(loss)
                    campaign[group, model] = fmean(losses)
                campaign[group, 'rotated'] = fmean(campaign[group, m] for m in ('rotate1', 'rotate2'))
            gains = {}
            for (group, model), loss in campaign.items():
                gain = loss - campaign[group, 'paired']
                grouped[case, speed, group, model].append((loss, gain))
                gains[group, model] = gain
            passed = min(gains['all', m] for m in ('unpaired', 'rotated')) >= .005
            if passed:
                achieved[case, speed].add(seed)
            fits[case, speed, seed] = dict(rho=rho, paired_interaction=v_p,
                                          unpaired_interaction=v_u, pass5=int(passed))
            if case == 'linear':
                interaction[speed, 'paired'].append(abs(v_p - 8))
                interaction[speed, 'unpaired'].append(abs(v_u - 8))

    for key, results in grouped.items():
        assert len(results) == len(SEEDS)
        losses, gains = zip(*results)
        mean = fmean(gains)
        margin = 3*stdev(gains)/sqrt(len(gains))
        grid[key] = dict(mae_mm=fmean(losses), gain_mm=mean, low_mm=mean-margin,
                         high_mm=mean+margin, wins=sum(g > 0 for g in gains))
    count = {case: len(achieved[case, 120] & achieved[case, 270]) for case in SCENARIOS}
    return inserts, fits, grid, count, {key: fmean(values) for key, values in interaction.items()}


def verify(name, computed, n, fields):
    assert len(computed) == n
    seen, peak = set(), 0.
    with (ROOT / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            key = tuple(row.pop(k) for k in fields)
            key = tuple(int(x) if x.isdigit() else x for x in key)
            assert key not in seen and computed[key].keys() == row.keys()
            seen.add(key)
            for field, target in computed[key].items():
                observed = row[field]
                err = abs(float(observed) - target)
                assert err < 1e-8, (key, field, observed, target)
                if field in ('wins', 'pass5'):
                    assert int(observed) == target
                peak = max(peak, err)
    assert seen == computed.keys()
    print(name, n, 'rows, max error', peak)


def audit():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    inserts, fits, grid, count, interaction = reconstruct()
    verify('insert', inserts, 6912, ('case', 'speed', 'seed', 'insert'))
    verify('fits', fits, 2304, ('case', 'speed', 'seed'))
    verify('grid', grid, 288, ('case', 'speed', 'group', 'model'))

    def primary(speed, model, column, group='all'):
        return grid['linear', speed, group, model][column]

    main = tuple(product(EXTREMES, ('unpaired', 'rotated')))
    positive = (all(primary(s, m, 'low_mm') >= .005 for s, m in main)
                and all(primary(s, m, 'gain_mm', 'first') > 0 for s, m in main)
                and all(primary(s, m, 'gain_mm') > 0 for s in EXTREMES
                        for m in ('A', 'exposure', 'median'))
                and max(count['common'], count['flat']) <= 19)
    negative = any(primary(s, m, 'high_mm') <= .002 for s, m in main)
    assert not (negative and positive)
    decision = 'positive' if positive else 'negative' if negative else 'inconclusive'
    result = json.loads((ROOT / 'result.json').read_text(encoding='utf-8'))
    assert result['outcome'] == decision
    print('Both-speed passes', count)
    print('Absolute interaction errors', interaction)
    print('Frozen result', decision)

    metrics = []
    for speed in EXTREMES:
        metrics.append(primary(speed, 'paired', 'mae_mm'))
        for model in ('unpaired', 'rotated'):
            metrics.extend(primary(speed, model, col) for col in ('gain_mm', 'low_mm', 'high_mm'))
        metrics.extend(interaction[speed, m] for m in ('paired', 'unpaired'))
        rho = fmean(fits['linear', speed, s]['rho'] for s in SEEDS)
        tools = np.unique(TOOL[SPEED == speed])
        by_tool = [fmean(inserts['linear', speed, s, t]['all_unpaired']
                         - inserts['linear', speed, s, t]['all_paired'] for s in SEEDS)
                   for t in tools]
        print(speed, 'mean fitted rho', rho, 'per-insert gains mm', by_tool)
    metrics.append(count['linear'])
    for value, metric in zip(metrics, result['metrics'], strict=True):
        assert abs(value - metric['value']) < 1e-8, (value, metric)
    print(len(metrics), 'metrics verified')


if __name__ == '__main__':
    audit()
