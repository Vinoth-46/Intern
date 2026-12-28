"""
Week 4: Supply Chain Network Optimization Using Python (SciPy MILP / HiGHS).

Formulates and solves a two-echelon Capacitated Facility Location & Multi-Scenario
Transportation Problem grounded in U.S. border freight corridors (Ports -> RDCs -> Markets).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp

BASE_DIR = Path(__file__).resolve().parent

PORTS = ["Laredo, TX", "El Paso, TX", "Otay Mesa, CA", "Detroit, MI", "Buffalo Niagara Falls, NY"]
RDCS = ["Dallas, TX", "Los Angeles, CA", "Chicago, IL", "Atlanta, GA", "Newark, NJ"]
MARKETS = [
    "Houston, TX",
    "Dallas-Fort Worth, TX",
    "Phoenix, AZ",
    "Los Angeles, CA",
    "Chicago, IL",
    "Detroit, MI",
    "Atlanta, GA",
    "New York / NJ",
]

BASE_PORT_CAPACITY = {
    "Laredo, TX": 5000,
    "El Paso, TX": 2400,
    "Otay Mesa, CA": 2800,
    "Detroit, MI": 3200,
    "Buffalo Niagara Falls, NY": 2200,
}

BASE_PORT_HANDLING_COST = {
    "Laredo, TX": 185.0,
    "El Paso, TX": 215.0,
    "Otay Mesa, CA": 225.0,
    "Detroit, MI": 205.0,
    "Buffalo Niagara Falls, NY": 220.0,
}

RDC_FIXED_COST = {
    "Dallas, TX": 3_400_000.0,
    "Los Angeles, CA": 4_100_000.0,
    "Chicago, IL": 3_600_000.0,
    "Atlanta, GA": 3_800_000.0,
    "Newark, NJ": 4_300_000.0,
}

RDC_CAPACITY = {
    "Dallas, TX": 7500,
    "Los Angeles, CA": 5500,
    "Chicago, IL": 7000,
    "Atlanta, GA": 5500,
    "Newark, NJ": 5000,
}

BASE_MARKET_DEMAND = {
    "Houston, TX": 1700,
    "Dallas-Fort Worth, TX": 1500,
    "Phoenix, AZ": 1000,
    "Los Angeles, CA": 1900,
    "Chicago, IL": 1800,
    "Detroit, MI": 1100,
    "Atlanta, GA": 1400,
    "New York / NJ": 1600,
}

# Approximate highway distances (miles) from Border Ports -> RDCs
INBOUND_MILES = np.array(
    [
        # Dal   LA    Chi   Atl   EWR
        [435, 1380, 1210, 1060, 1790],  # Laredo
        [635,  800, 1430, 1420, 2140],  # El Paso
        [1430, 130, 2020, 2180, 2790],  # Otay Mesa
        [1190, 2280,  285,  725,  635],  # Detroit
        [1390, 2540,  535,  890,  375],  # Buffalo Niagara Falls
    ],
    dtype=float,
)

# Approximate highway distances (miles) from RDCs -> Destination Markets
OUTBOUND_MILES = np.array(
    [
        # Hou   DFW   Phx    LA   Chi   Det   Atl   NY/NJ
        [240,   25, 1065, 1435,  925, 1185,  795, 1550],  # Dallas
        [1545, 1435,  370,   25, 2015, 2280, 2175, 2790],  # Los Angeles
        [1080,  925, 1750, 2015,   25,  285,  715,  790],  # Chicago
        [790,   795, 1810, 2175,  715,  725,   25,  865],  # Atlanta
        [1625, 1550, 2410, 2790,  790,  635,  865,   20],  # Newark
    ],
    dtype=float,
)

INBOUND_RATE_PER_MILE = 2.45
OUTBOUND_RATE_PER_MILE = 2.65
AVG_TRUCK_SPEED_MPH = 52.0


def solve_network_scenario(
    name: str,
    port_cap_override: dict[str, int] | None = None,
    port_cost_override: dict[str, float] | None = None,
    demand_scale: float = 1.0,
    time_penalty_per_hour: float = 0.0,
) -> dict[str, Any]:
    """Formulate and solve the 2-echelon supply chain MILP for a given scenario."""
    n_p, n_r, n_m = len(PORTS), len(RDCS), len(MARKETS)
    n_x = n_p * n_r  # inbound x_ij
    n_z = n_r * n_m  # outbound z_jk
    n_y = n_r        # binary RDC open y_j
    n_vars = n_x + n_z + n_y

    port_caps = {**BASE_PORT_CAPACITY, **(port_cap_override or {})}
    port_costs = {**BASE_PORT_HANDLING_COST, **(port_cost_override or {})}
    demands = {m: int(round(v * demand_scale)) for m, v in BASE_MARKET_DEMAND.items()}

    # Transit hours matrices
    in_hours = INBOUND_MILES / AVG_TRUCK_SPEED_MPH + 2.5  # +2.5h average customs/drayage dwell
    out_hours = OUTBOUND_MILES / AVG_TRUCK_SPEED_MPH

    # Cost vector c
    c = np.zeros(n_vars, dtype=float)
    in_unit_cost = np.zeros((n_p, n_r), dtype=float)
    out_unit_cost = np.zeros((n_r, n_m), dtype=float)

    for i, p in enumerate(PORTS):
        for j in range(n_r):
            monetary = port_costs[p] + INBOUND_MILES[i, j] * INBOUND_RATE_PER_MILE
            in_unit_cost[i, j] = monetary
            c[i * n_r + j] = monetary + time_penalty_per_hour * in_hours[i, j]

    for j in range(n_r):
        for k in range(n_m):
            monetary = OUTBOUND_MILES[j, k] * OUTBOUND_RATE_PER_MILE
            out_unit_cost[j, k] = monetary
            c[n_x + j * n_m + k] = monetary + time_penalty_per_hour * out_hours[j, k]

    for j, rdc in enumerate(RDCS):
        c[n_x + n_z + j] = RDC_FIXED_COST[rdc]

    # Constraints: A @ vars within [lb, ub]
    rows: list[np.ndarray] = []
    lbs: list[float] = []
    ubs: list[float] = []

    # 1. Port supply capacity: sum_j x_ij <= S_i
    for i, p in enumerate(PORTS):
        row = np.zeros(n_vars, dtype=float)
        for j in range(n_r):
            row[i * n_r + j] = 1.0
        rows.append(row)
        lbs.append(0.0)
        ubs.append(float(port_caps[p]))

    # 2. RDC flow conservation: sum_i x_ij - sum_k z_jk == 0
    for j in range(n_r):
        row = np.zeros(n_vars, dtype=float)
        for i in range(n_p):
            row[i * n_r + j] = 1.0
        for k in range(n_m):
            row[n_x + j * n_m + k] = -1.0
        rows.append(row)
        lbs.append(0.0)
        ubs.append(0.0)

    # 3. RDC capacity & activation: sum_i x_ij - C_j * y_j <= 0
    for j, rdc in enumerate(RDCS):
        row = np.zeros(n_vars, dtype=float)
        for i in range(n_p):
            row[i * n_r + j] = 1.0
        row[n_x + n_z + j] = -float(RDC_CAPACITY[rdc])
        rows.append(row)
        lbs.append(-np.inf)
        ubs.append(0.0)

    # 4. Market demand satisfaction: sum_j z_jk == D_k
    for k, m in enumerate(MARKETS):
        row = np.zeros(n_vars, dtype=float)
        for j in range(n_r):
            row[n_x + j * n_m + k] = 1.0
        rows.append(row)
        lbs.append(float(demands[m]))
        ubs.append(float(demands[m]))

    A = np.vstack(rows)
    constraints = LinearConstraint(A, lbs, ubs)

    integrality = np.zeros(n_vars, dtype=int)
    integrality[n_x + n_z :] = 1  # y_j are binary

    lb_vars = np.zeros(n_vars, dtype=float)
    ub_vars = np.full(n_vars, np.inf, dtype=float)
    ub_vars[n_x + n_z :] = 1.0
    bounds = Bounds(lb_vars, ub_vars)

    res = milp(c=c, integrality=integrality, bounds=bounds, constraints=constraints)
    if not res.success:
        raise RuntimeError(f"Optimization failed for {name}: {res.message}")

    sol = res.x
    x_sol = sol[:n_x].reshape(n_p, n_r)
    z_sol = sol[n_x : n_x + n_z].reshape(n_r, n_m)
    y_sol = np.round(sol[n_x + n_z :]).astype(int)

    # Monetary cost breakdown (excluding synthetic time penalty)
    port_handling_cost = float(sum(x_sol[i, :].sum() * port_costs[p] for i, p in enumerate(PORTS)))
    inbound_linehaul_cost = float(np.sum(x_sol * (INBOUND_MILES * INBOUND_RATE_PER_MILE)))
    outbound_cost = float(np.sum(z_sol * (OUTBOUND_MILES * OUTBOUND_RATE_PER_MILE)))
    fixed_rdc_cost = float(sum(y_sol[j] * RDC_FIXED_COST[rdc] for j, rdc in enumerate(RDCS)))
    total_monetary_cost = port_handling_cost + inbound_linehaul_cost + outbound_cost + fixed_rdc_cost

    total_demand = float(sum(demands.values()))
    total_truck_hours = float(np.sum(x_sol * in_hours) + np.sum(z_sol * out_hours))
    avg_transit_hours = total_truck_hours / total_demand

    port_flows = {p: round(float(x_sol[i, :].sum()), 1) for i, p in enumerate(PORTS)}
    rdc_flows = {rdc: round(float(x_sol[:, j].sum()), 1) for j, rdc in enumerate(RDCS)}
    active_rdcs = [rdc for j, rdc in enumerate(RDCS) if y_sol[j] == 1]

    return {
        "scenario": name,
        "status": "Optimal",
        "total_demand": int(total_demand),
        "total_monetary_cost": round(total_monetary_cost, 2),
        "cost_per_load": round(total_monetary_cost / total_demand, 2),
        "cost_breakdown": {
            "fixed_rdc": round(fixed_rdc_cost, 2),
            "port_handling": round(port_handling_cost, 2),
            "inbound_linehaul": round(inbound_linehaul_cost, 2),
            "outbound_distribution": round(outbound_cost, 2),
        },
        "avg_transit_hours": round(avg_transit_hours, 2),
        "active_rdcs": active_rdcs,
        "port_flows": port_flows,
        "rdc_flows": rdc_flows,
        "inbound_matrix": np.round(x_sol, 1).tolist(),
        "outbound_matrix": np.round(z_sol, 1).tolist(),
    }


def main() -> None:
    scenarios = [
        solve_network_scenario("Scenario A: Cost-Optimal Baseline"),
        solve_network_scenario(
            "Scenario B: Laredo 40% Disruption",
            port_cap_override={"Laredo, TX": 3000},
            port_cost_override={"Laredo, TX": 250.0},
        ),
        solve_network_scenario(
            "Scenario C: Service-Level (Time-Weighted)",
            time_penalty_per_hour=120.0,
        ),
    ]

    sensitivity = []
    for scale in [0.8, 0.9, 1.0, 1.1, 1.2, 1.25]:
        s = solve_network_scenario(f"Scale {int(scale * 100)}%", demand_scale=scale)
        sensitivity.append(
            {
                "demand_scale_pct": int(scale * 100),
                "total_demand": s["total_demand"],
                "total_cost": s["total_monetary_cost"],
                "cost_per_load": s["cost_per_load"],
                "avg_transit_hours": s["avg_transit_hours"],
                "active_rdc_count": len(s["active_rdcs"]),
            }
        )

    output = {"scenarios": scenarios, "demand_sensitivity": sensitivity}
    with open(BASE_DIR / "week4_optimization_results.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print("=== WEEK 4 SUPPLY CHAIN OPTIMIZATION RESULTS ===")
    for s in scenarios:
        print(
            f"\n{s['scenario']}\n"
            f"  Total Cost: ${s['total_monetary_cost']:,.0f} (${s['cost_per_load']:,.2f}/load) | "
            f"Avg Transit: {s['avg_transit_hours']:.2f} hrs\n"
            f"  Active RDCs ({len(s['active_rdcs'])}): {', '.join(s['active_rdcs'])}\n"
            f"  Port Flows: {s['port_flows']}"
        )


if __name__ == "__main__":
    main()
