"""Tests for the temporal-reflection Cloud-9 note.

Guards the note filed from the Technion time-reflection reel (Segal et al.,
Science 2026, DOI 10.1126/science.aek6411): the note must exist, carry the
paper's DOI, carry the correction that time itself did not reverse, keep its
limits on its face, and be listed in the research-notes index.
"""

import json
import re
import unittest
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
NOTE_PATH = REPO_ROOT / "docs" / "temporal-reflection-light-signal.md"
INDEX_PATH = REPO_ROOT / "docs" / "research-notes.json"
DOI = "10.1126/science.aek6411"


class TemporalReflectionNoteTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(NOTE_PATH.is_file(), f"note missing: {NOTE_PATH}")
        self.text = NOTE_PATH.read_text(encoding="utf-8")

    def test_note_has_doi(self):
        self.assertIn(DOI, self.text)

    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_carries_not_time_travel_correction(self):
        self.assertIn("time itself did not reverse", self.text.lower())
        self.assertRegex(
            self.text,
            re.compile(r"not time travel|nothing travels back in time",
                       re.IGNORECASE),
        )

    def test_note_states_limits(self):
        self.assertIn("ten-millionth", self.text)
        self.assertIn("photonic time-crystal laser is a prospect, not a result",
                      self.text)

    def test_note_names_paper_and_date(self):
        self.assertIn("Segal", self.text)
        self.assertIn("2026-12-03", self.text)

    def test_index_lists_note(self):
        self.assertTrue(INDEX_PATH.is_file(), f"index missing: {INDEX_PATH}")
        index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        entries = [e for e in index["notes"]
                   if e["file"] == "docs/temporal-reflection-light-signal.md"]
        self.assertEqual(len(entries), 1, "note must appear once in the index")
        title = self.text.splitlines()[0].lstrip("# ").strip()
        self.assertEqual(entries[0]["title"], title)
        self.assertGreaterEqual(len(index["notes"]), 44)

    def test_doi_resolves_live(self):
        """Crossref must know the DOI; skipped when there is no network."""
        try:
            with urllib.request.urlopen(
                    f"https://api.crossref.org/works/{DOI}",
                    timeout=15) as response:
                payload = json.loads(response.read())
        except (urllib.error.URLError, TimeoutError) as exc:
            self.skipTest(f"no live Crossref check: {exc}")
        message = payload["message"]
        self.assertEqual(message["DOI"], DOI)
        self.assertIn("time reflection",
                      " ".join(message.get("title", [])).lower())


if __name__ == "__main__":
    unittest.main()
