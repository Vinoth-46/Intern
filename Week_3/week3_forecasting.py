"""
Week 3: Predictive Modeling for Logistics Freight Demand Forecasting.

Uses historical U.S. DOT BTS Border Crossing freight data (2019-2026) to engineer
leakage-free lag, rolling, and cyclical seasonal features, then trains and evaluates
multiple scikit-learn regression models on a strict temporal 2026 holdout split.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"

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


def load_and_prepare_series(
    path: str | Path = DATA_DIR / "bts_freight_history_2019_2026.csv",
) -> pd.DataFrame:
    """Load multi-year BTS freight data, normalize keys, and sort chronologically."""
    df = pd.read_csv(path)
    df["port_code"] = (
        df["port_code"].astype(str).str.strip().str.replace(r"\.0$", "", regex=True).str.zfill(4)
    )
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value", "state", "date"]).copy()
    df = df[df["value"] >= 0].copy()

    # Deduplicate on natural series key
    df = df.sort_values(["port_code", "measure", "date", "value"], ascending=[True, True, True, False])
    df = df.drop_duplicates(subset=["port_code", "measure", "date"], keep="first").reset_index(drop=True)
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Build leakage-free lag, rolling, and cyclical calendar features per (port_code, measure)."""
    df = df.sort_values(["port_code", "measure", "date"]).copy()
    grp = df.groupby(["port_code", "measure"])["value"]

    df["lag_1"] = grp.shift(1)
    df["lag_2"] = grp.shift(2)
    df["lag_3"] = grp.shift(3)
    df["lag_6"] = grp.shift(6)
    df["lag_12"] = grp.shift(12)

    # Strictly causal rolling statistics (computed on shift(1) so current month is excluded)
    df["rolling_3m_mean"] = grp.transform(lambda s: s.shift(1).rolling(3, min_periods=2).mean())
    df["rolling_6m_mean"] = grp.transform(lambda s: s.shift(1).rolling(6, min_periods=3).mean())
    df["rolling_3m_std"] = grp.transform(lambda s: s.shift(1).rolling(3, min_periods=2).std()).fillna(0.0)
    df["mom_diff_lag1"] = df["lag_1"] - df["lag_2"]

    # Calendar & cyclical encoding
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["quarter"] = df["date"].dt.quarter
    df["month_sin"] = np.sin(2 * np.pi * df["month"] / 12.0)
    df["month_cos"] = np.cos(2 * np.pi * df["month"] / 12.0)

    required = NUMERIC_FEATURES + CATEGORICAL_FEATURES + ["value"]
    featured = df.dropna(subset=required).reset_index(drop=True)
    return featured


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    """Compute regression and logistics demand accuracy metrics."""
    y_pred_clipped = np.clip(y_pred, 0, None)
    mae = float(mean_absolute_error(y_true, y_pred_clipped))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred_clipped)))
    r2 = float(r2_score(y_true, y_pred_clipped))
    wape = float(np.sum(np.abs(y_true - y_pred_clipped)) / np.sum(np.abs(y_true)) * 100.0)
    return {
        "MAE": round(mae, 2),
        "RMSE": round(rmse, 2),
        "R2": round(r2, 4),
        "WAPE_pct": round(wape, 2),
    }


def train_and_evaluate(
    featured_df: pd.DataFrame,
    split_date: str = "2026-01-01",
) -> tuple[dict[str, Any], pd.DataFrame]:
    """Split temporally at split_date, train 4 ML models + persistence baseline, and evaluate."""
    train_df = featured_df[featured_df["date"] < split_date].copy()
    test_df = featured_df[featured_df["date"] >= split_date].copy()

    X_train = train_df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y_train = train_df["value"].to_numpy()
    X_test = test_df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y_test = test_df["value"].to_numpy()

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )

    models: dict[str, Pipeline] = {
        "Ridge Regression": Pipeline([("prep", preprocessor), ("reg", Ridge(alpha=10.0))]),
        "Decision Tree": Pipeline(
            [("prep", preprocessor), ("reg", DecisionTreeRegressor(max_depth=10, min_samples_leaf=5, random_state=42))]
        ),
        "Random Forest": Pipeline(
            [
                ("prep", preprocessor),
                ("reg", RandomForestRegressor(n_estimators=200, max_depth=14, min_samples_leaf=3, n_jobs=-1, random_state=42)),
            ]
        ),
        "Gradient Boosting": Pipeline(
            [
                ("prep", preprocessor),
                (
                    "reg",
                    GradientBoostingRegressor(
                        n_estimators=200, learning_rate=0.06, max_depth=5, subsample=0.85, random_state=42
                    ),
                ),
            ]
        ),
    }

    # 1. Persistence Baseline (y_hat = lag_1)
    results: dict[str, dict[str, float]] = {
        "Persistence Baseline (lag_1)": compute_metrics(y_test, test_df["lag_1"].to_numpy())
    }
    test_df["pred_Baseline"] = np.clip(test_df["lag_1"].to_numpy(), 0, None)

    feature_importances: list[dict[str, Any]] = []
    best_model_name = ""
    best_wape = float("inf")

    for name, pipe in models.items():
        pipe.fit(X_train, y_train)
        preds = np.clip(pipe.predict(X_test), 0, None)
        metrics = compute_metrics(y_test, preds)
        results[name] = metrics

        col_key = "pred_" + name.replace(" ", "_")
        test_df[col_key] = preds

        if metrics["WAPE_pct"] < best_wape:
            best_wape = metrics["WAPE_pct"]
            best_model_name = name

    # 2. Residual / Delta Forecasting: HistGradientBoosting predicting (value - lag_1)
    # Eliminates scale bias across small rural crossings and mega-ports (Laredo, Detroit)
    hgb_pipe = Pipeline(
        [
            ("prep", preprocessor),
            (
                "reg",
                HistGradientBoostingRegressor(
                    max_iter=200, learning_rate=0.05, max_depth=5, random_state=42
                ),
            ),
        ]
    )
    y_train_delta = y_train - train_df["lag_1"].to_numpy()
    hgb_pipe.fit(X_train, y_train_delta)
    hgb_preds = np.clip(test_df["lag_1"].to_numpy() + hgb_pipe.predict(X_test), 0, None)
    hgb_metrics = compute_metrics(y_test, hgb_preds)
    results["Residual Gradient Boosting (Delta)"] = hgb_metrics
    test_df["pred_Residual_Gradient_Boosting"] = hgb_preds
    if hgb_metrics["WAPE_pct"] < best_wape:
        best_wape = hgb_metrics["WAPE_pct"]
        best_model_name = "Residual Gradient Boosting (Delta)"

    # Extract feature importances from Gradient Boosting (or Random Forest)
    gb_pipe = models["Gradient Boosting"]
    feat_names = gb_pipe.named_steps["prep"].get_feature_names_out()
    importances = gb_pipe.named_steps["reg"].feature_importances_
    top_idx = np.argsort(importances)[::-1][:12]
    for i in top_idx:
        clean_name = feat_names[i].replace("num__", "").replace("cat__", "")
        feature_importances.append({"feature": clean_name, "importance": round(float(importances[i]), 4)})

    summary: dict[str, Any] = {
        "train_rows": int(len(train_df)),
        "test_rows": int(len(test_df)),
        "train_date_range": [str(train_df["date"].min().date()), str(train_df["date"].max().date())],
        "test_date_range": [str(test_df["date"].min().date()), str(test_df["date"].max().date())],
        "unique_ports_test": int(test_df["port_code"].nunique()),
        "best_model": best_model_name,
        "model_metrics": results,
        "top_feature_importances_gb": feature_importances,
    }
    return summary, test_df


def main() -> None:
    raw_df = load_and_prepare_series()
    featured_df = engineer_features(raw_df)
    summary, test_preds = train_and_evaluate(featured_df)

    with open(BASE_DIR / "week3_model_results.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    test_preds.to_csv(BASE_DIR / "week3_test_predictions.csv", index=False)

    print("=== WEEK 3 DEMAND FORECASTING RESULTS (2026 HOLDOUT) ===")
    print(f"Train rows: {summary['train_rows']} | Test rows: {summary['test_rows']}")
    print(f"Best model (by WAPE): {summary['best_model']}\n")
    for model, m in summary["model_metrics"].items():
        print(f"  {model:30s} | MAE={m['MAE']:8.2f} | RMSE={m['RMSE']:9.2f} | R2={m['R2']:.4f} | WAPE={m['WAPE_pct']:.2f}%")
    print("\nTop 5 Features (Gradient Boosting):")
    for fi in summary["top_feature_importances_gb"][:5]:
        print(f"  {fi['feature']}: {fi['importance']:.4f}")


if __name__ == "__main__":
    main()
