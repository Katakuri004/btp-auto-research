"""Audit the frozen damping tables from the analytic model using scalar arithmetic.

Run with Python 3.12 alongside the committed tables. No simulator imports, file
writes, fitted constants or machine data. Input widths are measured in mm here.
"""
import csv
import json
from collections import defaultdict
from itertools import product
from math import cos, hypot, isfinite, pi, sin, sqrt
from pathlib import Path
from statistics import fmean, linear_regression, median

HERE = Path(__file__).resolve().parent
ERROR = 1e-8
GAIN = 60_000
WIDTH = tuple(i / 20 for i in range(1, 6))
FREQ = tuple(i / 4 for i in range(1984, 2017))
GRID = ((.01, .0001), (.02, .0001), (.05, .0001), (.01, .001))
CASES = ('known', 'fixed', 'plus', 'minus', 'null', 'null_plus',
         'null_minus', 'mode2', 'mount')


def terms(f, delay):
    # Z/omega via half angles and a factored frequency difference.
    angle = pi * f * delay
    scale = GAIN * sin(angle) / (pi * f)
    return (2*pi * (500-f) * (500+f) / f + scale * sin(angle),
            scale * cos(angle))


def trace(vc, j, case, index, probe):
    speed = (vc, 180)[probe] / 60
    width = WIDTH[index]
    step = (index - 2) / 2
    tilt = (int(case.endswith('plus')) - int(case.endswith('minus'))) * (1 - 2*probe)
    radius = (80 + 2*j - (0 if case == 'fixed' else step)) / 2000
    rpm = speed * 30 / (pi * radius)
    delay = 2*pi*radius / speed
    reported = rpm * (1 + tilt / 10000)
    read_t = 60 / reported
    assert abs(60/rpm - delay) < 1e-12
    assert abs(delay - read_t * (1 + tilt / 10000)) < 1e-12
    active = case in CASES[:4]
    damping = 48 + 2*j + (12 + 120*width*active) / speed
    if case == 'mount' and probe == 1:
        damping += 2*step
    assert 30 <= damping <= 100
    magnitude, raw, adjusted, twin = [], [], [], []
    for f in FREQ:
        x, q = terms(f, delay)
        power = 1 + tilt * (step + (f-500)/4) / 200
        # Work with power divided by omega squared, then invert its square root.
        norm = hypot(x, damping + q)
        scaled = power / norm**2
        if case == 'mode2':
            scaled += .25 / hypot(2*pi * (506-f) * (506+f) / f, 45)**2
        else:
            assert abs(sqrt(power / scaled - x*x) - q - damping) < ERROR
        assert scaled > 0 and isfinite(scaled)
        magnitude.append(1 / sqrt(scaled))
        a, shift = terms(f, read_t)
        value = 1 / scaled - a*a
        assert value >= 0, 'unexpected clipped bin'
        raw.append(sqrt(value))
        adjusted.append(raw[-1] - shift)
        if case == 'known':
            alternate = 48 + 2*j + (48 - 120*width) / speed
            assert 30 <= alternate <= 100
            new_norm = hypot(x, alternate + q)
            new_force = (new_norm/norm)**2
            delta = abs(new_force / new_norm**2 / scaled - 1)
            assert delta < 1e-12
            twin.append((new_force, delta))
    return (rpm, reported, damping, median(raw), median(adjusted),
            (magnitude, read_t, damping), twin)


def intersect(data, eps, relative=0, pad_factor=0):
    """Solve the two inequalities in the norm, intersecting all bins."""
    magnitude, time, _ = data
    slack = GAIN * pad_factor * time
    minimum, maximum = 30., 100.
    for f, z in zip(FREQ, magnitude, strict=True):
        a, shift = terms(f, time * (1 + relative))
        bottom = z*sqrt(1-eps) - slack
        top = z*sqrt(1+eps) + slack
        if top < abs(a):
            return None
        maximum = min(maximum, sqrt((top-a)*(top+a)) - shift)
        if bottom > abs(a):
            minimum = max(minimum, sqrt((bottom-a)*(bottom+a)) - shift)
        if maximum < minimum:
            return None
    return minimum, maximum


def solve(inputs, eps, rho, check_truth):
    inside, outside = [], []
    for obs in inputs:
        samples = [pair for dt in (-rho, 0, rho)
                   if (pair := intersect(obs, eps, dt)) is not None]
        outer = intersect(obs, eps, pad_factor=rho)
        if check_truth:
            assert outer and outer[0] - ERROR <= obs[2] <= outer[1] + ERROR
            if rho == .0001:
                assert any(lo - ERROR <= obs[2] <= hi + ERROR for lo, hi in samples)
        for lo, hi in samples:
            assert outer and outer[0] - ERROR <= lo <= hi <= outer[1] + ERROR
        inside.append((min(x[0] for x in samples), max(x[1] for x in samples))
                      if samples else None)
        outside.append(outer)
    return slope_range(inside), slope_range(outside)


def slope(vector):
    return linear_regression(WIDTH, vector).slope


def slope_range(choices):
    if None in choices:
        return None
    # Pair A and B first, then minimize or maximize the slope using the
    # side of the average width rather than hard-coded regression weights.
    limits = []
    for side in (0, 1):
        differences = []
        for i, width in enumerate(WIDTH):
            a, b = choices[2*i:2*i+2]
            end = 1 - side if width < fmean(WIDTH) else side
            differences.append(b[end] - a[1-end])
        limits.append(slope(differences))
    return tuple(limits)


def zero_threshold(inputs):
    """At exact RPM, all traces are feasible even for eps=0."""
    def admitted(eps):
        lo, hi = slope_range([intersect(data, eps) for data in inputs])
        return lo <= 0 <= hi

    # A small lower tolerance avoids intersecting ten rounded singletons at zero.
    left, right = 1e-10, 1.
    assert not admitted(left) and admitted(right)
    for _ in range(45):
        middle = (left + right) / 2
        if admitted(middle):
            right = middle
        else:
            left = middle
    return right


def verify(name, rows, expected_count):
    peak = 0.
    with (HERE / (name + '.csv')).open(encoding='utf-8', newline='') as stream:
        reader = csv.reader(stream)
        header = next(reader)
        assert len(rows) == expected_count
        for line, (actual, expected) in enumerate(zip(reader, rows, strict=True), 2):
            for key, entry, target in zip(header, actual, expected, strict=True):
                if isinstance(target, (str, int)):
                    assert entry == str(target), (name, line, key, entry, target)
                else:
                    diff = abs(float(entry) - target)
                    assert diff < ERROR, (name, line, key, entry, target)
                    peak = max(peak, diff)
                    if key == 'max_rel_error':
                        assert 0 <= float(entry) < 1e-12
    print(f'{name}: {expected_count} rows, maximum absolute difference {peak:.4g}')


def audit():
    if not __debug__:
        raise RuntimeError('Checks require a Python interpreter with assertions enabled')
    assert 30 * sqrt((2*pi*500)**2 + GAIN - 50**2) > GAIN
    assert 30 > GAIN / (2*pi*min(FREQ))
    for phase, sign in ((.25, 1), (.75, -1)):
        assert abs(terms(500, phase/500)[1] - sign*GAIN/(1000*pi)) < ERROR

    visits, slopes, bounds, twins = [], [], [], []
    errors, reversals, spanning, detected = (defaultdict(list) for _ in range(4))
    contrast, correct, empty = [], [], []
    for vc, j, case in product((120, 180, 270), range(5), CASES):
        key = (vc, j+1, case)
        primary = vc != 180 and case in ('plus', 'minus')
        targets, apparent, corrected, readings, twins_data = [], [], [], [], []
        speed_factor = 1/3 - 60/vc
        for i, w in enumerate(WIDTH):
            a, b = (trace(vc, j, case, i, probe) for probe in (0, 1))
            readings.extend((a[5], b[5]))
            twins_data.extend(a[6] + b[6])
            target = (12 + 120*w*(case in CASES[:4])) * speed_factor
            raw, adj = b[3] - a[3], b[4] - a[4]
            targets.append(target)
            apparent.append(raw)
            corrected.append(adj)
            visits.append((*key, w, a[0], b[0], a[1], b[1], a[2], b[2], target,
                           raw, adj, adj-target))
            if primary:
                contrast.append((abs(raw-target), abs(adj-target)))

        truth, before, after = map(slope, (targets, apparent, corrected))
        assert abs(truth - 120*speed_factor*(case in CASES[:4])) < ERROR
        slopes.append((*key, truth, before, after, before-truth, after-truth, 0))
        if case == 'fixed':
            assert abs(before-truth) < ERROR
        if primary:
            correct.append(after * (1 if truth > 0 else -1) > ERROR)
            errors[vc, case].append((abs(before-truth), abs(after-truth)))
        elif case not in ('known', 'fixed'):
            group = case if case in ('mode2', 'mount') else 'null'
            assert abs(abs(after) - 20/3) > ERROR
            detected[group].append(abs(after) > 20/3)
        if case == 'known':
            reverse = slope([(48 - 120*w)*speed_factor for w in WIDTH])
            assert abs(reverse + truth) < ERROR
            powers, residuals = zip(*twins_data)
            critical = zero_threshold(readings) if vc != 180 else ''
            twins.append((vc, j+1, truth, reverse, min(powers), max(powers),
                          max(residuals), critical))

        for eps, rho in GRID:
            inner, outer = solve(readings, eps, rho, case != 'mode2')
            bounds.append((*key, eps, rho, int(bool(inner)), *(inner or ('', '')),
                           int(bool(outer)), *(outer or ('', ''))))
            if primary:
                if inner:
                    signed = inner[0] if truth > 0 else -inner[1]
                    assert abs(signed) > ERROR
                    if signed < 0:
                        reversals[eps, rho].append(key)
                else:
                    empty.append((eps, rho))
                if outer[0] < -ERROR and outer[1] > ERROR:
                    spanning[eps, rho].append(key)
                else:
                    assert all(x*truth > ERROR for x in outer)
            elif (eps, rho) == GRID[0] and case in ('mode2', 'mount'):
                assert bool(outer) == (case == 'mount')

    for spec in (('visits', visits, 675), ('slopes', slopes, 135),
                 ('bounds', bounds, 540), ('equivalent', twins, 15)):
        verify(*spec)
    assert len(detected['null']) == 55 and len(contrast) == 100
    assert empty == [GRID[-1]] * 20
    assert [len(spanning[g]) for g in GRID] == [1, 9, 20, 20]
    assert spanning[GRID[0]] == [(270, 5, 'minus')]
    assert reversals[GRID[1]] == [(270, i, 'minus') for i in (2, 4, 5)]

    # Apply the prespecified decision to each speed and perturbation separately.
    assert len(errors) == 4 and len(correct) == 20 and all(correct)
    assert not reversals[GRID[0]] and not any(detected['null'])
    for cell, sample in errors.items():
        assert len(sample) == 5
        app, corr = map(fmean, zip(*sample))
        print(cell, f'slope MAE {app:.6f} => {corr:.6f}')
        assert 3 + ERROR < corr < 20/3 - ERROR and corr < .50*app - ERROR

    primary_errors = [pair for cell in errors.values() for pair in cell]
    metrics = [len(twins), len(visits), sum(correct),
               *map(fmean, zip(*contrast)), *map(fmean, zip(*primary_errors)),
               len(spanning[GRID[0]]), *(len(reversals[x]) for x in GRID[:3]),
               *(sum(detected[x]) for x in ('null', 'mode2', 'mount')),
               max(row[-2] for row in twins)]
    result = json.loads((HERE / 'result.json').read_text(encoding='utf-8'))
    for value, metric in zip(metrics, result['metrics'], strict=True):
        assert abs(value - metric['value']) < ERROR, (value, metric)
    assert result['metrics'][-1]['value'] < 1e-12
    assert (result['outcome'], result['decision']) == ('inconclusive', 'retest')
    print(f'{len(metrics)} metrics verified. Frozen decision: inconclusive / retest.')


if __name__ == '__main__':
    audit()
