"""Unit tests for v3/data acquisition helpers, unified SI schema, and leakage guards."""

from __future__ import annotations

import hashlib
import math
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

import acquire
import schema


class TestUnitConversions:
    def test_length_to_meters(self):
        assert math.isclose(schema.to_meters(1.0, "m"), 1.0)
        assert math.isclose(schema.to_meters(0.30, "mm"), 3e-4)
        assert math.isclose(schema.to_meters(15.0, "um"), 1.5e-5)
        assert math.isclose(schema.to_meters(15.0, "µm"), 1.5e-5)
        assert math.isclose(schema.to_meters(500.0, "nm"), 5e-7)

    def test_length_to_micrometers(self):
        assert math.isclose(schema.to_micrometers(0.30, "mm"), 300.0)
        assert math.isclose(schema.to_micrometers(1.5e-5, "m"), 15.0)

    def test_speed_to_m_per_s(self):
        assert math.isclose(schema.to_m_per_s(240.0, "m/min"), 4.0)
        assert math.isclose(schema.to_m_per_s(6000.0, "mm/min"), 0.1)
        assert math.isclose(schema.to_m_per_s(3.5, "m/s"), 3.5)

    def test_invalid_unit_raises(self):
        with pytest.raises(ValueError):
            schema.to_meters(1.0, "inch")
        with pytest.raises(ValueError):
            schema.to_m_per_s(1.0, "rpm")


class TestChecksumAndIntegrity:
    def test_compute_hashes_matches_hashlib(self, tmp_path: Path):
        p = tmp_path / "sample.bin"
        payload = b"extra-drey-metrology-test-bytes-123456"
        p.write_bytes(payload)
        res = acquire.compute_hashes(p)
        assert res["bytes"] == len(payload)
        assert res["sha256"] == hashlib.sha256(payload).hexdigest()
        assert res["md5"] == hashlib.md5(payload).hexdigest()

    def test_verify_zip_integrity_ok_and_bad_md5(self, tmp_path: Path):
        zp = tmp_path / "ok.zip"
        with zipfile.ZipFile(zp, "w") as zf:
            zf.writestr("a.txt", "hello")
        h = acquire.compute_hashes(zp)
        ok_spec = acquire.FileSpec(
            url="https://example.invalid/ok.zip",
            filename="ok.zip",
            expected_size=h["bytes"],
            expected_md5=h["md5"],
            expected_sha256=h["sha256"],
        )
        chk = acquire.verify_file_integrity(zp, ok_spec)
        assert chk["size_ok"] and chk["md5_ok"] and chk["sha256_ok"] and chk["archive_ok"]
        assert chk["archive_members"] == 1

        bad_spec = acquire.FileSpec(
            url="https://example.invalid/ok.zip",
            filename="ok.zip",
            expected_md5="0" * 32,
        )
        chk_bad = acquire.verify_file_integrity(zp, bad_spec)
        assert not chk_bad["md5_ok"]
        assert "MD5 mismatch" in chk_bad["error"]

    def test_corrupt_zip_detected(self, tmp_path: Path):
        zp = tmp_path / "corrupt.zip"
        zp.write_bytes(b"not a real zip archive")
        spec = acquire.FileSpec(url="https://example.invalid/corrupt.zip", filename="corrupt.zip")
        chk = acquire.verify_file_integrity(zp, spec)
        assert chk["archive_ok"] is False

    def test_exact_and_near_duplicate_detection(self, tmp_path: Path):
        rng = np.random.default_rng(42)
        arr = rng.integers(0, 255, size=(64, 64), dtype=np.uint8)
        p1 = tmp_path / "img1.png"
        p2 = tmp_path / "img2_exact.png"
        p3 = tmp_path / "img3_near.png"
        p4 = tmp_path / "img4_diff.png"
        Image.fromarray(arr).save(p1)
        p2.write_bytes(p1.read_bytes())
        # Small brightness tweak -> near duplicate
        arr_near = np.clip(arr.astype(np.int16) + 3, 0, 255).astype(np.uint8)
        Image.fromarray(arr_near).save(p3)
        # Distinct gradient image
        grad = np.tile(np.linspace(0, 255, 64, dtype=np.uint8), (64, 1))
        Image.fromarray(grad).save(p4)

        dup = acquire.find_duplicates([p1, p2, p3, p4], hamming_threshold=4)
        assert dup["exact_duplicate_count"] == 1
        pair_sets = [{Path(x["a"]).name, Path(x["b"]).name} for x in dup["near_duplicate_pairs"]]
        assert {"img1.png", "img2_exact.png"} in pair_sets
        assert {"img1.png", "img3_near.png"} in pair_sets
        assert {"img1.png", "img4_diff.png"} not in pair_sets


class TestSchemaAndLeakageGuard:
    def test_leakage_guard_clean(self):
        tr = [{"tool_id": "CT017", "obs": 1}, {"tool_id": "CT017", "obs": 2}]
        va = [{"tool_id": "CT018", "obs": 3}]
        te = [{"tool_id": "CT019", "obs": 4}]
        ok, overlaps = schema.validate_no_specimen_leakage(tr, va, te)
        assert ok is True
        assert overlaps == {"train_val": [], "train_test": [], "val_test": []}
        schema.assert_no_specimen_leakage(tr, va, te)

    def test_leakage_guard_catches_overlap(self):
        tr = [{"tool_id": "CT017"}, {"tool_id": "CT018"}]
        va = [{"tool_id": "CT018"}]
        te = [{"tool_id": "CT017"}]
        ok, overlaps = schema.validate_no_specimen_leakage(tr, va, te)
        assert ok is False
        assert overlaps["train_val"] == ["CT018"]
        assert overlaps["train_test"] == ["CT017"]
        assert overlaps["val_test"] == []
        with pytest.raises(ValueError, match="Specimen-level leakage"):
            schema.assert_no_specimen_leakage(tr, va, te)

    def test_bundle_serialization_preserves_native_units(self, tmp_path: Path):
        ds = schema.Dataset(
            dataset_id="test-ds",
            source_url="https://example.org",
            version="v1",
            licence="CC-BY-4.0",
            process="turning",
            original_wear_definition="VBmax in native unknown units",
            native_wear_unit="unknown",
        )
        wm = schema.WearMeasurement(
            measurement_id="w1",
            dataset_id="test-ds",
            observation_id="o1",
            corner_id="c1",
            tool_id="t1",
            metric_name="Vb_native",
            value_native=123.4,
            unit_native="unknown",
            value_si_m=None,
            is_interpolated=True,
        )
        bundle = schema.UnifiedDatasetBundle(dataset=ds, wear_measurements=[wm])
        out = tmp_path / "bundle.json"
        bundle.save_json(out)
        assert out.exists()
        d = bundle.to_dict()
        assert d["wear_measurements"][0]["value_si_m"] is None
        assert d["wear_measurements"][0]["value_native"] == 123.4
        assert d["wear_measurements"][0]["is_interpolated"] is True
        assert d["dataset"]["licence"] == "CC-BY-4.0"

    def test_vicomtech_adapter_preserves_unverified_unit(self, tmp_path: Path):
        csv_p = tmp_path / "sample_vicomtech.csv"
        csv_p.write_text("ToolID,Vb,ax_rms\n1,12.5,0.2\n1,15.0,0.25\n2,8.0,0.18\n", encoding="utf-8")
        bundle = schema.load_vicomtech_bundle(csv_p)
        assert len(bundle.tools) == 2
        assert len(bundle.wear_measurements) == 3
        assert all(w.value_si_m is None for w in bundle.wear_measurements)
        assert all(w.is_interpolated is True for w in bundle.wear_measurements)
