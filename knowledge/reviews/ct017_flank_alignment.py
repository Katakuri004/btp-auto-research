"""Check optical scale and a sampled flank strip in paired public CT017 views.

Run from the repository root with the local TAR path. Emits measurements only.
The 0 s setup pair is outside the scored panel. No workbook outcomes are used.
"""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import tarfile

import cv2 as cv
import numpy as np


SHA = "ac4fcde0b90bf006b30c045c56fcf451baec4aae602884f0728edff44320cac7"
TIMES = tuple(range(60, 361, 30))
TAGS = ("FF", "FFL")
WIDTH, HEIGHT, CROP = 2048, 1536, 1344
STATIONS = np.arange(384, 1537, 96)
CENTERED = np.array([[2/3, 0, (WIDTH-1)/6], [0, 2/3, (HEIGHT-1)/6]])


def panel(path, times):
    """Check content identity, complete inventory and exact regular filenames."""
    with path.open("rb") as raw:
        if file_digest(raw, "sha256").hexdigest() != SHA:
            raise ValueError("CT017 release hash mismatch")
        raw.seek(0)
        with tarfile.open(fileobj=raw, mode="r:") as tar:
            members = [m for m in tar if m.isfile()]
            raw.seek(tar.offset)
            tail = raw.read()
            if len(tail) < 1024 or any(tail):
                raise ValueError("Unverified TAR end")
            for t in times:
                pair = []
                for tag in TAGS:
                    name = f"CT017_1/Images/Image/CT017_1_{t}s_{tag}.jpg"
                    member, = [m for m in members if m.name == name]
                    pixels = np.frombuffer(tar.extractfile(member).read(), np.uint8)
                    im = cv.imdecode(pixels, cv.IMREAD_COLOR | cv.IMREAD_IGNORE_ORIENTATION)
                    if im is None or im.shape != (HEIGHT, WIDTH, 3):
                        raise ValueError(f"Unexpected image geometry at {name}")
                    pair.append(im)
                yield t, pair


def bar(im, setup):
    # The 0 s bars both read 100 µm. Check the full text box at the same coordinates.
    def label(img):
        return cv.cvtColor(img[1451:1486, 1882:1981], cv.COLOR_BGR2GRAY)

    score = float(cv.matchTemplate(label(im), label(setup), cv.TM_CCOEFF_NORMED)[0, 0])
    b, g, r = cv.split(im[1416:1419, 1820:2020].astype(np.int16))
    blue = b - np.maximum(g, r) > 70
    spans = []
    for row in blue:
        xs = np.flatnonzero(row)
        if len(xs) and xs[-1] - xs[0] + 1 == len(xs):
            spans.append(len(xs))
    width = int(np.median(spans)) if len(spans) == 3 else None
    return {"label_corr": round(score, 5), "span_px": width,
            "usable": bool(score >= .98 and width and 45 <= width <= 125)}


def grey(im):
    # Exclude annotations from both fitting and validation.
    return cv.cvtColor(im[:CROP], cv.COLOR_BGR2GRAY)


def texture(gray):
    """Keep keypoints in the tool interior, away from the silhouette."""
    foreground = (cv.GaussianBlur(gray, (0, 0), 2) > 55).astype(np.uint8)
    depth = cv.distanceTransform(foreground, cv.DIST_L2, cv.DIST_MASK_PRECISE)
    sift = cv.SIFT_create(nfeatures=6000, contrastThreshold=.025)
    keys, desc = sift.detectAndCompute(gray, None)
    ids = [i for i, k in enumerate(keys)
           if depth[round(k.pt[1]), round(k.pt[0])] > max(64, 7*k.size)]
    xy = np.array([keys[i].pt for i in ids], dtype=np.float32)
    return xy, desc[ids] if ids else None


def fit(left, right):
    """Orientation-preserving similarity from mutually distinctive texture."""
    (p, a), (q, b) = left, right
    if min(len(p), len(q)) < 2:
        return None, {"matches": 0}

    def best(x, y):
        pairs = cv.BFMatcher(cv.NORM_L2).knnMatch(x, y, k=2)
        return {u.queryIdx: u.trainIdx for u, v in pairs if u.distance < .80*v.distance}

    rev = best(b, a)
    mutual = [(i, j) for i, j in best(a, b).items() if rev.get(j) == i]
    stats = {"matches": len(mutual)}
    if len(mutual) < 3:
        return None, stats
    i, j = zip(*mutual)
    src, dst = p[list(i)], q[list(j)]
    cv.setRNGSeed(17)
    mat, mask = cv.estimateAffinePartial2D(
        src, dst, method=cv.RANSAC, ransacReprojThreshold=3,
        maxIters=5000, confidence=.999, refineIters=10)
    if mat is None or not np.isfinite(mat).all():
        return None, stats
    # Count unique inlier locations, even if SIFT produced multiple orientations.
    inliers = np.unique(np.rint(src[mask.ravel() > 0]).astype(int), axis=0)
    if not len(inliers):
        return None, stats
    support = np.ptp(inliers, axis=0)
    scale = float(np.linalg.norm(mat[:, 0]))
    angle = float(np.degrees(np.arctan2(mat[1, 0], mat[0, 0])))
    stats.update(inliers=len(inliers), span_xy_px=support.tolist(),
                 scale=scale, rotation_deg=angle, matrix=mat.tolist(),
                 supported=bool(len(inliers) >= 12 and support[0] >= 600 and support[1] >= 200))
    return mat, stats


def silhouette(gray, threshold):
    """First dark-to-bright transition down each column with a short support check."""
    filtered = cv.GaussianBlur(gray, (0, 0), 2)
    y = (filtered >= threshold).argmax(0)
    x = np.arange(len(y))
    valid = (y >= 16) & (y < CROP-112)
    valid &= filtered[y-12, x] < threshold
    valid &= filtered[np.minimum(y+12, CROP-1), x] >= threshold
    return np.where(valid, y, np.nan)


def residuals(src, dst, mat):
    """Vertical discrepancy in 100× pixels. Also require room for an interior strip."""
    p = np.vstack([STATIONS, src[STATIONS], np.ones(len(STATIONS))])
    x, y = mat @ p
    u, v = mat @ (p + np.array([[0], [96], [0]]))
    inside = (u >= 0) & (u <= WIDTH-1) & (v < CROP) & (v > 0) & (y >= 0) & (y < CROP)
    edge = np.interp(x, np.arange(WIDTH), dst, left=np.nan, right=np.nan)
    return np.where(inside, y-edge, np.nan)


def check_strip(high, low, mat, threshold):
    src, dst = (silhouette(a, threshold) for a in (high, low))
    dy = residuals(src, dst, mat)
    baseline = residuals(src, dst, CENTERED)
    ok = np.isfinite(dy) & np.isfinite(baseline)
    stats = {"count": int(ok.sum()), "x_px": STATIONS[ok].tolist()}
    if ok.any():
        for name, values in (("fit", dy), ("center", baseline)):
            stats[name + "_dy_px"] = np.round(values[ok], 4).tolist()
            stats[name + "_p90_px"] = float(np.percentile(abs(values[ok]), 90))
    return stats


def compare(pair, setup):
    bars = [bar(im, ref) for im, ref in zip(pair, setup)]
    high, low = map(grey, pair)
    mat, stats = fit(texture(high), texture(low))
    result = {"bars": dict(zip(TAGS, bars)), "texture": stats, "pass": False}
    if mat is None or not all(b["usable"] for b in bars):
        return result
    h, l = (b["span_px"] for b in bars)
    # ±2 pixels per measured span is a deterministic endpoint sensitivity.
    lo, hi = (l-2)/(h+2), (l+2)/(h-2)
    strips = [check_strip(high, low, mat, t) for t in (55, 90)]
    result.update(scale_bounds=[lo, hi], strips=dict(zip(("55", "90"), strips)))
    result["pass"] = bool(
        stats["supported"] and abs(stats["rotation_deg"]) <= 5
        and lo <= stats["scale"] <= hi and abs(stats["scale"]*1.5 - 1) <= .05
        and all(s["count"] >= 11 and s["fit_p90_px"] <= 8 for s in strips))
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("--setup-only", action="store_true", help="Inspect the excluded 0 s pair")
    args = cli.parse_args()
    cv.setNumThreads(1)
    cv.ocl.setUseOpenCL(False)
    images = panel(args.archive, [0] if args.setup_only else [0, *TIMES])
    _, setup = next(images)
    rows = {0: compare(setup, setup)} if args.setup_only else {
        t: compare(pair, setup) for t, pair in images}
    print(json.dumps({"sha256": SHA, "opencv": cv.__version__, "numpy": np.__version__,
                      "passing_pairs": sum(r["pass"] for r in rows.values()),
                      "pairs": rows}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
