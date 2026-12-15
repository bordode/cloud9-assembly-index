"""Tests for the Laplace resonance Cloud-9 note.

Guards the note drafted from the @ordomirabilis sonification reel and
published sources on the Io-Europa-Ganymede Laplace resonance: the note
must exist, carry the 4:2:1 ratio and orbital periods, keep its limits
on its face, and have the required sections. It does not contain an
index-count check.
"""

import unittest
from pathlib import Path

DRAFT_ROOT = Path(__file__).resolve().parent.parent
NOTE_PATH = DRAFT_ROOT / "docs" / "laplace-resonance-moons-signal.md"


class LaplaceResonanceNoteTests(unittest.TestCase):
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

    def test_note_states_resonance_figures(self):
        self.assertIn("4:2:1", self.text)
        self.assertIn("1.769", self.text)
        self.assertIn("3.551", self.text)
        self.assertIn("7.155", self.text)
        self.assertIn("n_Io − 3n_Europa + 2n_Ganymede = 0", self.text)

    def test_note_states_limits(self):
        self.assertIn("the moons make no sound", self.text)
        self.assertIn("No assembly index was measured", self.text)
        self.assertIn("full paper not read", self.text)


if __name__ == "__main__":
    unittest.main()
