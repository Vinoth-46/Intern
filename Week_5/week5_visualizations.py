"""
Week 5: Simulation & Scenario Analysis Visualizations (Matplotlib & Seaborn).

Generates 4 publication-grade charts in Week_5/charts_week5/:
1. Daily On-Hand Inventory Trajectory (180-day sample trace)
2. Total Annual Cost Distribution (Seaborn KDE across 500 replications)
3. Service Fill Rate (%) Distribution (Boxplot across 500 replications)
4. Mean Annual Cost Components Breakdown (Stacked Bar)
"""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "charts_week5"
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

PALETTE = {
    "S1: Baseline Lean Policy": "#2B5C8F",
    "S2: Border Congestion Stress": "#D95F02",
    "S3: Safety-Stock Buffer": "#7570B3",
    "S4: Dual-Port Diversification": "#1B9E77",
}


def plot_inventory_traces(traces: dict[str, list[float]]) -> None:
    fig, ax = plt.subplots(figsize=(10.5, 4.6))
    days = np.arange(1, 181)
    for name in [
        "S2: Border Congestion Stress",
        "S3: Safety-Stock Buffer",
        "S4: Dual-Port Diversification",
    ]:
        ax.plot(days, traces[name][:180], linewidth=1.7, label=name, color=PALETTE[name], alpha=0.9)

    ax.axhline(0, color="#C53030", linestyle="--", linewidth=1.2, label="Stockout Threshold (0 Loads)")
    ax.set_title("Sample 180-Day On-Hand Inventory Trajectory (Replication #1)")
    ax.set_xlabel("Simulation Day")
    ax.set_ylabel("On-Hand Inventory (Truckloads)")
    ax.legend(loc="upper right", fontsize=8.5)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "01_daily_inventory_traces.png", bbox_inches="tight")
    plt.close()


def plot_cost_distribution(rep_df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9.8, 4.8))
    for name, grp in rep_df.groupby("scenario", sort=False):
        sns.kdeplot(
            grp["total_cost"] / 1e6,
            fill=True,
            alpha=0.28,
            linewidth=2.0,
            label=name,
            color=PALETTE[name],
            ax=ax,
        )
    ax.set_title("Total Annual Logistics Cost Distribution Across 500 Monte Carlo Replications")
    ax.set_xlabel("Total Annual Cost ($ Millions)")
    ax.set_ylabel("Probability Density")
    ax.legend(title="Scenario", loc="upper right", fontsize=8.5)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "02_total_cost_distribution_kde.png", bbox_inches="tight")
    plt.close()


def plot_fill_rate_boxplot(rep_df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    order = list(PALETTE.keys())
    sns.boxplot(
        data=rep_df,
        x="scenario",
        y="fill_rate_pct",
        order=order,
        hue="scenario",
        palette=PALETTE,
        legend=False,
        fliersize=2.5,
        ax=ax,
    )
    ax.axhline(95.0, color="#C53030", linestyle="--", linewidth=1.3, label="Target SLA (95% Fill Rate)")
    ax.set_title("Cycle Fill Rate (%) Distribution Across 500 Replications")
    ax.set_xlabel("Operational Scenario")
    ax.set_ylabel("Annual Fill Rate (%)")
    ax.tick_params(axis="x", rotation=14)
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "03_fill_rate_boxplot.png", bbox_inches="tight")
    plt.close()


def plot_cost_components(summaries: list[dict]) -> None:
    names = [s["scenario"].replace(": ", "\n") for s in summaries]
    holding = np.array([s["mean_holding_cost"] / 1e6 for s in summaries])
    stockout = np.array([s["mean_stockout_cost"] / 1e6 for s in summaries])
    order = np.array([s["mean_order_cost"] / 1e6 for s in summaries])

    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    x = np.arange(len(names))
    w = 0.5
    ax.bar(x, holding, w, label="Inventory Holding Cost", color="#2B5C8F")
    ax.bar(x, stockout, w, bottom=holding, label="Stockout / Expedite Penalty", color="#D95F02")
    ax.bar(x, order, w, bottom=holding + stockout, label="Fixed Order Cost", color="#1B9E77")

    totals = holding + stockout + order
    for i, tot in enumerate(totals):
        ax.text(i, tot + 0.18, f"${tot:.2f}M", ha="center", va="bottom", fontsize=9.5, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylabel("Mean Annual Cost ($ Millions)")
    ax.set_ylim(0, totals.max() * 1.16)
    ax.set_title("Mean Annual Cost Breakdown: Holding vs. Stockout Penalty")
    ax.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "04_cost_components_stacked.png", bbox_inches="tight")
    plt.close()


def main() -> None:
    with open(BASE_DIR / "week5_simulation_summary.json", encoding="utf-8") as f:
        data = json.load(f)
    rep_df = pd.read_csv(BASE_DIR / "week5_simulation_replications.csv")

    plot_inventory_traces(data["sample_traces"])
    plot_cost_distribution(rep_df)
    plot_fill_rate_boxplot(rep_df)
    plot_cost_components(data["summaries"])
    print(f"Generated 4 Week 5 charts in {OUT_DIR}/.")


if __name__ == "__main__":
    main()
