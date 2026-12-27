"""Scientific unit tests for E04 Image Registration Benchmark (pytest)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from common import (  # noqa: E402
    CROP_H,
    HEIGHT,
    RESULTS_DIR,
    WIDTH,
    decompose_affine_2x3,
    detect_scale_bar,
    eval_registration_error,
    extract_features,
    load_frames_from_tar,
    make_bar_mask,
    make_similarity_matrix,
    register_ecc,
    register_feature,
    register_phase_corr_translation,
    setup_determinism,
    to_gray,
)
from real_longitudinal import select_multicue  # noqa: E402


@pytest.fixture(scope="module")
def sample_ct017():
    setup_determinism()
    return load_frames_from_tar("CT017_1", times=[0, 150], tags=("FF", "FFL"))


@pytest.fixture(scope="module")
def textured_frame(sample_ct017):
    g = to_gray(sample_ct017[(0, "FF")], crop=True)
    return cv.resize(g, None, fx=0.5, fy=0.5, interpolation=cv.INTER_AREA)


def test_known_translation_recovery(textured_frame):
    """Translation-only & rigid estimators must recover known shift within 1.5 bench px."""
    h, w = textured_frame.shape
    center = (w / 2.0, h / 2.0)
    m_gt = make_similarity_matrix(14.0, -11.0, 0.0, 1.0, center)
    dst = cv.warpAffine(textured_frame, m_gt, (w, h), borderValue=0)
    pts = np.array([[w * 0.3, h * 0.5], [w * 0.5, h * 0.6], [w * 0.7, h * 0.5]])

    for fn in (
        lambda a, b: register_phase_corr_translation(a, b),
        lambda a, b: register_ecc(a, b, motion="translation", downscale=0.5, max_iters=100),
        lambda a, b: register_feature(a, b, detector="sift", model="rigid", seed=17),
        lambda a, b: register_feature(a, b, detector="orb", model="similarity", seed=17),
    ):
        res = fn(textured_frame, dst)
        assert res["ok"] and res["matrix"] is not None
        err = eval_registration_error(res["matrix"], m_gt, pts, center, um_per_px=2.0)
        assert err["tre_mean_px"] < 1.5, f"High translation error: {err}"


def test_known_rotation_and_scale_recovery(textured_frame):
    """Similarity estimators must recover known rotation + scale tightly; ECC Euclidean recovers rotation."""
    h, w = textured_frame.shape
    center = (w / 2.0, h / 2.0)
    m_rot = make_similarity_matrix(9.0, -7.0, 8.5, 1.0, center)
    dst_rot = cv.warpAffine(textured_frame, m_rot, (w, h), borderValue=0)
    m_sim = make_similarity_matrix(10.0, -8.0, -7.5, 1.06, center)
    dst_sim = cv.warpAffine(textured_frame, m_sim, (w, h), borderValue=0)
    pts = np.array([[w * 0.25, h * 0.5], [w * 0.5, h * 0.6], [w * 0.75, h * 0.5], [w * 0.5, h * 0.85]])

    # ECC Euclidean on rigid rotation
    r_ecc = register_ecc(textured_frame, dst_rot, motion="euclidean", downscale=0.5, max_iters=120)
    e_ecc = eval_registration_error(r_ecc["matrix"], m_rot, pts, center, um_per_px=2.0)
    assert e_ecc["ok"] and e_ecc["rot_err_deg"] < 0.3 and e_ecc["tre_mean_px"] < 1.5

    # SIFT & ORB similarity on rotation + scale
    for det in ("sift", "orb"):
        r = register_feature(textured_frame, dst_sim, detector=det, model="similarity", seed=17)
        e = eval_registration_error(r["matrix"], m_sim, pts, center, um_per_px=2.0)
        assert e["ok"]
        assert e["rot_err_deg"] < 0.1
        assert e["scale_err_pct"] < 0.2
        assert e["tre_mean_px"] < 0.5


def test_scale_bar_detection_and_masking(sample_ct017):
    """Detect 100 µm blue scale bar at expected 150× (~100 px) and 100× (~68 px); mask excludes all bar keypoints."""
    im_ff = sample_ct017[(150, "FF")]
    im_ffl = sample_ct017[(150, "FFL")]
    b_ff = detect_scale_bar(im_ff, sample_ct017[(0, "FF")])
    b_ffl = detect_scale_bar(im_ffl, sample_ct017[(0, "FFL")])

    assert b_ff["usable"] and 98 <= b_ff["int_span_px"] <= 103
    assert b_ffl["usable"] and 66 <= b_ffl["int_span_px"] <= 70
    assert 0.96 <= b_ff["um_per_px_fwhm"] <= 1.04
    assert 1.44 <= b_ffl["um_per_px_fwhm"] <= 1.52

    mask = make_bar_mask((HEIGHT, WIDTH))
    assert mask.shape == (HEIGHT, WIDTH)
    assert np.all(mask[CROP_H:, :] == 0)
    pts, _, _ = extract_features(to_gray(im_ff, crop=False), "sift", mask=mask)
    assert len(pts) > 500
    assert np.all(pts[:, 1] < CROP_H), "Keypoint leaked into masked scale-bar banner!"


def test_rigid_and_similarity_transform_constraints(textured_frame):
    """Rigid fit must have det=+1 and singular values [1, 1]; similarity must have zero shear and equal scales."""
    h, w = textured_frame.shape
    center = (w / 2.0, h / 2.0)
    m_gt = make_similarity_matrix(12.0, -5.0, 6.0, 1.07, center)
    dst = cv.warpAffine(textured_frame, m_gt, (w, h), borderValue=0)

    r_rig = register_feature(textured_frame, dst, detector="sift", model="rigid", seed=17)
    d_rig = decompose_affine_2x3(r_rig["matrix"])
    assert np.isclose(d_rig["det"], 1.0, atol=1e-6)
    assert np.allclose(d_rig["singular_values"], [1.0, 1.0], atol=1e-6)
    assert abs(d_rig["shear_cos"]) < 1e-6

    r_sim = register_feature(textured_frame, dst, detector="sift", model="similarity", seed=17)
    d_sim = decompose_affine_2x3(r_sim["matrix"])
    assert d_sim["det"] > 0
    assert np.isclose(d_sim["scale_x"], d_sim["scale_y"], rtol=1e-5)
    assert abs(d_sim["shear_cos"]) < 1e-5


def test_translation_error_evaluated_at_center():
    """Pure rotation around center must yield ~0 center translation error (not origin artifact!)."""
    center = (512.0, 336.0)
    m_gt = make_similarity_matrix(0.0, 0.0, 10.0, 1.0, center)
    m_est = make_similarity_matrix(0.0, 0.0, 10.0, 1.0, center)
    pts = np.array([[400.0, 300.0], [600.0, 400.0]])
    err = eval_registration_error(m_est, m_gt, pts, center, um_per_px=1.0)
    assert np.isclose(err["trans_err_px"], 0.0, atol=1e-9)
    # Perturb angle by 1 deg around center -> center shift still 0, TRE > 0
    m_rot1 = make_similarity_matrix(0.0, 0.0, 11.0, 1.0, center)
    err2 = eval_registration_error(m_rot1, m_gt, pts, center, um_per_px=1.0)
    assert np.isclose(err2["trans_err_px"], 0.0, atol=1e-9)
    assert err2["tre_mean_px"] > 1.5


def test_multicue_missing_mate_rejection():
    """Multi-cue gate must abstain on weak/ambiguous/narrow-coverage/bad-scale winners."""
    def mk(inliers, ratio=0.4, quads=4, hull=0.25, reproj=0.8, rot=0.2, scale=2/3, supported=True):
        return {
            "inliers": inliers, "inlier_ratio": ratio, "quadrant_count": quads,
            "hull_area_frac": hull, "median_reproj_px": reproj,
            "rotation_deg": rot, "scale": scale, "supported": supported,
        }

    # Strong unambiguous winner -> accepted
    assert select_multicue([mk(80), mk(520), mk(60)]) == 1
    # CT019_1 210s missing-mate style (232 vs 58): below tau_inliers=250 -> ABSTAIN
    assert select_multicue([mk(232), mk(58), mk(17)], tau_inliers=250) is None
    # High inliers but clustered in 1 quadrant -> ABSTAIN
    assert select_multicue([mk(400, quads=1, hull=0.02), mk(40), mk(20)]) is None
    # Margin too narrow -> ABSTAIN
    assert select_multicue([mk(350), mk(200), mk(30)], tau_margin=2.5) is None
    # Unphysical rotation (>5 deg) -> ABSTAIN
    assert select_multicue([mk(500, rot=9.5), mk(40), mk(30)]) is None
    # Unphysical scale (>5% off 2/3) -> ABSTAIN
    assert select_multicue([mk(500, scale=0.85), mk(40), mk(30)]) is None


def test_baseline_reproduction_results_if_present():
    """Verify exact repository failure counts and verdict parity (allows minor cross-build ±inlier RANSAC jitter)."""
    p = RESULTS_DIR / "baseline_reproduction.json"
    if not p.exists():
        pytest.skip("baseline_reproduction.json not yet generated")
    d = json.loads(p.read_text())
    assert d["flank_alignment_ct017"]["passing_pairs"] == 0
    assert d["flank_alignment_ct017"]["scored_pairs"] == 11
    assert d["flank_alignment_ct017"]["coverage_both_levels"] == 1
    assert d["datum_transfer_ct017"]["same_time_passes"] == 0
    assert d["datum_transfer_ct017"]["earlier_route_passes"] == 0
    assert d["datum_transfer_ct017"]["usable_links"] == 25
    assert d["datum_transfer_ct017"]["usable_H0_Ht"] == 0
    assert d["datum_transfer_ct017"]["usable_L0_Lt"] == 1
    assert d["datum_transfer_ct017"]["usable_Ht_Lt"] == 11
    assert d["datum_transfer_ct017"]["usable_Hprev_Lt"] == 11
    mm = d["missing_mate_ct018_ct019"]
    assert mm["present_correct"] == 23
    assert mm["absent_triplets"] == 42
    assert mm["texture_false_selections"] == 4
    assert mm["texture_abstentions"] == 38
    assert mm["by_edge"]["CT018_1"]["texture_false_selections"] == 0
    assert mm["by_edge"]["CT019_1"]["texture_false_selections"] == 4
    assert mm["geometry_false_selections"] == 1
    # Exact same 4 CT019_1 false-selection targets/replacements as frozen run
    got_cases = sorted((c["edge"], c["target_s"], c["replacement_s"]) for c in mm["false_selection_cases"])
    assert got_cases == [
        ("CT019_1", 210, 60),
        ("CT019_1", 510, -60),
        ("CT019_1", 510, 60),
        ("CT019_1", 570, -60),
    ]
