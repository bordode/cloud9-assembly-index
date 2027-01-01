"""Worked tests for note 75; they validate audit bookkeeping, not Langlands."""
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))
from langlands_claim_audit import run, semantic_gap_example, verdict


class Note75Tests(unittest.TestCase):
    def test_primary_counts_and_ratios(self):
        result = run()
        self.assertEqual(result["lean_lines"], 18_164_373)
        self.assertEqual(result["lean_files"], 129_496)
        self.assertEqual(result["checks_passed"], 6)
        self.assertEqual(result["checks_no_verdict"], 2)
        self.assertEqual(result["checks_rejected"], 0)
        self.assertAlmostEqual(result["lines_per_file"], 140.27, places=2)
        self.assertAlmostEqual(result["challenge_share_of_lines"], 0.00208, places=5)
        self.assertAlmostEqual(result["con_ron_prefix_coverage"], 0.718, places=3)

    def test_semantic_gap_is_real(self):
        gap = semantic_gap_example()
        self.assertTrue(gap["formal_statement_passes"])
        self.assertFalse(gap["intended_headline_passes"])
        self.assertEqual(gap["counterexample"], 0)

    def test_verdict_refuses_proved_while_semantics_open(self):
        self.assertEqual(
            verdict(6, 2, 0, semantic_audit_open=True),
            "formal_checks_strong_semantics_open",
        )
        self.assertEqual(
            verdict(8, 0, 0, semantic_audit_open=False),
            "all_recorded_gates_passed",
        )
        self.assertEqual(
            verdict(6, 1, 1, semantic_audit_open=True),
            "rejected_by_a_checker",
        )

    def test_note_and_index_markers(self):
        note = (ROOT / "docs/anonymous-langlands-lean-assembly-signal.md").read_text()
        for marker in (
            "Note 75",
            "constantterm/gln",
            "18,164,373",
            "6 of 8 checks passed",
            "Whether they say what their names suggest",
            "formal checks strong, semantics open",
            "https://math.mit.edu/~drew/gln/",
        ):
            self.assertIn(marker, note)
        index = json.loads((ROOT / "docs/research-notes.json").read_text())
        note_entries = [
            entry for entry in index["notes"]
            if entry.get("file") ==
            "docs/anonymous-langlands-lean-assembly-signal.md"
        ]
        self.assertEqual(len(note_entries), 1)


if __name__ == "__main__":
    unittest.main()
