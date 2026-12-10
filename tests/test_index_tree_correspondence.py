"""Tests that the research-notes index corresponds to the tree.

Rio's point, from his Dec 10 re-read at f6cf5a7: a count assertion
(``>= 44`` / ``>= 45``) stays green if every note were deleted and
replaced by the same number of different ones, and the two thresholds
disagree for no reason, so only the newest is a tripwire at all. What
actually catches a mistake is correspondence between the index and the
files on disk: every entry must resolve to a file in the tree, and no
file may be listed twice. This test never goes red when a note is
added, and goes red when the index and the tree disagree.
"""

import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = REPO_ROOT / "docs" / "research-notes.json"


class IndexTreeCorrespondenceTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(INDEX_PATH.is_file(), f"index missing: {INDEX_PATH}")
        self.index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        self.entries = self.index["notes"]

    def test_every_index_entry_resolves_to_a_file(self):
        """Each entry's file must exist in the tree (catches a dangling reference)."""
        missing = [e["file"] for e in self.entries
                   if not (REPO_ROOT / e["file"]).is_file()]
        self.assertEqual(missing, [], f"index entries with no file: {missing}")

    def test_no_file_listed_twice(self):
        """No file may appear twice in the index (catches a duplicate)."""
        files = [e["file"] for e in self.entries]
        duplicates = sorted({f for f in files if files.count(f) > 1})
        self.assertEqual(duplicates, [], f"files listed twice: {duplicates}")
