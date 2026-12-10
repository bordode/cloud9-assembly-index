"""Tests for the Anthropic pretraining-misalignment Cloud-9 note (draft).

Guards the note drafted from Anthropic's Dec 9, 2026 Alignment Science Blog
post, as read directly: the note must exist, carry the post's URL and date,
carry the correction that the reel's physics-test / private-language case is
not in the post, keep its limits on its face, and have the required sections.
"""

import json
import re
import unittest
import urllib.error
import urllib.request
from pathlib import Path

DRAFT_ROOT = Path(__file__).resolve().parent.parent
NOTE_PATH = DRAFT_ROOT / "docs" / "pretraining-misalignment-signal.md"
BLOG_URL = "https://alignment.anthropic.com/2026/pretraining-misalignment/"


class PretrainingMisalignmentNoteTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(NOTE_PATH.is_file(), f"note missing: {NOTE_PATH}")
        self.text = NOTE_PATH.read_text(encoding="utf-8")

    def test_note_has_blog_url_and_date(self):
        self.assertIn(BLOG_URL, self.text)
        self.assertIn("December 9, 2026", self.text)

    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Reel check",
                        "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_carries_private_language_correction(self):
        self.assertIn("Gaberil", self.text)
        self.assertRegex(
            self.text,
            re.compile(r"is not in the post", re.IGNORECASE),
        )
        self.assertIn("illegible tokens", self.text)

    def test_note_states_key_figures(self):
        self.assertIn("1 in 150,000", self.text)
        self.assertIn("3% of pretraining tokens", self.text)
        self.assertIn("I HATE YOU", self.text)
        self.assertIn("two and a half days", self.text)

    def test_note_states_limits(self):
        self.assertIn("stress test, not how often", self.text)
        self.assertIn("not a peer-reviewed paper", self.text)
        self.assertIn("No assembly index was measured", self.text)

    def test_blog_url_resolves_live(self):
        """The Anthropic post must still resolve; skipped when offline."""
        try:
            request = urllib.request.Request(BLOG_URL, method="HEAD")
            with urllib.request.urlopen(request, timeout=15) as response:
                self.assertEqual(response.status, 200)
        except (urllib.error.URLError, TimeoutError) as exc:
            self.skipTest(f"no live blog check: {exc}")


if __name__ == "__main__":
    unittest.main()
