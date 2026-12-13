"""
Data Ingestion and Preview Module for Logistics Border Crossing Data.

Supports fetching from the U.S. Department of Transportation (BTS) Socrata Open
Data API or loading a local CSV snapshot, followed by automated schema and data
quality profiling.
"""

from __future__ import annotations

import argparse
import json
import logging
import urllib.request
from pathlib import Path
from typing import Any

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("logistics_ingest")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
BTS_API_URL = "https://data.bts.gov/resource/keg4-3bc2.csv?%24limit=5000"
EXPECTED_COLUMNS = {
    "port_name",
    "state",
    "port_code",
    "border",
    "date",
    "measure",
    "value",
    "latitude",
    "longitude",
    "point",
}


def fetch_bts_dataset(url: str = BTS_API_URL, output_path: Path | str = "bts_border_crossing_raw.csv") -> Path:
    """Download the BTS Border Crossing Entry dataset from the public Socrata API."""
    output_path = Path(output_path)
    logger.info("Fetching dataset from %s -> %s", url, output_path)
    urllib.request.urlretrieve(url, output_path)
    logger.info("Download complete (%d bytes).", output_path.stat().st_size)
    return output_path


def load_dataset(filepath: Path | str) -> pd.DataFrame:
    """Load a CSV dataset into a DataFrame and validate expected columns."""
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"Dataset not found at {filepath}")

    df = pd.read_csv(filepath)
    missing_cols = EXPECTED_COLUMNS - set(df.columns)
    if missing_cols:
        raise ValueError(f"Dataset is missing expected columns: {sorted(missing_cols)}")

    logger.info("Loaded %d rows and %d columns from %s.", len(df), len(df.columns), filepath)
    return df


def profile_dataset(df: pd.DataFrame) -> dict[str, Any]:
    """Generate a structured data quality profile of the raw logistics dataset."""
    null_counts = df.isnull().sum().to_dict()
    null_pct = (df.isnull().mean() * 100).round(2).to_dict()

    exact_dupes = int(df.duplicated().sum())
    key_dupes = int(df.duplicated(subset=["port_code", "date", "measure"]).sum())

    # Check leading-zero truncation on port_code
    short_port_codes = int((df["port_code"].astype(str).str.len() < 4).sum())

    # Check non-positive values
    non_positive_values = int((df["value"].dropna() <= 0).sum())

    profile: dict[str, Any] = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "null_counts": {k: int(v) for k, v in null_counts.items()},
        "null_percentages": {k: float(v) for k, v in null_pct.items()},
        "exact_duplicate_rows": exact_dupes,
        "composite_key_duplicates": key_dupes,
        "short_port_codes_count": short_port_codes,
        "non_positive_values_count": non_positive_values,
        "unique_ports": int(df["port_name"].nunique()),
        "unique_states": int(df["state"].nunique(dropna=True)),
        "date_range": {
            "min": str(df["date"].min()),
            "max": str(df["date"].max()),
        },
        "measure_distribution": df["measure"].value_counts().to_dict(),
        "border_distribution": df["border"].value_counts().to_dict(),
    }
    return profile


def preview_dataset(df: pd.DataFrame, profile: dict[str, Any], n: int = 5) -> None:
    """Print a human-readable preview and quality summary to stdout."""
    print("=" * 72)
    print("LOGISTICS DATASET INGESTION & QUALITY PREVIEW")
    print("=" * 72)
    print(f"Shape: {profile['row_count']} rows x {profile['column_count']} columns")
    print(f"Date Range: {profile['date_range']['min']} to {profile['date_range']['max']}")
    print(f"Unique Ports: {profile['unique_ports']} | Unique States: {profile['unique_states']}")
    print("\n--- Sample Records (Head) ---")
    print(df.head(n).to_string(index=False))
    print("\n--- Missing Values Summary ---")
    for col, count in profile["null_counts"].items():
        if count > 0:
            print(f"  {col}: {count} ({profile['null_percentages'][col]}%)")
    print(f"\nExact Duplicates: {profile['exact_duplicate_rows']}")
    print(f"Composite-Key Duplicates (port_code, date, measure): {profile['composite_key_duplicates']}")
    print(f"Truncated Port Codes (<4 digits): {profile['short_port_codes_count']}")
    print("\n--- Measure Breakdown ---")
    for measure, cnt in profile["measure_distribution"].items():
        print(f"  {measure}: {cnt}")
    print("=" * 72)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest and preview BTS logistics dataset.")
    parser.add_argument("--input", type=str, default=str(DATA_DIR / "bts_border_crossing_raw.csv"), help="Path to raw CSV.")
    parser.add_argument("--fetch", action="store_true", help="Fetch fresh data from BTS API before preview.")
    parser.add_argument("--profile-out", type=str, default=str(BASE_DIR / "raw_profile.json"), help="Output path for JSON profile.")
    args = parser.parse_args()

    input_path = Path(args.input)
    if args.fetch or not input_path.exists():
        fetch_bts_dataset(output_path=input_path)

    df = load_dataset(input_path)
    profile = profile_dataset(df)
    preview_dataset(df, profile)

    with open(args.profile_out, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)
    logger.info("Saved raw data quality profile to %s.", args.profile_out)


if __name__ == "__main__":
    main()
