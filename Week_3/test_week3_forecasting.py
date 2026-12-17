"""Unit tests for Week 3 freight demand forecasting pipeline."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from week3_forecasting import compute_metrics, engineer_features, load_and_prepare_series


class TestWeek3Forecasting(unittest.TestCase):
    def test_no_leakage_and_temporal_order(self) -> None:
        raw = load_and_prepare_series()
        featured = engineer_features(raw)

        self.assertGreater(len(featured), 10000)
        self.assertFalse(featured["lag_1"].isna().any())
        self.assertFalse(featured["lag_12"].isna().any())

        # Verify lag_1 on Laredo Trucks matches prior month's value
        laredo = featured[(featured["port_name"] == "Laredo") & (featured["measure"] == "Trucks")].sort_values("date")
        self.assertGreater(len(laredo), 50)
        for i in range(1, 5):
            self.assertEqual(laredo.iloc[i]["lag_1"], laredo.iloc[i - 1]["value"])

    def test_metrics_computation(self) -> None:
        import numpy as np

        y_true = np.array([100.0, 200.0, 300.0])
        y_pred = np.array([110.0, 190.0, 300.0])
        m = compute_metrics(y_true, y_pred)
        self.assertAlmostEqual(m["MAE"], 6.67, places=2)
        self.assertAlmostEqual(m["WAPE_pct"], 3.33, places=2)


if __name__ == "__main__":
    unittest.main()
