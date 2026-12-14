"""Tests for the warp-bubble analogue Cloud-9 note.

Guards the note drafted from the Lawrence AI Solutions reel and project
page: the note must exist, carry the escape figures and the prediction
qualification, keep its limits on its face, and have the required
sections. It does not contain an index-count check.
"""

import unittest
from pathlib import Path

DRAFT_ROOT = Path(__file__).resolve().parent.parent
NOTE_PATH = DRAFT_ROOT / "docs" / "warp-bubble-analogue-signal.md"


class WarpBubbleNoteTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(NOTE_PATH.is_file(), f"note missing: {NOTE_PATH}")
        self.text = NOTE_PATH.read_text(encoding="utf-8")

    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Reel check",
                        "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_states_escape_figures(self):
        self.assertIn("74% escaped", self.text)
        self.assertIn("42% escaped", self.text)
        self.assertIn("5.9% escaped", self.text)
        self.assertIn("dc2e6dqnj2vs73dgjpc0", self.text)

    def test_note_states_prediction_qualification(self):
        self.assertIn("17.7%", self.text)
        self.assertIn("6.3%", self.text)
        self.assertIn("v3 companion prediction", self.text)

    def test_note_states_limits(self):
        self.assertIn("creator-reported", self.text)
        self.assertIn("not a physical warp engine", self.text)
        self.assertIn("No assembly index was measured", self.text)


if __name__ == "__main__":
    unittest.main()
