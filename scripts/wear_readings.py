"""Create and check blinded, fixed-station width sheets. All files stay local."""
import argparse
import csv
import json
from hashlib import sha256
from math import fsum, isfinite
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "data" / "meta"
FIELDS = ("image_id", "station", "boundary", "suspected_deposit", "width_mm")
PHASES = (("pre", "pre_image_id"), ("post", "reserved_post_image_id"))


def table(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.DictReader(file)
        header = rows.fieldnames or []
        if len(set(header)) != len(header) or not set(fields) <= set(header):
            raise ValueError(f"Missing or duplicate columns in {path.name}")
        for row in rows:
            if None in row or None in row.values():
                raise ValueError(f"Malformed row in {path.name}")
            yield row


def write(path, fields, rows):
    with path.open("x", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def inventory(folder):
    """Require an exact copy of assigned IDs and one status per phase."""
    assigned = folder / "assigned.csv"
    digest = sha256(assigned.read_bytes()).hexdigest()
    allocation = (folder / "allocation.txt").read_text(encoding="utf-8").splitlines()
    if "assigned.csv sha256=" + digest not in allocation:
        raise ValueError("Assigned sheet differs from its recorded digest")
    fixed = ("visit_id", "pre_image_id", "reserved_post_image_id",
             "edge_slot", "block", "assigned_order", "assigned_first_land")
    visits = {}
    for row in table(assigned, fixed):
        key = row["visit_id"]
        if not key or key in visits:
            raise ValueError("Missing or duplicate assigned visit")
        visits[key] = row
    if not visits:
        raise ValueError("Empty assigned sheet")
    result = []
    for row in table(folder / "actual.csv", (*fixed, "pre_status", "post_status")):
        original = visits.pop(row["visit_id"], None)
        if not original or any(original[k] != row[k] for k in fixed):
            raise ValueError("Unknown, duplicate or changed assignment")
        for phase, column in PHASES:
            status = row[phase + "_status"]
            if status not in ("acquired", "missing", "unusable") and not (
                    status == "unplanned" and phase == "post"):
                raise ValueError("Each phase needs a status. Only post can be unplanned")
            result.append((row["visit_id"], phase, row[column], status))
    if visits:
        raise ValueError("Keep all assigned visits, including incomplete ones")
    if len({r[2] for r in result}) != len(result) or any(
            not re.fullmatch(r"I[0-9a-f]{20}", r[2]) for r in result):
        raise ValueError("Invalid or duplicate blind image ID")
    return sorted(result)


def prepare(folder, stations):
    """Blind by the pseudorandom image IDs from pilot_schedule, never by visit order."""
    if stations < 2:
        raise ValueError("Use at least two fixed stations for a profile")
    records = inventory(folder)
    path = folder / "optics"
    path.mkdir(exist_ok=False)
    frozen = {"stations": stations, "records": records}
    (path / "index.json").write_text(json.dumps(frozen, indent=2) + "\n", encoding="utf-8")
    images = sorted(img for _, _, img, status in records if status == "acquired")
    rows = ({"image_id": img, "station": i} for img in images for i in range(1, stations + 1))
    write(path / "blind.csv", FIELDS, rows)


def summarize(folder, reader):
    """Return per-image readings. Signal eligibility and approvals are separate."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", reader) or reader.lower() == "blind":
        raise ValueError("Use a distinct alphanumeric reader code, optionally with hyphens")
    path = folder / "optics"
    frozen = json.loads((path / "index.json").read_text(encoding="utf-8"))
    records = inventory(folder)
    if frozen["records"] != [list(r) for r in records]:
        raise ValueError("Acquisition records changed since blinding")
    n = frozen["stations"]
    if type(n) is not int or n < 2:
        raise ValueError("Invalid station count")
    expected = {(img, str(i)) for _, _, img, status in records if status == "acquired"
                for i in range(1, n + 1)}
    readings = {}
    for row in table(path / (reader + ".csv"), FIELDS):
        key = (row["image_id"], row["station"])
        if key not in expected:
            raise ValueError("Duplicate or unassigned image or station")
        expected.remove(key)
        state = row["boundary"]
        deposit = row["suspected_deposit"]
        raw = row["width_mm"].strip()
        if state not in ("visible", "hidden", "uncertain", "datum-failed"):
            raise ValueError("Missing or invalid boundary status")
        if deposit not in ("yes", "no", "unknown"):
            raise ValueError("Record suspected deposit separately at every station")
        if state == "visible":
            width = float(raw)
            if not isfinite(width) or width < 0:
                raise ValueError("Widths must be finite and nonnegative")
        else:
            if raw:
                raise ValueError("Leave the width blank at an unresolved station")
            width = None
        readings[key] = (state, deposit, width)
    if expected:
        raise ValueError("Missing station rows. Mark hidden or uncertain points explicitly")
    output = []
    for visit, phase, img, status in records:
        profile = [readings[img, str(i)] for i in range(1, n + 1)] if status == "acquired" else []
        widths = [w for _, _, w in profile if w is not None]
        flags = {d for _, d, _ in profile}
        failed = {state for state, _, _ in profile if state != "visible"}
        if "datum-failed" in failed and any(s != "datum-failed" for s, _, _ in profile):
            raise ValueError("A failed reference invalidates all stations on that image")
        complete = len(widths) == n
        mean = fsum(widths) / n if complete else ""
        output.append({
            "visit_id": visit, "phase": phase, "image_id": img, "status": status,
            "visible": len(widths), "required": n,
            "issue": ",".join(sorted(failed)) if profile else status,
            "peak_mm": max(widths) if complete else "",
            "deposit": next((k for k in ("yes", "unknown", "no") if k in flags), ""),
            "pre_mean_mm": mean if phase == "pre" else "",
            "post_check_mm": mean if phase == "post" else "",
        })
    write(path / (reader + "-summary.csv"), list(output[0]), output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run_id")
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--stations", type=int, help="Create the blank reader sheet once")
    action.add_argument("--reader", help="Check a completed reader code CSV and write its summary")
    args = cli.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*", args.run_id):
        cli.error("Use the alphanumeric run ID from pilot_schedule, optionally with hyphens")
    folder = ROOT / args.run_id
    try:
        if args.reader is None:
            prepare(folder, args.stations)
        else:
            summarize(folder, args.reader)
    except (OSError, ValueError, OverflowError, csv.Error) as error:
        cli.error(str(error))
