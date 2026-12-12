"""Audit the regular TAR names for all three matched ExtraDrey parents, offline."""
import argparse
from collections import Counter
from hashlib import md5, sha256
import json
from pathlib import Path, PurePosixPath
import tarfile


CATALOGUE = (Path(__file__).resolve().parents[2] / "experiments/extradrey-exposure-baseline"
             / "runs/2026-12-11-02-archive-alignment/archive-observations.json")
CHECKS = {
    "CT017": ("9fb25ee35caec47be98fe4c6732fc2d1",
              "ac4fcde0b90bf006b30c045c56fcf451baec4aae602884f0728edff44320cac7"),
    "CT018": ("86efe738f65dd030b9fdf19e198152b0",
              "3b4d34bde0c06e8553273122871b3ed99b752d977788c1d4c5915fba7f39fb14"),
    "CT019": ("21d82c73aff15b53ce13d4457bac8b1a",
              "c01a17665e588d3c8c761ad9d036ed42c52d65ffd38e11beb423e8118d399094"),
}


def inventory(base, parent, record):
    edge, = record["cutting_edges"]
    archive, = record["archive_matches"]
    expected = record["expected_ids"]
    if archive != f"{edge}.tar" or edge != f"{parent}_1" or len(set(expected)) != len(expected):
        raise ValueError("Invalid parent, edge, archive or duplicate workbook keys")
    path = base / f"{archive}.part"
    size = path.stat().st_size
    if size != record["scan"]["size_bytes"]:
        raise ValueError("Unexpected length")
    release = md5(usedforsecurity=False)
    local = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(2**22), b""):
            release.update(block)
            local.update(block)
        if (release.hexdigest(), local.hexdigest()) != CHECKS[parent]:
            raise ValueError("Release or local checksum changed")
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r:") as tar:
            members = list(tar)
            padding = size - tar.offset
            stream.seek(tar.offset)
            tail = stream.read(padding) if 1024 <= padding <= 2**20 else b""
            if not tail or len(tail) != padding or any(tail):
                raise ValueError("Unverified TAR tail")
    folder = f"{edge}/Experiment_Data"
    files = Counter(m.name for m in members if m.isfile())
    mat = [p for p in files.elements() if p.lower().endswith(".mat")]
    bases = Counter(PurePosixPath(p).name.lower() for p in mat)
    return {
        "bytes": size, "md5": release.hexdigest(), "sha256": local.hexdigest(),
        "tail_zero_bytes": padding, "regular": files.total(),
        "directories": sum(m.isdir() for m in members),
        "other_members": sum(not (m.isfile() or m.isdir()) for m in members),
        "extensions": dict(sorted(Counter(PurePosixPath(p).suffix.lower()
                                          for p in files.elements()).items())),
        "experiment_directory": any(m.isdir() and m.name.rstrip("/") == folder for m in members),
        "regular_under_experiment_directory": sum(p.startswith(folder + "/") for p in files.elements()),
        "mat_members": len(mat),
        "by_visit": {key: {"exact": files[f"{folder}/{key}_Data.mat"],
                           "basename_anywhere": bases[f"{key}_data.mat".lower()]}
                     for key in expected},
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path)
    base = cli.parse_args().cache
    records = json.loads(CATALOGUE.read_text(encoding="utf-8"))["parents"]
    if records.keys() != CHECKS.keys() or [len(records[k]["expected_ids"]) for k in CHECKS] != [11, 9, 18]:
        raise ValueError("Unexpected parent coverage")
    print(json.dumps({k: inventory(base, k, records[k]) for k in CHECKS}, indent=2))
