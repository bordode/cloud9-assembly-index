"""Tests that the research-notes index corresponds to the tree.

The index/tree checks are set-based, not count-based: every index entry
must resolve to a file, no file may be listed twice, and every file
matching the documented research-note definition must be indexed.
"""

import json
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_PATH = REPO_ROOT / "docs"
INDEX_PATH = DOCS_PATH / "research-notes.json"

# Exact, documented legacy exceptions; all new notes use *-signal.md.
LEGACY_NOTE_PATHS = {
    "docs/senescent-cells-raman-barcode.md",
    "docs/neurons-steering-humanoids.md",
    "docs/othello-world-model-interpretability.md",
}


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

    def test_every_research_note_file_is_indexed(self):
        """Every documented note file must have a corresponding index entry."""
        convention_notes = {
            f"docs/{path.name}"
            for path in DOCS_PATH.glob("*-signal.md")
            if path.is_file()
        }
        note_files = convention_notes | LEGACY_NOTE_PATHS
        indexed_files = {entry["file"] for entry in self.entries}

        self.assertTrue(
            LEGACY_NOTE_PATHS.issubset(indexed_files),
            "legacy note exceptions missing from index: "
            f"{sorted(LEGACY_NOTE_PATHS - indexed_files)}",
        )
        self.assertEqual(
            indexed_files,
            note_files,
            "research-note/index mismatch; "
            f"unindexed note files: {sorted(note_files - indexed_files)}; "
            f"indexed files outside note definition: "
            f"{sorted(indexed_files - note_files)}",
        )
