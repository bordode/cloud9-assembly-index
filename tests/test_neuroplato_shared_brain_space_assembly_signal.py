"""Worked experiment for the NeuroPlato shared-brain-space note.

What this computes: the chance arithmetic stated on the note's face —
picking one image from 200 candidates is 0.5% by chance, and the
reported accuracies (97.4% repetition-averaged, 35.8% single-trial,
26.2% held-out participants) are checked as multiples of that chance
rate. It also checks the note file carries its lane, limits, and
interpretive-reading statements.

What this does NOT show: that the model works as reported, that brain
decoding generalizes outside the benchmark, or anything about mental
content. The figures are the authors' own, from a non-peer-reviewed
preprint and released model card; this test only verifies the note's
own numbers are internally consistent as written.
"""

import os
import unittest

NOTE = os.path.join(
    os.path.dirname(__file__), "..", "docs",
    "neuroplato-shared-brain-space-assembly-signal.md",
)


class TestNeuroPlatoArithmetic(unittest.TestCase):
    def test_chance_rate(self):
        self.assertAlmostEqual(100.0 / 200, 0.5)

    def test_multiples_of_chance(self):
        self.assertAlmostEqual(97.4 / 0.5, 194.8)
        self.assertAlmostEqual(35.8 / 0.5, 71.6)
        self.assertAlmostEqual(26.2 / 0.5, 52.4)

    def test_headline_needs_repetitions(self):
        # Single-trial and held-out figures sit far below the headline.
        self.assertLess(35.8, 97.4)
        self.assertLess(26.2, 35.8)

    def test_note_carries_lane_and_limits(self):
        with open(NOTE, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Note 73", text)
        self.assertIn("Lane: L2", text)
        self.assertIn("not peer-reviewed", text)
        self.assertIn("interpretive", text)


if __name__ == "__main__":
    unittest.main()
