"""Unit tests for Week 4 Supply Chain MILP Optimization."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from week4_optimization import (
    BASE_MARKET_DEMAND,
    BASE_PORT_CAPACITY,
    MARKETS,
    PORTS,
    RDC_CAPACITY,
    RDCS,
    solve_network_scenario,
)


class TestWeek4Optimization(unittest.TestCase):
    def test_baseline_feasibility_and_conservation(self) -> None:
        res = solve_network_scenario("Baseline Test")
        self.assertEqual(res["status"], "Optimal")
        self.assertEqual(res["total_demand"], sum(BASE_MARKET_DEMAND.values()))

        # Port capacity constraints
        for p in PORTS:
            self.assertLessEqual(res["port_flows"][p], BASE_PORT_CAPACITY[p] + 1e-6)

        # RDC capacity & conservation
        in_mat = np.array(res["inbound_matrix"])
        out_mat = np.array(res["outbound_matrix"])
        for j, rdc in enumerate(RDCS):
            inflow = float(in_mat[:, j].sum())
            outflow = float(out_mat[j, :].sum())
            self.assertAlmostEqual(inflow, outflow, places=2)
            self.assertLessEqual(inflow, RDC_CAPACITY[rdc] + 1e-6)

        # Market demand satisfaction
        for k, m in enumerate(MARKETS):
            self.assertAlmostEqual(float(out_mat[:, k].sum()), BASE_MARKET_DEMAND[m], places=2)

    def test_disruption_respects_laredo_cap(self) -> None:
        res = solve_network_scenario(
            "Laredo Cap Test",
            port_cap_override={"Laredo, TX": 3000},
            port_cost_override={"Laredo, TX": 250.0},
        )
        self.assertLessEqual(res["port_flows"]["Laredo, TX"], 3000.0 + 1e-6)

    def test_time_weighted_reduces_transit_hours(self) -> None:
        base = solve_network_scenario("Base")
        fast = solve_network_scenario("Fast", time_penalty_per_hour=120.0)
        self.assertLess(fast["avg_transit_hours"], base["avg_transit_hours"])


if __name__ == "__main__":
    unittest.main()
