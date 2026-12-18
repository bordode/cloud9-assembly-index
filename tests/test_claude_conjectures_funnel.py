"""Tests for the Claude Conjectures funnel experiment."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "experiments"))

from claude_conjectures_funnel import (  # noqa: E402
    CATALOG_SIZE, PRELIMINARY, cost_per_confirmed, funnel,
    grants_funded, scenarios,
)


class TestFunnel(unittest.TestCase):
    def test_catalog_is_small_fraction_of_candidates(self):
        # "Tens of thousands" of candidates -> 270 catalogued is a
        # selection funnel of at most a few percent.
        self.assertLess(funnel(10_000), 0.03)
        self.assertLess(funnel(90_000), 0.01)

    def test_preliminary_is_small_share_of_catalog(self):
        self.assertEqual(PRELIMINARY, 4)
        self.assertLess(PRELIMINARY / CATALOG_SIZE, 0.02)

    def test_cost_per_confirmed_depends_on_true_rate(self):
        # The whole economics hinge on the unknown true-positive rate:
        # a 1% rate costs 50x more per confirmed discovery than 50%.
        self.assertAlmostEqual(
            cost_per_confirmed(0.01) / cost_per_confirmed(0.50), 50.0)

    def test_cost_per_confirmed_at_full_truth_is_grant_size(self):
        self.assertEqual(cost_per_confirmed(1.0), 120_000)

    def test_invalid_rate_rejected(self):
        with self.assertRaises(ValueError):
            cost_per_confirmed(0)

    def test_grant_pool_covers_whole_catalog_cash(self):
        # $100M / $120k = 833 grants, more than the 270-entry catalog:
        # the headline pool is not the binding constraint on testing
        # every catalogued conjecture once.
        self.assertGreater(grants_funded(), CATALOG_SIZE)

    def test_scenarios_monotone(self):
        rows = scenarios()
        costs = [r["cash_cost_per_confirmed"] for r in rows]
        self.assertEqual(costs, sorted(costs, reverse=True))


if __name__ == "__main__":
    unittest.main()
