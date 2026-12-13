"""Unit tests for Week 2 EDA calculations."""

import unittest

from week2_eda import compute_eda_summary, load_cleaned_data


class TestWeek2EDA(unittest.TestCase):
    def test_eda_summary_consistency(self) -> None:
        df = load_cleaned_data("bts_border_crossing_cleaned.csv")
        summary = compute_eda_summary(df)

        self.assertEqual(summary["total_records"], 5000)
        self.assertEqual(summary["freight_records"], 1259)
        self.assertEqual(summary["truck_records"] + summary["train_records"], 1259)

        pareto = summary["pareto_trucks"]
        self.assertEqual(pareto["total_truck_ports"], 101)
        self.assertGreater(pareto["top5_share_pct"], 50.0)
        self.assertLessEqual(pareto["top10_share_pct"], 100.0)
        self.assertEqual(pareto["ports_for_80pct"], 13)

        # Correlation matrix diagonal should be 1.0
        self.assertEqual(summary["modal_correlation"]["Trucks"]["Trucks"], 1.0)


if __name__ == "__main__":
    unittest.main()
