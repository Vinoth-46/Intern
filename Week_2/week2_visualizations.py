"""
Week 2: Exploratory Data Analysis Visualizations (Matplotlib & Seaborn).

Generates six publication-grade charts in charts_week2/ covering:
1. Distribution & Skewness (Histogram + KDE, linear vs log10)
2. State-level Freight Spread (Boxplot + Stripplot)
3. Hub Concentration (Dual-axis Pareto Chart)
4. Monthly Seasonality by Border (Line Plot)
5. Port-level Modal Correlations (Seaborn Heatmap)
6. Multi-modal Congestion Relationship (Annotated Scatter Plot)
"""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
OUT_DIR = BASE_DIR / "charts_week2"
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


def plot_distribution_hist_kde(df: pd.DataFrame) -> None:
    trucks = df[df["measure"] == "Trucks"]["value"].astype(float)
    log_trucks = np.log10(trucks)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3))

    sns.histplot(trucks / 1000.0, bins=35, kde=True, color="#2B5C8F", ax=axes[0])
    axes[0].axvline(trucks.mean() / 1000.0, color="#D95F02", linestyle="--", linewidth=1.8, label=f"Mean: {trucks.mean():,.0f}")
    axes[0].axvline(trucks.median() / 1000.0, color="#1B9E77", linestyle="-", linewidth=1.8, label=f"Median: {trucks.median():,.0f}")
    axes[0].set_title(f"Raw Truck Crossings (Skew = {trucks.skew():.2f})")
    axes[0].set_xlabel("Monthly Truck Crossings (Thousands)")
    axes[0].set_ylabel("Port-Month Frequency")
    axes[0].legend()

    sns.histplot(log_trucks, bins=25, kde=True, color="#1B9E77", ax=axes[1])
    axes[1].axvline(np.log10(trucks.mean()), color="#D95F02", linestyle="--", linewidth=1.8, label="Log10(Mean)")
    axes[1].axvline(np.log10(trucks.median()), color="#2B5C8F", linestyle="-", linewidth=1.8, label="Log10(Median)")
    axes[1].set_title("Log10-Transformed Truck Crossings")
    axes[1].set_xlabel("log10(Monthly Truck Crossings)")
    axes[1].set_ylabel("Port-Month Frequency")
    axes[1].legend()

    fig.suptitle("Distribution of Monthly Truck Crossings: Linear vs. Log-Transformed", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "01_truck_distribution_hist_kde.png", bbox_inches="tight")
    plt.close()


def plot_state_freight_boxplot(df: pd.DataFrame) -> None:
    trucks = df[df["measure"] == "Trucks"].copy()
    top_states = (
        trucks.groupby("state")["value"]
        .sum()
        .sort_values(ascending=False)
        .head(8)
        .index.tolist()
    )
    sub = trucks[trucks["state"].isin(top_states)].copy()

    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    sns.boxplot(
        data=sub,
        x="state",
        y="value",
        order=top_states,
        hue="border",
        dodge=False,
        palette={"US-Mexico Border": "#D95F02", "US-Canada Border": "#2B5C8F"},
        fliersize=0,
        ax=ax,
    )
    sns.stripplot(
        data=sub,
        x="state",
        y="value",
        order=top_states,
        color="#222222",
        alpha=0.35,
        size=3.2,
        jitter=True,
        ax=ax,
    )
    ax.set_yscale("log")
    ax.set_title("Monthly Truck Crossing Spread Across Top 8 Freight States (Log Scale)")
    ax.set_xlabel("U.S. Border State (Ordered by Total Freight Volume)")
    ax.set_ylabel("Monthly Truck Crossings (Log Scale)")
    ax.tick_params(axis="x", rotation=20)
    ax.legend(title="Border Corridor", loc="lower left")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "02_state_freight_boxplot_strip.png", bbox_inches="tight")
    plt.close()


def plot_pareto_concentration(df: pd.DataFrame) -> None:
    trucks = df[df["measure"] == "Trucks"]
    port_vol = (
        trucks.groupby("port_name")["value"]
        .sum()
        .sort_values(ascending=False)
    )
    cum_pct = port_vol.cumsum() / port_vol.sum() * 100.0
    top15 = port_vol.head(15)
    top15_cum = cum_pct.head(15)

    fig, ax1 = plt.subplots(figsize=(10, 4.8))
    bars = ax1.bar(top15.index, top15.values / 1e6, color="#2B5C8F", alpha=0.88, label="Truck Crossings (M)")
    ax1.set_ylabel("Total Truck Crossings (Millions, Jan–Oct 2026)", color="#2B5C8F")
    ax1.tick_params(axis="x", rotation=35)
    for lbl in ax1.get_xticklabels():
        lbl.set_horizontalalignment("right")

    ax2 = ax1.twinx()
    ax2.plot(top15.index, top15_cum.values, color="#D95F02", marker="o", linewidth=2.2, label="Cumulative Share (%)")
    ax2.axhline(80, color="#1B9E77", linestyle="--", linewidth=1.5, label="80% Pareto Threshold (13 Ports)")
    ax2.set_ylabel("Cumulative Share of U.S. Truck Volume (%)", color="#D95F02")
    ax2.set_ylim(0, 105)
    ax2.grid(False)

    ax1.set_title("Pareto Concentration: Top 15 U.S. Border Ports by Truck Volume")
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="center right")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "03_pareto_truck_concentration.png", bbox_inches="tight")
    plt.close()


def plot_monthly_seasonality(df: pd.DataFrame) -> None:
    freight = df[df["transport_category"] == "Freight"].copy()
    monthly = (
        freight.groupby(["month", "border", "measure"])["value"]
        .sum()
        .reset_index()
    )

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3), sharex=True)
    palette = {"US-Mexico Border": "#D95F02", "US-Canada Border": "#2B5C8F"}

    for ax, measure, title in [
        (axes[0], "Trucks", "Monthly Truck Crossings by Border"),
        (axes[1], "Trains", "Monthly Train Crossings by Border"),
    ]:
        sub = monthly[monthly["measure"] == measure]
        sns.lineplot(
            data=sub,
            x="month",
            y="value",
            hue="border",
            style="border",
            markers=True,
            dashes=False,
            linewidth=2.2,
            palette=palette,
            ax=ax,
        )
        ax.set_title(title)
        ax.set_xlabel("Month (2026)")
        ax.set_xticks(range(1, 11))
        ax.set_ylabel("Total Crossings")
        ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
        ax.legend(title="Corridor")

    fig.suptitle("Seasonal Freight Trends Across U.S. Land Borders (Jan–Oct 2026)", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "04_monthly_freight_seasonality.png", bbox_inches="tight")
    plt.close()


def plot_modal_correlation_heatmap(df: pd.DataFrame) -> None:
    port_pivot = (
        df.groupby(["port_code", "measure"])["value"]
        .mean()
        .unstack(fill_value=0)
    )
    corr = port_pivot.corr()

    fig, ax = plt.subplots(figsize=(8.5, 6.5))
    sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-0.2,
        vmax=1.0,
        linewidths=0.5,
        square=True,
        ax=ax,
    )
    ax.set_title("Port-Level Modal Correlation Matrix (Mean Monthly Volume)")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "05_modal_correlation_heatmap.png", bbox_inches="tight")
    plt.close()


def plot_trucks_vs_vehicles_scatter(df: pd.DataFrame) -> None:
    port_meta = df[["port_code", "port_name", "border"]].drop_duplicates("port_code")
    piv = (
        df.groupby(["port_code", "measure"])["value"]
        .mean()
        .unstack(fill_value=0)
        .reset_index()
        .merge(port_meta, on="port_code", how="left")
    )
    sub = piv[(piv["Trucks"] > 0) & (piv["Personal Vehicles"] > 0)].copy()

    fig, ax = plt.subplots(figsize=(9, 5.2))
    sns.scatterplot(
        data=sub,
        x="Personal Vehicles",
        y="Trucks",
        hue="border",
        size="Trains",
        sizes=(30, 350),
        alpha=0.78,
        palette={"US-Mexico Border": "#D95F02", "US-Canada Border": "#2B5C8F"},
        ax=ax,
    )
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Port Congestion Profile: Mean Monthly Trucks vs. Personal Vehicles (Sized by Trains)")
    ax.set_xlabel("Mean Monthly Personal Vehicles (Log Scale)")
    ax.set_ylabel("Mean Monthly Trucks (Log Scale)")

    # Annotate top 5 truck ports
    top_hubs = sub.sort_values("Trucks", ascending=False).head(5)
    for _, row in top_hubs.iterrows():
        ax.annotate(
            row["port_name"],
            (row["Personal Vehicles"], row["Trucks"]),
            textcoords="offset points",
            xytext=(6, 4),
            fontsize=8.5,
            fontweight="bold",
            color="#222222",
        )

    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", borderaxespad=0)
    plt.tight_layout()
    plt.savefig(OUT_DIR / "06_trucks_vs_trains_scatter.png", bbox_inches="tight")
    plt.close()


def main() -> None:
    df = pd.read_csv(DATA_DIR / "bts_border_crossing_cleaned.csv")
    plot_distribution_hist_kde(df)
    plot_state_freight_boxplot(df)
    plot_pareto_concentration(df)
    plot_monthly_seasonality(df)
    plot_modal_correlation_heatmap(df)
    plot_trucks_vs_vehicles_scatter(df)
    print(f"Generated 6 Week 2 EDA charts in {OUT_DIR}/.")


if __name__ == "__main__":
    main()
