"""Build the comprehensive Week 4 Supply Chain Network Optimization Report (.docx)."""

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

OUTPUT_DOC = BASE_DIR / "Week4_Supply_Chain_Network_Optimization_Report.docx"


def build_week4_report() -> None:
    with open(BASE_DIR / "week4_optimization_results.json", encoding="utf-8") as f:
        data = json.load(f)

    scenarios = data["scenarios"]
    sensitivity = data["demand_sensitivity"]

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
    rk = p_kicker.add_run("LOGISTICS DATA ENGINEERING & ANALYTICS INTERNSHIP — WEEK 4 DELIVERABLE")
    rk.font.name = "Calibri"
    rk.font.size = Pt(10)
    rk.font.bold = True
    rk.font.color.rgb = TEAL

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(8)
    rt = p_title.add_run("Supply Chain Network Optimization Using Python")
    rt.font.name = "Calibri"
    rt.font.size = Pt(24)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(18)
    rs = p_sub.add_run(
        "A Mixed-Integer Linear Programming (MILP) Framework for Two-Echelon Cross-Border Facility Location, "
        "Port Routing, Disruption Resilience, and Cost–Lead-Time Trade-Offs"
    )
    rs.font.name = "Calibri"
    rs.font.size = Pt(12)
    rs.font.color.rgb = SLATE

    add_styled_table(
        doc,
        ["Attribute", "Details"],
        [
            ["Optimization Problem", "Two-Echelon Capacitated Facility Location & Multi-Scenario Transportation MILP"],
            ["Network Topology", "5 U.S. Border Entry Ports -> 5 Candidate RDCs -> 8 U.S. Metro Demand Markets (12,000 loads/mo)"],
            ["Solver & Libraries", "SciPy optimize.milp (HiGHS Mixed-Integer Solver), NumPy, Pandas, Matplotlib, Seaborn"],
            ["Scenarios Evaluated", "A: Cost-Optimal Baseline | B: Laredo 40% Disruption | C: Service-Level (Time-Weighted)"],
            ["Codebase Modules", "week4_optimization.py, week4_visualizations.py, test_week4_optimization.py, build_week4_report.py"],
        ],
    )

    add_callout(
        doc,
        "Executive Summary",
        "Following Weeks 1–3—where we cleaned U.S. DOT border crossing data, uncovered extreme freight concentration "
        "(Laredo handling 24.07% of U.S. truck crossings), and built demand forecasting models—Week 4 translates those "
        "insights into an actionable Mixed-Integer Linear Programming (MILP) network optimizer using SciPy's HiGHS solver. "
        "Modeling a 12,000-truckload/month shipper network across 5 border ports, 5 candidate Regional Distribution Centers "
        "(RDCs), and 8 metro markets, the Baseline solution achieves an optimal monthly cost of $33.01M ($2,750.76/load) "
        "by consolidating into 3 RDCs (Dallas, Los Angeles, Chicago) at 14.76 hours average transit. Under a 40% Laredo "
        "disruption (Scenario B), the solver reroutes 1,600 loads through El Paso and Buffalo Niagara Falls at a +1.88% "
        "cost premium (+$620.2k/mo). Under a time-weighted service objective (Scenario C), opening a 4th RDC in Newark, NJ "
        "cuts average transit time by 16.1% (to 12.39 hours) for just +1.30% additional cost (+$428.4k/mo).",
    )

    # ---- SECTION 1 ----
    add_heading_1(doc, "1. Logistics Scenario & Mathematical Formulation")
    add_body(
        doc,
        "Cross-border importers and third-party logistics (3PL) providers face a recurring strategic tension: routing "
        "freight through mega-hubs like Laredo, TX minimizes unit customs handling costs, but creates acute vulnerability "
        "to bridge congestion and border delays. Meanwhile, operating more Regional Distribution Centers (RDCs) shortens "
        "last-mile delivery times at the expense of multi-million-dollar monthly facility leases.",
    )
    add_body(
        doc,
        "We formulate this business problem as a two-echelon Capacitated Facility Location and Transportation MILP "
        "with 70 decision variables (25 inbound port-to-RDC flows x_ij, 40 outbound RDC-to-market flows z_jk, and "
        "5 binary facility activation flags y_j in {0, 1}):",
    )

    add_styled_table(
        doc,
        ["Component", "Mathematical Definition", "Operational Meaning"],
        [
            [
                "Objective Function",
                "Minimize sum(c_ij * x_ij) + sum(d_jk * z_jk) + sum(F_j * y_j) + w_t * Total_Hours",
                "Minimizes fixed RDC leases + port handling + inbound/outbound linehaul + optional transit-time penalty.",
            ],
            [
                "Port Capacity (5)",
                "sum_j x_ij <= S_i   for all ports i",
                "Inbound volume through each border port cannot exceed monthly customs/drayage capacity.",
            ],
            [
                "Flow Conservation (5)",
                "sum_i x_ij - sum_k z_jk == 0   for all RDCs j",
                "Every truckload entering an RDC must exit to a destination market (no phantom inventory).",
            ],
            [
                "RDC Activation (5)",
                "sum_i x_ij - C_j * y_j <= 0   for all RDCs j",
                "Freight can only route through RDC j if y_j = 1 (paying fixed cost F_j), capped at capacity C_j.",
            ],
            [
                "Market Demand (8)",
                "sum_j z_jk == D_k   for all markets k",
                "100% of forecasted monthly demand across all 8 U.S. metro markets must be fulfilled.",
            ],
        ],
    )

    # ---- SECTION 2 ----
    add_heading_1(doc, "2. Python MILP Implementation (SciPy HiGHS)")
    add_body(
        doc,
        "The model is implemented in week4_optimization.py using scipy.optimize.milp, which wraps the industrial-grade "
        "HiGHS branch-and-cut solver. Using vectorized NumPy constraint matrices ensures sub-second global optimality:",
    )

    add_code_block(
        doc,
        "Annotated Code Snippet 1: Building Constraints & Solving MILP with SciPy (week4_optimization.py)",
        """
# 1. Port supply capacity: sum_j x_ij <= S_i
for i, p in enumerate(PORTS):
    row = np.zeros(n_vars, dtype=float)
    for j in range(n_r):
        row[i * n_r + j] = 1.0
    rows.append(row); lbs.append(0.0); ubs.append(float(port_caps[p]))

# 2. RDC flow conservation & activation: sum_i x_ij - sum_k z_jk == 0 and sum_i x_ij - C_j*y_j <= 0
for j, rdc in enumerate(RDCS):
    cons_row = np.zeros(n_vars, dtype=float)
    cons_row[[i * n_r + j for i in range(n_p)]] = 1.0
    cons_row[[n_x + j * n_m + k for k in range(n_m)]] = -1.0
    rows.append(cons_row); lbs.append(0.0); ubs.append(0.0)

    cap_row = np.zeros(n_vars, dtype=float)
    cap_row[[i * n_r + j for i in range(n_p)]] = 1.0
    cap_row[n_x + n_z + j] = -float(RDC_CAPACITY[rdc])
    rows.append(cap_row); lbs.append(-np.inf); ubs.append(0.0)

integrality = np.zeros(n_vars, dtype=int)
integrality[n_x + n_z :] = 1  # y_j are binary facility open/close variables
res = milp(c=c, integrality=integrality, bounds=Bounds(lb_vars, ub_vars), constraints=LinearConstraint(np.vstack(rows), lbs, ubs))
""",
    )

    # ---- SECTION 3 ----
    add_heading_1(doc, "3. Multi-Scenario Results & Comparative Analysis")
    add_body(
        doc,
        "Table 2 summarizes the exact optimal solutions across all three strategic scenarios:",
    )
    scen_rows = []
    for s in scenarios:
        scen_rows.append([
            s["scenario"],
            f"${s['total_monetary_cost']:,.0f}",
            f"${s['cost_per_load']:,.2f}",
            f"{s['avg_transit_hours']:.2f} hrs",
            f"{len(s['active_rdcs'])} ({', '.join(s['active_rdcs'])})",
        ])
    add_styled_table(
        doc,
        ["Scenario", "Total Monthly Cost", "Cost / Load", "Avg Transit", "Active RDCs"],
        scen_rows,
    )

    add_figure(
        doc,
        str(BASE_DIR / "charts_week4/01_scenario_cost_breakdown.png"),
        "Figure 1: Monthly cost breakdown across Fixed RDC, Port Handling, Inbound Linehaul, and Outbound Distribution.",
    )
    add_figure(
        doc,
        str(BASE_DIR / "charts_week4/02_port_flow_rerouting.png"),
        "Figure 2: Optimal border port allocations showing freight diversion from Laredo to El Paso and Buffalo under Scenario B.",
    )
    add_figure(
        doc,
        str(BASE_DIR / "charts_week4/03_rdc_utilization_comparison.png"),
        "Figure 3: RDC capacity utilization across scenarios. Scenario C activates Newark, NJ to cut East Coast lead times.",
    )

    add_body(
        doc,
        "Key Scenario Insights: (1) Under cost minimization (Scenario A), closing Atlanta and Newark saves $8.1M/month "
        "in fixed leases while Dallas, Los Angeles, and Chicago absorb all 12,000 loads. (2) Under a 40% Laredo "
        "disruption (Scenario B), the solver shifts 700 loads to El Paso and 900 loads to Buffalo Niagara Falls "
        "(maxing Buffalo at 100% capacity) for a manageable +1.88% cost increase. (3) Under time-weighted service "
        "optimization (Scenario C), opening Newark, NJ reduces average transit time by 2.37 hours (-16.1%) for only "
        "$35.70 extra per load.",
    )

    # ---- SECTION 4 ----
    add_heading_1(doc, "4. Demand Sensitivity & Network Scaling Analysis")
    add_body(
        doc,
        "To test robustness against the seasonal demand swings observed in Week 2 (+39.4% from Jan to Mar) and "
        "forecasted in Week 3, we solved the network across demand multipliers from 80% (9,600 loads) to 125% (15,000 loads):",
    )

    sens_rows = []
    for row in sensitivity:
        sens_rows.append([
            f"{row['demand_scale_pct']}%",
            f"{row['total_demand']:,}",
            f"${row['total_cost']:,.0f}",
            f"${row['cost_per_load']:,.2f}",
            f"{row['avg_transit_hours']:.2f} hrs",
            str(row["active_rdc_count"]),
        ])
    add_styled_table(
        doc,
        ["Demand Scale", "Total Loads", "Total Cost", "Cost / Load", "Avg Transit", "Active RDCs"],
        sens_rows,
    )

    add_figure(
        doc,
        str(BASE_DIR / "charts_week4/04_demand_sensitivity_curve.png"),
        "Figure 4: Network sensitivity curve illustrating economies of scale and the 120% capacity threshold.",
    )

    # ---- SECTION 5 ----
    add_heading_1(doc, "5. Limitations, Real-World Applicability & Future Improvements")
    add_bullet(
        doc,
        "Limitation 1 — Deterministic Demand & Static Transit Times: ",
        "The MILP assumes fixed monthly demand and constant 52 mph highway speeds. In practice, border wait times "
        "spike non-linearly as port utilization approaches 90–100%. Future work should replace linear port costs with "
        "piecewise-linear congestion curves and two-stage stochastic programming using Week 3's P90 forecast intervals.",
    )
    add_bullet(
        doc,
        "Limitation 2 — Single-Period & Truck-Only Scope: ",
        "The current model optimizes a single representative month without inventory carry-over or intermodal rail "
        "links. Integrating multi-period inventory holding costs and rail corridors (given Week 2's r = 0.605 Trucks–Trains "
        "co-location) would further reduce landed costs during peak Q1/Q3 surges.",
    )
    add_bullet(
        doc,
        "Real-World Applicability: ",
        "This exact MILP structure powers enterprise Transportation Management Systems (TMS) and 3PL network design "
        "studies—allowing logistics managers to quantify the exact dollar cost of resilience (Scenario B) and speed "
        "(Scenario C) before signing multi-year warehouse leases.",
    )

    doc.save(OUTPUT_DOC)
    print(f"Saved Week 4 report to {OUTPUT_DOC.resolve()}")


if __name__ == "__main__":
    build_week4_report()
