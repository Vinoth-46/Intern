"""Unit tests for Week 6 Integrated Data Science Pipeline."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from week6_integrated_pipeline import (
    stage1_clean_data,
    stage2_eda_diagnostics,
    stage3_forecast_p50_p90,
    stage4_integrated_optimization,
)


class TestWeek6IntegratedPipeline(unittest.TestCase):
    def test_end_to_end_pipeline_contract(self) -> None:
        cleaned_df, audit = stage1_clean_data()
        self.assertEqual(audit["cleaned_rows"], 11915)
        self.assertEqual(audit["port_codes_zero_padded"], 2992)

        eda = stage2_eda_diagnostics(cleaned_df)
        self.assertGreater(eda["top5_share_pct"], 50.0)

        metrics, test_df = stage3_forecast_p50_p90(cleaned_df)
        self.assertGreaterEqual(metrics["R2"], 0.99)
        self.assertGreaterEqual(metrics["p90_empirical_coverage_pct"], 85.0)
        self.assertTrue((test_df["pred_p90"] >= test_df["pred_p50"]).all())

        opt = stage4_integrated_optimization(metrics)
        self.assertEqual(len(opt["scenarios"]), 3)
        self.assertGreater(opt["p90_to_p50_surge_multiplier"], 1.0)


if __name__ == "__main__":
    unittest.main()
