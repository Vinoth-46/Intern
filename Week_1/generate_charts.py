"""Generate publication-quality visual charts for the logistics data cleaning report."""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
CHART_DIR = BASE_DIR / "charts"
CHART_DIR.mkdir(exist_ok=True)

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def main() -> None:
    raw_df = pd.read_csv(DATA_DIR / "bts_border_crossing_raw.csv")
    clean_df = pd.read_csv(DATA_DIR / "bts_border_crossing_cleaned.csv")

    # 1. Missing Values Before vs After
    cols = ["state", "latitude", "longitude", "value", "point"]
    raw_nulls = [int(raw_df[c].isna().sum()) for c in cols]
    clean_nulls = [int(clean_df[c].isna().sum()) if c in clean_df.columns else 0 for c in cols]

    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    x = range(len(cols))
    width = 0.35
    b1 = ax.bar([i - width / 2 for i in x], raw_nulls, width, label="Raw Dataset", color="#D95F02")
    b2 = ax.bar([i + width / 2 for i in x], clean_nulls, width, label="Cleaned Dataset", color="#1B9E77")
    ax.set_xticks(list(x))
    ax.set_xticklabels(["state", "latitude", "longitude", "value", "point (dropped)"])
    ax.set_ylabel("Missing Record Count")
    ax.set_title("Missing Values Resolution: Raw vs. Cleaned Dataset")
    ax.legend()
    for bar in b1:
        h = bar.get_height()
        ax.annotate(f"{h}", (bar.get_x() + bar.get_width() / 2, h), ha="center", va="bottom", fontsize=9)
    for bar in b2:
        h = bar.get_height()
        ax.annotate(f"{h}", (bar.get_x() + bar.get_width() / 2, h), ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "missing_values_comparison.png", dpi=200)
    plt.close()

    # 2. Top 8 Freight Ports (Trucks + Trains)
    freight_df = clean_df[clean_df["transport_category"] == "Freight"]
    top_ports = (
        freight_df.groupby(["port_name", "state"])["value"]
        .sum()
        .sort_values(ascending=False)
        .head(8)
        .sort_values(ascending=True)
    )
    labels = [f"{p} ({s})" for p, s in top_ports.index]

    fig, ax = plt.subplots(figsize=(8.0, 4.4))
    bars = ax.barh(labels, top_ports.values / 1e6, color="#2B5C8F")
    ax.set_xlabel("Total Freight Crossings (Millions, Jan-Oct 2026)")
    ax.set_title("Top 8 U.S. Border Ports by Freight Volume (Trucks & Trains)")
    for bar in bars:
        w = bar.get_width()
        ax.annotate(f"{w:.2f}M", (w, bar.get_y() + bar.get_height() / 2), ha="left", va="center", fontsize=9, xytext=(4, 0), textcoords="offset points")
    ax.set_xlim(0, top_ports.values.max() / 1e6 * 1.15)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "top_freight_ports.png", dpi=200)
    plt.close()

    # 3. Truck Crossings Distribution & IQR Outliers by Border
    trucks = clean_df[clean_df["measure"] == "Trucks"]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    borders = ["US-Canada Border", "US-Mexico Border"]
    data = [trucks[trucks["border"] == b]["value"].values for b in borders]
    ax.boxplot(data, tick_labels=borders, showfliers=True, flierprops=dict(marker="o", markersize=4, alpha=0.5, markerfacecolor="#D95F02"))
    ax.set_yscale("log")
    ax.set_ylabel("Monthly Truck Crossings (Log Scale)")
    ax.set_title("Monthly Truck Crossings by Border (Highlighting Legitimate Mega-Port Outliers)")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "truck_outliers_by_border.png", dpi=200)
    plt.close()

    print("Generated 3 charts in charts/.")


if __name__ == "__main__":
    main()
