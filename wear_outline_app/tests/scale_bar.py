"""Length of the burned-in blue 100 um bar in every photograph, in photograph pixels.

Usage: .venv/Scripts/python wear_outline_app/tests/scale_bar.py [insert ...]
"""
import collections, json, sys
from pathlib import Path
import cv2, numpy as np

FILES = Path(__file__).resolve().parents[2] / "data/public/extradrey-flank/files"


def bar(im):
    """Width between the outer half-height points of the blue bar, sub-pixel, or None."""
    h, w = im.shape[:2]
    y0, x0 = int(.85 * h), int(.8 * w)
    c = im[y0:, x0:].astype(np.float32)
    b = np.clip(c[..., 0] - np.maximum(c[..., 1], c[..., 2]), 0, None)
    rows = (b > 120).sum(1)
    y = np.flatnonzero(rows > .8 * rows.max())
    if rows.max() < 30:
        return None
    p = b[y].mean(0)
    t = p.max() / 2
    k = np.flatnonzero(p > t)
    a, z = k[0], k[-1]
    left = a - (p[a] - t) / max(p[a] - p[a - 1], 1e-6) if a else a
    right = z + (p[z] - t) / max(p[z] - p[z + 1], 1e-6) if z + 1 < len(p) else z
    return float(right - left)


if __name__ == "__main__":
    g = collections.defaultdict(list)
    for f in sorted(FILES.glob("*.jpg")):
        if len(sys.argv) > 1 and f.name[:5] not in sys.argv[1:]:
            continue
        im = cv2.imread(str(f))
        g[(f.stem.split("s_")[0].rsplit("_", 1)[0], f.stem.split("_")[-1], im.shape[1])].append((f.stem, bar(im)))
    for k, v in sorted(g.items()):
        x = np.array([b for _, b in v if b])
        odd = [(n, None if b is None else round(b, 1)) for n, b in v if b is None or abs(b - np.median(x)) > 1]
        print(*k, "n", len(v), "median", round(float(np.median(x)), 2), "min", round(x.min(), 2), "max", round(x.max(), 2), odd[:6] or "")
