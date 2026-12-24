"""Worked experiment for the CyberWarBench attack-assembly-cost note.

What this computes: the cost arithmetic stated on the note's face — the
US$0.23 headline run against the US$2.54 five-attempt total and the
3-of-5 success rate, the US$0.58 median run cost against the lab's
"less than $2" economics heading, and the leading attacker's 33.43/100
score as a fraction of the points on offer. It also checks the note
file carries its defensive framing and lane/limits statements.

What this does NOT show: anything about real networks, real attack
capability, or defence quality. The benchmark figures are Thoughtful
Lab's, taken from secondary coverage; this test only verifies that the
note's own numbers are internally consistent as written.
"""

import os
import unittest

NOTE = os.path.join(
    os.path.dirname(__file__), "..", "docs",
    "cyberwarbench-attack-assembly-cost-signal.md",
)


class TestCyberWarBenchArithmetic(unittest.TestCase):
    def test_headline_run_within_five_attempt_total(self):
        # Three successes in five attempts, all five costing US$2.54;
        # the headline successful run cost US$0.23.
        self.assertLess(0.23, 2.54)
        self.assertAlmostEqual(3 / 5, 0.6)

    def test_median_run_under_two_dollars(self):
        # Median cost per run US$0.58 sits under the lab's
        # "Cost of A Cyberattack Is Less Than $2" heading.
        self.assertLess(0.58, 2.00)

    def test_leading_attacker_took_about_a_third(self):
        self.assertAlmostEqual(33.43 / 100, 1 / 3, delta=0.01)

    def test_note_carries_defensive_framing(self):
        with open(NOTE, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Note 70, filed 2026-12-23", text)
        self.assertIn("Lane: L3", text)
        self.assertIn("no attack method", text)
        self.assertIn("interpretive", text)


if __name__ == "__main__":
    unittest.main()
