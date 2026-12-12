"""Test temporal pairing of two flank views on two reserved ExtraDrey edges.

The image scorer sees only texture descriptors. Filename times are the answer
key for the retrieval task. No workbook labels or CT017 pixels enter this test.
"""
import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path
import tarfile

import cv2 as cv
import numpy as np

from ct017_flank_alignment import WIDTH, HEIGHT, grey, texture
from ct017_datum_transfer import connection


ARCHIVES = {
    "CT018_1": (965416960, "86efe738f65dd030b9fdf19e198152b0", 30, 270),
    "CT019_1": (1243432960, "21d82c73aff15b53ce13d4457bac8b1a", 90, 600),
}


def choose(matches):
    """Pick only from an unordered set, using no time or archive metadata."""
    scores = [m.get("inliers", 0) for m in matches]
    first, second, _ = sorted(scores, reverse=True)
    supported = [i for i, m in enumerate(matches) if m["usable"]]
    baseline = supported[0] if len(supported) == 1 else None
    winner = scores.index(first)
    accepted = first > second and first >= 2*second and winner in supported
    return (winner if accepted else None), baseline


def evaluate(high, low, t):
    times = [t-30, t, t+30]
    if low[t] is None or any(high[s] is None for s in times):
        return {"decision": "unavailable", "geometry": "unavailable"}
    matches = [connection(high[s], low[t], 2/3) for s in times]
    prediction, baseline = choose(matches)

    def verdict(index):
        if index is None:
            return "abstain"
        return "correct" if times[index] == t else "wrong"

    return {"decision": verdict(prediction), "geometry": verdict(baseline),
            "links_by_offset_s": dict(zip(("-30", "0", "+30"), matches))}


def score(path, edge):
    size, md5, start, end = ARCHIVES[edge]
    if path.stat().st_size != size:
        raise ValueError(f"Wrong {edge} length")
    with path.open("rb") as stream:
        if file_digest(stream, "md5").hexdigest() != md5:
            raise ValueError(f"Wrong {edge} MD5")
        stream.seek(0)
        digest = file_digest(stream, "sha256").hexdigest()
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r:") as tar:
            files = [m for m in tar if m.isfile()]
            stream.seek(tar.offset)
            tail = stream.read()
            if len(tail) < 1024 or any(tail):
                raise ValueError("Invalid TAR tail")
            high, low, missing, seen = {}, {}, [], set()
            for tag, target in (("FF", high), ("FFL", low)):
                for t in range(start, end+1, 30):
                    if tag == "FFL" and t in (start, end):
                        continue
                    name = f"{edge}/Images/Image/{edge}_{t}s_{tag}.jpg"
                    members = [m for m in files if m.name == name]
                    if len(members) > 1:
                        raise ValueError(f"Duplicate member {name}")
                    if not members:
                        missing.append(name)
                        target[t] = None
                        continue
                    raw = tar.extractfile(members[0]).read()
                    im = cv.imdecode(np.frombuffer(raw, np.uint8),
                                     cv.IMREAD_COLOR | cv.IMREAD_IGNORE_ORIENTATION)
                    if im is None or im.shape != (HEIGHT, WIDTH, 3):
                        raise ValueError(f"Unsupported image {name}")
                    crop = grey(im)
                    key = sha256(crop.tobytes()).digest()
                    if key in seen:
                        raise ValueError("Duplicate grayscale crop within edge")
                    seen.add(key)
                    target[t] = texture(crop)
    rows = {t: evaluate(high, low, t) for t in sorted(low)}
    return {"md5": md5, "sha256": digest, "missing": missing, "targets": rows}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path)
    base = cli.parse_args().cache
    cv.setNumThreads(1)
    cv.ocl.setUseOpenCL(False)
    data = {edge: score(base / f"{edge}.tar.part", edge) for edge in ARCHIVES}
    print(json.dumps({"opencv": cv.__version__, "numpy": np.__version__, "edges": data},
                     indent=2, allow_nan=False))
