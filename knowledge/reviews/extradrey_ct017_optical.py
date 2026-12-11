"""Check paired flank images against CT017 workbook checkpoint times."""

import argparse
from collections import Counter
from hashlib import file_digest
import json
from pathlib import Path
import tarfile
from urllib.request import urlopen

from extradrey_coverage import WORKBOOK_URL, read_rows


PARENT = "CT017"
EDGE = "CT017_1"
VISITS = tuple(f"ES003_{index}" for index in range(67, 78))
ARCHIVE_SHA256 = "ac4fcde0b90bf006b30c045c56fcf451baec4aae602884f0728edff44320cac7"


def image_matches(names, seconds):
    if seconds < 0 or not seconds.is_integer():
        return {"error": "No exact integer-second filename key"}
    stem = f"{EDGE}_{int(seconds)}s_"
    return {
        "150x": names[f"{EDGE}/Images/Image/{stem}FF.jpg"],
        "100x": names[f"{EDGE}/Images/Image/{stem}FFL.jpg"],
        "mask": names[f"{EDGE}/Images/Mask/{stem}FF_mask.png"],
        "heightmap_150x": names[f"{EDGE}/Images/Heightmap/{stem}FF_3D.csv.gz"],
        "heightmap_100x": names[f"{EDGE}/Images/Heightmap/{stem}FFL_3D.csv.gz"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    with args.archive.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != ARCHIVE_SHA256:
            raise ValueError("Expected the verified public CT017 archive")
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r:") as archive:
            names = Counter(member.name for member in archive if member.isfile())
            end = archive.offset
        padding = args.archive.stat().st_size - end
        stream.seek(end)
        if not 1024 <= padding <= 1024 * 1024 or any(stream.read(padding)):
            raise ValueError("The TAR tail did not verify")
    with urlopen(WORKBOOK_URL, timeout=25) as response:
        rows = [row for row in read_rows(response) if row["A"] in VISITS]
    if sorted(row["A"] for row in rows) != sorted(VISITS):
        raise ValueError("Expected unique keys for all recorded CT017 visits")
    observations = {}
    for row in sorted(rows, key=lambda record: record["R"]):
        if (row["M"], row["N"]) != (PARENT, EDGE) or row.get("AG", 0) <= 0 or row["AF"] != 1:
            raise ValueError("Visit lacks the pinned edge, positive label, or image flag")
        observations[row["A"]] = {
            "start_seconds": row["Q"], "end_seconds": row["R"],
            "start": image_matches(names, row["Q"]), "end": image_matches(names, row["R"]),
        }
    print(json.dumps({"edge": EDGE, "archive_sha256": ARCHIVE_SHA256, "visits": observations}, indent=2))


if __name__ == "__main__":
    main()
