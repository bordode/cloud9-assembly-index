"""Tests for the quantum-torment Cloud-9 note.

Guards the note filed from the IFLScience piece on quantum immortality
(Aranyosi, Ratio 2012, DOI 10.1111/j.1467-9329.2012.00540.x): the note must
exist, carry the paper's DOI, carry the correction that many-worlds is an
interpretation rather than an established result, keep its limits on its
face, and be listed in the research-notes index.
"""

import json
import re
import unittest
import urllib.error
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
NOTE_PATH = REPO_ROOT / "docs" / "quantum-torment-many-worlds-signal.md"
INDEX_PATH = REPO_ROOT / "docs" / "research-notes.json"
DOI = "10.1111/j.1467-9329.2012.00540.x"


class QuantumTormentNoteTests(unittest.TestCase):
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

    def test_note_carries_interpretation_correction(self):
        self.assertIn("many-worlds is an interpretation", self.text.lower())
        self.assertIn("not an established result", self.text)

    def test_note_states_limits(self):
        self.assertIn("untestable in practice", self.text)
        self.assertIn("the full paper was not read", self.text)
        self.assertRegex(
            self.text,
            re.compile(r"thought experiment, not something to run",
                       re.IGNORECASE),
        )

    def test_note_names_paper_and_date(self):
        self.assertIn("Aranyosi", self.text)
        self.assertIn("Ratio", self.text)
        self.assertIn("2012", self.text)
        self.assertIn("Lewis", self.text)
        self.assertIn("Struldbrugg", self.text)

    def test_index_lists_note(self):
        self.assertTrue(INDEX_PATH.is_file(), f"index missing: {INDEX_PATH}")
        index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        entries = [e for e in index["notes"]
                   if e["file"] == "docs/quantum-torment-many-worlds-signal.md"]
        self.assertEqual(len(entries), 1, "note must appear once in the index")
        title = self.text.splitlines()[0].lstrip("# ").strip()
        self.assertEqual(entries[0]["title"], title)
        self.assertGreaterEqual(len(index["notes"]), 45)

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
        self.assertIn("quantum torment",
                      " ".join(message.get("title", [])).lower())


if __name__ == "__main__":
    unittest.main()
