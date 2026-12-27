"""Scientific unit & regression tests for Wave 2 Track C (E08, E09, E14)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from interference_sim import (
    DEFAULT_SEED,
    MORPHOLOGY_TYPES,
    DepositScene,
    OpticalParams,
    WearLand,
    apply_optical_metrology,
    evaluate_geometry,
    load_extradrey_manifest,
    make_morphology_scene,
    make_rect_mask,
    make_rect_protrusion,
    run_stress_test_grid,
    validate_analytic_rectangles,
    verify_extradrey_split_isolation,
)
from morphology_sensitivity import (
    _make_exact_rect_scene,
    generate_morphology_dataset,
    run_equal_area_experiment,
    run_signed_cancellation_study,
)
from label_corruption_e14 import (
    apply_label_corruption,
    evaluate_regime,
    load_vicomtech_dataset,
    make_loto_splits,
)

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"


# ---------------------------------------------------------------------------
# E08 tests
# ---------------------------------------------------------------------------
def test_zero_deposit_yields_zero_bias():
    land = WearLand(w_true_um=250.0, zone_b_um=1000.0, geom_type="scalloped", roughness_amp_um=15.0)
    empty_scene = DepositScene(kind="none", lobes=[], opacity=0.0)
    g = evaluate_geometry(land, empty_scene)
    assert g.total_deposit_area_um2 == 0.0
    assert g.boundary_intersection_length_um == 0.0
    assert g.n_obscured_stations == 0
    assert abs(g.delta_w_geom_continuous_um) == pytest.approx(0.0, abs=1e-12)
    assert abs(g.delta_w_geom_station_um) == pytest.approx(0.0, abs=1e-12)

    opt = OpticalParams(reg_err_um=0.0, scale_err_frac=0.0, noise_sd_um=0.0, blur_sigma_um=0.0, glare_frac=0.0)
    obs = apply_optical_metrology(land, g, opt, np.random.default_rng(42))
    assert obs["delta_w_obs_um"] == pytest.approx(0.0, abs=1e-12)
    assert obs["n_missing_stations"] == 0


def test_analytic_rectangle_protrusion_and_mask_exact():
    land = WearLand(w_true_um=250.0, zone_b_um=1000.0, geom_type="uniform", n_grid=2001)
    # Exact protrusion: b=300 um, h=50 um, L_B=1000 um => +15.0 um
    sc_prot = make_rect_protrusion(land, width_um=300.0, height_um=50.0, center_frac=0.5, opacity=1.0)
    gp = evaluate_geometry(land, sc_prot)
    assert gp.delta_w_geom_continuous_um == pytest.approx(+15.0, abs=0.25)

    # Exact masking: b=400 um, h=50 um, L_B=1000 um => -20.0 um
    sc_mask = make_rect_mask(land, width_um=400.0, depth_um=50.0, center_frac=0.5, opacity=1.0)
    gm = evaluate_geometry(land, sc_mask)
    assert gm.delta_w_geom_continuous_um == pytest.approx(-20.0, abs=0.25)

    # Full suite including discrete 11-station bound check
    check = validate_analytic_rectangles()
    assert check["all_continuous_pass"] is True
    assert check["all_station_within_bound"] is True


def test_all_seven_morphologies_and_pj_occlusion():
    land = WearLand(w_true_um=220.0, zone_b_um=1000.0, geom_type="uniform")
    rng = np.random.default_rng(123)
    for kind in MORPHOLOGY_TYPES:
        sc = make_morphology_scene(land, kind, width_um=300.0, height_um=50.0, rng=rng,
                                   signed_shift=50.0 if kind == "edge_localised_pj" else None)
        g = evaluate_geometry(land, sc)
        assert g.total_deposit_area_um2 > 0.0
        if kind == "interior":
            assert g.boundary_intersection_length_um == 0.0
            assert abs(g.delta_w_geom_continuous_um) == pytest.approx(0.0, abs=1e-9)
        elif kind == "protruding_bue":
            assert g.delta_w_geom_continuous_um > 5.0
        elif kind == "boundary_masking_bul":
            assert g.delta_w_geom_continuous_um < -5.0
        elif kind == "edge_localised_pj":
            assert g.pj_contact_length_um > 100.0
            assert g.delta_w_geom_continuous_um > 5.0  # outward overhang expands apparent w = q - p

    # Inward p_j masking must reduce apparent wear (-)
    sc_in = make_morphology_scene(land, "edge_localised_pj", width_um=300.0, height_um=50.0, signed_shift=-50.0)
    g_in = evaluate_geometry(land, sc_in)
    assert g_in.delta_w_geom_continuous_um < -5.0


def test_extradrey_parent_tool_split_zero_leakage():
    manifest = load_extradrey_manifest()
    assert len(manifest) == 9
    check = verify_extradrey_split_isolation(manifest)
    assert check["zero_overlap"] is True
    assert check["n_parent_tools"] == 3


def test_e08_deterministic_reproducibility():
    df1, s1 = run_stress_test_grid(seed=99, n_draws_per_cell=3)
    df2, s2 = run_stress_test_grid(seed=99, n_draws_per_cell=3)
    assert s1 == s2
    np.testing.assert_allclose(df1["delta_w_obs_um"].values, df2["delta_w_obs_um"].values, rtol=0, atol=0)


# ---------------------------------------------------------------------------
# E09 tests
# ---------------------------------------------------------------------------
def test_equal_area_invariance_across_locations():
    eq_df = run_equal_area_experiment(target_area_um2=24000.0, w_true_um=250.0)
    # All deposits share IDENTICAL area within <0.5% (dx=0.5 um grid endpoint discretization)
    assert eq_df["area_rel_err"].max() < 0.005
    # Interior & near-q_j non-touching yield exact zero bias
    dw_int = eq_df.loc[eq_df["mode"] == "interior", "delta_w_geom_cont_um"].iloc[0]
    dw_near = eq_df.loc[eq_df["mode"] == "near_qj_no_touch", "delta_w_geom_cont_um"].iloc[0]
    assert dw_int == pytest.approx(0.0, abs=1e-9)
    assert dw_near == pytest.approx(0.0, abs=1e-9)
    # Boundary-touching equal-area deposits yield dramatic +/-24 um shifts!
    dw_prot = eq_df.loc[(eq_df["mode"] == "qj_protruding") & (eq_df["width_um"] == 200.0), "delta_w_geom_cont_um"].iloc[0]
    dw_mask = eq_df.loc[eq_df["mode"] == "qj_masking", "delta_w_geom_cont_um"].iloc[0]
    dw_pj_out = eq_df.loc[eq_df["mode"] == "pj_occlude_outward", "delta_w_geom_cont_um"].iloc[0]
    dw_pj_in = eq_df.loc[eq_df["mode"] == "pj_occlude_inward", "delta_w_geom_cont_um"].iloc[0]
    assert dw_prot == pytest.approx(+24.0, abs=0.5)
    assert dw_mask == pytest.approx(-24.0, abs=0.5)
    assert dw_pj_out == pytest.approx(+24.0, abs=0.5)
    assert dw_pj_in == pytest.approx(-24.0, abs=0.5)


def test_signed_cancellation_small_mean_large_individual_risk():
    _, summary, _ = run_signed_cancellation_study(n_corners=1200, seed=DEFAULT_SEED)
    assert abs(summary["mean_delta_w_obs_um"]) < 2.5
    assert summary["frac_abs_gt_15um"] > 0.45
    assert summary["passes_naive_tost_15um"] is True
    assert summary["critical_band_250_350_flip_300_rate"] > 0.25


def test_e09_deterministic_reproducibility():
    d1 = generate_morphology_dataset(n_samples=60, seed=777)
    d2 = generate_morphology_dataset(n_samples=60, seed=777)
    np.testing.assert_allclose(d1["delta_w_geom_um"].values, d2["delta_w_geom_um"].values, rtol=0, atol=0)
    np.testing.assert_allclose(d1["delta_w_obs_um"].values, d2["delta_w_obs_um"].values, rtol=0, atol=0)


# ---------------------------------------------------------------------------
# E14 tests
# ---------------------------------------------------------------------------
def test_e14_loto_zero_tool_leakage_and_coverage():
    df, _ = load_vicomtech_dataset()
    tools = df["tool"].values.astype(int)
    splits = make_loto_splits(tools)
    assert len(splits) == 13
    seen_test = []
    for t_id, tr_idx, te_idx in splits:
        assert set(tools[tr_idx]).isdisjoint(set(tools[te_idx]))
        assert set(tools[te_idx]) == {t_id}
        seen_test.extend(te_idx.tolist())
    assert sorted(seen_test) == list(range(len(df)))


def test_e14_clean_vs_corrupt_evaluation_separation_and_native_units():
    df, feat_cols = load_vicomtech_dataset()
    X = df[feat_cols].values.astype(float)
    y = df["Vb"].values.astype(float)
    tools = df["tool"].values.astype(int)
    speed = df["CON.A.SREAL.S"].values.astype(float)

    res_pos = evaluate_regime(X, y, tools, speed, "sys_positive", "ridge", severity=1.0, seed=DEFAULT_SEED)
    # Systematic positive bias on training labels must shift clean-test predictions positive
    # while appearing noticeably better (lower RMSE) when wrongly evaluated against corrupted test labels
    assert res_pos["eval_vs_clean_test"]["mean_bias_pred_minus_ref"] > 15.0
    assert res_pos["eval_vs_corrupt_test"]["rmse_native"] < res_pos["eval_vs_clean_test"]["rmse_native"]

    # Clean regime leaves labels completely unchanged
    y_c = apply_label_corruption(y, "clean", speed, float(y.std()), float(np.median(y)), float(np.median(speed)), np.random.default_rng(0))
    np.testing.assert_array_equal(y, y_c)

    # Check native-unit safety flags in saved E14 JSON (if generated)
    e14_json = RESULTS_DIR / "e14_label_corruption.json"
    if e14_json.exists():
        meta = json.loads(e14_json.read_text())
        assert meta["dataset"]["vb_unit_confirmed"] is False
        assert meta["dataset"]["si_conversion_applied"] is False
