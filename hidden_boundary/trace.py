"""Semi-automatic boundary tracer for straightened strips.

The boundary is the lower edge of the dark line that ends the bright worn land: dark just above,
lighter coating just below, bright land higher up. A dynamic-programming path maximises that
evidence. Columns are kept only when evidence is strong and two smoothing scales agree.
These are machine traces, not human annotations.
"""
import cv2, numpy as np
from strip import PAD, UM


def _box(c, a, b):
    """Mean of rows y+a .. y+b-1 for each y, from the cumulative sum c (H+1, W)."""
    H = c.shape[0] - 1
    y = np.arange(H)
    lo, hi = np.clip(y + a, 0, H), np.clip(y + b, 0, H)
    return (c[hi] - c[lo]) / np.maximum(hi - lo, 1)[:, None]


def _path(score, step, bend):
    """Best left-to-right path; `bend` penalises vertical movement per column, up to `step` rows."""
    H, W = score.shape
    D = np.full((H, W), -1e9, np.float32)
    B = np.zeros((H, W), np.int16)
    D[:, 0] = score[:, 0]
    ks = np.arange(-step, step + 1)
    for x in range(1, W):
        c = np.full((len(ks), H), -1e9, np.float32)
        for i, k in enumerate(ks):
            a, b = max(0, k), min(H, H + k)
            c[i, a - k:b - k] = D[a:b, x - 1] - bend * abs(k)
        j = c.argmax(0)
        D[:, x] = score[:, x] + c[j, np.arange(H)]
        B[:, x] = np.arange(H) + ks[j]
    p = np.zeros(W, np.int32)
    p[-1] = D[:, -1].argmax()
    for x in range(W - 1, 0, -1):
        p[x - 1] = B[p[x], x]
    return p


def evidence(strip, sx):
    L = cv2.GaussianBlur(strip.astype(np.float32).mean(2), (0, 0), sigmaX=sx, sigmaY=.8)
    ref = np.percentile(L[L > 5], 60) if (L > 5).any() else 1
    L = L / ref
    c = np.vstack([np.zeros((1, L.shape[1]), np.float32), np.cumsum(L, 0)])
    below, dark = _box(c, 1, 9), _box(c, -6, 0)
    # bright land: mean from the cutting edge (at most 30 rows up) to 7 rows above the candidate
    y = np.arange(L.shape[0])
    lo, hi = np.clip(np.maximum(y - 30, PAD + 1), 0, None), np.clip(y - 7, 0, None)
    n = np.maximum(hi - lo, 0)
    land = np.where((n >= 3)[:, None], (c[np.maximum(hi, lo)] - c[lo]) / np.maximum(n, 1)[:, None], 0)
    up = np.clip(below - dark, -1, 1)              # dark -> coating
    down = np.clip(land - dark, -1, 1)             # bright land -> dark
    s = np.minimum(np.minimum(up, .6), 1.5 * np.minimum(down, .6)) + .25 * np.clip(up, 0, .6)
    s[:PAD + 8] = -.5
    s[PAD + 215:] = -2
    return s, up, down


def trace(strip, valid):
    """Return (row positions relative to the edge in strip px, confidence bool) per column."""
    s1, up, down = evidence(strip, 2.0)
    s2, _, _ = evidence(strip, 7.0)
    p1, p2 = _path(s1, 3, .10), _path(s2, 2, .25)
    x = np.arange(strip.shape[1])
    u = cv2.blur(np.minimum(up, down)[p1, x][None].astype(np.float32), (25, 1))[0]
    agree = np.abs(p1 - p2) <= 6
    ok = (u > .10) & agree & valid[np.minimum(p1 + 30, strip.shape[0] - 1), x]
    # drop short islands
    ok = cv2.morphologyEx(ok.astype(np.uint8)[None], cv2.MORPH_OPEN, np.ones((1, 31), np.uint8))[0] > 0
    y = cv2.medianBlur(p1.astype(np.float32)[None], 5)[0] - PAD
    return y, ok


def from_mask(m, valid):
    """Boundary from an author mask (0 background, 85 flank wear, 170 tool, 255 adhesion).

    Returns (row positions relative to the edge, usable columns, columns touched by adhesion).
    A column is usable when wear starts near the edge, forms one run and ends on tool surface.
    """
    H, W = m.shape
    y, ok = np.zeros(W, np.float32), np.zeros(W, bool)
    adh = (m == 255).any(0)
    for x in np.where((m == 85).any(0))[0]:
        r = np.where(m[:, x] == 85)[0]
        end = r[-1] + 1
        y[x] = end - PAD
        ok[x] = (r[0] <= PAD + 40 and len(r) >= .8 * (end - r[0]) and end + 6 < H
                 and (m[end:end + 6, x] == 170).all() and valid[end + 5, x] and not adh[x])
    return y, ok, adh
