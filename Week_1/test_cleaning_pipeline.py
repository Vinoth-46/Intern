"""Unit tests for LogisticsDataCleaner."""

import unittest

import numpy as np
import pandas as pd

from cleaning_pipeline import LogisticsDataCleaner


class TestLogisticsDataCleaner(unittest.TestCase):
    def _sample_dirty_df(self) -> pd.DataFrame:
        return pd.DataFrame(
            [
                {
                    "port_name": "  Trout River  ",
                    "state": "New York",
                    "port_code": 715,
                    "border": "US-Canada Border",
                    "date": "2026-10-01T00:00:00.000",
                    "measure": "Trucks",
                    "value": 100.0,
                    "latitude": 44.99,
                    "longitude": -74.31,
                    "point": "POINT (-74.31 44.99)",
                },
                # Exact duplicate of row 0
                {
                    "port_name": "  Trout River  ",
                    "state": "New York",
                    "port_code": 715,
                    "border": "US-Canada Border",
                    "date": "2026-10-01T00:00:00.000",
                    "measure": "Trucks",
                    "value": 100.0,
                    "latitude": 44.99,
                    "longitude": -74.31,
                    "point": "POINT (-74.31 44.99)",
                },
                # Composite-key duplicate with null value (should be dropped in favor of non-null)
                {
                    "port_name": "Trout River",
                    "state": "New York",
                    "port_code": 715,
                    "border": "US-Canada Border",
                    "date": "2026-10-01T00:00:00.000",
                    "measure": "Trucks",
                    "value": np.nan,
                    "latitude": 44.99,
                    "longitude": -74.31,
                    "point": "POINT (-74.31 44.99)",
                },
                # Missing state/coords for Chief Mountain (3315) + missing value
                {
                    "port_name": "Chief Mountain Mt Poe",
                    "state": np.nan,
                    "port_code": 3315,
                    "border": "US-Canada Border",
                    "date": "2026-09-01T00:00:00.000",
                    "measure": "Personal Vehicles",
                    "value": 4500.0,
                    "latitude": np.nan,
                    "longitude": np.nan,
                    "point": np.nan,
                },
                {
                    "port_name": "Chief Mountain Mt Poe",
                    "state": np.nan,
                    "port_code": 3315,
                    "border": "US-Canada Border",
                    "date": "2026-10-01T00:00:00.000",
                    "measure": "Personal Vehicles",
                    "value": np.nan,
                    "latitude": np.nan,
                    "longitude": np.nan,
                    "point": np.nan,
                },
            ]
        )

    def test_full_pipeline_cleans_and_audits(self) -> None:
        cleaner = LogisticsDataCleaner()
        cleaned, audit = cleaner.run(self._sample_dirty_df())

        self.assertEqual(audit["rows_input"], 5)
        self.assertEqual(audit["exact_duplicates_removed"], 1)
        self.assertEqual(audit["composite_key_duplicates_removed"], 1)
        self.assertEqual(audit["rows_output"], 3)
        self.assertEqual(audit["states_imputed"], 2)
        self.assertEqual(audit["values_imputed"], 1)
        self.assertEqual(audit["remaining_nulls"], {})

        # Check port_code zero-padding and whitespace trimming
        trout = cleaned[cleaned["port_code"] == "0715"].iloc[0]
        self.assertEqual(trout["port_name"], "Trout River")
        self.assertEqual(trout["transport_category"], "Freight")
        self.assertFalse(trout["is_value_imputed"])

        # Check imputed Chief Mountain record
        cm_imputed = cleaned[(cleaned["port_code"] == "3315") & (cleaned["is_value_imputed"])].iloc[0]
        self.assertEqual(cm_imputed["state"], "Montana")
        self.assertEqual(cm_imputed["value"], 4500)
        self.assertEqual(cm_imputed["transport_category"], "Passenger")


if __name__ == "__main__":
    unittest.main()
