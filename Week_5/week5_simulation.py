"""
Week 5: Simulation and Scenario Analysis for Logistics Operations.

Simulates 365-day stochastic inventory replenishment and cross-border port lead-time
dynamics at a Regional Distribution Center (Dallas, TX RDC fed by Laredo & El Paso)
across 500 Monte Carlo replications per scenario.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent

HOLDING_COST_PER_LOAD_DAY = 45.0
STOCKOUT_PENALTY_PER_LOAD = 950.0
ORDER_FIXED_COST = 1200.0


def simulate_single_replication(
    rng: np.random.Generator,
    days: int = 365,
    mean_daily_demand: float = 150.0,
    demand_cv: float = 0.22,
    reorder_point: float = 350.0,
    order_up_to: float = 900.0,
    base_lead_days: float = 1.8,
    delay_prob: float = 0.05,
    delay_extra_days: float = 2.5,
    dual_sourcing: bool = False,
) -> dict[str, Any]:
    """Run one 365-day stochastic simulation of RDC inventory and border arrivals."""
    on_hand = float(order_up_to * 0.75)
    # Pipeline: list of (arrival_day, qty)
    pipeline: list[tuple[int, float]] = []

    total_demand = 0.0
    total_fulfilled = 0.0
    total_stockout = 0.0
    total_holding_cost = 0.0
    total_stockout_cost = 0.0
    total_order_cost = 0.0
    order_count = 0
    stockout_days = 0

    daily_inv_trace: list[float] = []
    daily_stockout_trace: list[float] = []

    for day in range(days):
        # 1. Receive scheduled arrivals
        arriving = sum(qty for arr_day, qty in pipeline if arr_day == day)
        pipeline = [(arr_day, qty) for arr_day, qty in pipeline if arr_day > day]
        on_hand += arriving

        # 2. Realize stochastic daily demand (seasonal wave + Gamma noise)
        seasonal_factor = 1.0 + 0.12 * np.sin(2.0 * np.pi * day / 365.0)
        mu = mean_daily_demand * seasonal_factor
        shape = 1.0 / (demand_cv**2)
        scale = mu / shape
        demand = float(rng.gamma(shape, scale))
        total_demand += demand

        # 3. Fulfill demand or record stockout (lost/expedited)
        if on_hand >= demand:
            on_hand -= demand
            total_fulfilled += demand
            stockout = 0.0
        else:
            fulfilled = max(0.0, on_hand)
            stockout = demand - fulfilled
            on_hand = 0.0
            total_fulfilled += fulfilled
            total_stockout += stockout
            stockout_days += 1

        total_holding_cost += on_hand * HOLDING_COST_PER_LOAD_DAY
        total_stockout_cost += stockout * STOCKOUT_PENALTY_PER_LOAD

        daily_inv_trace.append(on_hand)
        daily_stockout_trace.append(stockout)

        # 4. Inventory position review & replenishment order
        in_transit = sum(qty for _, qty in pipeline)
        inv_position = on_hand + in_transit
        if inv_position <= reorder_point:
            order_qty = max(0.0, order_up_to - inv_position)
            if order_qty > 0:
                order_count += 1
                total_order_cost += ORDER_FIXED_COST
                if dual_sourcing:
                    # Split 65% Laredo / 35% El Paso with independent delay draws
                    q1 = order_qty * 0.65
                    q2 = order_qty * 0.35
                    lt1 = int(np.ceil(rng.lognormal(np.log(base_lead_days), 0.25) + (delay_extra_days if rng.random() < delay_prob else 0.0)))
                    lt2 = int(np.ceil(rng.lognormal(np.log(base_lead_days + 0.3), 0.20) + (delay_extra_days * 0.6 if rng.random() < (delay_prob * 0.5) else 0.0)))
                    pipeline.append((day + max(1, lt1), q1))
                    pipeline.append((day + max(1, lt2), q2))
                else:
                    lt = int(np.ceil(rng.lognormal(np.log(base_lead_days), 0.25) + (delay_extra_days if rng.random() < delay_prob else 0.0)))
                    pipeline.append((day + max(1, lt), order_qty))

    fill_rate = (total_fulfilled / total_demand * 100.0) if total_demand > 0 else 100.0
    total_cost = total_holding_cost + total_stockout_cost + total_order_cost

    return {
        "total_cost": total_cost,
        "holding_cost": total_holding_cost,
        "stockout_cost": total_stockout_cost,
        "order_cost": total_order_cost,
        "fill_rate_pct": fill_rate,
        "stockout_days": stockout_days,
        "total_stockout_loads": total_stockout,
        "avg_on_hand": float(np.mean(daily_inv_trace)),
        "order_count": order_count,
        "inv_trace": daily_inv_trace,
        "stockout_trace": daily_stockout_trace,
    }


def run_scenario(
    name: str,
    n_replications: int = 500,
    seed: int = 42,
    **sim_kwargs: Any,
) -> tuple[dict[str, Any], pd.DataFrame, list[float]]:
    """Run n_replications of a scenario and return summary stats, rep DataFrame, and sample trace."""
    rng = np.random.default_rng(seed)
    records = []
    sample_trace: list[float] = []

    for r in range(n_replications):
        res = simulate_single_replication(rng, **sim_kwargs)
        if r == 0:
            sample_trace = res["inv_trace"]
        records.append(
            {
                "scenario": name,
                "replication": r,
                "total_cost": res["total_cost"],
                "holding_cost": res["holding_cost"],
                "stockout_cost": res["stockout_cost"],
                "order_cost": res["order_cost"],
                "fill_rate_pct": res["fill_rate_pct"],
                "stockout_days": res["stockout_days"],
                "avg_on_hand": res["avg_on_hand"],
            }
        )

    df = pd.DataFrame(records)
    summary = {
        "scenario": name,
        "replications": n_replications,
        "mean_total_cost": round(float(df["total_cost"].mean()), 2),
        "std_total_cost": round(float(df["total_cost"].std()), 2),
        "p95_total_cost": round(float(df["total_cost"].quantile(0.95)), 2),
        "mean_holding_cost": round(float(df["holding_cost"].mean()), 2),
        "mean_stockout_cost": round(float(df["stockout_cost"].mean()), 2),
        "mean_order_cost": round(float(df["order_cost"].mean()), 2),
        "mean_fill_rate_pct": round(float(df["fill_rate_pct"].mean()), 2),
        "p05_fill_rate_pct": round(float(df["fill_rate_pct"].quantile(0.05)), 2),
        "mean_stockout_days": round(float(df["stockout_days"].mean()), 2),
        "mean_avg_on_hand": round(float(df["avg_on_hand"].mean()), 1),
    }
    return summary, df, sample_trace


def main() -> None:
    configs = [
        ("S1: Baseline Lean Policy", dict(reorder_point=350, order_up_to=900, delay_prob=0.05, dual_sourcing=False)),
        ("S2: Border Congestion Stress", dict(reorder_point=350, order_up_to=900, delay_prob=0.22, dual_sourcing=False)),
        ("S3: Safety-Stock Buffer", dict(reorder_point=550, order_up_to=1150, delay_prob=0.22, dual_sourcing=False)),
        ("S4: Dual-Port Diversification", dict(reorder_point=450, order_up_to=1000, delay_prob=0.22, dual_sourcing=True)),
    ]

    summaries = []
    all_reps = []
    traces = {}

    for idx, (name, kwargs) in enumerate(configs):
        summary, rep_df, trace = run_scenario(name, n_replications=500, seed=100 + idx, **kwargs)
        summaries.append(summary)
        all_reps.append(rep_df)
        traces[name] = trace

    rep_combined = pd.concat(all_reps, ignore_index=True)
    rep_combined.to_csv(BASE_DIR / "week5_simulation_replications.csv", index=False)

    with open(BASE_DIR / "week5_simulation_summary.json", "w", encoding="utf-8") as f:
        json.dump({"summaries": summaries, "sample_traces": traces}, f, indent=2)

    print("=== WEEK 5 MONTE CARLO SIMULATION RESULTS (500 REPLICATIONS x 365 DAYS) ===")
    for s in summaries:
        print(
            f"\n{s['scenario']}\n"
            f"  Mean Cost: ${s['mean_total_cost']:,.0f} (P95: ${s['p95_total_cost']:,.0f}) | "
            f"Holding: ${s['mean_holding_cost']:,.0f} | Stockout: ${s['mean_stockout_cost']:,.0f}\n"
            f"  Mean Fill Rate: {s['mean_fill_rate_pct']:.2f}% (P05: {s['p05_fill_rate_pct']:.2f}%) | "
            f"Stockout Days/Yr: {s['mean_stockout_days']:.1f}"
        )


if __name__ == "__main__":
    main()
