"""Audit ExtraDrey archive coverage without downloading full sensor archives."""

import json
from pathlib import PurePosixPath
import re
from urllib.error import URLError
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile

from extradrey_coverage import WORKBOOK_URL, common_range, read_rows


API = "https://tore.tuhh.de/dspace-cris-server/api/core"
ITEM = "83322c14-70fe-4d09-b491-2506bd6689a3"
PARENTS = ("CT017", "CT018", "CT019")
MAX_CATALOG_BYTES = 2_000_000
MAX_ARCHIVE_BYTES = 2_000_000


def catalog(path, key):
    with urlopen(f"{API}/{path}?size=100", timeout=25) as response:
        payload = response.read(MAX_CATALOG_BYTES + 1)
    if len(payload) > MAX_CATALOG_BYTES:
        raise ValueError("Catalogue exceeded the byte limit")
    page = json.loads(payload)
    if page.get("_links", {}).get("next"):
        raise ValueError("Catalogue exceeds the registered single-page request")
    return page["_embedded"][key]


class RangeReader:
    """Let zipfile inspect the ZIP directory using bounded requests."""

    def __init__(self, url, size):
        self.url = url
        self.size = size
        self.offset = 0
        self.received = 0

    def tell(self):
        return self.offset

    def seek(self, offset, whence=0):
        base = (0, self.offset, self.size)[whence]
        self.offset = base + offset
        return self.offset

    def read(self, length=-1):
        available = max(0, self.size - self.offset)
        length = available if length < 0 else min(available, length)
        if length == 0:
            return b""
        if self.offset < 0 or length + self.received > MAX_ARCHIVE_BYTES:
            raise ValueError("ZIP access would exceed the registered range budget")
        start, end = self.offset, self.offset + length - 1
        request = Request(self.url, headers={"Range": f"bytes={start}-{end}", "Accept-Encoding": "identity"})
        with urlopen(request, timeout=25) as response:
            if response.status != 206 or response.headers.get("Content-Range") != f"bytes {start}-{end}/{self.size}":
                raise ValueError("Archive endpoint did not honor the exact byte range")
            data = response.read(length)
        self.received += len(data)
        if len(data) != length:
            raise ValueError("Archive returned a short byte range")
        self.offset += length
        return data


def matched_rows():
    with urlopen(WORKBOOK_URL, timeout=25) as response:
        rows = list(read_rows(response))
    return [r for r in rows if (r["F"], r["G"], r["K"], r["L"], r["S"], r["T"], r["U"]) ==
            ("SE005", "C45", "CNMG160608-MM5", "C2839", 1.6, 230, 0.25)
            and r.get("AG", 0) > 0 and r["AC"] and r["AF"]]


def scan_archive(entry, cohort):
    name = entry["name"]
    size = entry["sizeBytes"]
    reader = RangeReader(f"{API}/bitstreams/{entry['uuid']}/content", size)
    result = {"archive": name, "bitstream": entry["uuid"], "size_bytes": size}
    try:
        if not name.lower().endswith(".zip"):
            raise ValueError("Archive format is outside the registered ZIP directory check")
        with ZipFile(reader) as archive:
            members = [member for member in archive.infolist() if member.filename.lower().endswith(".mat")]
        by_id = {}
        for member in members:
            basename = PurePosixPath(member.filename.replace("\\", "/")).name
            identifiers = re.findall(r"(?<![A-Z0-9])ES\d+_\d+(?!\d)", basename.upper())
            if len(identifiers) == 1:
                by_id.setdefault(identifiers[0], []).append(member)
        unique = {key: entries[0] for key, entries in by_id.items() if len(entries) == 1}
        result.update(
            mat_members=len(members),
            matched_members={row["A"]: unique[row["A"]].filename for row in cohort if row["A"] in unique},
            ambiguous_ids=[row["A"] for row in cohort if len(by_id.get(row["A"], [])) > 1],
            sample_members=[
                {"experiment": row["A"], "member": unique[row["A"]].filename,
                 "compressed_bytes": unique[row["A"]].compress_size,
                 "uncompressed_bytes": unique[row["A"]].file_size}
                for row in (cohort[0], cohort[(len(cohort) - 1) // 2], cohort[-1])
                if row["A"] in unique
            ],
        )
    except (OSError, URLError, ValueError, BadZipFile) as error:
        result["inspection_error"] = str(error)
    result["range_bytes_received"] = reader.received
    return result


def main():
    rows = matched_rows()
    groups = [[row for row in rows if row["M"] == tool] for tool in PARENTS]
    if {row["M"] for row in rows} != set(PARENTS) or len({row["A"] for row in rows}) != len(rows):
        raise ValueError("Pinned workbook differs from the planned group or experiment keys")
    low, high = common_range(groups)
    bundles = catalog(f"items/{ITEM}/bundles", "bundles")
    original, = (bundle for bundle in bundles if bundle["name"] == "ORIGINAL")
    entries = catalog(f"bundles/{original['uuid']}/bitstreams", "bitstreams")
    output = {"common_vbmax_mm": [low, high], "parents": {}}
    for parent, group in zip(PARENTS, groups):
        inside = sorted((row for row in group if low <= row["AG"] / 1000 <= high), key=lambda row: (row["R"], row["A"]))
        matches = [entry for entry in entries if re.search(rf"(?<![A-Z0-9]){parent}(?!\d)", entry["name"].upper())]
        output["parents"][parent] = {
            "cutting_edges": sorted({row["N"] for row in group}),
            "labels": len(group),
            "expected_ids": [row["A"] for row in inside],
            "archive_matches": [entry["name"] for entry in matches],
            "scan": scan_archive(matches[0], inside) if len(matches) == 1 and inside else None,
        }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
