"""Read-only q-0005 check using raw-coordinate augmented QR. No import of thinning.py."""
import csv
import json
from collections import Counter
from itertools import product
from math import fsum, hypot, isfinite, sqrt
from pathlib import Path
from random import Random
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
ARMS = ('dense', 'retain_even', 'interp_even', 'retain_odd', 'interp_odd')
METRICS = ('gain', 'mae_a', 'mae_b', 'exposure', 'median',
           'gain_minus', 'gain_middle', 'gain_plus', 'delta_gain')
OFFSETS = (-1, 0, 1)
VISITS = range(1, 9)
MARGIN = 0.005
GUARD = 0.0005 + 1e-10
CHANGE = 0.003 + 1e-10
TOL = 1e-9


def histories(power, frac, amp, seed, beta):
    # Slots are (speed, insert, visit), never indexed by the label.
    gen = Random(seed)
    x, widths = {}, {}
    for s, j, v in product(OFFSETS, OFFSETS, VISITS):
        t = v/8
        z = (20 + 3*s + j) / 20 * (t + frac*(t**power - t))
        noise = (2 * gen.random() - 1)*amp
        x[s, j, v] = (1., t, s, z + noise + s*beta*z, z + noise)
        widths[s, j, v] = (20 + 180*z) / 1000
        assert .02 <= widths[s, j, v] <= .236 + 1e-14
    return x, widths


def labels(tr, dense, mask, fill):
    # Interpolate on training-only insert trajectories in visit time.
    supplied = {k: dense[k] for k in tr if k[2] in mask}
    assert len(supplied) == 6 * len(mask)
    if not fill:
        return supplied
    out = supplied.copy()
    for s, j, v in tr:
        if v not in mask:
            a, b = max(i for i in mask if i < v), min(i for i in mask if i > v)
            assert (b-a) == 2
            out[s, j, v] = ((b-v)*supplied[s, j, a] + (v-a)*supplied[s, j, b])/(b-a)
            assert out[s, j, v] >= dense[s, j, v] - 1e-12
    return out


def qr_fit(x, y, idx):
    """No standardization. An unpenalized intercept absorbs column centering.
    A raw slope has penalty n*lambda*SD^2 from standardized mean-loss ridge.
    Encode that by pseudo-observations, then Givens rotations, no Gram matrix.
    """
    d = len(idx)
    rows = [[x[k][i] for i in idx] + [v] for k, v in y.items()]
    n = len(rows)
    for m in range(1, d):
        z = [r[m] for r in rows[:n]]
        mu = fsum(z) / n
        reg = [0.] * (d+1)
        reg[m] = .1*sqrt(fsum((q-mu)**2 for q in z))
        rows.append(reg)
    for c in range(d):
        a = rows[c]
        for row in rows[c+1:]:
            if row[c] == 0:
                continue
            radius = hypot(a[c], row[c])
            co, si = a[c] / radius, row[c] / radius
            a[c] = radius
            row[c] = 0.
            for b in range(c+1, d+1):
                a[b], row[b] = co*a[b]+si*row[b], co*row[b]-si*a[b]
    weights = [0.] * d
    for c in reversed(range(d)):
        weights[c] = (rows[c][-1] - fsum(rows[c][k]*weights[k] for k in range(c+1,d)))/rows[c][c]
    return lambda k: fsum(w*x[k][i] for w, i in zip(weights, idx))


def recompute(case):
    power, fraction, amp, seed, beta, hold = case
    x, gold = histories(power, fraction, amp, seed, beta)
    train = [k for k in gold if k[0] != hold]
    test = list(product([hold], OFFSETS, VISITS))
    assert len(train) == 48 and len(test) == 24 and set(train).isdisjoint(test)
    arms = {}
    for arm in ARMS:
        mask = set(VISITS) if arm == 'dense' else retained(arm)
        y = labels(train, gold, mask, arm.startswith('interp'))
        assert set(y).isdisjoint(test)
        assert set(Counter(k[:2] for k in y).values()) == {5 if arm.startswith('retain') else 8}
        if power == 1 and arm.startswith('interp'):
            assert max(abs(y[k]-gold[k]) for k in train) < 1e-12
        values = sorted(y.values())
        middle = len(values)//2
        med = (values[middle-1]+values[middle])/2
        models = [qr_fit(x, y, idx) for idx in ((0,1,2,3), (0,1,2,4), (0,1,2))]
        models.append(lambda k: med)
        losses = [[abs(gold[k]-model(k)) for k in test] for model in models]
        ae = [fsum(row)/24 for row in losses]
        effects = [a-b for a,b in zip(*losses[:2])]
        individual = [fsum(effects[i:i+8])/8 for i in range(0,24,8)]
        gain = fsum(individual)/3
        assert abs(gain-(ae[0]-ae[1])) < 1e-12
        if beta == 0:
            assert max(map(abs, individual)) < 1e-10
        shift = 0 if arm == 'dense' else gain-arms['dense'][0]
        arms[arm] = (gain, *ae, *individual, shift)
        if power == 1 and arm.startswith('interp'):
            assert max(abs(a-b) for a,b in zip(arms[arm], arms['dense'])) < 1e-10
    return arms


def retained(arm):
    return {1,2,4,6,8} if arm.endswith('even') else {1,3,5,7,8}


def crossed(dense, fitted):
    low, high = sorted((dense, fitted))
    raw = low < MARGIN <= high
    guarded = raw and low <= MARGIN-GUARD and high >= MARGIN+GUARD and high-low >= CHANGE
    return int(raw), int(guarded)


def audit():
    with (ROOT/'scores.csv').open(encoding='ascii', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2250
    grid = {}
    for row in rows:
        case = tuple(float(row[k]) for k in ('power','fraction','amplitude','seed','beta','hold'))
        key = (case, row['arm'])
        assert key not in grid
        grid[key] = row
    shapes = [(1,0), (4,.5), (4,1), (8,.5), (8,1)]
    shocks = [(0,0)] + list(product((.04,.12),(101,202,303,404)))
    result, flags = {}, {}
    worst = 0.
    slack = float('inf')
    for (p,f), (am,seed), b, h in product(shapes, shocks, (-.35,-.2,0,.2,.35), (-1,1)):
        c = p,f,am,seed,b,h
        result[c] = recompute(c)
        ref = result[c]['dense'][0]
        for arm, check in result[c].items():
            row = grid[c,arm]
            assert all(isfinite(v) for v in check)
            err = max(abs(v - float(row[m])) for v,m in zip(check, METRICS, strict=True))
            assert err < TOL, (c,arm,err)
            worst = max(worst,err)
            flags[c,arm] = crossed(ref, check[0])
            assert flags[c,arm] == (int(row['flip']),int(row['guarded_flip']))
            assert flags[c,arm] == crossed(float(grid[c,'dense']['gain']),float(row['gain']))
            slack = min(slack, abs(check[0]-MARGIN), abs(abs(check[0]-MARGIN)-GUARD),
                        abs(abs(check[-1])-CHANGE))
    assert len(result) == 450 and slack > 2*TOL
    print('Verified rows',len(grid),'max discrepancy (mm)',worst,'minimum threshold distance (mm)',slack)
    return result,flags

def verify_report(results, flags):
    curved = [c for c in results if c[0] > 1]
    assert len(curved) == 360
    groups = {}
    for arm in ARMS[1:]:
        raw = {c for c in curved if flags[c,arm][0]}
        guarded = {c for c in curved if flags[c,arm][1]}
        peak = max(abs(results[c][arm][-1]) for c in curved)
        groups[arm] = raw, guarded, peak
        print(arm, len(raw), len(guarded), 'peak (mm)', peak)
    report = (ROOT/'REPORT.md').read_text(encoding='utf8')
    for label,arm in zip(('Fit on even schedule', 'Fill gaps in even schedule',
                          'Fit on odd schedule', 'Fill gaps in odd schedule'), ARMS[1:]):
        ra,gu,peak = groups[arm]
        assert f'| {label} | {len(ra)} | {len(gu)} | {peak*1000:.3f} |' in report
    even, odd = 'interp_even','interp_odd'
    r1,g1,p1 = groups[even]
    r2,g2,_ = groups[odd]
    assert (len(r1 & r2), len(g1 & g2)) == (6,0)
    assert [sum(c[-1] == -1 for c in r) for r in (r1, r2)] == [21,6]
    assert [sum(flags[c,a][0] for c in results if c[0] == 1)
            for a in ARMS[1:]] == [2,0,1,0]
    signs = [(results[c]['dense'][0], results[c][a][0])
             for c in curved for a in (even,odd)
             if results[c]['dense'][0]*results[c][a][0] < 0]
    assert len(signs) == 1 and [round(1000*x,3) for x in signs[0]] == [-.664,2.051]
    examples = [(c,a) for c in curved for a in (even,odd) if flags[c,a][1]]
    assert len(examples) == 4 and not g2
    for c,a in examples:
        p,f,amp,seed,b,h = c
        assert (p,b,h) == (8,.2,-1)
        vals = results[c]
        assert 0 < vals[a][0] < MARGIN < vals['dense'][0]
        table = ' | '.join(f'{1000*vals[m][0]:.3f}' for m in ('dense', even, odd))
        assert f'| {f} | {amp} | {seed} | {table} |' in report
    selected, arm = max(examples, key=lambda k: abs(results[k[0]][k[1]][-1]))
    assert selected == (8,1,0,0,.2,-1) and arm == even
    best = results[selected]
    gap = abs(best[even][-1])
    print('Guarded examples',examples,'largest absolute shift (mm)',gap)
    assert [round(1000*x,3) for x in best['dense'][:8]] == [
        10.273,10.953,.680,30.737,27.974,9.856,10.273,10.691]
    assert [round(1000*x,3) for x in best[even][:8]] == [
        4.358,11.820,7.463,33.146,28.301,3.987,4.358,4.729]
    assert round(1000*best['retain_even'][0],3) == 11.124
    chord = 90*((6/8)**8 + 1 - 2*(7/8)**8)
    assert round(chord,3) == 37.161
    actual = (len(curved),len(r1),len(r2),len(g1),len(g2),len(g1 & g2),
              1-len(retained(even))/8, gap, p1)
    result = json.loads((ROOT/'result.json').read_text(encoding='utf8'))
    deviations = [abs(m['value']-x) for m,x in zip(result['metrics'],actual,strict=True)]
    assert max(deviations) < TOL and result['outcome'] == 'positive'
    svg = ElementTree.parse(ROOT/'inspection.svg')
    bars = [s for s in svg.iterfind('.//{*}rect') if s.get('x') == '468']
    dots = list(svg.iterfind('.//{*}circle'))
    assert len(bars) == 5 and len(dots) == 40
    for i,(bar, arm) in enumerate(zip(bars, ARMS, strict=True)):
        assert abs(float(bar.get('width'))-30000*best[arm][0]) < .000051
        marks = {k for k, d in enumerate(dots[8*i:8*i+8],1) if d.get('fill') != '#f4f8fa'}
        assert marks == (set(VISITS) if i == 0 else retained(arm))
    print('Maximum result metric difference',max(deviations),'Report and figure checks passed')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions to run the independent check')
    verify_report(*audit())
