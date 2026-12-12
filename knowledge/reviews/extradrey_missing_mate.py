"""Challenge the registered three-candidate rule with its correct mate removed."""
import argparse
from hashlib import file_digest
from itertools import permutations
import json
from pathlib import Path
import tarfile

import cv2 as cv
import numpy as np

from extradrey_pairing import ARCHIVES, choose, connection, grey, texture


SHA = {
    "CT018_1": "3b4d34bde0c06e8553273122871b3ed99b752d977788c1d4c5915fba7f39fb14",
    "CT019_1": "c01a17665e588d3c8c761ad9d036ed42c52d65ffd38e11beb423e8118d399094",
}


def select(links, offsets):
    """Test invariance to all six orderings, including mapping back to offsets."""
    results = set()
    for order in permutations(offsets):
        picks = choose([links[i] for i in order])
        results.add(tuple(None if p is None else order[p] for p in picks))
    if len(results) != 1:
        raise ValueError("Order-dependent selector")
    score, geometry = results.pop()
    return {"offsets": offsets, "selected": score, "geometry": geometry}


def test_edge(path, edge):
    _, _, start, end = ARCHIVES[edge]
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != SHA[edge]:
            raise ValueError("Expected the previously checked public archive")
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r:") as archive:
            def descriptors(t, tag):
                name = f"{edge}/Images/Image/{edge}_{t}s_{tag}.jpg"
                raw = archive.extractfile(name).read()
                img = cv.imdecode(np.frombuffer(raw, np.uint8),
                                  cv.IMREAD_COLOR | cv.IMREAD_IGNORE_ORIENTATION)
                return texture(grey(img))

            high = {s: descriptors(s, "FF") for s in range(start, end+1, 30)}
            observations = {}
            for t in range(start+30, end, 30):
                low = descriptors(t, "FFL")
                links = {delta: connection(high[t+delta], low, 2/3)
                         for delta in (-60, -30, 0, 30, 60) if t+delta in high}
                observations[t] = {
                    "inliers": {k: link.get("inliers", 0) for k, link in links.items()},
                    "supported": {k: link["usable"] for k, link in links.items()},
                    "present": select(links, (-30, 0, 30)),
                    "absent": [select(links, (-30, 30, k)) for k in (-60, 60) if k in links],
                }
            return observations


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    base = parser.parse_args().cache
    cv.setNumThreads(1)
    cv.ocl.setUseOpenCL(False)
    output = {edge: test_edge(base / f"{edge}.tar.part", edge) for edge in SHA}
    print(json.dumps(output, indent=2, allow_nan=False))
