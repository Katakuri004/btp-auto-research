"""Inspect bounded portions of the three matched ExtraDrey TAR archives."""

import json
from pathlib import Path, PurePosixPath
import re
import tarfile
from time import monotonic
from urllib.request import urlopen

from extradrey_archive_audit import API, RangeReader


INPUT = Path(__file__).resolve().parents[2] / (
    "experiments/extradrey-exposure-baseline/runs/2026-12-11-02-archive-alignment/archive-observations.json"
)
PREFIX_BYTES = 64 * 1024 * 1024
TIME_LIMIT = 30


class TimedRangeReader(RangeReader):
    def __init__(self, url, size):
        super().__init__(url, size)
        self.deadline = monotonic() + TIME_LIMIT

    def read(self, length=-1):
        if monotonic() > self.deadline:
            raise ValueError("TAR range time budget reached")
        return super().read(length)


class PrefixReader:
    def __init__(self, response):
        self.response = response
        self.received = 0
        self.deadline = monotonic() + TIME_LIMIT

    def read(self, size):
        if self.received >= PREFIX_BYTES or monotonic() > self.deadline:
            raise ValueError("TAR prefix budget reached")
        block = self.response.read(min(size, PREFIX_BYTES - self.received))
        self.received += len(block)
        return block


def inspect(reader, mode, expected):
    output = {"backend": mode, "parser_stopped_without_error": False, "file_members_seen": 0, "mat_members_seen": 0,
              "first_member": None, "candidate_members": {}}
    try:
        with tarfile.open(fileobj=reader, mode=mode, bufsize=65536) as archive:
            for member in archive:
                if output["first_member"] is None:
                    output["first_member"] = member.name
                if not member.isfile():
                    continue
                output["file_members_seen"] += 1
                basename = PurePosixPath(member.name.replace("\\", "/")).name.upper()
                if not basename.endswith(".MAT"):
                    continue
                output["mat_members_seen"] += 1
                tokens = re.findall(r"(?<![A-Z0-9])ES\d+_\d+(?!\d)", basename)
                if len(tokens) == 1 and tokens[0] in expected:
                    output["candidate_members"].setdefault(tokens[0], []).append(
                        {"name": member.name, "size_bytes": member.size, "offset_data": member.offset_data}
                    )
        output["parser_stopped_without_error"] = True
    except (OSError, ValueError, tarfile.TarError) as error:
        output["inspection_stop"] = str(error)
    output["bytes_read"] = reader.received
    return output


def main():
    with INPUT.open(encoding="utf-8-sig") as source:
        observations = json.load(source)
    output = {}
    for parent, cohort in observations["parents"].items():
        scan = cohort["scan"]
        expected = set(cohort["expected_ids"])
        url = f"{API}/bitstreams/{scan['bitstream']}/content"
        ranges = inspect(TimedRangeReader(url, scan["size_bytes"]), "r:", expected)
        output[parent] = {"archive": scan["archive"], "expected_count": len(expected), "ranges": ranges}
        if any(len(members) == 1 for members in ranges["candidate_members"].values()):
            continue
        try:
            with urlopen(url, timeout=25) as response:
                length = response.headers.get("Content-Length")
                if response.status != 200 or (length is not None and int(length) != scan["size_bytes"]):
                    raise ValueError("Full-response size or status disagrees with the official catalogue")
                output[parent]["prefix"] = inspect(PrefixReader(response), "r|", expected)
        except (OSError, ValueError) as error:
            output[parent]["prefix"] = {"inspection_stop": str(error), "bytes_read": 0}
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
