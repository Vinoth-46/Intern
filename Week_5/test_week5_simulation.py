"""Unit tests for Week 5 Monte Carlo Logistics Simulation."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from week5_simulation import run_scenario


class TestWeek5Simulation(unittest.TestCase):
    def test_congestion_increases_stockouts_and_cost(self) -> None:
        s1, _, _ = run_scenario("Baseline", n_replications=50, seed=10, reorder_point=350, order_up_to=900, delay_prob=0.05)
        s2, _, _ = run_scenario("Congested", n_replications=50, seed=11, reorder_point=350, order_up_to=900, delay_prob=0.22)
        self.assertLess(s2["mean_fill_rate_pct"], s1["mean_fill_rate_pct"])
        self.assertGreater(s2["mean_total_cost"], s1["mean_total_cost"])

    def test_dual_sourcing_improves_fill_rate_over_congested_lean(self) -> None:
        s2, _, _ = run_scenario("Congested", n_replications=50, seed=11, reorder_point=350, order_up_to=900, delay_prob=0.22)
        s4, _, _ = run_scenario(
            "Dual",
            n_replications=50,
            seed=12,
            reorder_point=450,
            order_up_to=1000,
            delay_prob=0.22,
            dual_sourcing=True,
        )
        self.assertGreater(s4["mean_fill_rate_pct"], s2["mean_fill_rate_pct"])
        self.assertLess(s4["mean_total_cost"], s2["mean_total_cost"])


if __name__ == "__main__":
    unittest.main()
