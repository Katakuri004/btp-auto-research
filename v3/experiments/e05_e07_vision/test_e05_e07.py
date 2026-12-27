"""Comprehensive pytest suite for E05, E06, and E07."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from common import (
    assert_no_specimen_leakage,
    extradrey_parent_tool,
    parse_extradrey_filename,
    zenodo_insert_prefix,
)
from deposit_recognition import audit_deposit_labels, extract_deposit_features
from measurement_engine import (
    CuttingEdgeDatum,
    detect_extradrey_scalebar,
    estimate_local_boundary_normals,
    extract_cutting_edge_datum,
    measure_wear_land,
    ransac_line_fit,
)
from segmentation import (
    compute_segmentation_metrics,
    demonstrate_iou_vs_um_mismatch,
)


# ---------------------------------------------------------------------------
# E05 tests: scale bar, unit conversion, station placement, normals, abstention
# ---------------------------------------------------------------------------

def _make_horizontal_datum(y_edge: float = 20.0) -> CuttingEdgeDatum:
    return CuttingEdgeDatum(
        valid=True, reason="TEST",
        p0=(0.0, y_edge), tangent=(1.0, 0.0), inward_normal=(0.0, 1.0),
        angle_deg=0.0, inlier_ratio=1.0, residual_mad_px=0.0, n_inliers=50, n_total=50,
    )


def test_scalebar_detector_synthetic_100um():
    # Create dark 2048x1536 frame with crisp 100 px blue bar (BGR: 255, 0, 0) & white label box below
    img = np.zeros((1536, 2048, 3), dtype=np.uint8)
    img[1414:1418, 1880:1980] = (255, 0, 0)  # exact 100 px wide bar
    img[1426:1452, 1895:1965] = (240, 240, 240)  # white label box
    res = detect_extradrey_scalebar(img, known_length_um=100.0)
    assert res.valid
    assert res.white_label_found
    assert abs(res.bar_length_px - 100.0) <= 1.0
    assert abs(res.um_per_px - 1.0) <= 0.015
    assert abs(res.px_per_um - 1.0) <= 0.015
    assert res.u_subpx_um_per_px is not None and res.u_subpx_um_per_px > 0


def test_scalebar_detector_abstains_on_blank_image():
    blank = np.zeros((1536, 2048, 3), dtype=np.uint8)
    res = detect_extradrey_scalebar(blank)
    assert not res.valid
    assert res.um_per_px is None
    assert res.px_per_um is None


def test_unit_conversion_and_uncalibrated_safety():
    datum = _make_horizontal_datum(y_edge=20.0)
    mask = np.zeros((300, 1000), dtype=bool)
    mask[20:120, 100:900] = True  # exact height = 100 px, length = 800 px

    # Calibrated at 1.5 µm/px (like 100x FFL)
    m_cal = measure_wear_land(mask, datum, um_per_px=1.5, n_stations=11, active_span_s_px=(100.0, 899.0))
    assert m_cal.status == "VALID"
    assert m_cal.calibrated is True
    assert abs(m_cal.vb_b_mean_px - 100.0) <= 1.0
    assert abs(m_cal.vb_b_mean_um - 150.0) <= 1.5
    assert abs(m_cal.area_um2 - (mask.sum() * 1.5 ** 2)) < 1e-6
    assert abs(m_cal.area_equiv_width_um - 150.0) <= 2.0

    # Uncalibrated (um_per_px=None): MUST refuse µm conversion
    m_unc = measure_wear_land(mask, datum, um_per_px=None, n_stations=11, active_span_s_px=(100.0, 899.0))
    assert m_unc.calibrated is False
    assert m_unc.vb_b_mean_um is None
    assert m_unc.vb_max_continuous_um is None
    assert m_unc.area_um2 is None
    assert "UNCALIBRATED_PIXEL_SPACE_ONLY" in m_unc.warnings
    assert abs(m_unc.vb_b_mean_px - 100.0) <= 1.0


def test_station_placement_and_wavy_recovery():
    datum = _make_horizontal_datum(y_edge=10.0)
    L = 1000
    mask = np.zeros((300, L), dtype=bool)
    xs = np.arange(L, dtype=float)
    # Linear ramp from 80 px to 180 px -> exact mean = 130 px, max = 180 px
    profile = 80.0 + 100.0 * (xs / (L - 1))
    for x in range(L):
        mask[10:10 + int(round(profile[x])), x] = True

    m11 = measure_wear_land(mask, datum, um_per_px=1.0, n_stations=11, active_span_s_px=(0.0, float(L - 1)))
    assert len(m11.station_coords_s_px) == 11
    # Check strictly increasing & uniform midpoint spacing
    diffs = np.diff(m11.station_coords_s_px)
    assert np.allclose(diffs, diffs[0], atol=1e-6)
    assert abs(m11.vb_b_mean_um - 130.0) <= 1.5
    assert abs(m11.continuous_mean_um - 130.0) <= 1.5
    assert abs(m11.area_equiv_width_um - 130.0) <= 1.5
    assert abs(m11.vb_max_continuous_um - 180.0) <= 1.5
    # Area/L matches exact pixel count within boundary rounding
    assert abs(m11.area_px - float(mask.sum())) < 1e-6


def test_datum_ransac_rejects_protruding_burr_and_normal_math():
    # Straight angled edge y = 0.5*x + 200 with a protruding burr outlier blob
    xs = np.linspace(100, 1100, 80)
    ys = 0.5 * xs + 200.0
    # Corrupt 10 points as protruding adhesion flake (-90 px)
    ys_corr = ys.copy()
    ys_corr[30:40] -= 90.0
    pts = np.column_stack([xs, ys_corr])
    fit = ransac_line_fit(pts, inlier_thresh_px=4.0, n_iter=300, seed=42)
    assert fit is not None
    p0, t, inliers = fit
    assert inliers.sum() >= 68
    expected_angle = math.degrees(math.atan2(0.5, 1.0))
    got_angle = math.degrees(math.atan2(t[1], t[0]))
    assert abs(got_angle - expected_angle) < 0.8

    # Check local boundary normal angle for slope dw/ds = +1 -> atan(-1) = -45 deg
    s = np.arange(0.0, 200.0, 1.0)
    w = 50.0 + 1.0 * s
    angs = estimate_local_boundary_normals(s, w, t, np.array([-t[1], t[0]]), half_window=5)
    assert np.allclose(angs[10:-10], -45.0, atol=0.5)


def test_extract_datum_orthogonality_and_inward_sign():
    # Diagonal tool filling lower-left half
    h, w = 300, 400
    yy, xx = np.mgrid[0:h, 0:w]
    tool_mask = (yy - 0.5 * xx - 60) >= 0
    datum = extract_cutting_edge_datum(tool_mask, side="upper_right", step_px=6, seed=123)
    assert datum.valid
    t = np.array(datum.tangent)
    n = np.array(datum.inward_normal)
    assert abs(np.linalg.norm(t) - 1.0) < 1e-6
    assert abs(np.linalg.norm(n) - 1.0) < 1e-6
    assert abs(float(t @ n)) < 1e-6
    assert n[1] > 0  # points downward into tool body


def test_abstention_on_empty_blank_invalid_and_discontinuous_masks():
    valid_d = _make_horizontal_datum(20.0)
    invalid_d = CuttingEdgeDatum(
        valid=False, reason="EMPTY_TOOL_MASK",
        p0=(0.0, 0.0), tangent=(1.0, 0.0), inward_normal=(0.0, 1.0),
        angle_deg=0.0, inlier_ratio=0.0, residual_mad_px=float("nan"), n_inliers=0, n_total=0,
    )
    blank = np.zeros((200, 500), dtype=bool)
    assert measure_wear_land(blank, valid_d, um_per_px=1.0).status == "ABSTAIN_EMPTY_MASK"
    assert measure_wear_land(np.ones((200, 500), dtype=bool), invalid_d, um_per_px=1.0).status == "ABSTAIN_INVALID_DATUM"

    # Tiny isolated speck -> insufficient span
    tiny = np.zeros((200, 500), dtype=bool)
    tiny[20:40, 200:208] = True
    assert measure_wear_land(tiny, valid_d, um_per_px=1.0, n_stations=11).status == "ABSTAIN_INSUFFICIENT_SPAN"

    # Two small chunks far apart with big gap -> discontinuous (<50%)
    disc = np.zeros((200, 800), dtype=bool)
    disc[20:80, 50:110] = True
    disc[20:80, 650:710] = True
    assert measure_wear_land(disc, valid_d, um_per_px=1.0, n_stations=11).status == "ABSTAIN_DISCONTINUOUS_BOUNDARY"


# ---------------------------------------------------------------------------
# Split leakage guard tests
# ---------------------------------------------------------------------------

def test_specimen_level_split_leakage_guards():
    assert zenodo_insert_prefix("11A (1).jpg") == "11"
    assert zenodo_insert_prefix("39D (3).jpg") == "39"
    assert extradrey_parent_tool("CT017_1_180s_FFL.jpg") == "CT017"
    meta = parse_extradrey_filename("CT018_1_240s_FFL.jpg")
    assert meta["parsed"] and meta["tool_id"] == "CT018" and meta["time_s"] == 240 and meta["nominal_mag_x"] == 100

    # Disjoint passes
    assert_no_specimen_leakage(["CT017", "CT018"], ["CT019"], context="ok")
    # Overlap MUST raise AssertionError
    with pytest.raises(AssertionError, match="leakage"):
        assert_no_specimen_leakage(["11", "12", "13"], ["13", "14"], context="zenodo_bad")


# ---------------------------------------------------------------------------
# E06 tests: segmentation metrics & IoU-vs-µm mismatch
# ---------------------------------------------------------------------------

def test_segmentation_metrics_and_mismatch():
    gt = np.zeros((100, 100), dtype=bool)
    gt[20:60, 20:80] = True
    m_perf = compute_segmentation_metrics(gt, gt, um_per_px=1.0)
    assert m_perf["dice"] == pytest.approx(1.0)
    assert m_perf["iou"] == pytest.approx(1.0)
    assert m_perf["bf1"] == pytest.approx(1.0)
    assert m_perf["hausdorff_um"] == pytest.approx(0.0)

    empty = np.zeros_like(gt)
    m_emp = compute_segmentation_metrics(empty, gt, um_per_px=1.0)
    assert m_emp["dice"] == 0.0 and m_emp["iou"] == 0.0

    # Controlled mismatch MUST show a high-IoU (>0.92) case exceeding 15 µm VB_max error!
    mm = demonstrate_iou_vs_um_mismatch()
    notch_case = [s for s in mm["scenarios"] if s["scenario"] == "missed_narrow_notch_85um"][0]
    assert notch_case["iou"] > 0.92
    assert notch_case["abs_vb_max_err_um"] > 70.0
    assert notch_case["exceeds_15um_tolerance"] is True


# ---------------------------------------------------------------------------
# E07 tests: deposit label audit honesty & feature extractor
# ---------------------------------------------------------------------------

def test_deposit_label_audit_finds_zero_adhesion_255_pixels():
    audit = audit_deposit_labels()
    assert audit["any_pixel_level_deposit_mask_exists"] is False
    assert audit["any_extradrey_adhesion_255_pixels_exist"] is False
    assert audit["datasets"]["extradrey_v1"]["declares_adhesion_255"] is True
    assert audit["datasets"]["extradrey_v1"]["total_adhesion_255_px"] == 0
    assert audit["datasets"]["extradrey_v1"]["total_png_masks"] == 3
    assert audit["datasets"]["elte_tcm_46k"]["has_pixel_deposit_labels"] is False
    assert "CANNOT" in audit["rgb_limitation"]


def test_deposit_feature_extractor_finite():
    img = np.full((128, 128, 3), 120, dtype=np.uint8)
    feats = extract_deposit_features(img)
    assert len(feats) == 16
    assert all(math.isfinite(v) for v in feats.values())
