"""
Week 6 Capstone: Integrated Visualizations (Stages 2, 3, and 4).

Generates 4 publication-grade charts in Week_6/charts_week6/:
1. Stage 2: Top 10 Truck Ports Pareto Concentration (2026)
2. Stage 3: P50 Forecast & P90 Surge Band vs. Actuals (Laredo & Detroit)
3. Stage 4: Forecast-Driven MILP Cost vs. Transit Time Trade-Off
4. Stage 4: Border Port Allocations Across P50 and P90 Plans
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
sys.path.insert(0, str(ROOT_DIR / "Week_4"))
from week4_optimization import PORTS

OUT_DIR = BASE_DIR / "charts_week6"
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


def plot_stage2_pareto(forecast_df: pd.DataFrame) -> None:
    trucks = forecast_df[forecast_df["measure"] == "Trucks"]
    port_vol = trucks.groupby("port_name")["value"].sum().sort_values(ascending=False)
    top10 = port_vol.head(10)
    cum_pct = (port_vol.cumsum() / port_vol.sum() * 100.0).head(10)

    fig, ax1 = plt.subplots(figsize=(9.5, 4.6))
    ax1.bar(top10.index, top10.values / 1e6, color="#2B5C8F", alpha=0.88, label="Truck Crossings (M)")
    ax1.set_ylabel("2026 Truck Crossings (Millions)", color="#2B5C8F")
    ax1.tick_params(axis="x", rotation=30)
    for lbl in ax1.get_xticklabels():
        lbl.set_horizontalalignment("right")

    ax2 = ax1.twinx()
    ax2.plot(top10.index, cum_pct.values, color="#D95F02", marker="o", linewidth=2.2, label="Cumulative Share (%)")
    ax2.axhline(80, color="#1B9E77", linestyle="--", linewidth=1.4, label="80% Threshold")
    ax2.set_ylabel("Cumulative Share (%)", color="#D95F02")
    ax2.set_ylim(0, 105)
    ax2.grid(False)

    ax1.set_title("Stage 2 EDA: Top 10 U.S. Truck Hubs Account for 75%+ of Border Freight")
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="center right")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "01_eda_pareto_2026_hubs.png", bbox_inches="tight")
    plt.close()


def plot_stage3_p50_p90(forecast_df: pd.DataFrame) -> None:
    trucks = forecast_df[forecast_df["measure"] == "Trucks"].copy()
    trucks["date"] = pd.to_datetime(trucks["date"])

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5), sharex=True)
    for ax, port in zip(axes, ["Laredo", "Detroit"]):
        sub = trucks[trucks["port_name"] == port].sort_values("date")
        ax.plot(sub["date"], sub["value"] / 1000.0, marker="o", color="#1A202C", linewidth=2.1, label="Actual")
        ax.plot(sub["date"], sub["pred_p50"] / 1000.0, marker="s", linestyle="--", color="#1B9E77", linewidth=1.9, label="P50 Forecast")
        ax.fill_between(
            sub["date"],
            sub["pred_p50"] / 1000.0,
            sub["pred_p90"] / 1000.0,
            color="#1B9E77",
            alpha=0.22,
            label="P50–P90 Surge Band",
        )
        ax.set_title(f"{port} — 2026 Actual vs. P50/P90 Forecast")
        ax.set_ylabel("Monthly Trucks (Thousands)")
        ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}k"))
        ax.tick_params(axis="x", rotation=25)
        ax.legend(fontsize=8.5, loc="lower right")

    fig.suptitle("Stage 3 Predictive Modeling: P50 Forecasts & P90 Surge Intervals (91.5% Empirical Coverage)", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "02_p50_p90_forecast_band_laredo_detroit.png", bbox_inches="tight")
    plt.close()


def plot_stage4_tradeoff(scenarios: list[dict]) -> None:
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    colors = ["#2B5C8F", "#1B9E77", "#D95F02"]
    for sc, col in zip(scenarios, colors):
        x = sc["avg_transit_hours"]
        y = sc["total_monetary_cost"] / 1e6
        ax.scatter(x, y, s=220, color=col, edgecolors="#1A202C", linewidth=1.2, zorder=4)
        ax.annotate(
            f"{sc['scenario']}\n(${y:.2f}M | {x:.2f} hrs | {len(sc['active_rdcs'])} RDCs)",
            (x, y),
            textcoords="offset points",
            xytext=(10, -4 if "Service" in sc["scenario"] else 8),
            fontsize=8.5,
            fontweight="bold",
        )
    ax.set_xlabel("Average Network Transit Time (Hours) — Lower is Faster")
    ax.set_ylabel("Total Monthly Supply Chain Cost ($ Millions)")
    ax.set_xlim(11.8, 16.5)
    ax.set_ylim(32.5, 35.6)
    ax.set_title("Stage 4 Optimization: Cost vs. Speed Trade-Off Across Integrated Plans")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "03_integrated_milp_cost_vs_transit.png", bbox_inches="tight")
    plt.close()


def plot_stage4_port_allocations(scenarios: list[dict]) -> None:
    rows = []
    for sc in scenarios:
        for p in PORTS:
            rows.append({"Plan": sc["scenario"], "Port": p, "Loads": sc["port_flows"][p]})
    df = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(9.5, 4.7))
    sns.barplot(data=df, x="Port", y="Loads", hue="Plan", palette=["#2B5C8F", "#1B9E77", "#D95F02"], ax=ax)
    ax.set_title("Stage 4 Optimization: Border Port Allocations Under P50 vs. P90 Resilient Plans")
    ax.set_xlabel("U.S. Border Entry Port")
    ax.set_ylabel("Monthly Truckloads Allocated")
    ax.tick_params(axis="x", rotation=15)
    ax.legend(title="Integrated Plan", fontsize=8.5)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "04_port_allocation_p50_vs_p90.png", bbox_inches="tight")
    plt.close()


def main() -> None:
    with open(BASE_DIR / "week6_capstone_summary.json", encoding="utf-8") as f:
        summary = json.load(f)
    forecast_df = pd.read_csv(BASE_DIR / "week6_forecast_outputs.csv")

    plot_stage2_pareto(forecast_df)
    plot_stage3_p50_p90(forecast_df)
    plot_stage4_tradeoff(summary["stage4_optimization"]["scenarios"])
    plot_stage4_port_allocations(summary["stage4_optimization"]["scenarios"])
    print(f"Generated 4 Week 6 charts in {OUT_DIR}/.")


if __name__ == "__main__":
    main()
