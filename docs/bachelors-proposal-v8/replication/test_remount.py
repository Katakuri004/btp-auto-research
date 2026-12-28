"""Synthetic software fixtures only. These are not measurements."""
from pathlib import Path
import csv
import unittest
from remount import measure


class RemountTests(unittest.TestCase):
    def setUp(self):
        with Path(__file__).with_name("remount.csv").open() as handle:
            self.rows = list(csv.DictReader(handle))
        for row in self.rows:
            row.update(dx_um="3", dy_um="4", reader1_um="250", reader2_um="250", reader3_um="250")

    def test_limits(self):
        for row in self.rows[:11]:
            row["reader1_um"] = "265"
        res = measure(self.rows)
        self.assertTrue(res["aligned"] and res["repeatable"])
        self.assertEqual(res["R"], 5)
        self.assertEqual(res["max_reader_gap"], 15)
        self.rows[0]["reader1_um"] = "266"
        self.assertFalse(measure(self.rows)["repeatable"])

    def test_far_station(self):
        self.rows[-1]["dy_um"] = "4.01"
        self.assertFalse(measure(self.rows)["aligned"])

    def test_no_imputation(self):
        self.assertRaises(ValueError, measure, self.rows[:-1])
        self.assertRaises(ValueError, measure, self.rows + self.rows[:1])
        for invalid in ["", "nan", "-2", "inf"]:
            self.rows[1]["reader2_um"] = invalid
            self.assertRaises(ValueError, measure, self.rows)


if __name__ == "__main__":
    unittest.main()
