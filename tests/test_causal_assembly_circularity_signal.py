"""Worked tests for note 74; they validate toy bookkeeping, not time travel."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
from causal_assembly_circularity import run, transitive_percolation, is_acyclic


class Note74Tests(unittest.TestCase):
    def test_poset_is_acyclic(self):
        self.assertTrue(is_acyclic(transitive_percolation(seed=1)))

    def test_penalty_lowers_proxy_by_construction(self):
        result = run(trials=200)
        self.assertLess(result["penalized_mean_relations"], result["mean_relations"])
        self.assertEqual(result["postselection_discarded_fraction"], 0.75)

    def test_note_and_index_markers(self):
        note = (ROOT / "docs/causal-set-assembly-pctc-circularity-signal.md").read_text()
        for marker in ("Note 74", "circular", "partially ordered", "not evidence",
                       "arXiv:2612.10509", "identification uncertain"):
            self.assertIn(marker, note)
        index = json.loads((ROOT / "docs/research-notes.json").read_text())
        note_entries = [
            entry for entry in index["notes"]
            if entry.get("file") ==
            "docs/causal-set-assembly-pctc-circularity-signal.md"
        ]
        self.assertEqual(len(note_entries), 1)


if __name__ == "__main__":
    unittest.main()
