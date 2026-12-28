"""
Week 4: Supply Chain Network Optimization Visualizations (Matplotlib & Seaborn).

Generates 4 publication-grade charts in Week_4/charts_week4/:
1. Scenario Cost Breakdown (Stacked Bar + Avg Transit Hours)
2. Port Flow Rerouting Under Disruption & Time Priority
3. RDC Utilization & Facility Activation Across Scenarios
4. Demand Scaling Sensitivity Curve (Cost & Transit Time)
"""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from week4_optimization import RDC_CAPACITY, RDCS, PORTS

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "charts_week4"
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


def plot_cost_breakdown(scenarios: list[dict]) -> None:
    names = [s["scenario"].replace(": ", "\n") for s in scenarios]
    fixed = np.array([s["cost_breakdown"]["fixed_rdc"] / 1e6 for s in scenarios])
    port = np.array([s["cost_breakdown"]["port_handling"] / 1e6 for s in scenarios])
    inbound = np.array([s["cost_breakdown"]["inbound_linehaul"] / 1e6 for s in scenarios])
    outbound = np.array([s["cost_breakdown"]["outbound_distribution"] / 1e6 for s in scenarios])
    transit = [s["avg_transit_hours"] for s in scenarios]

    fig, ax = plt.subplots(figsize=(9.2, 4.9))
    x = np.arange(len(names))
    w = 0.48

    ax.bar(x, fixed, w, label="Fixed RDC Lease/Ops", color="#1B365D")
    ax.bar(x, port, w, bottom=fixed, label="Port / Customs Handling", color="#1B7A6E")
    ax.bar(x, inbound, w, bottom=fixed + port, label="Inbound Linehaul", color="#2B5C8F")
    ax.bar(x, outbound, w, bottom=fixed + port + inbound, label="Outbound Distribution", color="#D95F02")

    totals = fixed + port + inbound + outbound
    for i, (tot, hrs) in enumerate(zip(totals, transit)):
        ax.text(i, tot + 0.6, f"${tot:.2f}M\n({hrs:.2f} hrs)", ha="center", va="bottom", fontsize=9, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylabel("Total Monthly Supply Chain Cost ($ Millions)")
    ax.set_ylim(0, totals.max() * 1.18)
    ax.set_title("Monthly Cost Breakdown & Lead-Time Comparison Across Scenarios")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "01_scenario_cost_breakdown.png", bbox_inches="tight")
    plt.close()


def plot_port_rerouting(scenarios: list[dict]) -> None:
    rows = []
    for s in scenarios:
        short_name = s["scenario"].split(":")[0]
        for p in PORTS:
            rows.append({"Scenario": short_name, "Port": p, "Loads": s["port_flows"][p]})
    df = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    sns.barplot(
        data=df,
        x="Port",
        y="Loads",
        hue="Scenario",
        palette=["#2B5C8F", "#D95F02", "#1B9E77"],
        ax=ax,
    )
    ax.set_title("Optimal Border Port Allocations: Baseline vs. Disruption vs. Time-Weighted")
    ax.set_xlabel("U.S. Border Entry Port")
    ax.set_ylabel("Monthly Truckloads Allocated")
    ax.tick_params(axis="x", rotation=15)
    ax.legend(title="Scenario")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "02_port_flow_rerouting.png", bbox_inches="tight")
    plt.close()


def plot_rdc_utilization(scenarios: list[dict]) -> None:
    rows = []
    for s in scenarios:
        short_name = s["scenario"].split(":")[0]
        for rdc in RDCS:
            util = s["rdc_flows"][rdc] / RDC_CAPACITY[rdc] * 100.0
            rows.append({"Scenario": short_name, "RDC": rdc, "Utilization_pct": util})
    df = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(9.0, 4.6))
    sns.barplot(
        data=df,
        y="RDC",
        x="Utilization_pct",
        hue="Scenario",
        palette=["#2B5C8F", "#D95F02", "#1B9E77"],
        ax=ax,
    )
    ax.axvline(100, color="#C53030", linestyle="--", linewidth=1.3, label="Max Capacity (100%)")
    ax.set_xlim(0, 115)
    ax.set_xlabel("RDC Throughput Utilization (% of Capacity)")
    ax.set_ylabel("Regional Distribution Center (RDC)")
    ax.set_title("RDC Activation & Capacity Utilization Across Scenarios")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "03_rdc_utilization_comparison.png", bbox_inches="tight")
    plt.close()


def plot_demand_sensitivity(sensitivity: list[dict]) -> None:
    df = pd.DataFrame(sensitivity)

    fig, ax1 = plt.subplots(figsize=(8.8, 4.5))
    l1 = ax1.plot(df["demand_scale_pct"], df["total_cost"] / 1e6, marker="o", linewidth=2.2, color="#2B5C8F", label="Total Cost ($M)")
    ax1.set_xlabel("Demand Scale (% of Baseline 12,000 Loads/Mo)")
    ax1.set_ylabel("Total Monthly Cost ($ Millions)", color="#2B5C8F")

    ax2 = ax1.twinx()
    l2 = ax2.plot(df["demand_scale_pct"], df["avg_transit_hours"], marker="s", linestyle="--", linewidth=2.0, color="#D95F02", label="Avg Transit (hrs)")
    ax2.set_ylabel("Average Transit Time (Hours)", color="#D95F02")
    ax2.grid(False)

    for _, row in df.iterrows():
        ax1.annotate(
            f"{int(row['active_rdc_count'])} RDCs",
            (row["demand_scale_pct"], row["total_cost"] / 1e6),
            textcoords="offset points",
            xytext=(0, 8),
            ha="center",
            fontsize=8,
            color="#1B365D",
        )

    lines = l1 + l2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc="upper left")
    ax1.set_title("Network Sensitivity: Total Cost & Transit Time vs. Demand Scaling")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "04_demand_sensitivity_curve.png", bbox_inches="tight")
    plt.close()


def main() -> None:
    with open(BASE_DIR / "week4_optimization_results.json", encoding="utf-8") as f:
        data = json.load(f)
    plot_cost_breakdown(data["scenarios"])
    plot_port_rerouting(data["scenarios"])
    plot_rdc_utilization(data["scenarios"])
    plot_demand_sensitivity(data["demand_sensitivity"])
    print(f"Generated 4 Week 4 charts in {OUT_DIR}/.")


if __name__ == "__main__":
    main()
