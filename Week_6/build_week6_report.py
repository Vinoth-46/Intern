"""Build the comprehensive Week 6 Integrated Capstone Report (.docx)."""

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

OUTPUT_DOC = BASE_DIR / "Week6_Integrated_Logistics_Efficiency_Report.docx"


def build_week6_report() -> None:
    with open(BASE_DIR / "week6_capstone_summary.json", encoding="utf-8") as f:
        s = json.load(f)

    s1 = s["stage1_cleaning"]
    s2 = s["stage2_eda"]
    s3 = s["stage3_forecasting"]
    s4 = s["stage4_optimization"]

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
    rk = p_kicker.add_run("LOGISTICS DATA ENGINEERING & ANALYTICS INTERNSHIP — WEEK 6 CAPSTONE")
    rk.font.name = "Calibri"
    rk.font.size = Pt(10)
    rk.font.bold = True
    rk.font.color.rgb = TEAL

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run("Integrated Data Science Project for Logistics Efficiency Improvement")
    rt.font.name = "Calibri"
    rt.font.size = Pt(24)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(18)
    rs = p_sub.add_run(
        "An End-to-End Python Pipeline Bridging Data Cleaning, Exploratory Analytics, Quantile Demand Forecasting "
        "(P50 & P90), and Mixed-Integer Network Optimization on U.S. Border Freight Data (2019–2026)"
    )
    rs.font.name = "Calibri"
    rs.font.size = Pt(12)
    rs.font.color.rgb = SLATE

    add_styled_table(
        doc,
        ["Pipeline Stage", "Method / Library", "Key Quantitative Outcome"],
        [
            ["Stage 1: Data Cleaning", "Pandas Schema & Key Normalization", f"{s1['raw_rows']:,} rows validated; {s1['port_codes_zero_padded']:,} port codes zero-padded; 0 nulls"],
            ["Stage 2: Exploratory Analysis", "Pandas Pareto & Surge Diagnostics", f"Top 5 ports = {s2['top5_share_pct']}% of truck freight; Q1 surge = +{s2['q1_surge_pct']}%"],
            ["Stage 3: Predictive Modeling", "HistGradientBoosting (P50 & P90)", f"P50 WAPE = {s3['WAPE_pct']}% | R² = {s3['R2']} | P90 Coverage = {s3['p90_empirical_coverage_pct']}%"],
            ["Stage 4: MILP Optimization", "SciPy optimize.milp (HiGHS)", f"P90 Surge = {s4['p90_to_p50_surge_multiplier']}x; Service plan cuts transit -16.1% for +1.30% cost"],
        ],
    )

    add_callout(
        doc,
        "Executive Summary",
        "In isolation, data cleaning, exploratory analysis, machine learning, and optimization solve only fragments of a "
        "logistics problem. This Week 6 Capstone integrates all four disciplines into a single reproducible Python "
        "pipeline (week6_integrated_pipeline.py) addressing North American cross-border freight inefficiency—specifically "
        "over-reliance on congested mega-ports and reactive capacity planning. Starting from 11,915 U.S. DOT BTS "
        "freight records (2019–2026), Stage 1 standardizes port identifiers and timestamps; Stage 2 diagnoses extreme "
        "hub concentration (Top 5 ports carrying 55.26% of 2026 truck volume); Stage 3 trains Residual "
        "HistGradientBoosting models to produce both P50 forecasts (5.75% WAPE, R² = 0.9960) and P90 surge bounds "
        "(91.5% empirical coverage); and Stage 4 feeds that P90 surge multiplier (1.055x) directly into a SciPy MILP "
        "network optimizer. The resulting Forecast-Driven P90 Resilient Plan routes 12,660 monthly loads across 4 RDCs "
        "at 12.67 hours average transit while capping Laredo exposure at 4,000 loads.",
    )

    # ---- SECTION 1 ----
    add_heading_1(doc, "1. Problem Statement & Integrated Architecture")
    add_body(
        doc,
        "Cross-border shippers frequently suffer from a disconnect between analytics teams and operations: "
        "data engineers clean historical feeds, analysts spot bottlenecks, data scientists build point forecasts, "
        "and network planners route trucks using static spreadsheets. When border demand surges (such as Q1's "
        "January-to-March jump) or Laredo faces customs delays, static routing plans break down.",
    )
    add_body(
        doc,
        "Our integrated architecture resolves this by passing structured outputs directly from each stage to the next: "
        "Stage 1 (Cleaned Panel) -> Stage 2 (Pareto & Skewness Diagnostics) -> Stage 3 (P50 & P90 Demand Signals) -> "
        "Stage 4 (Forecast-Driven MILP Routing & Facility Activation).",
    )

    # ---- SECTION 2 ----
    add_heading_1(doc, "2. Stage 1 & Stage 2: Data Cleaning & Exploratory Diagnostics")
    add_body(
        doc,
        "Stage 1 (stage1_clean_data) processes 11,915 Trucks and Trains records from 2019-01-01 to 2026-10-01, "
        "zero-padding 2,992 truncated CBP port codes, forward/backward-filling missing state metadata by port_code, "
        "and deduplicating on (port_code, measure, date). Stage 2 (stage2_eda_diagnostics) then profiles the 2026 "
        "truck network: across " + str(s2["unique_truck_ports_2026"]) + " active truck ports, Laredo alone handles "
        f"{s2['laredo_share_pct']}% of volume, the Top 5 ports handle {s2['top5_share_pct']}%, and {s2['ports_for_80pct']} "
        f"ports reach the 80% Pareto threshold (skewness = {s2['truck_skewness_2026']}).",
    )
    add_figure(
        doc,
        str(BASE_DIR / "charts_week6/01_eda_pareto_2026_hubs.png"),
        "Figure 1 (Stage 2): Pareto concentration of 2026 U.S. border truck traffic across the Top 10 hubs.",
    )

    # ---- SECTION 3 ----
    add_heading_1(doc, "3. Stage 3: Quantile Demand Forecasting (P50 & P90)")
    add_body(
        doc,
        "Addressing a key limitation identified in Week 3—where models produced only point estimates—Stage 3 trains "
        "two Residual HistGradientBoostingRegressor models on 2020–2025 data (9,058 rows) to predict month-over-month "
        "demand changes (value − lag_1) for 2026 (1,283 rows): a P50 expected-demand model and a P90 quantile model "
        "(loss='quantile', quantile=0.90) that bounds upper-tail surge risk.",
    )
    add_code_block(
        doc,
        "Annotated Code Snippet 1: P50 & P90 Quantile Residual Forecasting (week6_integrated_pipeline.py)",
        """
# P50 Expected Demand Residual Model
p50_pipe = Pipeline([
    ("prep", preprocessor),
    ("reg", HistGradientBoostingRegressor(max_iter=200, learning_rate=0.05, max_depth=5, random_state=42)),
])
p50_pipe.fit(X_train, y_train_delta)
pred_p50 = np.clip(test_df["lag_1"].to_numpy() + p50_pipe.predict(X_test), 0, None)

# P90 Upper-Bound Surge Residual Model (90th Percentile Quantile Loss)
p90_pipe = Pipeline([
    ("prep", preprocessor),
    ("reg", HistGradientBoostingRegressor(loss="quantile", quantile=0.90, max_iter=200, learning_rate=0.05, max_depth=5, random_state=42)),
])
p90_pipe.fit(X_train, y_train_delta)
pred_p90 = np.clip(test_df["lag_1"].to_numpy() + p90_pipe.predict(X_test), 0, None)
""",
    )
    add_figure(
        doc,
        str(BASE_DIR / "charts_week6/02_p50_p90_forecast_band_laredo_detroit.png"),
        "Figure 2 (Stage 3): 2026 Actual truck crossings vs. P50 forecast and shaded P50–P90 surge band (91.5% coverage).",
    )

    # ---- SECTION 4 ----
    add_heading_1(doc, "4. Stage 4: Forecast-Driven MILP Network Optimization")
    add_body(
        doc,
        "Stage 4 bridges predictive analytics and prescriptive optimization: it computes the ratio of P90 to P50 "
        f"predicted demand across the 5 core network hubs (yielding a {s4['p90_to_p50_surge_multiplier']}x surge "
        "multiplier, or +5.5% peak volume) and solves three MILP network plans using SciPy's HiGHS solver:",
    )

    scen_rows = []
    for sc in s4["scenarios"]:
        scen_rows.append([
            sc["scenario"],
            f"{sc['total_demand']:,}",
            f"${sc['total_monetary_cost']:,.0f}",
            f"${sc['cost_per_load']:,.2f}",
            f"{sc['avg_transit_hours']:.2f} hrs",
            f"{len(sc['active_rdcs'])} ({', '.join(sc['active_rdcs'])})",
        ])
    add_styled_table(
        doc,
        ["Integrated Plan", "Loads/Mo", "Total Cost", "Cost/Load", "Avg Transit", "Active RDCs"],
        scen_rows,
    )

    add_figure(
        doc,
        str(BASE_DIR / "charts_week6/03_integrated_milp_cost_vs_transit.png"),
        "Figure 3 (Stage 4): Cost vs. Average Transit Time trade-off across the three forecast-driven MILP plans.",
    )
    add_figure(
        doc,
        str(BASE_DIR / "charts_week6/04_port_allocation_p50_vs_p90.png"),
        "Figure 4 (Stage 4): Optimal border port allocations under P50 Baseline, P50 Service, and P90 Resilient plans.",
    )

    # ---- SECTION 5 ----
    add_heading_1(doc, "5. Actionable Recommendations & Capstone Conclusions")
    add_bullet(
        doc,
        "1. Adopt Forecast-Driven Dynamic Routing Over Static Annual Plans: ",
        "Linking P50/P90 quantile forecasts directly to the MILP optimizer lets planners pre-book El Paso and Buffalo "
        "drayage capacity ahead of Q1 surges rather than paying emergency spot rates.",
    )
    add_bullet(
        doc,
        "2. Activate Newark, NJ RDC for Time-Critical & Surge Resilience: ",
        "Opening Newark alongside Dallas, Los Angeles, and Chicago cuts average network transit time by 16.1% "
        "(14.76 -> 12.39 hrs) for +1.30% cost and provides essential East Coast headroom under P90 demand.",
    )
    add_bullet(
        doc,
        "3. Enforce a 4,000-Load Congestion Guardrail at Laredo: ",
        "Combining Stage 2 Pareto findings with Stage 4 MILP stress-testing shows that capping Laredo exposure while "
        "routing overflow via El Paso and Buffalo protects service levels without triggering network infeasibility.",
    )
    add_bullet(
        doc,
        "4. Production Roadmap: ",
        "Schedule this pipeline on a monthly cron job: ingest fresh BTS/TMS data -> retrain P50/P90 Residual GB -> "
        "re-solve MILP allocations -> publish automated port-diversion alerts when P90 forecasts exceed 85% of port capacity.",
    )

    doc.save(OUTPUT_DOC)
    print(f"Saved Week 6 Capstone report to {OUTPUT_DOC.resolve()}")


if __name__ == "__main__":
    build_week6_report()
