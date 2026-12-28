"""Simulated adhered-metal patches pasted over strips whose boundary is known.

Texture is real smeared metal cut from worn lands of a permitted set of inserts. The outline is
procedural. Position, width and depth are drawn WITHOUT looking at the boundary, so the outline
cannot leak the answer beyond the fact that it covers it.
"""
import cv2, numpy as np
from strip import PAD

ROWS = 256
HALO = 4   # a boundary point is hidden when the patch covers it with this margin in rows (8 µm)


def bank(records, min_h=26, min_w=48):
    """Real worn-land crops (BGR uint8) from labelled records, tagged by photograph name."""
    out = []
    for r in records:
        y, ok = r["y"], r["ok"]
        for a in range(0, len(y) - min_w, min_w):
            s = slice(a, a + min_w)
            if ok[s].mean() < .9:
                continue
            h = int(np.percentile(y[s][ok[s]], 15)) - 3
            t = r["strip"][PAD + 3:PAD + max(h, 0), s].astype(np.float32)
            if h < min_h:
                continue
            rows = t.mean((1, 2))
            keep = rows > .75 * np.percentile(rows, 90)     # drop dark rows above and below the metal
            i = np.where(~keep)[0]
            e = np.concatenate([[-1], i, [len(rows)]])
            j = np.diff(e).argmax()                         # longest bright run
            t = t[e[j] + 1:e[j + 1]]
            if len(t) >= min_h - 6 and t.mean() > 85 and t.std() > 12:
                out.append((r["name"], t.astype(np.uint8)))
    return out


def _noise(n, scale, rng):
    k = max(2, int(np.ceil(n / scale)) + 1)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), rng.standard_normal(k))


def _fill(t, h, w, rng):
    """Stretch a texture crop along depth to h rows and lay neighbouring crops along the edge to w columns."""
    t = t[:, ::-1] if rng.random() < .5 else t
    fx = rng.uniform(.9, 1.8)
    k = int(np.ceil(w / (t.shape[1] * fx))) + 1
    t = np.concatenate([t if i % 2 else t[:, ::-1] for i in range(k)], 1)
    n = max(8, int(min(t.shape[0], h / rng.uniform(1, 3))))
    i = rng.integers(0, t.shape[0] - n + 1)
    t = cv2.resize(t[i:i + n], (int(t.shape[1] * fx) + 1, h), interpolation=cv2.INTER_CUBIC)
    j = rng.integers(0, t.shape[1] - w + 1)
    return t[:, j:j + w].astype(np.float32)


def patch_alpha(W, rng, wmin=30, wmax=230):
    """Patch opacity map ROWS x W. Uses no information about the strip."""
    w = int(rng.uniform(wmin, wmax))
    x0 = int(rng.uniform(-w * .3, W - w * .7))
    x = np.arange(W)
    u = (x - x0) / w * 2 - 1
    depth = rng.uniform(25, 200)
    prof = np.clip(1 - np.abs(u) ** rng.uniform(2, 8), 0, None) ** rng.uniform(.3, 1)
    low = depth * prof * (1 + .12 * _noise(W, 40, rng)) + 3.5 * _noise(W, 9, rng) + 1.5 * _noise(W, 2.5, rng)
    top = -rng.uniform(0, PAD) + 2 * _noise(W, 12, rng) if rng.random() < .8 else rng.uniform(0, 40) + 4 * _noise(W, 15, rng)
    r = (np.arange(ROWS) - PAD)[:, None]
    a = ((r <= low) & (r >= top) & (np.abs(u) < 1)).astype(np.float32)
    return cv2.GaussianBlur(a, (0, 0), .8)


def paste(strip, tex, rng, n=None, **kw):
    """Return (image, covered bool ROWS x W) after pasting one to three patches."""
    im = strip.astype(np.float32)
    H, W = im.shape[:2]
    cov = np.zeros((H, W), bool)
    for _ in range(n or rng.choice([1, 2, 3], p=[.6, .3, .1])):
        a = patch_alpha(W, rng, **kw)
        if a.max() < .5:
            continue
        yy, xx = np.where(a.max(1) > .01)[0], np.where(a.max(0) > .01)[0]
        Y, X = slice(yy[0], yy[-1] + 1), slice(max(0, xx[0] - 8), min(W, xx[-1] + 9))
        A = a[:, X]
        t = np.zeros((H, A.shape[1], 3), np.float32)
        t[Y] = _fill(tex[rng.integers(len(tex))][1], yy[-1] + 1 - yy[0], A.shape[1], rng)
        t[Y] = (t[Y] - t[Y].mean()) * rng.uniform(.9, 1.5) + rng.uniform(95, 190)
        g = cv2.GaussianBlur(A, (0, 0), 3)
        lit = cv2.Sobel(g, cv2.CV_32F, 0, 1) + .5 * cv2.Sobel(g, cv2.CV_32F, 1, 0)
        t = t + rng.uniform(10, 40) * lit[..., None] + 14 * _noise(A.shape[1], 60, rng)[None, :, None]
        sh = cv2.GaussianBlur(np.roll(A, (rng.integers(1, 5), rng.integers(-2, 3)), (0, 1)), (0, 0), rng.uniform(1.5, 4))
        c = im[:, X] * (1 - rng.uniform(.2, .7) * sh * (1 - A))[..., None]
        im[:, X] = c * (1 - A[..., None]) + t * A[..., None]
        cov |= a > .5
    return np.clip(im, 0, 255).astype(np.uint8), cov


def hidden(cov, y, ok):
    """Columns whose known boundary lies under a patch, with HALO rows covered on both sides."""
    q = np.clip(np.round(y).astype(int) + PAD, HALO, cov.shape[0] - HALO - 1)
    x = np.arange(cov.shape[1])
    return ok & cov[q, x] & cov[q - HALO, x] & cov[q + HALO, x]
