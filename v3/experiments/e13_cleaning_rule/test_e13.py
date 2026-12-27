"""Unit & scientific invariant tests for E13 (Exploratory Cleaning Rule)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest
from sklearn.model_selection import GroupKFold

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import cleaning_rule_e13 as e13


class _StubModel:
    """Simple deterministic stub returning fixed probability p."""

    def __init__(self, p: float) -> None:
        self.p = float(p)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        p = np.full(len(X), self.p, dtype=float)
        return np.column_stack([1.0 - p, p])


class _RaisingModel:
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        raise RuntimeError("simulated inference crash")


def _clean_features() -> dict:
    return {
        "deposit_area_fraction": 0.01,
        "boundary_intersection_length_um": 0.0,
        "n_obscured_stations": 0.0,
        "dist_from_cutting_edge_clipped_um": 120.0,
        "min_dist_to_qj_clipped_um": 80.0,
        "log_deposit_aspect_ratio": 0.7,
        "touches_boundary": 0.0,
        "mean_opacity": 0.85,
        "w_obs_uncleaned_um": 200.0,
    }


def test_leakage_guard_zero_group_overlap() -> None:
    df_in, df_sh = e13.generate_datasets(
        n_indomain_inserts=15, n_shifted_inserts=10, corners_per_insert=6, seed=1234
    )
    assert set(df_in["base_group"]).isdisjoint(set(df_sh["base_group"]))
    assert set(df_in["corner_id"]).isdisjoint(set(df_sh["corner_id"]))

    groups = df_in["base_group"].to_numpy()
    y = df_in["y_latent"].to_numpy()
    X = df_in[list(e13.OBSERVABLE_FEATURES)].to_numpy()
    gkf = GroupKFold(n_splits=5)
    for tr, va in gkf.split(X, y, groups=groups):
        assert len(set(groups[tr]).intersection(set(groups[va]))) == 0


def test_oracle_features_excluded() -> None:
    for banned in ("local_protrusion_amp_abs_um", "oracle_protrusion_abs_um", "delta_w_geom_um", "delta_w_obs_um"):
        assert banned not in e13.OBSERVABLE_FEATURES


def test_five_state_conservative_fallback_invariants() -> None:
    valid_feats = _clean_features()
    low_risk_model = _StubModel(0.02)

    # 1. Valid specimen with model_validated=True DOES permit State 2
    w_val = e13.SafeCleaningRuleWrapper(low_risk_model, model_validated=True)
    ok_res = w_val.evaluate(e13.SpecimenContext(valid_feats, w_obs_um=200.0))
    assert ok_res["state"] == e13.RULE_STATE_NO_CLEAN
    assert ok_res["skip_cleaning_permitted"] is True

    # 2. Unvalidated model (default E13!) NEVER outputs State 2
    w_unval = e13.SafeCleaningRuleWrapper(low_risk_model, model_validated=False)
    unval_res = w_unval.evaluate(e13.SpecimenContext(valid_feats, w_obs_um=200.0))
    assert unval_res["state"] == e13.RULE_STATE_UNCERTAIN
    assert unval_res["skip_cleaning_permitted"] is False

    # 3. Every adversarial / OOD / NaN / failure case NEVER outputs State 2
    bad_cases = [
        e13.SpecimenContext({**valid_feats, "deposit_area_fraction": float("nan")}, w_obs_um=200.0),
        e13.SpecimenContext({**valid_feats, "boundary_intersection_length_um": float("inf")}, w_obs_um=200.0),
        e13.SpecimenContext({**valid_feats, "mean_opacity": None}, w_obs_um=200.0),
        e13.SpecimenContext({**valid_feats, "mean_opacity": "bad"}, w_obs_um=200.0),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, manifest_ok=False),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, calibration_ok=False),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, focus_ok=False),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, datum_ok=False),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, removal_protocol_ok=False),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, alloy_family="AISI4140"),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, carbide_grade="UNKNOWN_COATING"),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, wear_mode="chipping"),
        e13.SpecimenContext(valid_feats, w_obs_um=500.0),
        e13.SpecimenContext(valid_feats, w_obs_um=20.0),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, n_readable_stations=10),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, dual_grader_agree=False),
        e13.SpecimenContext({**valid_feats, "boundary_intersection_length_um": 12.0}, w_obs_um=200.0),
        e13.SpecimenContext(valid_feats, w_obs_um=200.0, contact_within_guard_band=True),
        e13.SpecimenContext({**valid_feats, "w_obs_uncleaned_um": 295.0}, w_obs_um=295.0),
    ]
    for ctx in bad_cases:
        res = w_val.evaluate(ctx)
        assert res["state"] != e13.RULE_STATE_NO_CLEAN, f"Unsafe skip for {ctx}: {res}"
        assert res["skip_cleaning_permitted"] is False

    # 4. Model crash or invalid probability -> State 5 technical_failure
    crash_res = e13.SafeCleaningRuleWrapper(_RaisingModel(), model_validated=True).evaluate(
        e13.SpecimenContext(valid_feats, w_obs_um=200.0)
    )
    assert crash_res["state"] == e13.RULE_STATE_TECH_FAIL
    assert crash_res["skip_cleaning_permitted"] is False

    bad_prob_res = e13.SafeCleaningRuleWrapper(_StubModel(float("nan")), model_validated=True).evaluate(
        e13.SpecimenContext(valid_feats, w_obs_um=200.0)
    )
    assert bad_prob_res["state"] == e13.RULE_STATE_TECH_FAIL

    # 5. Guard-band probability -> State 3; high probability -> State 1
    mid_res = e13.SafeCleaningRuleWrapper(_StubModel(0.15), model_validated=True).evaluate(
        e13.SpecimenContext(valid_feats, w_obs_um=200.0)
    )
    assert mid_res["state"] == e13.RULE_STATE_UNCERTAIN

    hi_res = e13.SafeCleaningRuleWrapper(_StubModel(0.45), model_validated=True).evaluate(
        e13.SpecimenContext(valid_feats, w_obs_um=200.0)
    )
    assert hi_res["state"] == e13.RULE_STATE_CLEAN


def test_deterministic_seeds() -> None:
    r1 = e13.run_e13_pipeline(
        n_indomain_inserts=12, n_shifted_inserts=6, corners_per_insert=6, seed=999, save_outputs=False
    )
    r2 = e13.run_e13_pipeline(
        n_indomain_inserts=12, n_shifted_inserts=6, corners_per_insert=6, seed=999, save_outputs=False
    )
    assert r1["data_provenance"]["fresh_in_domain"] == r2["data_provenance"]["fresh_in_domain"]
    assert r1["model_benchmark"]["l2_logreg"]["in_domain_true"] == r2["model_benchmark"]["l2_logreg"]["in_domain_true"]
    assert r1["model_benchmark"]["calibrated_hgb"]["shifted_true"] == r2["model_benchmark"]["calibrated_hgb"]["shifted_true"]


def test_clopper_pearson_exact_values() -> None:
    # Known values verified against v3/design/blocker_D_safe_rule.md §5.1
    lo, hi = e13.clopper_pearson_ci(9, 10)
    assert math.isclose(lo, 0.5550, abs_tol=2e-4)
    assert math.isclose(hi, 0.9975, abs_tol=2e-4)

    lo10, hi10 = e13.clopper_pearson_ci(10, 10)
    assert math.isclose(lo10, 0.6915, abs_tol=2e-4)
    assert hi10 == 1.0

    lo0, hi0 = e13.clopper_pearson_ci(0, 10)
    assert lo0 == 0.0
    assert 0.0 < hi0 < 0.35


def test_metrics_cost_and_risk_coverage_sanity() -> None:
    rng = np.random.default_rng(7)
    y = (rng.random(200) < 0.35).astype(int)
    p = np.clip(0.6 * y + rng.normal(0.2, 0.25, size=200), 0.0, 1.0)

    # Always-clean baseline sanity
    m_ac = e13.compute_binary_metrics(y, np.ones_like(p), threshold=0.5)
    assert m_ac["sensitivity"] == 1.0
    assert m_ac["specificity"] == 0.0
    assert m_ac["fnr"] == 0.0
    assert m_ac["cost_at_thr"]["5:1"] == m_ac["cost_at_thr"]["10:1"] == m_ac["cost_at_thr"]["20:1"]

    # Imperfect model cost monotonicity across 5:1 < 10:1 < 20:1
    m = e13.compute_binary_metrics(y, p, threshold=0.5)
    assert 0.0 <= m["brier"] <= 1.0
    assert m["cost_at_thr"]["5:1"] <= m["cost_at_thr"]["10:1"] <= m["cost_at_thr"]["20:1"]

    # Risk-coverage: as margin widens, effective FNR must be non-increasing and hit 0 at full abstention
    rc = e13.compute_risk_coverage_curve(y, p, base_thr=0.5, margins=[0.0, 0.1, 0.25, 0.55])
    efnrs = [row["effective_fnr"] for row in rc]
    assert all(efnrs[i] >= efnrs[i + 1] - 1e-12 for i in range(len(efnrs) - 1))
    assert rc[-1]["effective_fnr"] == 0.0
    assert rc[-1]["clean_burden"] == 1.0


def test_exploratory_metadata_flags() -> None:
    res = e13.run_e13_pipeline(
        n_indomain_inserts=12, n_shifted_inserts=6, corners_per_insert=6, seed=2026, save_outputs=False
    )
    assert res["status"] == "EXPLORATORY_ONLY"
    assert res["industrially_validated"] is False
    assert res["five_state_wrapper_audit"]["unvalidated_skip_count"] == 0
    assert res["five_state_wrapper_audit"]["adversarial_probes_all_safe"] is True
    assert "development_riley_2020" in res["riley_2020_sizing_constraint"]


def test_safe_wrapper_rejects_high1_fail_open_inputs() -> None:
    import pytest

    class LowRiskModel:
        def predict_proba(self, X):
            return np.tile([0.99, 0.01], (len(X), 1))

    wrapper = e13.SafeCleaningRuleWrapper(LowRiskModel(), model_validated=True)

    # NaN / disordered constructor thresholds must raise ValueError
    with pytest.raises(ValueError):
        e13.SafeCleaningRuleWrapper(LowRiskModel(), model_validated=True, p_skip_max=float("nan"))
    with pytest.raises(ValueError):
        e13.SafeCleaningRuleWrapper(LowRiskModel(), model_validated=True, u_single_um=float("nan"))
    with pytest.raises(ValueError):
        e13.SafeCleaningRuleWrapper(LowRiskModel(), model_validated=True, p_skip_max=0.5, p_clean_min=0.4)

    def base_feat(**overrides):
        d = {
            "deposit_area_fraction": 0.01,
            "boundary_intersection_length_um": 0.0,
            "n_obscured_stations": 0.0,
            "dist_from_cutting_edge_clipped_um": 120.0,
            "min_dist_to_qj_clipped_um": 40.0,
            "log_deposit_aspect_ratio": 0.5,
            "touches_boundary": 0.0,
            "mean_opacity": 0.4,
            "w_obs_uncleaned_um": 200.0,
        }
        d.update(overrides)
        return d

    # Valid clean low-risk interior deposit passes ONLY when every check is strictly valid
    ok = wrapper.evaluate(e13.SpecimenContext(features=base_feat(), w_obs_um=200.0))
    assert ok["state"] == e13.RULE_STATE_NO_CLEAN

    bad_cases = [
        e13.SpecimenContext(features=base_feat(deposit_area_fraction=-5.0), w_obs_um=200.0),
        e13.SpecimenContext(features=base_feat(deposit_area_fraction=5.0), w_obs_um=200.0),
        e13.SpecimenContext(features=base_feat(boundary_intersection_length_um=-100.0), w_obs_um=200.0),
        e13.SpecimenContext(features=base_feat(touches_boundary=1.0), w_obs_um=200.0),
        e13.SpecimenContext(features=base_feat(n_obscured_stations=5.0), w_obs_um=200.0),
        e13.SpecimenContext(features=base_feat(min_dist_to_qj_clipped_um=0.0), w_obs_um=200.0),
        e13.SpecimenContext(features=base_feat(mean_opacity=-2.0), w_obs_um=200.0),
        e13.SpecimenContext(features=base_feat(deposit_area_fraction=False), w_obs_um=200.0),
        e13.SpecimenContext(features=base_feat(), w_obs_um=200.0, manifest_ok="false"),  # type: ignore[arg-type]
        e13.SpecimenContext(features=base_feat(), w_obs_um=200.0, dual_grader_agree="no"),  # type: ignore[arg-type]
        e13.SpecimenContext(features=base_feat(), w_obs_um=200.0, n_readable_stations=12),
        e13.SpecimenContext(features=base_feat(w_obs_uncleaned_um=296.0), w_obs_um=200.0),
        e13.SpecimenContext(features=base_feat(), w_obs_um=np.complex128(200 + 1j)),  # type: ignore[arg-type]
        e13.SpecimenContext(features=["bad"], w_obs_um=200.0),  # type: ignore[arg-type]
    ]
    for ctx in bad_cases:
        out = wrapper.evaluate(ctx)
        assert out["skip_cleaning_permitted"] is False, f"Failed open on {ctx}: {out}"
        assert out["state"] != e13.RULE_STATE_NO_CLEAN
