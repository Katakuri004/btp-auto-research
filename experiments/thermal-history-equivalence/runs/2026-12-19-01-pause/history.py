"""Dimensionless turning history screen. Writes only to the requested output folder."""
import csv
from decimal import Decimal as D, localcontext
from itertools import product
from pathlib import Path
import sys
import time


def cut(y, length, tau):
    return 1 - (1 - y) * (-length / tau).exp()


def state(before, gap, dwell, k, tau, start=D(0)):
    """Initial state at the first probe, using the whole production contact time as unit."""
    on = before, 1 - before
    assert sum(on) == 1 and min(*on, gap, dwell, k) >= 0
    y = cut(start, on[0], tau) * (-k * gap / tau).exp()
    return cut(y, on[1], tau) * (-k * dwell / tau).exp()


def solve(a, g, d, k, r):
    b = 1 - a
    # Both histories cut the same stock at the same rate with equal heat input.
    def compare(x, y, gap=g, off=k, pause=d, start=D(0)):
        one = state(x, gap, pause, off, r, start)
        two = state(y, gap, pause, off, r, start)
        assert 0 <= one <= 1 and 0 <= two <= 1
        return one - two

    early = state(a, g, d, k, r)
    late = state(b, g, d, k, r)
    delta = early - late
    tol = D('1e-27')
    factored = (1 - (-k*g/r).exp()) * ((-a/r).exp() - (-b/r).exp()) * (-k*d/r).exp()
    assert abs(delta - factored) < tol and delta >= -tol
    assert abs(compare(b, a) + delta) < tol
    assert abs(compare(a, b, start=D('0.75')) - delta) < tol
    assert abs(compare(a, a)) < tol
    assert abs(compare(a, b, gap=D(0))) < tol
    assert abs(compare(a, b, off=D(0))) < tol
    assert delta <= compare(a, b, pause=D(0)) + tol
    # First quarter of a contact-time unit in a common probe. Common forcing cancels.
    h = D('0.25')
    mean_gap = delta * (1 - (-h/r).exp()) * r / h
    assert -tol <= mean_gap <= delta + tol
    return early, late, delta, mean_gap


def main(out):
    t0 = time.perf_counter()
    inputs = product([D(n)/8 for n in (1, 2, 3)], [D(n)/8 for n in (1, 4, 8, 16)],
                     [D(n)/8 for n in (0, 1, 4, 16, 32)], [D(n)/2 for n in (1, 2, 4)],
                     [D(2)**j for j in range(-6, 7)])
    rows = []
    for args in inputs:
        with localcontext() as ctx:
            ctx.prec = 36
            low = solve(*args)
            ctx.prec = 55
            high = solve(*args)
            assert max(abs(u-v) for u, v in zip(low, high)) < D('1e-27')
        rows.append((*args, *high))
    assert len(rows) == len({row[:5] for row in rows}) == 2340
    primary = [row for row in rows if row[:3] == (D('.25'), D('.5'), D('.125'))]
    assert len(primary) == 39
    table = []
    for tau in sorted({row[4] for row in primary}):
        block = [row for row in primary if row[4] == tau]
        assert [row[3] for row in block] == [D('.5'), 1, 2]
        table.append((tau, *(row[7] for row in block), min(row[8] for row in block)))
    robust = max(min(*p[1:4], *q[1:4]) for p, q in zip(table, table[1:]))
    out.mkdir(parents=True, exist_ok=True)
    for filename, fields, data, nin in (
        ('history.csv', 'early_fraction gap dwell k tau early late delta probe_mean', rows, 5),
        ('primary.csv', 'tau k_half k_one k_two min_probe_mean', table, 1),
    ):
        with (out/filename).open('w', newline='', encoding='ascii') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(fields.split())
            for row in data:
                writer.writerow([*row[:nin], *(f'{v:.15f}' for v in row[nin:])])
    print(f'cases={len(rows)} primary={len(primary)} robust={robust:.15f}')
    print(f'largest_primary={max(p[7] for p in primary):.15f} elapsed_s={time.perf_counter()-t0:.3f}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    main(Path(sys.argv[1]))
