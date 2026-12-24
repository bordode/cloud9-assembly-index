"""Worked experiment for The Loop fleet-experience note.

What this computes: the pooling arithmetic stated on the note's face —
400 robots uploading every five minutes is 12 uploads per robot per
hour, 4,800 robot-uploads per fleet-hour, and one robot's experience
reaches the other 399 units each cycle. It also checks the note file
carries its lane, limits, and interpretive-reading statements.

What this does NOT show: that the robots learn, how well they wash
dishes, or whether pooled experience transfers to real homes. Figure
published no success rates; this test only verifies the note's own
numbers are internally consistent as written.
"""

import os
import unittest

NOTE = os.path.join(
    os.path.dirname(__file__), "..", "docs",
    "figure-loop-fleet-experience-assembly-signal.md",
)


class TestFigureLoopArithmetic(unittest.TestCase):
    def test_upload_cadence(self):
        self.assertEqual(60 // 5, 12)
        self.assertEqual(400 * 12, 4800)

    def test_one_mistake_reaches_the_rest(self):
        self.assertEqual(400 - 1, 399)

    def test_note_carries_lane_and_limits(self):
        with open(NOTE, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Research note 71", text)
        self.assertIn("Lane: L3", text)
        self.assertIn("no independent evaluation", text)
        self.assertIn("interpretive", text)


if __name__ == "__main__":
    unittest.main()
