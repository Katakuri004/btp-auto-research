"""Verify the public CT017 edge archive and inspect three preregistered files."""

import argparse
from hashlib import md5, sha256
import json
import math
from pathlib import Path
import re
import tarfile
from time import monotonic

import h5py


ARCHIVE_BYTES = 923_494_400
CATALOGUE_MD5 = "9fb25ee35caec47be98fe4c6732fc2d1"
VISITS = tuple(f"ES003_{index}" for index in range(67, 78))
SAMPLES = ("ES003_67", "ES003_72", "ES003_77")
NAMED_SCALARS = {"vbmax", "samplerate", "samplingrate", "samplingfrequency", "spindlespeed"}


def checksums(path):
    if path.stat().st_size != ARCHIVE_BYTES:
        raise ValueError("The archive byte length differs from the official record")
    catalogue = md5(usedforsecurity=False)
    fingerprint = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            catalogue.update(block)
            fingerprint.update(block)
    if catalogue.hexdigest() != CATALOGUE_MD5:
        raise ValueError("The archive does not match the official MD5 checksum")
    return catalogue.hexdigest(), fingerprint.hexdigest()


def member_path(visit):
    return f"CT017_1/Experiment_Data/{visit}_Data.mat"


def inspect_matlab(stream):
    with h5py.File(stream, "r") as dataset:
        objects = []
        values = {}
        visited = 0

        def record(name, item):
            nonlocal visited
            visited += 1
            if isinstance(item, h5py.Dataset):
                objects.append({"path": name, "shape": item.shape, "dtype": str(item.dtype)})
                field = re.sub(r"[^a-z0-9]", "", name.rsplit("/", 1)[-1].lower())
                if field in NAMED_SCALARS and item.size == 1 and item.dtype.kind in "fiu":
                    value = item[...].item()
                    if math.isfinite(value):
                        values[name] = value
            elif "/" not in name:
                objects.append({"path": name, "kind": "group"})
            if visited >= 128:
                return "limit reached"
            return None

        for name in dataset:
            if name.startswith("#"):
                continue
            obj = dataset[name]
            if record(name, obj):
                break
            if isinstance(obj, h5py.Group):
                limit = obj.visititems(lambda child, item: record(f"{name}/{child}", item))
                if limit:
                    break
        return {"root": sorted(dataset.keys()), "schema": objects, "named_scalars": values,
                "schema_visit_limit_reached": visited >= 128}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path, help="Read-only path to the public CT017_1.tar cache")
    args = cli.parse_args()
    start = monotonic()
    release_md5, local_sha256 = checksums(args.archive)
    names = {member_path(visit): [] for visit in VISITS}
    samples = {}
    with args.archive.open("rb") as file, tarfile.open(fileobj=file, mode="r:") as archive:
        for member in archive:
            if member.isfile() and member.name in names:
                names[member.name].append(member)
        padding = ARCHIVE_BYTES - archive.offset
        file.seek(archive.offset)
        tail = file.read(padding) if 1024 <= padding <= 1024 * 1024 else b""
        terminator_verified = len(tail) == padding and len(tail) >= 1024 and not any(tail)
        for visit in SAMPLES:
            matches = names[member_path(visit)]
            if len(matches) != 1:
                samples[visit] = {"inspection_error": "Expected one regular member at the documented path"}
                continue
            member = matches[0]
            try:
                with archive.extractfile(member) as stream:
                    description = inspect_matlab(stream)
                samples[visit] = {"member_bytes": member.size, "offset_data": member.offset_data, **description}
            except (OSError, TypeError, ValueError) as error:
                samples[visit] = {"inspection_error": str(error)}
    print(json.dumps({
        "archive_bytes": ARCHIVE_BYTES, "catalogue_md5": release_md5, "archive_sha256": local_sha256,
        "verified_tar_terminator": terminator_verified, "tar_padding_bytes": padding,
        "member_counts": {visit: len(names[member_path(visit)]) for visit in VISITS},
        "samples": samples, "h5py": h5py.__version__, "hdf5": h5py.version.hdf5_version,
        "local_validation_seconds": round(monotonic() - start, 3),
    }, indent=2))


if __name__ == "__main__":
    main()
