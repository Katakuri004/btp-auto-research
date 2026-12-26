"""Unit tests for deposit_contrast.py (algebra, noise floor, margin power, GUM, analysis)."""
import math
import unittest

import deposit_contrast as dc


class TestDepositContrast(unittest.TestCase):
    def test_repeat_treatment_counterexamples(self):
        rows = dc.repeat_treatment_diagnostic(10.0)
        self.assertEqual([r["d_um"] for r in rows], [10.0, 0.0, -10.0, 14.0, 10.0])

    def test_capture_noise_ratios(self):
        noise = dc.capture_noise_summary(12.5, 3)
        self.assertAlmostEqual(noise["delta1_sd_um"], 10.2062, places=3)
        self.assertAlmostEqual(noise["d_sd_um"], 17.6777, places=3)
        self.assertAlmostEqual(noise["variance_ratio_d_to_delta1"], 3.0)

    def test_folded_normal_null_floor(self):
        f10 = dc.folded_normal_null_floor(10.2, 15.0)
        f15 = dc.folded_normal_null_floor(15.0, 15.0)
        f20 = dc.folded_normal_null_floor(20.0, 15.0)
        self.assertAlmostEqual(f10["expected_abs_um"], 8.14, places=2)
        self.assertAlmostEqual(f10["share_gt_delta_pct"], 14.1, places=1)
        self.assertAlmostEqual(f15["expected_abs_um"], 11.97, places=2)
        self.assertAlmostEqual(f15["share_gt_delta_pct"], 31.7, places=1)
        self.assertAlmostEqual(f20["expected_abs_um"], 15.96, places=2)
        self.assertAlmostEqual(f20["share_gt_delta_pct"], 45.3, places=1)

    def test_margin_power_matches_review_audit(self):
        se = 15.0 * math.sqrt(2.0 * dc.deff(3.0, 0.30) / 45.0)
        self.assertAlmostEqual(se, 4.0, places=4)
        self.assertAlmostEqual(dc.power_exceeds_margin(15.0, 15.0, se), 0.025, places=3)
        self.assertAlmostEqual(dc.power_exceeds_margin(20.0, 15.0, se), 0.239, places=2)
        self.assertAlmostEqual(dc.power_exceeds_margin(25.0, 15.0, se), 0.705, places=2)
        self.assertEqual(dc.n_for_margin_power(15.0, 25.0, 15.0, 3.0, 0.30), 57)
        self.assertEqual(dc.n_for_margin_power(15.0, 20.0, 15.0, 3.0, 0.30), 227)

    def test_control_gate_false_fail_and_track_a_scale(self):
        self.assertAlmostEqual(dc.control_gate_false_fail_pct(10.2, 10, 5.0), 12.1, places=1)
        self.assertAlmostEqual(dc.control_gate_false_fail_pct(15.0, 10, 5.0), 29.2, places=1)
        self.assertAlmostEqual(dc.single_mean_half_width(10.0, 24), 4.00, places=2)

    def test_paired_gum_budget_and_registration(self):
        reg = dc.paired_difference_budget(5.0, 8.0 / 2.534, 3, 3, True)
        unreg = dc.paired_difference_budget(12.5, 8.0 / 2.534, 3, 3, False)
        self.assertAlmostEqual(reg["rep_and_reader_only_U_k2_um"], 9.66, places=1)
        self.assertAlmostEqual(unreg["rep_and_reader_only_U_k2_um"], 21.05, places=1)
        self.assertLess(reg["U_k2_um"], unreg["U_k2_um"])

    def test_missingness_bounds_and_analyze(self):
        self.assertAlmostEqual(dc.missingness_bound_impact(0.03, 0.60), 18.0, places=2)
        self.assertLess(dc.missingness_bound_impact(0.03, (2.0 / 11.0) * 0.05), 0.5)
        rows = [
            {"group": "deposit", "insert_id": "I1", "complete_map": True, "w0_mm": 0.310, "w1_mm": 0.290, "p_scatter_mm": 0.002},
            {"group": "deposit", "insert_id": "I2", "complete_map": True, "w0_mm": 0.290, "w1_mm": 0.310, "p_scatter_mm": 0.001},
            {"group": "deposit", "insert_id": "I3", "complete_map": False, "partial_d1_mm": 0.005, "partial_stations_missing": 2},
            {"group": "clear", "insert_id": "C1", "complete_map": True, "w0_mm": 0.205, "w1_mm": 0.195},
            {"group": "clear", "insert_id": "C2", "complete_map": True, "w0_mm": 0.195, "w1_mm": 0.205},
        ]
        res = dc.analyze_corners(rows, delta_um=15.0, criterion_mm=0.30, expanded_u_mm=0.010)
        self.assertAlmostEqual(res["mean_delta1_dep_um"], 0.0, places=3)
        self.assertAlmostEqual(res["mean_abs_dep_um"], 20.0, places=3)
        self.assertAlmostEqual(res["mean_abs_clr_um"], 10.0, places=3)
        self.assertGreater(res["excess_deposit_sd_um"], 15.0)
        self.assertIsNotNone(res["station_level_bounds_um"])
        self.assertAlmostEqual(res["edge_scatter_p_mean_um"], 1.5, places=3)

    def test_workload_reduction(self):
        old = dc.workload_estimate(111, 111, 3, 3, 11, False, 0)
        lean = dc.workload_estimate(45, 45, 2, 3, 11, True, 12)
        self.assertEqual(old["captures"], 1332)
        self.assertEqual(old["image_readings"], 3996)
        self.assertEqual(old["point_clicks"], 87912)
        self.assertEqual(lean["point_clicks"], 15642)
        self.assertLess(lean["point_clicks"], old["point_clicks"] // 5)

    def test_chi2_and_tost_sizing(self):
        self.assertAlmostEqual(dc.upper_sd_confidence_limit(1.0, 9, 0.80), 1.293, places=2)
        n_tost = dc.size_did_tost(15.0, 15.0, 3.0, 0.3, 0.80)
        self.assertGreaterEqual(dc.did_estimation_precision(15.0, n_tost, n_tost, 3.0, 0.3, 15.0)["power_tost_at_zero"], 0.80)


if __name__ == "__main__":
    unittest.main()
