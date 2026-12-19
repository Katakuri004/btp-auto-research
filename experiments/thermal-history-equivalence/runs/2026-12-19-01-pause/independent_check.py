"""Independent numerical audit of the two CSVs and the reported decision.

Run with python independent_check.py. Standard library only, reads local artifacts.
Integrate source contributions directly in accumulated thermal age. There is no
step recurrence and no analytic early-minus-late expression in this check.
"""
import csv
from fractions import Fraction
from functools import lru_cache
from itertools import product
import json
from math import ceil, exp, fsum
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
EPS = 1e-8
R = [2.0**i for i in range(-6, 7)]
K = [0.5, 1.0, 2.0]


@lru_cache(maxsize=None)
def integral(start, span, density):
    """Composite Simpson integral of exp(-age), with panel width <= 1/density."""
    n = 2 * max(1, ceil(span*density/2))
    h = span/n
    odd = fsum(exp(-start-i*h) for i in range(1, n, 2))
    even = fsum(exp(-start-i*h) for i in range(2, n, 2))
    return (exp(-start) + 4*odd + 2*even + exp(-start-span))*h/3


def profile(f, g, d, k, r, density, initial=0.0):
    # Integrate all earlier contact contributions back from the measurement.
    # Age accumulates at rate 1/r during contact and k/r while idle.
    schedule = [(f, True), (g, False), (1-f, True), (d, False)]
    assert sum(t for t, active in schedule if active) == 1
    assert sum(t for t, active in schedule if not active) == g + d
    q = 0.0
    terms = []
    for length, on in reversed(schedule):
        age = length*(1 if on else k)/r
        if on:
            terms.append(integral(q, age, density))
        q += age
    y = fsum([*terms, initial*exp(-q)])
    assert -EPS <= y <= 1+EPS
    return y


def pair(key, density):
    a, g, d, k, r = key
    b = 1-a

    def y(f, gap=g, wait=d, idle=k, start=0):
        return profile(f, gap, wait, idle, r, density, start)

    early, late = y(a), y(b)
    diff = early - late
    # Over a common probe, each old input is attenuated by a separable
    # kernel exp(-old_age) exp(-probe_age). New input cancels pointwise.
    span = 0.25/r
    mean = diff * (integral(0, span, density)/span)
    controls = (y(a)-early, y(b)-y(a)+diff, y(a, gap=0)-y(b, gap=0),
                y(a, idle=0)-y(b, idle=0), y(a, start=.75)-y(b, start=.75)-diff)
    assert max(map(abs, controls)) <= EPS
    assert -EPS <= mean <= diff+EPS and diff <= y(a, wait=0)-y(b, wait=0)+EPS
    return early, late, diff, mean


def read_rows(name, columns, nkeys):
    rows = {}
    with (ROOT/name).open(encoding='ascii', newline='') as src:
        reader = csv.reader(src)
        assert next(reader) == columns.split()
        for row in reader:
            assert len(row) == len(columns.split())
            key = tuple(map(float, row[:nkeys]))
            assert key not in rows
            rows[key] = tuple(map(float, row[nkeys:]))
    return rows


def main():
    rows = read_rows('history.csv', 'early_fraction gap dwell k tau early late delta probe_mean', 5)
    grid = set(product([.125, .25, .375], [.125, .5, 1, 2], [0, .125, .5, 2, 4], K, R))
    assert set(rows) == grid and len(grid) == 2340
    values = {p: pair(p, 512) for p in grid}
    coarse = {p: pair(p, 256) for p in grid}
    for name, ref in [('history', rows), ('coarser mesh', coarse)]:
        errors = [max(abs(values[p][i]-ref[p][i]) for p in grid) for i in range(4)]
        print(name, 'max errors (early, late, D, probe mean):', errors)
        assert max(errors) <= EPS
    primary = read_rows('primary.csv', 'tau k_half k_one k_two min_probe_mean', 1)
    assert set(primary) == {(r,) for r in R}
    def get(r, k, d=.125):
        return values[.25, .5, d, k, r]
    full = max(values, key=lambda p: values[p][2])
    start = {r: min(get(r, k)[2] for k in K) for r in R}
    mean = {r: min(get(r, k)[3] for k in K) for r in R}
    max_table_error = 0.0
    for r in R:
        expected = [get(r, k)[2] for k in K] + [mean[r]]
        max_table_error = max(max_table_error, *(abs(m-n) for m, n in zip(primary[r,], expected)))
    print('primary max error:', max_table_error)
    assert max_table_error <= EPS
    pairs = {(r, 2*r): min(start[r], start[2*r]) for r in R[:-1]}
    passed = [key for key, score in pairs.items() if score-EPS >= .05]
    best = max(pairs, key=pairs.get)
    rejection = values[full][2]+EPS <= .01
    scores = {
        'Best adjacent-pair lower envelope': pairs[best],
        'Largest primary D': max(get(r, k)[2] for r, k in product(R, K)),
        'Largest full-grid D': values[full][2],
        'Smallest mean over the winning pair': min(mean[r] for r in best),
        'Largest D with primary pause geometry at dwell 4T':
            max(get(r, k, 4)[2] for r, k in product(R, K)),
    }
    result = json.loads((ROOT/'result.json').read_text(encoding='utf-8'))
    metrics = result['metrics']
    assert len(metrics) == len(scores) and {m['name'] for m in metrics} == set(scores)
    assert all(m['unit'] == 'fraction of steady rise' and
               abs(scores[m['name']]-m['value']) <= EPS for m in metrics)
    print('passed', passed, 'best', best, 'full-grid maximum at', full)
    print(scores)
    assert passed == [(.25, .5), (.5, 1)] and best == (.25, .5)
    assert full == (.125, 2, 0, 2, .5) and not rejection
    assert result['outcome'] == 'positive' and result['decision'] == 'advance'
    report = (ROOT/'REPORT.md').read_text(encoding='utf-8')
    table = [line.strip('|').split('|') for line in report.splitlines() if line.startswith('| ')][1:]
    assert len(table) == 7
    for ratio, first, average in table:
        r = float(Fraction(ratio.strip()))
        assert f'{start[r]:.6f}' == first.strip() and f'{mean[r]:.6f}' == average.strip()
    bars = [float(b.get('height')) for b in ElementTree.parse(ROOT/'timing.svg').iter()
            if b.tag.endswith('}rect') and b.get('width') == '32']
    assert len(bars) == len(R)
    assert all(abs(height-1000*start[r]) <= .00005 for height, r in zip(bars, R))
    print('All 2340 pairs, controls, primary rows, metrics, report table and SVG bars matched.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O to enable validation')
    main()
