"""Tests for the Neptune-Pluto fifth Cloud-9 note.

Guards the note drafted from the @ordomirabilis sonification reel and
published sources on the Neptune-Pluto 3:2 mean-motion resonance: the
note must exist, carry the 3:2 ratio and orbital periods, keep its
limits on its face, and have the required sections. It does not
contain an index-count check.
"""

import unittest
from pathlib import Path

DRAFT_ROOT = Path(__file__).resolve().parent.parent
NOTE_PATH = DRAFT_ROOT / "docs" / "neptune-pluto-fifth-signal.md"


class NeptunePlutoFifthNoteTests(unittest.TestCase):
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
        self.assertIn("3:2", self.text)
        self.assertIn("164.8", self.text)
        self.assertIn("247.9", self.text)
        self.assertIn("16–17 AU", self.text)

    def test_note_states_limits(self):
        self.assertIn("approximately, not exactly, 3:2", self.text)
        self.assertIn("not a sound either planet emits", self.text)
        self.assertIn("no assembly index was measured", self.text)
        self.assertIn("full paper not read", self.text)
        self.assertNotIn("Review-only", self.text)


if __name__ == "__main__":
    unittest.main()
