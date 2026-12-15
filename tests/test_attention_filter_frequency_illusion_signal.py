"""Tests for the attention-filter Cloud-9 note.

Guards the note drafted from the @metacognic RAS reel checked against
the primary literature: the note must exist, carry the bit-rate figures
with their provenance, keep its limits on its face, and have the
required sections. It does not contain an index-count check.
"""

import unittest
from pathlib import Path

DRAFT_ROOT = Path(__file__).resolve().parent.parent
NOTE_PATH = DRAFT_ROOT / "docs" / "attention-filter-frequency-illusion-signal.md"


class AttentionFilterNoteTests(unittest.TestCase):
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

    def test_note_states_figures_and_provenance(self):
        self.assertIn("11 million bits per second", self.text)
        self.assertIn("Zimmermann", self.text)
        self.assertIn("Zwicky", self.text)
        self.assertIn("Moruzzi and Magoun in 1949", self.text)
        self.assertIn("10 bits per second", self.text)

    def test_note_states_limits(self):
        self.assertIn("order-of-magnitude comparison, not a measurement", self.text)
        self.assertIn("simplification of distributed attention", self.text)
        self.assertIn("no assembly index was measured", self.text)


if __name__ == "__main__":
    unittest.main()
