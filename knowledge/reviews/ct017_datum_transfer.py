"""Can two routes through the magnifications place the same initial reference?

The 30 s time mismatch tests specificity. Both routes share the same edge and
endpoint images. Small disagreement cannot validate the absolute reference.
"""
import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np

from ct017_flank_alignment import (
    CROP, SHA, STATIONS, TAGS, TIMES, WIDTH, bar, fit, grey, panel, silhouette, texture,
)


def connection(a, b, expected):
    """Estimate one link using only the descriptors and check the fitted geometry."""
    _, info = fit(a, b)
    info["usable"] = bool(info.get("supported") and abs(info["rotation_deg"]) <= 5
                          and abs(info["scale"]/expected - 1) <= .05)
    return info


def project(points, link):
    matrix = np.asarray(link["matrix"])
    return points @ matrix[:, :2].T + matrix[:, 2]


def inside(points):
    return ((points >= 0) & (points <= [WIDTH-1, CROP-1])).all(axis=1)


def compare(points, links, via_high, via_low, bars_ok):
    """Compare routes in 100× coordinates. An unusable link loses the route."""
    keys = [*via_high, *via_low]
    r = {"links": keys, "bars_ok": bars_ok, "pass": False}
    if not bars_ok or not all(links[k]["usable"] for k in keys):
        return r

    def route(keys):
        mid = project(points, links[keys[0]])
        end = project(mid, links[keys[1]])
        return end, inside(mid) & inside(end)

    a, ma = route(via_high)
    b, mb = route(via_low)
    valid = ma & mb
    delta = a[valid] - b[valid]
    r["station_x"] = STATIONS[valid].tolist()
    if not len(delta):
        return r
    err = np.linalg.norm(delta, axis=1)
    shifted = np.linalg.norm(delta + [0, 16], axis=1)
    # A shift on one path only checks the scale and sensitivity of the scoring code.
    p90 = float(np.percentile(err, 90))
    r.update(difference_xy_px=delta.tolist(), p90_px=p90,
             max_px=float(err.max()), shifted_p90_px=float(np.percentile(shifted, 90)))
    r["pass"] = len(delta) == len(STATIONS) and p90 <= 8
    return r


def measure(path):
    pairs = panel(path, [0, 30, *TIMES])
    _, setup = next(pairs)
    initial = grey(setup[0])
    y = np.mean([silhouette(initial, t)[STATIONS] for t in (55, 90)], axis=0)
    if not np.isfinite(y).all():
        raise ValueError("Incomplete initial reference")
    points = np.column_stack((STATIONS, y))
    h0, l0 = (texture(grey(im)) for im in setup)
    links = {"H0-L0": connection(h0, l0, 2/3)}
    bars = {0: [bar(im, im) for im in setup]}
    results = {}
    prev = None
    for t, pair in pairs:
        bars[t] = [bar(im, ref) for im, ref in zip(pair, setup)]
        h = texture(grey(pair[0]))
        links[f"H0-H{t}"] = connection(h0, h, 1)
        if t in TIMES:
            low = texture(grey(pair[1]))
            links[f"L0-L{t}"] = connection(l0, low, 1)
            low_route = ["H0-L0", f"L0-L{t}"]
            results[t] = {}
            for name, s, desc in (("same", t, h), ("earlier", t-30, prev)):
                cross = f"H{s}-L{t}"
                link = connection(desc, low, 2/3)
                links[cross] = link
                bars_ok = all(b["usable"] for b in (*bars[0], bars[s][0], bars[t][1]))
                results[t][name] = compare(
                    points, links, [f"H0-H{s}", cross], low_route, bars_ok)
        prev = h
    return {"sha256": SHA, "opencv": cv.__version__, "numpy": np.__version__,
            "reference_xy": points.tolist(), "bar_order": TAGS, "bars": bars,
            "links": links, "visits": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    cv.setNumThreads(1)
    cv.ocl.setUseOpenCL(False)
    print(json.dumps(measure(parser.parse_args().archive), indent=2, allow_nan=False))
