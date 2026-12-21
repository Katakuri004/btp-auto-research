"""Synthetic turning spectra. No records or machine settings are read."""
import csv
import sys
from pathlib import Path

import numpy as np

# Shape of trace arrays is (visit, probe, frequency). Use SI except W in mm.
M, F0, G, B = 1., 500., 60000., .001
K = M * (2*np.pi*F0)**2
F = F0 + np.arange(-16, 17)*.25
O = 2*np.pi*F
W = np.arange(1, 6)*.05
U = np.arange(-2, 3)[:, None, None]/2
H = np.arange(-2, 3)*2.     # OLS weights per mm, including an intercept
SIDE = np.array([1., -1.])[None, :, None]
RHO = .0001
TOL = 1e-8


def components(tau):
    """Real and imaginary regenerative terms after division of Z by omega."""
    return ((K-M*O**2+G*(1-np.cos(O*tau)))/O, G*np.sin(O*tau)/O)


def response(tau, d, force):
    z = K-M*O**2 + 1j*O*d + G*(1-np.exp(-1j*O*tau))
    return O**4*force/abs(z)**2


def fit(y, tau):
    a, q = components(tau)
    r = O**2/y - a**2
    p = np.sqrt(np.maximum(0, r))
    return np.median(p, axis=2), np.median(p-q, axis=2), int(np.sum(r < 0))


def limits(y, tau, eps, pad=0.):
    # Positive imaginary branch. All bins must agree on a single d per trace.
    a, q = components(tau)
    low = np.maximum(0., O*np.sqrt((1-eps)/y)-pad)
    high = O*np.sqrt((1+eps)/y)+pad
    lower = np.sqrt(np.maximum(0., low**2-a**2))-q
    upper = np.sqrt(np.maximum(0., high**2-a**2))-q
    return np.maximum(30., lower.max(2)), np.minimum(100., upper.min(2))


def extrema(lo, hi):
    weights = H[:, None] * np.array([-1., 1.])
    x, y = weights*lo, weights*hi
    return np.minimum(x, y).sum(), np.maximum(x, y).sum()


def bounds(y, tau, eps, rho):
    # A feasible witness uses a separate sampled delay in each trace.
    cuts = [limits(y, tau*(1+s*rho), eps) for s in (-1, 0, 1)]
    lo, hi = np.array([x[0] for x in cuts]), np.array([x[1] for x in cuts])
    keep = lo <= hi + TOL
    inside = (np.where(keep, lo, np.inf).min(0), np.where(keep, hi, -np.inf).max(0))
    outside = limits(y, tau, eps, G*rho*tau)
    i_ok = bool(keep.any(0).all())
    o_ok = bool(np.all(outside[0] <= outside[1]+TOL))
    if i_ok:
        assert o_ok and np.all(inside[0] >= outside[0]-TOL) and np.all(inside[1] <= outside[1]+TOL)
    return inside, outside, i_ok, o_ok


def critical(y, tau, truth):
    """First force tolerance admitting a zero fitted contrast slope at exact RPM."""
    left, right = 0., .99
    for _ in range(42):
        mid = (left+right)/2
        lo, hi = extrema(*limits(y, tau, mid))
        if lo <= 0 <= hi:
            right = mid
        else:
            left = mid
    lo, hi = extrema(*limits(y, tau, right))
    assert lo <= 0 <= hi and lo-TOL <= truth <= hi+TOL and left > 0
    return right


def simulate(out):
    # Sufficient stability for all delays, all d in [30,100].
    assert 100**2 < 2*M*(K+G) and 30 > G/O.min()
    assert G < 30*np.sqrt((K+G)/M - (100/(2*M))**2)
    assert abs(components(.25/F0)[1][16]-G/(2*np.pi*F0)) < TOL
    assert abs(components(.75/F0)[1][16]+G/(2*np.pi*F0)) < TOL
    assert abs(H.sum()) < TOL and abs(H @ W - 1) < TOL
    visits, slopes, ranges, twins = [], [], [], []
    # Force tilt and RPM bias enter with opposite signs on the two probes.
    cases = [('known', True, 0), ('fixed', True, 0), ('plus', True, 1),
             ('minus', True, -1), ('null', False, 0), ('null_plus', False, 1),
             ('null_minus', False, -1), ('mode2', False, 0), ('mount', False, 0)]
    for vc in (120, 180, 270):
        v = np.array([vc, 180.])[None, :, None]/60
        for j in range(5):
            c = 48 + 2*j
            for name, active, sign in cases:
                key = [vc, j+1, name]
                diameter = (80+2*j - (0 if name == 'fixed' else 1)*U)*.001
                tau = np.pi*diameter/v
                rpm = 60/tau
                assert np.max(abs(np.pi*diameter*rpm/60-v)) < 1e-12
                measured = rpm*(1+sign*RHO*SIDE)
                observed = 60/measured
                d = c + B/v*(12000+120000*W[:, None, None]*active)
                process = (d[:, 1, 0]-d[:, 0, 0]).copy()
                slope = H @ process
                assert abs(slope - 120000*B*(1/3-60/vc)*active) < TOL
                if name == 'mount':
                    d[:, 1] += 2*U[:, 0]
                assert d.min() >= 30 and d.max() <= 100
                force = 1 + sign*.005*SIDE*(U+(F-F0)/4)
                y = response(tau, d, force)
                if name == 'mode2':
                    z2 = M*((2*np.pi*506)**2-O**2)+1j*45*O
                    y = y + .25*O**4/abs(z2)**2
                assert np.isfinite(y).all() and (y > 0).all()
                app, corr, clipped = fit(y, observed)
                if name != 'mode2':
                    _, oracle, bad = fit(y/force, tau)
                    assert not bad and np.max(abs(oracle-d[:, :, 0])) < TOL
                    if sign == 0:
                        assert not clipped and np.max(abs(corr-d[:, :, 0])) < TOL
                da, dc = app[:, 1]-app[:, 0], corr[:, 1]-corr[:, 0]
                for k in range(5):
                    visits.append(key+[W[k], *rpm[k, :, 0], *measured[k, :, 0],
                                       *d[k, :, 0], process[k], da[k], dc[k], dc[k]-process[k]])
                sa, sc = H @ da, H @ dc
                slopes.append(key+[slope, sa, sc, sa-slope, sc-slope, clipped])
                if name == 'fixed':
                    assert abs(sa-slope) < TOL
                for eps, rho in ((.01, RHO), (.02, RHO), (.05, RHO), (.01, .001)):
                    inn, ext, ik, ok = bounds(y, observed, eps, rho)
                    if name != 'mode2':
                        truth = d[:, :, 0]
                        assert ok and np.all(ext[0] <= truth+TOL) and np.all(ext[1] >= truth-TOL), (key, eps, rho)
                        # The true delay is sampled when rho=RHO, unlike the wider sensitivity.
                        if rho == RHO:
                            assert ik and np.all(inn[0] <= truth+TOL) and np.all(inn[1] >= truth-TOL), (key, eps, rho)
                    ranges.append(key+[eps, rho, int(ik), *(extrema(*inn) if ik else ('','')),
                                       int(ok), *(extrema(*ext) if ok else ('',''))])
                if name == 'known':
                    # Same c, geometry and RPM. Reverse the wear coefficient about W=.15 mm.
                    alt = c + B/v*(48000-120000*W[:, None, None])
                    assert alt.min() >= 30 and alt.max() <= 100
                    a, q = components(tau)
                    f_alt = y*(a*a+(q+alt)**2)/O**2
                    residual = np.max(abs(response(tau, alt, f_alt)/y-1))
                    opposite = H @ (alt[:, 1, 0]-alt[:, 0, 0])
                    assert residual < 1e-12 and abs(opposite+slope) < TOL
                    margin = critical(y, tau, slope) if vc != 180 else ''
                    twins.append([vc, j+1, slope, opposite, f_alt.min(), f_alt.max(), residual, margin])
    out.mkdir(exist_ok=True, parents=True)
    base = 'Vc_A,insert,case,'
    for file, header, rows, n in (
        ('visits', base+'VB,rpm_A,rpm_B,read_A,read_B,d_A,d_B,target,apparent,corrected,error', visits, 675),
        ('slopes', base+'target,apparent,corrected,err_app,err_corr,clipped_bins', slopes, 135),
        ('bounds', base+'force_tolerance,delay_tolerance,witness,inner_lo,inner_hi,outer_possible,outer_lo,outer_hi', ranges, 540),
        ('equivalent', 'Vc_A,insert,slope,alternative,force_min,force_max,max_rel_error,zero_tolerance', twins, 15)):
        assert len(rows) == n and all(len(row) == len(header.split(',')) for row in rows)
        with (out/(file+'.csv')).open('w', newline='', encoding='utf-8') as stream:
            writer = csv.writer(stream, lineterminator='\n')
            writer.writerow(header.split(','))
            writer.writerows(rows)


if __name__ == '__main__':
    simulate(Path(sys.argv[1]))