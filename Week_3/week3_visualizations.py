"""
Week 3: Predictive Modeling Visualizations (Matplotlib & Seaborn).

Generates 5 publication-grade charts in Week_3/charts_week3/ comparing
forecasting models, actual vs. predicted demand, residuals, and feature importances.
"""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "charts_week3"
OUT_DIR.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams.update(
    {
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "figure.dpi": 200,
    }
)


def plot_model_comparison(results: dict) -> None:
    metrics = results["model_metrics"]
    df_m = pd.DataFrame(metrics).T.reset_index().rename(columns={"index": "Model"})
    df_m = df_m.sort_values("WAPE_pct", ascending=True)

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4))
    colors = ["#1B9E77" if "Residual" in m or "Baseline" in m else "#2B5C8F" for m in df_m["Model"]]

    axes[0].barh(df_m["Model"], df_m["WAPE_pct"], color=colors)
    axes[0].invert_yaxis()
    axes[0].set_xlabel("WAPE (%) — Lower is Better")
    axes[0].set_title("Weighted Absolute Percentage Error (WAPE)")
    for idx, val in enumerate(df_m["WAPE_pct"]):
        axes[0].text(val + 0.1, idx, f"{val:.2f}%", va="center", fontsize=9)
    axes[0].set_xlim(0, df_m["WAPE_pct"].max() * 1.18)

    axes[1].barh(df_m["Model"], df_m["RMSE"], color=colors)
    axes[1].invert_yaxis()
    axes[1].set_xlabel("RMSE (Monthly Crossings) — Lower is Better")
    axes[1].set_title("Root Mean Squared Error (RMSE)")
    for idx, val in enumerate(df_m["RMSE"]):
        axes[1].text(val + 25, idx, f"{val:,.0f}", va="center", fontsize=9)
    axes[1].set_xlim(0, df_m["RMSE"].max() * 1.18)

    fig.suptitle("Model Performance Comparison on 2026 Freight Holdout Set (n = 1,283)", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "01_model_comparison_metrics.png", bbox_inches="tight")
    plt.close()


def plot_actual_vs_predicted(preds_df: pd.DataFrame) -> None:
    sub = preds_df[(preds_df["value"] > 0) & (preds_df["pred_Residual_Gradient_Boosting"] > 0)].copy()

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    for ax, col, title, color in [
        (axes[0], "pred_Residual_Gradient_Boosting", "Residual Gradient Boosting (R2 = 0.9960)", "#1B9E77"),
        (axes[1], "pred_Random_Forest", "Random Forest (R2 = 0.9943)", "#2B5C8F"),
    ]:
        ax.scatter(sub["value"], sub[col], alpha=0.45, s=22, color=color, edgecolors="none")
        lims = [1, max(sub["value"].max(), sub[col].max()) * 1.2]
        ax.plot(lims, lims, "r--", linewidth=1.5, label="Perfect Forecast (y = x)")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(lims)
        ax.set_ylim(lims)
        ax.set_title(title)
        ax.set_xlabel("Actual Monthly Crossings (Log Scale)")
        ax.set_ylabel("Predicted Monthly Crossings (Log Scale)")
        ax.legend(loc="upper left")

    fig.suptitle("Actual vs. Predicted Freight Demand Across All Ports (Jan–Oct 2026)", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "02_actual_vs_predicted_scatter.png", bbox_inches="tight")
    plt.close()


def plot_top_ports_timeseries(preds_df: pd.DataFrame) -> None:
    trucks = preds_df[preds_df["measure"] == "Trucks"].copy()
    trucks["date"] = pd.to_datetime(trucks["date"])
    top4 = (
        trucks.groupby("port_name")["value"]
        .sum()
        .sort_values(ascending=False)
        .head(4)
        .index.tolist()
    )

    fig, axes = plt.subplots(2, 2, figsize=(11.5, 6.8), sharex=True)
    axes_flat = axes.flatten()

    for ax, port in zip(axes_flat, top4):
        sub = trucks[trucks["port_name"] == port].sort_values("date")
        ax.plot(sub["date"], sub["value"] / 1000.0, marker="o", linewidth=2.2, color="#1A202C", label="Actual")
        ax.plot(sub["date"], sub["pred_Residual_Gradient_Boosting"] / 1000.0, marker="s", linestyle="--", linewidth=1.9, color="#1B9E77", label="Residual GB")
        ax.plot(sub["date"], sub["pred_Random_Forest"] / 1000.0, marker="^", linestyle=":", linewidth=1.8, color="#D95F02", label="Random Forest")
        ax.set_title(f"{port} — 2026 Truck Demand Forecast")
        ax.set_ylabel("Monthly Trucks (Thousands)")
        ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}k"))
        ax.tick_params(axis="x", rotation=25)
        ax.legend(fontsize=8, loc="best")

    fig.suptitle("2026 Holdout Forecast vs. Actuals for Top 4 U.S. Truck Hubs", fontsize=13, fontweight="bold", y=1.01)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "03_top_ports_2026_forecast_timeseries.png", bbox_inches="tight")
    plt.close()


def plot_residuals(preds_df: pd.DataFrame) -> None:
    resid = preds_df["value"] - preds_df["pred_Residual_Gradient_Boosting"]

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3))
    sns.histplot(resid, bins=50, kde=True, color="#2B5C8F", ax=axes[0])
    axes[0].axvline(0, color="#D95F02", linestyle="--", linewidth=1.6)
    axes[0].set_xlim(-6000, 6000)
    axes[0].set_title("Residual Error Distribution (Zoomed ±6,000)")
    axes[0].set_xlabel("Forecast Error (Actual − Predicted)")
    axes[0].set_ylabel("Frequency")

    axes[1].scatter(preds_df["pred_Residual_Gradient_Boosting"] / 1000.0, resid / 1000.0, alpha=0.45, s=20, color="#1B9E77")
    axes[1].axhline(0, color="#D95F02", linestyle="--", linewidth=1.6)
    axes[1].set_title("Residuals vs. Predicted Volume")
    axes[1].set_xlabel("Predicted Monthly Crossings (Thousands)")
    axes[1].set_ylabel("Residual Error (Thousands)")

    fig.suptitle("Residual Diagnostics — Residual Gradient Boosting Model", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "04_residual_error_distribution.png", bbox_inches="tight")
    plt.close()


def plot_feature_importance(results: dict) -> None:
    fi = pd.DataFrame(results["top_feature_importances_gb"]).head(10).sort_values("importance", ascending=True)

    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    bars = ax.barh(fi["feature"], fi["importance"], color="#2B5C8F")
    ax.set_xlabel("Relative Feature Importance (Gain)")
    ax.set_title("Top 10 Engineered Features Driving Freight Demand Forecasts")
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.008, bar.get_y() + bar.get_height() / 2, f"{w:.3f}", va="center", fontsize=8.5)
    ax.set_xlim(0, fi["importance"].max() * 1.15)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "05_feature_importance_ranking.png", bbox_inches="tight")
    plt.close()


def main() -> None:
    with open(BASE_DIR / "week3_model_results.json", encoding="utf-8") as f:
        results = json.load(f)
    preds_df = pd.read_csv(BASE_DIR / "week3_test_predictions.csv")

    plot_model_comparison(results)
    plot_actual_vs_predicted(preds_df)
    plot_top_ports_timeseries(preds_df)
    plot_residuals(preds_df)
    plot_feature_importance(results)
    print(f"Generated 5 Week 3 charts in {OUT_DIR}/.")


if __name__ == "__main__":
    main()
