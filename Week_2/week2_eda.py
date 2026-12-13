"""
Week 2: Exploratory Data Analysis (EDA) of Logistics Border Crossing Data.

Computes descriptive statistics, skewness/kurtosis, Pareto concentration,
monthly seasonality, state/border summaries, and port-level modal correlations.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"


def load_cleaned_data(path: str | Path = DATA_DIR / "bts_border_crossing_cleaned.csv") -> pd.DataFrame:
    """Load the Week 1 cleaned dataset and parse date column."""
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"])
    return df


def compute_eda_summary(df: pd.DataFrame) -> dict[str, Any]:
    """Compute comprehensive logistics EDA metrics and return as a structured dict."""
    freight = df[df["transport_category"] == "Freight"].copy()
    trucks = df[df["measure"] == "Trucks"].copy()
    trains = df[df["measure"] == "Trains"].copy()

    # 1. Descriptive statistics by measure
    measure_stats = {}
    for measure, grp in df.groupby("measure"):
        s = grp["value"]
        measure_stats[measure] = {
            "count": int(s.count()),
            "sum": int(s.sum()),
            "mean": round(float(s.mean()), 2),
            "median": round(float(s.median()), 2),
            "std": round(float(s.std()), 2),
            "min": int(s.min()),
            "q25": round(float(s.quantile(0.25)), 2),
            "q75": round(float(s.quantile(0.75)), 2),
            "max": int(s.max()),
            "skewness": round(float(s.skew()), 3),
        }

    # 2. Border-level Freight vs Passenger summary
    border_summary = {}
    for (border, cat), grp in df.groupby(["border", "transport_category"]):
        border_summary[f"{border} | {cat}"] = {
            "records": int(len(grp)),
            "total_volume": int(grp["value"].sum()),
            "mean_volume": round(float(grp["value"].mean()), 2),
            "unique_ports": int(grp["port_code"].nunique()),
        }

    # 3. Pareto / Concentration analysis on Trucks
    port_trucks = (
        trucks.groupby(["port_code", "port_name", "state", "border"])["value"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )
    total_truck_vol = float(port_trucks["value"].sum())
    port_trucks["cum_pct"] = (port_trucks["value"].cumsum() / total_truck_vol * 100).round(2)
    top5_share = float(port_trucks.head(5)["value"].sum() / total_truck_vol * 100)
    top10_share = float(port_trucks.head(10)["value"].sum() / total_truck_vol * 100)
    ports_for_80pct = int((port_trucks["cum_pct"] <= 80.0).sum() + 1)

    # 4. Monthly seasonality for Freight (Trucks & Trains)
    monthly_freight = (
        freight.groupby(["month", "measure"])["value"]
        .sum()
        .unstack(fill_value=0)
        .to_dict(orient="index")
    )

    # 5. State-level Freight ranking (Top 8 states)
    state_freight = (
        freight.groupby("state")["value"]
        .agg(["count", "sum", "mean", "median"])
        .sort_values("sum", ascending=False)
        .head(8)
    )
    state_freight_dict = {
        state: {
            "records": int(row["count"]),
            "total_freight": int(row["sum"]),
            "mean_monthly": round(float(row["mean"]), 1),
            "median_monthly": round(float(row["median"]), 1),
        }
        for state, row in state_freight.iterrows()
    }

    # 6. Port-level modal correlation matrix (pivot mean monthly volume per port)
    port_pivot = (
        df.groupby(["port_code", "measure"])["value"]
        .mean()
        .unstack(fill_value=0)
    )
    corr_matrix = port_pivot.corr().round(3).to_dict()

    return {
        "total_records": int(len(df)),
        "freight_records": int(len(freight)),
        "truck_records": int(len(trucks)),
        "train_records": int(len(trains)),
        "measure_stats": measure_stats,
        "border_summary": border_summary,
        "pareto_trucks": {
            "total_truck_ports": int(len(port_trucks)),
            "total_truck_volume": int(total_truck_vol),
            "top5_share_pct": round(top5_share, 2),
            "top10_share_pct": round(top10_share, 2),
            "ports_for_80pct": ports_for_80pct,
            "top10_ports": port_trucks.head(10).to_dict(orient="records"),
        },
        "monthly_freight": {int(k): {m: int(v) for m, v in vals.items()} for k, vals in monthly_freight.items()},
        "top_states_freight": state_freight_dict,
        "modal_correlation": corr_matrix,
    }


def main() -> None:
    df = load_cleaned_data()
    summary = compute_eda_summary(df)
    with open(BASE_DIR / "week2_eda_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("=== WEEK 2 EDA SUMMARY ===")
    print(f"Total records: {summary['total_records']} | Freight: {summary['freight_records']}")
    p = summary["pareto_trucks"]
    print(
        f"Truck Pareto: {p['total_truck_ports']} ports | Top 5 = {p['top5_share_pct']}% | "
        f"Top 10 = {p['top10_share_pct']}% | 80% threshold = {p['ports_for_80pct']} ports"
    )
    print("\nTop 5 Truck Ports:")
    for row in p["top10_ports"][:5]:
        print(f"  {row['port_name']} ({row['state']}): {row['value']:,} (cum {row['cum_pct']}%)")
    print("\nTop States by Freight:")
    for st, vals in list(summary["top_states_freight"].items())[:5]:
        print(f"  {st}: {vals['total_freight']:,} ({vals['records']} records)")


if __name__ == "__main__":
    main()
