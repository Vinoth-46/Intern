"""Build the comprehensive Week 2 Logistics EDA & Visualization Report (.docx)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR.parent / "Week_1"))

from build_report import (
    NAVY,
    SLATE,
    TEAL,
    add_body,
    add_bullet,
    add_callout,
    add_code_block,
    add_figure,
    add_heading_1,
    add_heading_2,
    add_styled_table,
)

OUTPUT_DOC = BASE_DIR / "Week2_Logistics_EDA_and_Visualization_Report.docx"


def build_week2_report() -> None:
    with open(BASE_DIR / "week2_eda_summary.json", encoding="utf-8") as f:
        eda = json.load(f)

    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    # ---- COVER / TITLE BLOCK ----
    p_kicker = doc.add_paragraph()
    p_kicker.paragraph_format.space_before = Pt(24)
    p_kicker.paragraph_format.space_after = Pt(4)
    rk = p_kicker.add_run("LOGISTICS DATA ENGINEERING & ANALYTICS INTERNSHIP — WEEK 2 DELIVERABLE")
    rk.font.name = "Calibri"
    rk.font.size = Pt(10)
    rk.font.bold = True
    rk.font.color.rgb = TEAL

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run("Exploratory Data Analysis and Visualization of Logistics Data")
    rt.font.name = "Calibri"
    rt.font.size = Pt(24)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(18)
    rs = p_sub.add_run(
        "Uncovering Freight Concentration, Seasonal Demand Surges, and Multi-Modal Congestion Patterns "
        "Using Pandas, Matplotlib, and Seaborn on U.S. Border Crossing Data"
    )
    rs.font.name = "Calibri"
    rs.font.size = Pt(12)
    rs.font.color.rgb = SLATE

    add_styled_table(
        doc,
        ["Attribute", "Details"],
        [
            ["Dataset Analyzed", "Cleaned U.S. DOT BTS Border Crossing Entry Data (bts_border_crossing_cleaned.csv)"],
            ["Analytical Scope", "5,000 records | 1,259 Freight rows (Trucks & Trains) | 101 Truck Ports | Jan–Oct 2026"],
            ["Libraries Used", "Pandas, NumPy, Matplotlib, Seaborn (v0.13.2)"],
            ["Codebase Modules", "week2_eda.py, week2_visualizations.py, test_week2_eda.py, build_week2_report.py"],
            ["Core Findings", "Top 13 ports handle 80% of U.S. truck freight; Laredo alone handles 24.07%; Trucks–Trains r = 0.605"],
        ],
    )

    add_callout(
        doc,
        "Executive Summary",
        "Building on the cleaned U.S. DOT Bureau of Transportation Statistics (BTS) dataset from Week 1, this Week 2 "
        "exploratory data analysis (EDA) investigates how freight and passenger traffic behave across 110 North American "
        "border ports. Using Pandas for statistical profiling and Matplotlib/Seaborn for multi-dimensional visualization, "
        "we uncovered extreme hub concentration: just 13 of 101 truck ports carry 80% of all U.S. border truck volume, "
        "with Laredo, Texas alone processing 2.54 million trucks (24.07% of the national total). Freight volume shows "
        "heavy right-skew (skewness = 5.50; mean = 10,918 vs. median = 748), a sharp +39.4% seasonal surge from January "
        "to March, and strong co-location between truck and rail corridors (r = 0.605).",
    )

    # ---- SECTION 1 ----
    add_heading_1(doc, "1. Analytical Objectives & Pandas Exploration Strategy")
    add_body(
        doc,
        "Raw summary averages often hide critical operational risks in logistics networks. Our EDA workflow in "
        "week2_eda.py was designed to answer four practical supply chain questions: (1) How skewed is port-level "
        "freight demand, and are averages misleading? (2) How concentrated is cross-border trucking across U.S. hubs "
        "(Pareto 80/20 risk)? (3) What monthly seasonal peaks occur between Q1 and Q4? (4) Do high-volume truck hubs "
        "co-locate with rail terminals and passenger bottlenecks?",
    )

    add_code_block(
        doc,
        "Annotated Code Snippet 1: Pandas Pareto & Modal Correlation Analysis (week2_eda.py)",
        """
# 1. Pareto / Concentration analysis on Trucks
port_trucks = (
    trucks.groupby(["port_code", "port_name", "state", "border"])["value"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)
total_truck_vol = float(port_trucks["value"].sum())
port_trucks["cum_pct"] = (port_trucks["value"].cumsum() / total_truck_vol * 100).round(2)
ports_for_80pct = int((port_trucks["cum_pct"] <= 80.0).sum() + 1)

# 2. Port-level modal correlation matrix (pivot mean monthly volume per port)
port_pivot = (
    df.groupby(["port_code", "measure"])["value"]
    .mean()
    .unstack(fill_value=0)
)
corr_matrix = port_pivot.corr().round(3)
""",
    )

    # ---- SECTION 2 ----
    add_heading_1(doc, "2. Descriptive Statistics & Skewness Summary (Pandas)")
    add_body(
        doc,
        "Table 2 summarizes the distribution of monthly crossing counts across all eight BTS measures. Notice the "
        "dramatic divergence between mean and median across every freight and passenger mode—driven by a small tier "
        "of mega-ports alongside dozens of low-volume rural crossings.",
    )

    stats_rows = []
    for m, s in eda["measure_stats"].items():
        stats_rows.append([
            m,
            f"{s['count']:,}",
            f"{s['sum']:,}",
            f"{s['mean']:,.1f}",
            f"{s['median']:,.1f}",
            f"{s['max']:,}",
            f"{s['skewness']:.2f}",
        ])
    add_styled_table(
        doc,
        ["Measure", "Records", "Total Volume", "Mean", "Median", "Max", "Skewness"],
        stats_rows,
    )

    # ---- SECTION 3 ----
    add_heading_1(doc, "3. Choice of Visualizations & Logistics KPI Mapping")
    add_body(
        doc,
        "Each visualization in week2_visualizations.py was purposefully selected to expose a distinct structural "
        "property of the logistics network that summary tables alone cannot convey:",
    )
    add_styled_table(
        doc,
        ["Visualization Type", "Library / Function", "Why Chosen & Logistics KPI Illuminated"],
        [
            [
                "Histogram + KDE (Linear vs. Log10)",
                "Seaborn histplot(kde=True)",
                "Exposes extreme right-skew (5.50) and justifies median/log-scale SLA benchmarking over arithmetic means.",
            ],
            [
                "Boxplot + Stripplot (Log Scale)",
                "Seaborn boxplot + stripplot",
                "Compares within-state throughput spread across Top 8 freight states without hiding individual port observations.",
            ],
            [
                "Dual-Axis Pareto Chart",
                "Matplotlib bar + twinx plot",
                "Quantifies network concentration risk (80% of truck freight flowing through just 13 of 101 ports).",
            ],
            [
                "Multi-Panel Seasonal Line Plot",
                "Seaborn lineplot",
                "Tracks month-over-month freight demand swings (Jan trough vs. March peak) across US-Mexico and US-Canada.",
            ],
            [
                "Correlation Heatmap",
                "Seaborn heatmap(annot=True)",
                "Reveals port-level co-location between Trucks, Trains (r = 0.605), and Personal Vehicles (r = 0.412).",
            ],
            [
                "Annotated Log-Log Scatter Plot",
                "Seaborn scatterplot",
                "Maps multi-modal congestion risk by plotting Trucks vs. Personal Vehicles, sized by Rail (Trains) volume.",
            ],
        ],
    )

    # ---- SECTION 4 ----
    add_heading_1(doc, "4. Visual Analysis & Interpretation of Findings")

    add_heading_2(doc, "4.1 Distribution & Power-Law Skewness (Histogram + KDE)")
    add_figure(
        doc,
        str(BASE_DIR / "charts_week2/01_truck_distribution_hist_kde.png"),
        "Figure 1: Linear vs. Log10-transformed monthly truck crossings. The mean (10,918) is 14.6x higher than the median (748).",
    )
    add_body(
        doc,
        "Interpretation: On a linear scale (left), nearly all 967 truck port-month observations stack into the first "
        "bin near zero while a long tail stretches past 250,000 crossings/month (skewness = 5.50). Applying a log10 "
        "transformation (right) reveals a clear multi-modal structure: small regional crossings (~10^2 to 10^3 trucks/month) "
        "versus major commercial corridors (~10^4 to 10^5+ trucks/month). Logistics planners must therefore segment ports "
        "into volume tiers rather than applying one-size-fits-all capacity targets.",
    )

    add_heading_2(doc, "4.2 State-Level Freight Spread (Boxplot + Stripplot)")
    add_figure(
        doc,
        str(BASE_DIR / "charts_week2/02_state_freight_boxplot_strip.png"),
        "Figure 2: Monthly truck crossing distribution across the Top 8 freight states, colored by border corridor.",
    )
    add_body(
        doc,
        "Interpretation: Texas leads all states with 4,524,207 total freight crossings (157 records), followed by "
        "Michigan (1,802,852) and California (1,232,846). Crucially, the stripplot overlay shows that Texas exhibits "
        "the widest internal spread—spanning small crossings under 1,000 trucks/month up to Laredo's ~254,000 trucks/month. "
        "By contrast, Washington (160 records, 467,077 total freight) has more port-month observations than Texas but "
        "operates primarily as a distributed network of smaller northern crossings.",
    )

    add_heading_2(doc, "4.3 Hub Concentration & Single-Point-of-Failure Risk (Pareto Chart)")
    add_figure(
        doc,
        str(BASE_DIR / "charts_week2/03_pareto_truck_concentration.png"),
        "Figure 3: Pareto concentration of U.S. border truck traffic. Just 13 of 101 ports handle 80% of all crossings.",
    )
    add_body(
        doc,
        "Interpretation: Cross-border trucking is heavily concentrated. Laredo, Texas alone processes 2,541,313 trucks "
        "(24.07% of all U.S. border truck volume, peaking at 268,861 trucks in a single month—3.5x the US-Mexico IQR "
        "upper fence of 76,155.5), followed by Detroit (1,126,380; 10.67%, peaking at 131,014 trucks/month—24.9x the "
        "US-Canada IQR fence of 5,258.0), Otay Mesa (831,568; 7.88%), Buffalo Niagara Falls (721,069; 6.83%), and Port "
        "Huron (651,140; 6.17%). Together, the Top 5 ports handle 55.61% and the Top 10 handle 75.29%. Any customs "
        "outage, bridge closure, or weather disruption at Laredo or Detroit immediately impacts a quarter to a third "
        "of national land-border freight.",
    )

    add_heading_2(doc, "4.4 Seasonal Freight Trends by Border Corridor (Line Plot)")
    add_figure(
        doc,
        str(BASE_DIR / "charts_week2/04_monthly_freight_seasonality.png"),
        "Figure 4: Monthly Trucks and Trains crossings across US-Mexico and US-Canada borders (Jan–Oct 2026).",
    )
    add_body(
        doc,
        "Interpretation: Freight demand exhibits a pronounced Q1 rebound. Total truck crossings dip to a January "
        "post-holiday trough of 814,471 (1,982 trains), then surge +39.4% to a March peak of 1,135,599 trucks "
        "(2,747 trains) as manufacturing and agricultural shipments ramp up. Volume remains sustained between 1.06M and "
        "1.11M trucks/month through October (1,098,081). Notably, the US-Mexico border consistently carries higher truck "
        "volume, whereas the US-Canada border maintains higher train crossing counts.",
    )

    add_heading_2(doc, "4.5 Port-Level Modal Correlations (Seaborn Heatmap)")
    add_code_block(
        doc,
        "Annotated Code Snippet 2: Seaborn Heatmap & Annotated Scatter Plot (week2_visualizations.py)",
        """
# Correlation heatmap across all 8 crossing measures
port_pivot = df.groupby(["port_code", "measure"])["value"].mean().unstack(fill_value=0)
sns.heatmap(port_pivot.corr(), annot=True, fmt=".2f", cmap="RdBu_r", center=0, square=True, ax=ax)

# Multi-modal scatter plot (log-log scale, sized by Trains)
sns.scatterplot(
    data=sub, x="Personal Vehicles", y="Trucks",
    hue="border", size="Trains", sizes=(30, 350), alpha=0.78, ax=ax
)
ax.set_xscale("log")
ax.set_yscale("log")
""",
    )
    add_figure(
        doc,
        str(BASE_DIR / "charts_week2/05_modal_correlation_heatmap.png"),
        "Figure 5: Correlation matrix of mean monthly port volumes across all eight BTS crossing measures.",
    )
    add_body(
        doc,
        "Interpretation: Trucks show a strong positive correlation with Trains (r = 0.605)—confirming that major "
        "freight ports function as true intermodal hubs with co-located highway and rail infrastructure. Trucks also "
        "correlate moderately with Personal Vehicles (r = 0.412) and Buses (r = 0.34+), indicating that high-volume "
        "commercial crossings often sit inside dense urban corridors where freight and commuter traffic compete for "
        "shared bridge and customs capacity.",
    )

    add_heading_2(doc, "4.6 Multi-Modal Congestion Profile (Log-Log Scatter Plot)")
    add_figure(
        doc,
        str(BASE_DIR / "charts_week2/06_trucks_vs_trains_scatter.png"),
        "Figure 6: Mean monthly Trucks vs. Personal Vehicles (log-log scale), colored by border and sized by Train volume.",
    )
    add_body(
        doc,
        "Interpretation: Plotting Trucks against Personal Vehicles on a log-log scale separates ports into clear "
        "operational archetypes. Upper-right hubs (Laredo, Detroit, Buffalo Niagara Falls, Otay Mesa) combine massive "
        "truck throughput with heavy commuter vehicle traffic and substantial rail activity (large markers), making them "
        "prime candidates for dedicated FAST/commercial lanes and grade-separated approaches.",
    )

    # ---- SECTION 5 ----
    add_heading_1(doc, "5. Strategic Logistics & Supply Chain Recommendations")
    add_bullet(
        doc,
        "1. Mitigate Single-Port Concentration Risk (Laredo & Detroit): ",
        "Because 55.61% of U.S. truck freight transits just 5 ports (and 24.07% transits Laredo alone), shippers "
        "operating US–Mexico lanes should pre-qualify secondary Texas/Arizona crossings (e.g., Eagle Pass, Pharr, "
        "Nogales) in their TMS routing guides for rapid diversion during peak congestion or customs delays.",
    )
    add_bullet(
        doc,
        "2. Align Carrier Capacity with Q1–March Seasonal Surges: ",
        "Freight volumes jump +39.4% between January (814k trucks) and March (1.14M trucks). Carriers and 3PLs should "
        "lock in drayage capacity and customs brokerage staffing by mid-February rather than scaling reactively in March.",
    )
    add_bullet(
        doc,
        "3. Leverage Intermodal Rail-Truck Co-Location: ",
        "Given the strong Trucks–Trains correlation (r = 0.605) at hubs like Laredo, Detroit, and Port Huron, shippers "
        "moving non-time-critical freight can shift volume onto cross-border rail during peak highway wait times.",
    )
    add_bullet(
        doc,
        "4. Use Tiered Medians Instead of Global Averages for KPIs: ",
        "With truck skewness at 5.50, global mean benchmarks (10,918 trucks/month) misrepresent both mega-hubs and "
        "regional crossings. Performance SLAs and wait-time models should be stratified by port volume tier.",
    )

    doc.save(OUTPUT_DOC)
    print(f"Saved Week 2 report to {OUTPUT_DOC.resolve()}")


if __name__ == "__main__":
    build_week2_report()
