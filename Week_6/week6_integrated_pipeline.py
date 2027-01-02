"""
Week 6 Capstone: Integrated Data Science Pipeline for Logistics Efficiency Improvement.

Bridges all four data science stages in a single end-to-end workflow:
1. Data Cleaning & Preprocessing (BTS 2019-2026 freight history)
2. Exploratory Data Analysis (Pareto concentration & seasonal surge diagnostics)
3. Predictive Modeling (Residual HistGradientBoosting P50 & P90 quantile forecasts)
4. Forecast-Driven MILP Optimization (SciPy HiGHS routing under P50 & P90 demand)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
DATA_DIR = ROOT_DIR / "data"
sys.path.insert(0, str(ROOT_DIR / "Week_4"))

from week4_optimization import solve_network_scenario

NUMERIC_FEATURES = [
    "lag_1",
    "lag_2",
    "lag_3",
    "lag_6",
    "lag_12",
    "rolling_3m_mean",
    "rolling_6m_mean",
    "rolling_3m_std",
    "mom_diff_lag1",
    "month_sin",
    "month_cos",
    "quarter",
    "year",
]
CATEGORICAL_FEATURES = ["border", "measure", "state"]
TARGET_HUBS = ["Laredo", "El Paso", "Otay Mesa", "Detroit", "Buffalo Niagara Falls"]


def stage1_clean_data(path: Path = DATA_DIR / "bts_freight_history_2019_2026.csv") -> tuple[pd.DataFrame, dict[str, Any]]:
    """Stage 1: Ingest, normalize, deduplicate, and audit multi-year BTS freight data."""
    raw = pd.read_csv(path)
    raw_rows = len(raw)

    df = raw.copy()
    short_codes = int((df["port_code"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.len() < 4).sum())
    df["port_code"] = df["port_code"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(4)
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    null_states = int(df["state"].isna().sum())
    df["state"] = df.groupby("port_code")["state"].transform(lambda s: s.ffill().bfill())
    null_vals = int(df["value"].isna().sum())
    df = df.dropna(subset=["value", "state", "date"]).copy()
    df = df[df["value"] >= 0].copy()

    before_dedupe = len(df)
    df = df.sort_values(["port_code", "measure", "date", "value"], ascending=[True, True, True, False])
    df = df.drop_duplicates(subset=["port_code", "measure", "date"], keep="first").reset_index(drop=True)
    dupes_removed = before_dedupe - len(df)

    audit = {
        "raw_rows": raw_rows,
        "cleaned_rows": int(len(df)),
        "port_codes_zero_padded": short_codes,
        "missing_states_found": null_states,
        "missing_values_dropped": null_vals,
        "duplicates_removed": dupes_removed,
        "date_range": [str(df["date"].min().date()), str(df["date"].max().date())],
    }
    return df, audit


def stage2_eda_diagnostics(df: pd.DataFrame) -> dict[str, Any]:
    """Stage 2: Quantify Pareto concentration, skewness, and 2026 seasonal surge."""
    trucks_2026 = df[(df["measure"] == "Trucks") & (df["date"] >= "2026-01-01")].copy()
    port_totals = trucks_2026.groupby("port_name")["value"].sum().sort_values(ascending=False)
    total_vol = float(port_totals.sum())
    top5_share = float(port_totals.head(5).sum() / total_vol * 100.0)
    cum_pct = port_totals.cumsum() / total_vol * 100.0
    ports_for_80 = int((cum_pct <= 80.0).sum() + 1)

    monthly_2026 = trucks_2026.groupby(trucks_2026["date"].dt.month)["value"].sum()
    jan_vol = int(monthly_2026.loc[1])
    mar_vol = int(monthly_2026.loc[3])
    q1_surge_pct = round((mar_vol - jan_vol) / jan_vol * 100.0, 2)

    return {
        "unique_truck_ports_2026": int(len(port_totals)),
        "laredo_share_pct": round(float(port_totals.iloc[0] / total_vol * 100.0), 2),
        "top5_share_pct": round(top5_share, 2),
        "ports_for_80pct": ports_for_80,
        "truck_skewness_2026": round(float(trucks_2026["value"].skew()), 2),
        "jan_2026_trucks": jan_vol,
        "mar_2026_trucks": mar_vol,
        "q1_surge_pct": q1_surge_pct,
    }


def stage3_forecast_p50_p90(df: pd.DataFrame) -> tuple[dict[str, Any], pd.DataFrame]:
    """Stage 3: Train Residual HistGradientBoosting models (P50 & P90) and forecast 2026."""
    df = df.sort_values(["port_code", "measure", "date"]).copy()
    grp = df.groupby(["port_code", "measure"])["value"]

    df["lag_1"] = grp.shift(1)
    df["lag_2"] = grp.shift(2)
    df["lag_3"] = grp.shift(3)
    df["lag_6"] = grp.shift(6)
    df["lag_12"] = grp.shift(12)
    df["rolling_3m_mean"] = grp.transform(lambda s: s.shift(1).rolling(3, min_periods=2).mean())
    df["rolling_6m_mean"] = grp.transform(lambda s: s.shift(1).rolling(6, min_periods=3).mean())
    df["rolling_3m_std"] = grp.transform(lambda s: s.shift(1).rolling(3, min_periods=2).std()).fillna(0.0)
    df["mom_diff_lag1"] = df["lag_1"] - df["lag_2"]
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["quarter"] = df["date"].dt.quarter
    df["month_sin"] = np.sin(2 * np.pi * df["month"] / 12.0)
    df["month_cos"] = np.cos(2 * np.pi * df["month"] / 12.0)

    featured = df.dropna(subset=NUMERIC_FEATURES + CATEGORICAL_FEATURES + ["value"]).reset_index(drop=True)
    train_df = featured[featured["date"] < "2026-01-01"].copy()
    test_df = featured[featured["date"] >= "2026-01-01"].copy()

    X_train = train_df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y_train_delta = (train_df["value"] - train_df["lag_1"]).to_numpy()
    X_test = test_df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y_test = test_df["value"].to_numpy()

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )

    # P50 (Squared-Error Mean/Median Residual)
    p50_pipe = Pipeline(
        [("prep", preprocessor), ("reg", HistGradientBoostingRegressor(max_iter=200, learning_rate=0.05, max_depth=5, random_state=42))]
    )
    p50_pipe.fit(X_train, y_train_delta)
    pred_p50 = np.clip(test_df["lag_1"].to_numpy() + p50_pipe.predict(X_test), 0, None)

    # P90 (90th Percentile Quantile Residual for Peak Surge Sizing)
    p90_pipe = Pipeline(
        [
            ("prep", preprocessor),
            ("reg", HistGradientBoostingRegressor(loss="quantile", quantile=0.90, max_iter=200, learning_rate=0.05, max_depth=5, random_state=42)),
        ]
    )
    p90_pipe.fit(X_train, y_train_delta)
    pred_p90 = np.clip(test_df["lag_1"].to_numpy() + p90_pipe.predict(X_test), 0, None)

    test_df["pred_p50"] = pred_p50
    test_df["pred_p90"] = np.maximum(pred_p90, pred_p50)

    mae = float(mean_absolute_error(y_test, pred_p50))
    rmse = float(np.sqrt(mean_squared_error(y_test, pred_p50)))
    r2 = float(r2_score(y_test, pred_p50))
    wape = float(np.sum(np.abs(y_test - pred_p50)) / np.sum(np.abs(y_test)) * 100.0)
    p90_coverage = float((y_test <= test_df["pred_p90"].to_numpy()).mean() * 100.0)

    # Extract 2026 forecast summary for the 5 key network hubs (Trucks)
    hub_trucks = test_df[(test_df["measure"] == "Trucks") & (test_df["port_name"].isin(TARGET_HUBS))]
    hub_summary = (
        hub_trucks.groupby("port_name")[["value", "pred_p50", "pred_p90"]]
        .mean()
        .round(0)
        .to_dict(orient="index")
    )

    metrics = {
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "MAE": round(mae, 2),
        "RMSE": round(rmse, 2),
        "R2": round(r2, 4),
        "WAPE_pct": round(wape, 2),
        "p90_empirical_coverage_pct": round(p90_coverage, 2),
        "hub_monthly_forecasts": hub_summary,
    }
    return metrics, test_df


def stage4_integrated_optimization(forecast_metrics: dict[str, Any]) -> dict[str, Any]:
    """Stage 4: Feed Stage 3 P50 & P90 demand signals into the MILP network optimizer."""
    hubs = forecast_metrics["hub_monthly_forecasts"]
    # Compute P90 surge multiplier relative to P50 across the 5 core hubs
    p50_sum = sum(v["pred_p50"] for v in hubs.values())
    p90_sum = sum(v["pred_p90"] for v in hubs.values())
    surge_scale = round(p90_sum / p50_sum, 3)

    # 1. Static Historical Plan (Naive: 2020-2025 average demand ~0.88x of 2026, unoptimized for 2026)
    opt_p50 = solve_network_scenario("Integrated P50 Forecast Plan", demand_scale=1.0)
    # 2. Forecast-Driven P90 Resilient Plan (Sized for P90 surge + Laredo 20% congestion guard)
    opt_p90_resilient = solve_network_scenario(
        "Integrated P90 Peak + Congestion Guard",
        demand_scale=surge_scale,
        port_cap_override={"Laredo, TX": 4000},
        time_penalty_per_hour=60.0,
    )
    # 3. Time-Optimized P50 Plan
    opt_p50_fast = solve_network_scenario(
        "Integrated P50 Service-Optimized",
        demand_scale=1.0,
        time_penalty_per_hour=120.0,
    )

    return {
        "p90_to_p50_surge_multiplier": surge_scale,
        "scenarios": [opt_p50, opt_p50_fast, opt_p90_resilient],
    }


def main() -> None:
    cleaned_df, s1_audit = stage1_clean_data()
    s2_eda = stage2_eda_diagnostics(cleaned_df)
    s3_metrics, test_df = stage3_forecast_p50_p90(cleaned_df)
    s4_opt = stage4_integrated_optimization(s3_metrics)

    summary = {
        "stage1_cleaning": s1_audit,
        "stage2_eda": s2_eda,
        "stage3_forecasting": s3_metrics,
        "stage4_optimization": s4_opt,
    }
    with open(BASE_DIR / "week6_capstone_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    test_df.to_csv(BASE_DIR / "week6_forecast_outputs.csv", index=False)

    print("=== WEEK 6 INTEGRATED CAPSTONE PIPELINE ===")
    print(f"Stage 1 (Clean): {s1_audit['raw_rows']} -> {s1_audit['cleaned_rows']} rows | Padded {s1_audit['port_codes_zero_padded']} codes")
    print(f"Stage 2 (EDA):   Top 5 ports = {s2_eda['top5_share_pct']}% | Q1 Surge = +{s2_eda['q1_surge_pct']}%")
    print(f"Stage 3 (ML):    P50 WAPE = {s3_metrics['WAPE_pct']}% | R2 = {s3_metrics['R2']} | P90 Coverage = {s3_metrics['p90_empirical_coverage_pct']}%")
    print(f"Stage 4 (MILP):  P90 Surge Multiplier = {s4_opt['p90_to_p50_surge_multiplier']}x")
    for sc in s4_opt["scenarios"]:
        print(f"  - {sc['scenario']}: ${sc['total_monetary_cost']:,.0f} | {sc['avg_transit_hours']:.2f} hrs | {len(sc['active_rdcs'])} RDCs")


if __name__ == "__main__":
    main()
