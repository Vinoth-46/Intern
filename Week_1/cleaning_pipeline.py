"""
Modular Data Cleaning Pipeline for Logistics & Border Crossing Data.

Addresses common logistics data quality issues:
1. Format normalization (zero-padded port codes, ISO date parsing, string trimming).
2. Exact and composite-key deduplication with deterministic resolution.
3. Domain-aware missing value imputation with lineage flags.
4. Geospatial validation, logistics mode classification, and IQR outlier flagging.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

logger = logging.getLogger("logistics_cleaner")
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"

# Authoritative CBP Port Code reference for ports with known missing metadata
PORT_METADATA_LOOKUP: dict[str, dict[str, Any]] = {
    "3315": {
        "port_name_clean": "Chief Mountain",
        "state": "Montana",
        "latitude": 48.999444,
        "longitude": -113.660556,
    }
}

FREIGHT_MEASURES = {
    "Trucks",
    "Trains",
    "Truck Containers Loaded",
    "Truck Containers Empty",
    "Rail Containers Loaded",
    "Rail Containers Empty",
}


class LogisticsDataCleaner:
    """End-to-end, auditable data cleaning pipeline for logistics crossing data."""

    def __init__(self) -> None:
        self.audit: dict[str, Any] = {}

    def normalize_formats(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize text casing, zero-pad port codes, and parse temporal fields."""
        df = df.copy()

        # Strip whitespace and standardize casing on string columns
        for col in ["port_name", "state", "border", "measure"]:
            if col in df.columns:
                mask = df[col].notna()
                df.loc[mask, col] = (
                    df.loc[mask, col]
                    .astype(str)
                    .str.strip()
                    .str.replace(r"\s+", " ", regex=True)
                )

        # Preserve 4-digit US CBP port codes (e.g., 715 -> '0715')
        raw_codes = df["port_code"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
        short_count = int((raw_codes.str.len() < 4).sum())
        df["port_code"] = raw_codes.str.zfill(4)
        self.audit["port_codes_zero_padded"] = short_count

        # Parse ISO timestamps into datetime64 and derive calendar features
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        invalid_dates = int(df["date"].isna().sum())
        if invalid_dates > 0:
            df = df.dropna(subset=["date"]).copy()
        self.audit["invalid_dates_dropped"] = invalid_dates

        df["year"] = df["date"].dt.year.astype(int)
        df["month"] = df["date"].dt.month.astype(int)
        df["quarter"] = df["date"].dt.quarter.astype(int)

        # Drop redundant WKT 'point' column (coordinates are stored in latitude/longitude)
        if "point" in df.columns:
            df = df.drop(columns=["point"])
            self.audit["dropped_redundant_columns"] = ["point"]

        return df

    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove exact duplicates and resolve composite-key (port_code, date, measure) conflicts."""
        initial_rows = len(df)
        df = df.drop_duplicates().copy()
        exact_removed = initial_rows - len(df)

        # Sort so non-null and higher values appear first before deduplicating on business key
        df = df.sort_values(
            by=["port_code", "date", "measure", "value"],
            ascending=[True, True, True, False],
            na_position="last",
        )
        before_key_dedupe = len(df)
        df = df.drop_duplicates(subset=["port_code", "date", "measure"], keep="first").copy()
        key_removed = before_key_dedupe - len(df)

        self.audit["exact_duplicates_removed"] = int(exact_removed)
        self.audit["composite_key_duplicates_removed"] = int(key_removed)
        return df.reset_index(drop=True)

    def handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Impute missing state/coordinates via port lookup and missing counts via group median."""
        df = df.copy()
        states_imputed = 0
        coords_imputed = 0

        # 1. Port-code reference enrichment for missing state and geospatial coordinates
        for code, meta in PORT_METADATA_LOOKUP.items():
            code_mask = df["port_code"] == code
            if not code_mask.any():
                continue

            state_missing = code_mask & df["state"].isna()
            if state_missing.any():
                df.loc[state_missing, "state"] = meta["state"]
                states_imputed += int(state_missing.sum())

            lat_missing = code_mask & df["latitude"].isna()
            lon_missing = code_mask & df["longitude"].isna()
            if lat_missing.any() or lon_missing.any():
                df.loc[lat_missing, "latitude"] = meta["latitude"]
                df.loc[lon_missing, "longitude"] = meta["longitude"]
                coords_imputed += int((lat_missing | lon_missing).sum())

        # 2. Fallback: propagate non-null state/coords within the same port_code if available
        for col in ["state", "latitude", "longitude"]:
            before_nulls = int(df[col].isna().sum())
            if before_nulls > 0:
                df[col] = df.groupby("port_code")[col].transform(lambda s: s.ffill().bfill())
                filled = before_nulls - int(df[col].isna().sum())
                if col == "state":
                    states_imputed += filled
                elif col == "latitude":
                    coords_imputed += filled

        # 3. Handle negative values (invalid counts) before imputation
        df["value"] = pd.to_numeric(df["value"], errors="coerce")
        negative_mask = df["value"] < 0
        negative_count = int(negative_mask.sum())
        if negative_count > 0:
            df.loc[negative_mask, "value"] = np.nan
        self.audit["negative_values_nullified"] = negative_count

        # 4. Group-wise median imputation for missing crossing counts, with lineage flag
        missing_val_mask = df["value"].isna()
        values_imputed = int(missing_val_mask.sum())
        df["is_value_imputed"] = missing_val_mask

        if values_imputed > 0:
            port_measure_medians = df.groupby(["port_code", "measure"])["value"].transform("median")
            df["value"] = df["value"].fillna(port_measure_medians)

            # Secondary fallback at (border, measure) level if a port has only one record
            border_measure_medians = df.groupby(["border", "measure"])["value"].transform("median")
            df["value"] = df["value"].fillna(border_measure_medians)

        df["value"] = df["value"].round().astype("Int64")

        self.audit["states_imputed"] = int(states_imputed)
        self.audit["coordinates_imputed"] = int(coords_imputed)
        self.audit["values_imputed"] = int(values_imputed)
        return df

    def validate_and_enrich(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate geographic bounds, classify freight vs passenger, and flag IQR outliers."""
        df = df.copy()

        # Geographic sanity bounds check
        valid_geo = df["latitude"].between(-90, 90) & df["longitude"].between(-180, 180)
        invalid_geo_count = int((~valid_geo).sum())
        self.audit["invalid_geocoordinates_flagged"] = invalid_geo_count

        # Logistics mode classification
        df["transport_category"] = np.where(
            df["measure"].isin(FREIGHT_MEASURES),
            "Freight",
            "Passenger",
        )

        # IQR-based outlier flagging per (border, measure) — preserves legitimate mega-ports
        def _iqr_outlier_flags(series: pd.Series) -> pd.Series:
            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1
            upper = q3 + 1.5 * iqr
            return series > upper

        df["is_outlier"] = (
            df.groupby(["border", "measure"])["value"]
            .transform(_iqr_outlier_flags)
            .fillna(False)
            .astype(bool)
        )
        self.audit["outliers_flagged"] = int(df["is_outlier"].sum())
        return df

    def run(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
        """Execute all cleaning stages in sequence and return cleaned DataFrame + audit log."""
        self.audit = {"rows_input": int(len(df)), "columns_input": int(len(df.columns))}

        cleaned = self.normalize_formats(df)
        cleaned = self.remove_duplicates(cleaned)
        cleaned = self.handle_missing_values(cleaned)
        cleaned = self.validate_and_enrich(cleaned)

        self.audit["rows_output"] = int(len(cleaned))
        self.audit["columns_output"] = int(len(cleaned.columns))
        self.audit["remaining_nulls"] = {
            k: int(v) for k, v in cleaned.isnull().sum().to_dict().items() if v > 0
        }
        return cleaned, self.audit


def run_pipeline(
    input_path: str | Path = DATA_DIR / "bts_border_crossing_raw.csv",
    output_path: str | Path = DATA_DIR / "bts_border_crossing_cleaned.csv",
    audit_path: str | Path = BASE_DIR / "cleaning_audit.json",
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load raw CSV, run LogisticsDataCleaner, and persist cleaned CSV + audit JSON."""
    raw_df = pd.read_csv(input_path)
    cleaner = LogisticsDataCleaner()
    cleaned_df, audit = cleaner.run(raw_df)

    cleaned_df.to_csv(output_path, index=False)
    with open(audit_path, "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)

    logger.info("Cleaned dataset saved to %s (%d rows).", output_path, len(cleaned_df))
    logger.info("Cleaning audit saved to %s.", audit_path)
    return cleaned_df, audit


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )
    _, audit_report = run_pipeline()
    print(json.dumps(audit_report, indent=2))
