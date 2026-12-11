"""Audit tool grouping and wear coverage in the ExtraDrey documentation workbook."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from itertools import combinations
from pathlib import Path
import re
from urllib.request import urlopen
from xml.etree import ElementTree
from zipfile import ZipFile


WORKBOOK_URL = (
    "https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/"
    "e57d3e95-a8f7-4794-a306-94ca4af93fcf/content"
)
WORKBOOK_SHA256 = "6c44272f394817e4ded071127828b020cb9dbff54a6628c3801c1f60ae9feebb"
MAX_BYTES = 1_000_000
CONDITION_FIELDS = ("G", "S", "U")
NUMERIC_FIELDS = ("Q", "R", "S", "T", "U", "V", "X", "Y", "AC", "AF", "AG")
TEXT_FIELDS = ("A", "F", "G", "K", "L", "M", "N")


def read_rows(stream):
    data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or sha256(data).hexdigest() != WORKBOOK_SHA256:
        raise ValueError("Expected the pinned ExtraDrey documentation workbook")

    with ZipFile(BytesIO(data)) as workbook:
        sheet = ElementTree.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
    for row in sheet.findall(".//{*}row"):
        cells = {cell.attrib["r"].rstrip("0123456789"): cell for cell in row.findall("{*}c")}
        texts = {
            key: "".join(node.text or "" for node in cells[key].findall(".//{*}t")).strip()
            for key in TEXT_FIELDS if key in cells
        }
        if not re.fullmatch(r"ES\d+_\d+", texts.get("A", "")):
            continue
        numbers = {
            key: float(cells[key].findtext("{*}v"))
            for key in NUMERIC_FIELDS if key in cells
        }
        assert set(numbers) >= set(NUMERIC_FIELDS) - {"AG"}
        assert all(cells[key].find("{*}f") is None for key in numbers)
        assert all(texts[key] for key in TEXT_FIELDS)
        yield {**texts, **numbers}


def parents(records):
    return {row["M"] for row in records}


def wear_range(records):
    wear = [row["AG"] / 1000 for row in records]
    return min(wear), max(wear)


def common_range(groups):
    low, high = zip(*(wear_range(records) for records in groups))
    return max(low), min(high)


def eligible(cohorts, size):
    for condition, by_speed in sorted(cohorts.items()):
        for speeds in combinations(sorted(by_speed), size):
            groups = [by_speed[speed] for speed in speeds]
            parent_sets = [parents(group) for group in groups]
            reused = set().union(*(a & b for a, b in combinations(parent_sets, 2)))
            groups = [[row for row in group if row["M"] not in reused] for group in groups]
            if min(len(parents(group)) for group in groups) >= 3:
                low, high = common_range(groups)
                if high > low:
                    yield condition, speeds, low, high


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, help="Local copy of the pinned public workbook")
    args = parser.parse_args()
    if args.workbook is None:
        with urlopen(WORKBOOK_URL, timeout=30) as response:
            rows = list(read_rows(response))
    else:
        with args.workbook.open("rb") as stream:
            rows = list(read_rows(stream))

    labeled = [row for row in rows if "AG" in row]
    assert len({row["A"] for row in rows}) == len(rows)
    assert all(row["AG"] > 0 for row in labeled)
    assert all(abs(row["Y"] / (row["V"] * row["X"] / 60) - row["U"]) < 1e-9 for row in rows)
    print(f"Rows {len(rows)}, numeric wear {len(labeled)}, absent wear cells {len(rows) - len(labeled)}")
    print(f"Exactly 30-second cutting-time spans {sum(r['R'] - r['Q'] == 30 for r in rows)}")
    print(f"Labeled acceleration/image flags {dict(Counter((row['AC'], row['AF']) for row in labeled))}")

    cohorts = defaultdict(lambda: defaultdict(list))
    for row in labeled:
        condition = tuple(row[key] for key in CONDITION_FIELDS)
        cohorts[condition][row["T"]].append(row)
    counts = [len(parents(group)) for speeds in cohorts.values() for group in speeds.values()]
    print(f"Matched conditions {len(cohorts)}, labeled speed cells {len(counts)}")
    print(f"Speed cells with at least three labeled parents {sum(count >= 3 for count in counts)}")
    print("Eligible speed pairs", list(eligible(cohorts, 2)))
    print("Eligible speed triples", list(eligible(cohorts, 3)))
    print()

    candidate = cohorts[("C45", 1.6, 0.25)]
    overlap = common_range(candidate.values())
    for speed, records in sorted(candidate.items()):
        lo, hi = wear_range(records)
        common = [row for row in records if overlap[0] <= row["AG"] / 1000 <= overlap[1]]
        print(f"{speed:g} m/min, {len(records)} rows, {len(parents(records))} parents, "
              f"{len({row['N'] for row in records})} edges, VB_max {lo:.5f}-{hi:.5f} mm")
        print("  Parent IDs", sorted(parents(records)))
        setup_groups = defaultdict(list)
        for row in records:
            setup_groups[(row["F"], row["K"], row["L"])].append(row)
        for setup, group in sorted(setup_groups.items()):
            print("  Setup, geometry, batch", setup, "rows", len(group), "parents", sorted(parents(group)))
        print("  Common band label rows", len(common), "and parents", sorted(parents(common)))
    for (speed_a, a), (speed_b, b) in combinations(sorted(candidate.items()), 2):
        print(f"{speed_a:g} / {speed_b:g} shared parents", sorted(parents(a) & parents(b)))
    print(f"Pooled overlap {overlap[0]:.5f}-{overlap[1]:.5f} mm")

    fallback = [r for r in candidate[230] if (r["F"], r["L"]) == ("SE005", "C2839")]
    by_parent = [[r for r in fallback if r["M"] == tool] for tool in sorted(parents(fallback))]
    lo, hi = common_range(by_parent)
    print(f"Single-speed matched setup/batch: {len(fallback)} rows, common range {lo:.5f}-{hi:.5f} mm")
    for group in by_parent:
        count = sum(lo <= r["AG"] / 1000 <= hi for r in group)
        print(f"  {group[0]['M']}: {len(group)} label rows, {count} in the common range")


if __name__ == "__main__":
    main()
