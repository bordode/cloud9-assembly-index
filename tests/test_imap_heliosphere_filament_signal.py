"""Tests for the IMAP heliosphere filament Cloud-9 note.

Guards the note drafted from NASA's December 8, 2026 IMAP announcement,
read directly: the note must exist, carry the announcement date and URL,
carry the filament findings, keep its limits on its face, and have the
required sections. It does not contain an index-count check.
"""

import unittest
import urllib.error
import urllib.request
from pathlib import Path

DRAFT_ROOT = Path(__file__).resolve().parent.parent
NOTE_PATH = DRAFT_ROOT / "docs" / "imap-heliosphere-filament-signal.md"
NASA_URL = ("https://science.nasa.gov/science-research/heliophysics/"
            "filament-structure-found-at-solar-systems-edge-with-nasas-imap/")


class ImapFilamentNoteTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(NOTE_PATH.is_file(), f"note missing: {NOTE_PATH}")
        self.text = NOTE_PATH.read_text(encoding="utf-8")

    def test_note_has_announcement_date_and_url(self):
        self.assertIn("December 8, 2026", self.text)
        self.assertIn(NASA_URL, self.text)

    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Discovery check",
                        "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_states_filament_finding(self):
        self.assertIn("filament", self.text)
        self.assertIn("scalloped", self.text)
        self.assertIn("11-year cycle", self.text)
        self.assertIn("Lagrange point 1", self.text)
        self.assertIn("first evidence of such a vortex", self.text)

    def test_note_states_limits(self):
        self.assertIn("first six months", self.text)
        self.assertIn("origin is unconfirmed", self.text)
        self.assertIn("No assembly index was measured", self.text)

    def test_nasa_url_resolves_live(self):
        """The NASA announcement page must still resolve; skipped when offline."""
        try:
            request = urllib.request.Request(NASA_URL, method="HEAD")
            with urllib.request.urlopen(request, timeout=15) as response:
                self.assertEqual(response.status, 200)
        except (urllib.error.URLError, TimeoutError) as exc:
            self.skipTest(f"no live NASA check: {exc}")


if __name__ == "__main__":
    unittest.main()
