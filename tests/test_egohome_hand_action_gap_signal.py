"""Tests for the EgoHome Cloud-9 note (draft).

Guards the note drafted from Dohmann et al., arXiv:2612.08218, abstract read
directly: the note must exist, carry the arXiv identifier and submission
date, carry the hand-action gap figures, keep its limits on its face, and
have the required sections. It does not contain an index-count check.
"""

import unittest
import urllib.error
import urllib.request
from pathlib import Path

DRAFT_ROOT = Path(__file__).resolve().parent.parent
NOTE_PATH = DRAFT_ROOT / "docs" / "egohome-hand-action-gap-signal.md"
ARXIV_URL = "https://arxiv.org/abs/2612.08218"


class EgoHomeNoteTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(NOTE_PATH.is_file(), f"note missing: {NOTE_PATH}")
        self.text = NOTE_PATH.read_text(encoding="utf-8")

    def test_note_has_arxiv_id_and_date(self):
        self.assertIn("arXiv:2612.08218", self.text)
        self.assertIn("December 4, 2026", self.text)
        self.assertIn(ARXIV_URL, self.text)

    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Reel check",
                        "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_states_hand_action_gap(self):
        self.assertIn("417,912", self.text)
        self.assertIn("3,351", self.text)
        self.assertIn("no tested model scores above 50", self.text)
        self.assertIn("0.830", self.text)
        self.assertIn("0.560", self.text)

    def test_note_states_limits(self):
        self.assertIn("unrefereed preprint", self.text)
        self.assertIn("abstract was read directly", self.text)
        self.assertIn("full paper was not read", self.text)
        self.assertIn("No assembly index was measured", self.text)

    def test_arxiv_url_resolves_live(self):
        """The arXiv abstract page must still resolve; skipped when offline."""
        try:
            request = urllib.request.Request(ARXIV_URL, method="HEAD")
            with urllib.request.urlopen(request, timeout=15) as response:
                self.assertEqual(response.status, 200)
        except (urllib.error.URLError, TimeoutError) as exc:
            self.skipTest(f"no live arXiv check: {exc}")


if __name__ == "__main__":
    unittest.main()
