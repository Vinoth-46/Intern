"""Build the comprehensive Week 5 Logistics Simulation & Scenario Analysis Report (.docx)."""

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

OUTPUT_DOC = BASE_DIR / "Week5_Logistics_Simulation_and_Scenario_Analysis_Report.docx"


def build_week5_report() -> None:
    with open(BASE_DIR / "week5_simulation_summary.json", encoding="utf-8") as f:
        data = json.load(f)
    summaries = data["summaries"]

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
    rk = p_kicker.add_run("LOGISTICS DATA ENGINEERING & ANALYTICS INTERNSHIP — WEEK 5 DELIVERABLE")
    rk.font.name = "Calibri"
    rk.font.size = Pt(10)
    rk.font.bold = True
    rk.font.color.rgb = TEAL

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run("Simulation and Scenario Analysis for Logistics Operations")
    rt.font.name = "Calibri"
    rt.font.size = Pt(24)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(18)
    rs = p_sub.add_run(
        "A 500-Replication Monte Carlo Simulation of Stochastic RDC Inventory Replenishment, "
        "Cross-Border Lead-Time Volatility, and Dual-Port Risk Pooling"
    )
    rs.font.name = "Calibri"
    rs.font.size = Pt(12)
    rs.font.color.rgb = SLATE

    add_styled_table(
        doc,
        ["Attribute", "Details"],
        [
            ["Simulated Operation", "Dallas, TX Regional Distribution Center (RDC) fed by Laredo & El Paso Border Ports"],
            ["Simulation Scale", "4 Operational Scenarios x 500 Monte Carlo Replications x 365 Days (730,000 simulated days)"],
            ["Stochastic Inputs", "Seasonal Gamma Daily Demand (CV = 0.22) + Log-Normal Customs Lead Time + Delay Spikes"],
            ["Best Performing Policy", "S4 Dual-Port Diversification: $6.79M/yr mean cost | 97.95% fill rate | 15.4 stockout days/yr"],
            ["Codebase Modules", "week5_simulation.py, week5_visualizations.py, test_week5_simulation.py, build_week5_report.py"],
        ],
    )

    add_callout(
        doc,
        "Executive Summary",
        "Deterministic optimization models (like Week 4's MILP) identify optimal static routes, but real-world "
        "logistics operations are governed by daily randomness in customer demand and customs border clearance times. "
        "In Week 5, we built a 365-day discrete-day Monte Carlo simulation (500 replications per scenario) modeling "
        "inventory replenishment at our Dallas, TX RDC. Under normal border conditions (S1), a lean (s, S) policy "
        "achieves a 94.88% fill rate at $7.87M/yr. When border congestion spikes (S2: 22% delay probability), the lean "
        "policy collapses to an 88.49% fill rate and $10.66M/yr in total cost ($5.99M in stockout penalties). Adding "
        "brute-force safety stock (S3) restores service to 96.11% but inflates holding costs to $7.62M/yr ($9.74M total). "
        "By contrast, Dual-Port Diversification (S4: 65% Laredo / 35% El Paso) achieves the highest service (97.95% "
        "fill rate) and lowest total cost ($6.79M/yr)—proving that multi-port risk pooling outperforms excess inventory.",
    )

    # ---- SECTION 1 ----
    add_heading_1(doc, "1. Simulation Objectives, Variables & Constraints")
    add_body(
        doc,
        "The objective of this simulation is to quantify how stochastic demand fluctuations and cross-border customs "
        "delays interact with warehouse inventory policies—measuring both expected performance (mean annual cost, "
        "fill rate) and tail risk (95th-percentile cost P95, 5th-percentile worst-case fill rate P05).",
    )
    add_styled_table(
        doc,
        ["Parameter / Variable", "Distribution / Value", "Logistics Rationale"],
        [
            ["Daily Outbound Demand", "Gamma(CV = 0.22), mean 150 loads/day +/- 12% seasonal wave", "Captures right-skewed daily order surges and Q1/Q3 seasonality."],
            ["Base Customs Lead Time", "Log-Normal(mean = 1.8 days, sigma = 0.25)", "Reflects normal highway drayage + customs clearance variability."],
            ["Border Delay Spike", "+2.5 extra days with probability p = 5% (S1) or 22% (S2–S4)", "Models bridge inspections, weather, and congestion slowdowns."],
            ["Cost Structure", "Holding: $45/load/day | Stockout: $950/load | Order: $1,200", "Balances warehouse carrying cost against expedite/lost-sale penalties."],
            ["Inventory Policy (ROP, S)", "Review daily: if (On-Hand + In-Transit) <= ROP, order up to S", "Standard continuous-review (s, S) replenishment rule."],
        ],
    )

    # ---- SECTION 2 ----
    add_heading_1(doc, "2. Python Simulation Model & Annotated Code")
    add_body(
        doc,
        "Each 365-day replication in week5_simulation.py executes four daily steps in strict chronological order: "
        "(1) receive arriving pipeline shipments, (2) sample seasonal Gamma demand, (3) fulfill demand or log stockout "
        "penalties, and (4) trigger single-port or dual-port replenishment orders when inventory position drops below ROP.",
    )

    add_code_block(
        doc,
        "Annotated Code Snippet 1: Daily Stochastic Replenishment & Dual-Port Splitting (week5_simulation.py)",
        """
# Inventory position review & replenishment order
in_transit = sum(qty for _, qty in pipeline)
inv_position = on_hand + in_transit
if inv_position <= reorder_point:
    order_qty = max(0.0, order_up_to - inv_position)
    if order_qty > 0:
        order_count += 1
        total_order_cost += ORDER_FIXED_COST
        if dual_sourcing:
            # Split 65% Laredo / 35% El Paso with independent delay draws
            q1, q2 = order_qty * 0.65, order_qty * 0.35
            lt1 = int(np.ceil(rng.lognormal(np.log(base_lead_days), 0.25)
                      + (delay_extra_days if rng.random() < delay_prob else 0.0)))
            lt2 = int(np.ceil(rng.lognormal(np.log(base_lead_days + 0.3), 0.20)
                      + (delay_extra_days * 0.6 if rng.random() < (delay_prob * 0.5) else 0.0)))
            pipeline.append((day + max(1, lt1), q1))
            pipeline.append((day + max(1, lt2), q2))
""",
    )

    # ---- SECTION 3 ----
    add_heading_1(doc, "3. Statistical Summary Across All Four Scenarios")
    add_body(
        doc,
        "Table 2 summarizes the 500-replication Monte Carlo distributions for each scenario:",
    )
    stat_rows = []
    for s in summaries:
        stat_rows.append([
            s["scenario"],
            f"${s['mean_total_cost']:,.0f}",
            f"${s['p95_total_cost']:,.0f}",
            f"${s['mean_holding_cost']:,.0f}",
            f"${s['mean_stockout_cost']:,.0f}",
            f"{s['mean_fill_rate_pct']:.2f}%",
            f"{s['p05_fill_rate_pct']:.2f}%",
            f"{s['mean_stockout_days']:.1f}",
        ])
    add_styled_table(
        doc,
        ["Scenario", "Mean Cost", "P95 Tail Cost", "Holding Cost", "Stockout Cost", "Mean Fill", "P05 Fill", "Stockout Days"],
        stat_rows,
    )

    # ---- SECTION 4 ----
    add_heading_1(doc, "4. Visual Scenario Analysis & Interpretation")

    add_heading_2(doc, "4.1 Daily Inventory Trajectories (180-Day Sample)")
    add_figure(
        doc,
        str(BASE_DIR / "charts_week5/01_daily_inventory_traces.png"),
        "Figure 1: Sample 180-day on-hand inventory trace comparing S2 (frequent zero-outs), S3 (high buffer), and S4 (dual-port).",
    )
    add_body(
        doc,
        "Interpretation: Under S2 (orange), border delays repeatedly drain on-hand stock to zero before replenishment "
        "arrives (58.1 stockout days/year). S3 (purple) avoids most stockouts by holding ~460+ loads on average, while "
        "S4 (green) maintains a steady buffer above zero because split Laredo/El Paso arrivals rarely stall simultaneously.",
    )

    add_heading_2(doc, "4.2 Cost Tail Risk & Fill-Rate Reliability (500 Replications)")
    add_figure(
        doc,
        str(BASE_DIR / "charts_week5/02_total_cost_distribution_kde.png"),
        "Figure 2: Probability density of total annual logistics cost across 500 replications per scenario.",
    )
    add_figure(
        doc,
        str(BASE_DIR / "charts_week5/03_fill_rate_boxplot.png"),
        "Figure 3: Cycle fill rate (%) distribution across 500 replications compared against the 95% SLA target.",
    )
    add_figure(
        doc,
        str(BASE_DIR / "charts_week5/04_cost_components_stacked.png"),
        "Figure 4: Mean annual cost composition showing how S4 eliminates stockout penalties without excessive holding cost.",
    )
    add_body(
        doc,
        "Interpretation: Figure 2 shows that S2 not only has the highest average cost ($10.66M) but also the widest "
        "right-tail risk (P95 = $12.21M). In Figure 3, only S3 (96.11%) and S4 (97.95%) consistently clear the 95% SLA "
        "target—and S4's worst-case P05 fill rate (96.77%) beats S1's average (94.88%). Figure 4 confirms why: S4 cuts "
        "stockout penalties by 82.2% vs. S2 ($1.07M vs. $5.99M) while keeping holding cost at $5.62M.",
    )

    # ---- SECTION 5 ----
    add_heading_1(doc, "5. Limitations & Strategic Logistics Recommendations")
    add_bullet(
        doc,
        "Recommendation 1 — Prioritize Dual-Port Sourcing Over Excess Safety Stock: ",
        "Splitting replenishment 65/35 between Laredo and El Paso saves $2.95M/year compared to brute-force safety "
        "stock (S4 vs. S3) while delivering +1.84 percentage points higher fill rate.",
    )
    add_bullet(
        doc,
        "Recommendation 2 — Size Buffers to P95 Tail Risk, Not Averages: ",
        "Evaluating inventory policies on mean values hides worst-case SLA breaches (S2 P05 fill rate = 85.01%). "
        "Logistics teams should set reorder points using Monte Carlo P05/P95 stress bounds.",
    )
    add_bullet(
        doc,
        "Model Limitations & Future Work: ",
        "The current simulation assumes independent Laredo/El Paso delays and lost-sales stockouts rather than "
        "backorders. Future iterations can introduce correlated regional weather disruptions, carrier truckload "
        "minimums, and dynamic reorder points linked directly to Week 3's monthly demand forecasts.",
    )

    doc.save(OUTPUT_DOC)
    print(f"Saved Week 5 report to {OUTPUT_DOC.resolve()}")


if __name__ == "__main__":
    build_week5_report()
