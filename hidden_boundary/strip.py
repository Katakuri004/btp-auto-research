"""Straighten a flank photograph into a strip: columns follow the cutting edge, rows are depth.

Row 0 lies PAD px outside the edge. Scale is UM µm per strip pixel for both magnifications,
using the burned-in 100 µm bar lengths measured in the project (99.055 px at 150x, 66.124 px at 100x).
The edge datum is a robust quadratic through the tool/background silhouette of the same photograph.
"""
import cv2, numpy as np

UM, PAD, DEPTH = 2.0, 16, 240          # µm/px, rows outside the edge, rows inside the flank (480 µm)
PX_UM = {"FF": 0.99055, "FFL": 0.66124}  # source px per µm


def _label_zone(h, w):
    """The burned-in scale bar and its label occupy this bottom-right corner."""
    return int(.9 * h), int(.9 * w)


def silhouette(img):
    """Outline points (x, y) between the tool and the background, and the tool mask. Any edge angle."""
    h, w = img.shape[:2]
    # In-focus tool surface has fine texture. The background is out of focus, even when hazy.
    g = img.max(2).astype(np.float32)
    e = cv2.GaussianBlur(np.abs(cv2.GaussianBlur(g, (0, 0), 1) - cv2.GaussianBlur(g, (0, 0), 4)), (0, 0), 5)
    y0, x0 = _label_zone(h, w)
    e[y0:, x0:] = 0
    m = (e > np.median(e[:200, -200:]) + 2.0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2:
        return None, None
    m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    # background = largest non-tool region, so holes inside the tool are ignored
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - m)
    if n < 2:
        return None, None
    tool = (lab != 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    c = max(cv2.findContours(tool, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(np.float64)
    k = (c[:, 0] > 6) & (c[:, 0] < w - 7) & (c[:, 1] > 6) & (c[:, 1] < h - 7) & ~((c[:, 1] > y0 - 12) & (c[:, 0] > x0 - 12))
    return c[k], tool


def edge_datum(img, iters=500, tol=10.0, seed=0):
    """Robust quadratic through the outline. Returns origin, unit tangent, coefficients, inlier share, extent."""
    p, tool = silhouette(img)
    if p is None or len(p) < 400:
        return None
    r = np.random.default_rng(seed)
    p = p[r.permutation(len(p))[:600]]
    # orientation from the best straight line, then a quadratic about it
    i, j = r.integers(0, len(p), (2, 600))
    d = p[j] - p[i]
    L = np.hypot(*d.T)
    i, d, L = i[L > 200], d[L > 200], L[L > 200]
    k = np.abs(d[:, 1]) > .35 * L         # the camera setup always shows the edge running top to bottom
    i, d, L = i[k], d[k], L[k]
    if not len(L):
        return None
    d = d / L[:, None]
    dist = np.abs((p[None, :, 0] - p[i, 0][:, None]) * -d[:, 1:] + (p[None, :, 1] - p[i, 1][:, None]) * d[:, :1])
    t = d[(dist < 2 * tol).sum(1).argmax()]
    q = p[i[(dist < 2 * tol).sum(1).argmax()]]
    p = p[np.abs((p - q) @ np.array([-t[1], t[0]])) < 150]
    o = p.mean(0)
    yy, xx = np.nonzero(tool[::16, ::16])
    if (np.array([-t[1], t[0]]) @ (np.array([xx.mean(), yy.mean()]) * 16 - o)) < 0:
        t = -t                              # the normal must point into the tool
    u, v = (p - o) @ t, (p - o) @ np.array([-t[1], t[0]])
    L = np.ptp(u)
    best, bi = 0, None
    for _ in range(iters):
        i = r.choice(len(u), 3, replace=False)
        if np.min(np.abs(np.diff(np.sort(u[i])))) < .15 * L:
            continue
        c = np.polyfit(u[i], v[i], 2)
        if abs(c[0]) * L * L / 4 > .03 * L:   # sagitta limit
            continue
        k = (np.abs(np.polyval(c, u) - v) < tol).sum()
        if k > best:
            best, bi = k, np.abs(np.polyval(c, u) - v) < tol
    if bi is None:
        return None
    for _ in range(3):
        c = np.polyfit(u[bi], v[bi], 2)
        bi = np.abs(np.polyval(c, u) - v) < tol
    return o, t, c, float(bi.mean()), (float(u.min()), float(u.max()))


def straighten(img, view, mask=None):
    """Return dict(strip uint8 HxWx3 BGR, valid HxW bool, inlier, map) or None."""
    d = edge_datum(img)
    if d is None:
        return None
    o, t, c, inl, (a, b) = d
    k = PX_UM[view] * UM                 # source px per strip px
    n = np.array([-t[1], t[0]])
    us = np.arange(a, b, k)
    dv = np.polyval(np.polyder(c), us)
    # unit normal of the curve at each station
    N = (-dv[:, None] * t + n) / np.sqrt(1 + dv ** 2)[:, None]
    C = o + us[:, None] * t + np.polyval(c, us)[:, None] * n
    d_ = (np.arange(DEPTH + PAD) - PAD) * k
    X = (C[None, :, 0] + d_[:, None] * N[None, :, 0]).astype(np.float32)
    Y = (C[None, :, 1] + d_[:, None] * N[None, :, 1]).astype(np.float32)
    h, w = img.shape[:2]
    y0, x0 = _label_zone(h, w)
    valid = (X >= 0) & (X < w - 1) & (Y >= 0) & (Y < h - 1) & ~((Y > y0) & (X > x0))
    s = cv2.remap(cv2.GaussianBlur(img, (0, 0), max(.4, .4 * k)), X, Y, cv2.INTER_LINEAR)
    s[~valid] = 0
    m = None
    if mask is not None:
        m = cv2.remap(mask, X, Y, cv2.INTER_NEAREST)
        m[~valid] = 0
    return {"strip": s, "valid": valid, "mask": m, "inlier": inl, "len_um": float((b - a) / PX_UM[view])}
