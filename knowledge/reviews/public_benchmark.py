"""Audit matched tool-held-out and within-tool test splits on Vicomtech turning."""

import argparse
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from urllib.request import urlopen

import numpy as np


COMMIT = "fa7941101847541cdd31339d6481ee61d152d80f"
CSV_URL = (
    f"https://raw.githubusercontent.com/Vicomtech/dataset-machine-tool-wear/{COMMIT}"
    "/Dataset_Machine_tool_wear.csv"
)
CSV_SHA256 = "0199bc69cae5e74be3d668244f708da78450c669be641d254b5ca6aa712dda56"
FEATURES = ("Ax1_RMS", "Ay1_RMS", "Az1_RMS")
MODELS = ("Training median", "Ridge", "5-NN")
SEED = 3251
REPEATS = 10


def load_release(local_csv):
    if local_csv is None:
        with urlopen(CSV_URL, timeout=30) as response:
            raw = response.read()
    else:
        raw = local_csv.read_bytes()
    if sha256(raw).hexdigest() != CSV_SHA256:
        raise ValueError("CSV does not match the pinned Vicomtech release")

    records = list(csv.DictReader(StringIO(raw.decode("utf-8-sig"))))
    tool = np.array([int(row["tool"]) for row in records])
    wear = np.array([float(row["Vb"]) for row in records])
    vibration = np.array([[float(row[name]) for name in FEATURES] for row in records])
    if not np.isfinite(wear).all() or not np.isfinite(vibration).all():
        raise ValueError("Non-finite wear or vibration values in the release")
    return tool, wear, vibration


def scores(vibration, wear, train, test):
    train_features = vibration[train]
    mean = train_features.mean(axis=0)
    scale = train_features.std(axis=0)
    scale[scale == 0] = 1
    train_features = (train_features - mean) / scale
    test_features = (vibration[test] - mean) / scale
    train_wear = wear[train]

    intercept = train_wear.mean()
    ridge_weights = np.linalg.solve(
        train_features.T @ train_features + np.eye(train_features.shape[1]),
        train_features.T @ (train_wear - intercept),
    )
    distances = ((test_features[:, None, :] - train_features[None, :, :]) ** 2).sum(axis=2)
    nearest = np.argpartition(distances, kth=4, axis=1)[:, :5]
    predictions = (
        np.full(test.size, np.median(train_wear)),
        intercept + test_features @ ridge_weights,
        train_wear[nearest].mean(axis=1),
    )
    return [float(np.abs(prediction - wear[test]).mean()) for prediction in predictions]


def audit(tool, wear, vibration):
    tool_ids = np.unique(tool)
    errors = np.empty((len(tool_ids), REPEATS, 2, len(MODELS)))
    for tool_number, test_tool in enumerate(tool_ids):
        target_rows = np.flatnonzero(tool == test_tool)
        other_rows = np.flatnonzero(tool != test_tool)
        for repeat in range(REPEATS):
            rng = np.random.default_rng(SEED + repeat)
            target_permuted = rng.permutation(target_rows)
            test_size = max(1, round(len(target_rows) / 5))
            test, same_tool_train = target_permuted[:test_size], target_permuted[test_size:]
            shared_train = rng.permutation(other_rows)[:len(other_rows) - len(same_tool_train)]
            mixed_train = np.concatenate((shared_train, same_tool_train))
            assert len(mixed_train) == len(other_rows)
            assert np.intersect1d(other_rows, test).size == 0
            assert np.intersect1d(mixed_train, test).size == 0
            assert (tool[mixed_train] == test_tool).sum() == len(same_tool_train)
            errors[tool_number, repeat, 0] = scores(vibration, wear, other_rows, test)
            errors[tool_number, repeat, 1] = scores(vibration, wear, mixed_train, test)
    return tool_ids, errors.mean(axis=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Optional local copy of the pinned public release")
    args = parser.parse_args()
    tool, wear, vibration = load_release(args.csv)
    tool_ids, errors = audit(tool, wear, vibration)
    print(f"{len(tool)} rows, {len(tool_ids)} tool IDs, {REPEATS} repeats per tool")
    print(f"Seed range {SEED}-{SEED + REPEATS - 1}, NumPy {np.__version__}")
    print("MAE in native CSV Vb units")
    print("| Model | Held-out-tool MAE | Mixed-tool MAE | Gap | Tools with positive gap |")
    print("|---|---:|---:|---:|---:|")
    for model, name in enumerate(MODELS):
        grouped, mixed = errors[:, :, model].T
        gap = grouped - mixed
        print(f"| {name} | {grouped.mean():.2f} | {mixed.mean():.2f} | "
              f"{gap.mean():+.2f} | {(gap > 0).sum()}/{len(tool_ids)} |")
    print()
    print("| Tool ID | CSV rows | 5-NN held-out MAE | 5-NN mixed MAE | Gap |")
    print("|---:|---:|---:|---:|---:|")
    for tool_id, (grouped, mixed) in zip(tool_ids, errors[:, :, MODELS.index("5-NN")]):
        count = (tool == tool_id).sum()
        print(f"| {tool_id} | {count} | {grouped:.2f} | {mixed:.2f} | {grouped - mixed:+.2f} |")


if __name__ == "__main__":
    main()
