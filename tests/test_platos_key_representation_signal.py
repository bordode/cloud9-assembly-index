"""Worked-experiment tests for Cloud-9 note #20:
docs/platos-key-representation-signal.md
("Plato's Key: factual representations that transfer between LLMs").

What this computes
------------------
Recomputations from the note's own stated inputs: transfer accuracy
relative to the self-swap reference (41% vs 55%), illustrative absolute
accuracies implied by the chained-rotation (99%) and 256-PC (74%)
retention medians, the dark-memory recovery contrast (18% vs <=1.1%),
scale arithmetic (12 models / 8 families / 20 pairs / 8,800 facts /
16 relations / <5,000 training facts / 1.5B-27B parameters), source-vs-
body numerical consistency, and the Nov 2026 chronology. Framing guards
assert the lane, limits, and attribution exactly as the note states them.

What this does NOT show
-----------------------
It does not verify the Hazy Research result itself, re-run any LLM
experiment, or measure a Cloud-9 assembly index (the note says the
result does not either). Several headline percentages arrive without
raw counts or denominators in the note; those absences are asserted
plainly as findings rather than filled in. Retention medians applied
to the 41% median below are illustrative arithmetic only: a median of
per-pair ratios need not equal the ratio of medians.
"""
import re
import unittest
from datetime import date
from pathlib import Path


def _load_note() -> str:
    here = Path(__file__).resolve().parent
    candidates = [
        here / ".." / "docs" / "platos-key-representation-signal.md",
        here / ".." / "sources" / "platos-key-representation-signal.md",
    ]
    for c in candidates:
        if c.exists():
            return c.read_text(encoding="utf-8")
    raise FileNotFoundError(f"note not found in {[str(c) for c in candidates]}")


NOTE = _load_note()


class TestQuantitativeClaims(unittest.TestCase):
    def test_transfer_vs_self_swap(self):
        self.assertIn("Median transfer accuracy was 41%", NOTE)
        self.assertIn("55% for a recipient self-swap", NOTE)
        # Recomputed: 14 percentage-point gap; transfer reaches ~74.5%
        # of the self-swap reference, a ~25.5% relative shortfall.
        self.assertEqual(55 - 41, 14)
        self.assertAlmostEqual(41 / 55 * 100, 74.545, places=3)
        self.assertAlmostEqual((55 - 41) / 55 * 100, 25.455, places=3)

    def test_retention_medians_illustrative_absolute(self):
        self.assertIn("retained a median 99% of direct rotation accuracy", NOTE)
        self.assertIn("256 principal components per LLM retained a median 74%", NOTE)
        # Illustrative only (median-of-ratios caveat in module docstring):
        self.assertAlmostEqual(0.99 * 41, 40.59, places=2)   # chained
        self.assertAlmostEqual(0.74 * 41, 30.34, places=2)   # 256 PCs
        # FLAG (coincidence guard): 41/55 = 74.5% is numerically near the
        # unrelated 74% PC-retention figure; the note keeps them distinct
        # and so must any reader -- asserted here so they are not conflated.
        self.assertNotAlmostEqual(41 / 55 * 100, 74.0, places=1)

    def test_dark_memory_contrast(self):
        self.assertIn('recovered 18% of the recipient\'s "dark memories"', NOTE)
        self.assertIn("no control recovered more than 1.1%", NOTE)
        # Recomputed bounds: >=16.9 pp gap, >=16.36x the best control.
        self.assertAlmostEqual(18 - 1.1, 16.9, places=1)
        self.assertAlmostEqual(18 / 1.1, 16.364, places=3)
        self.assertGreater(18 / 1.1, 16)

    def test_scale_arithmetic(self):
        for token in ("12 base LLMs", "eight families", "20 model pairs",
                      "8,800 facts across 16 relations", "1.5B–27B parameters"):
            self.assertIn(token, NOTE)
        self.assertEqual(8800 / 16, 550)          # mean facts/relation if even
        self.assertEqual(12 / 8, 1.5)             # mean models/family
        self.assertEqual(27 / 1.5, 18)            # 18x parameter span
        self.assertEqual(27 - 1.5, 25.5)          # 25.5B absolute span

    def test_training_facts_bound(self):
        self.assertIn("fewer than 5,000 training facts", NOTE)
        # <5,000 is <56.8% of the 8,800-fact set; exact count unstated.
        self.assertAlmostEqual(5000 / 8800 * 100, 56.818, places=3)
        self.assertLess(4999 / 8800, 0.5682)

    def test_pair_coverage_denominator_unspecified(self):
        # FLAG: 12 models admit 132 ordered / 66 unordered pairs; the note
        # does not say whether its 20 pairs are ordered (donor->recipient
        # direction matters for a swap), so coverage is 15.2% or 30.3%
        # depending on the unstated convention. Asserted at true state.
        self.assertEqual(12 * 11, 132)
        self.assertEqual(12 * 11 // 2, 66)
        self.assertAlmostEqual(20 / 132 * 100, 15.152, places=3)
        self.assertAlmostEqual(20 / 66 * 100, 30.303, places=3)
        self.assertNotIn("ordered", NOTE)
        self.assertNotIn("unordered", NOTE)

    def test_missing_denominators_and_uncertainty(self):
        # FLAG: no raw counts behind 41/55/18/1.1%, no dark-memory
        # denominator, no per-pair spread, no confidence interval, and no
        # hidden-state dimension -- so 256 PCs cannot be expressed as a
        # fraction of full width from the note alone.
        for absent in ("confidence interval", "standard error",
                       "hidden dimension", "±"):
            self.assertNotIn(absent, NOTE)
        self.assertIsNone(re.search(r"\b\d+\s*/\s*\d+\b", NOTE))

    def test_body_source_numerical_consistency(self):
        body, _, sources = NOTE.partition("## Sources")
        for token in ("12", "20", "8,800", "41%", "55%", "99%", "74%",
                      "256", "18%", "1.1%"):
            self.assertIn(token, body, token)
            self.assertIn(token, sources, token)
        # 16 relations / <5,000 training facts appear in body only.
        self.assertIn("16 relations", body)
        self.assertNotIn("16 relations", sources)

    def test_chronology(self):
        self.assertIn("Blog post, 25 November 2026", NOTE)
        self.assertIn("Instagram reel, 29 November 2026", NOTE)
        self.assertIn("read directly on 2026-11-30", NOTE)
        blog, reel, read = date(2026, 11, 25), date(2026, 11, 29), date(2026, 11, 30)
        self.assertEqual((reel - blog).days, 4)
        self.assertEqual((read - blog).days, 5)
        self.assertEqual((read - reel).days, 1)
        self.assertLess(blog, reel)
        self.assertLess(reel, read)


class TestFramingGuards(unittest.TestCase):
    def test_lane_and_evidence_status(self):
        self.assertIn("Lane: L2 (reported result, narrow scope)", NOTE)
        self.assertIn("lab report, not a peer-reviewed paper", NOTE)
        self.assertIn("scope is factual recall in base LLMs", NOTE)
        self.assertIn("reported, not presented as peer-reviewed", NOTE)

    def test_interpretive_marking_and_limits(self):
        self.assertIn("The Cloud-9 reading is interpretive and marked as such", NOTE)
        self.assertIn("## The Cloud-9 reading (interpretive)", NOTE)
        self.assertIn("not a claim about consciousness or a universal mind", NOTE)
        self.assertIn("does not measure a Cloud-9 assembly index", NOTE)
        self.assertIn("should not be read beyond factual recall in the tested "
                      "base models until independent replication", NOTE)

    def test_open_territory_named(self):
        for item in ("multi-hop reasoning", "post-trained LLMs",
                     "larger models", "other modalities"):
            self.assertIn(item, NOTE)
        self.assertIn("remain to be tested", NOTE)

    def test_method_as_stated(self):
        self.assertIn("a rotation and one global scale, fit in closed form", NOTE)
        self.assertIn("without gradient descent", NOTE)
        self.assertIn("swaps a single hidden state", NOTE)
        self.assertIn("Platonic Representation Hypothesis", NOTE)
        self.assertIn("partly interchangeable", NOTE)

    def test_attribution_and_discovery_route(self):
        self.assertIn("Cloud-9 Research Collective", NOTE)
        self.assertIn("prepared by Ari for Dean Bordode", NOTE)
        self.assertIn("Hazy Research, Stanford (2026)", NOTE)
        self.assertIn("Hatsu (@hatsunama)", NOTE)
        # Reel credited twice as discovery route only, never as evidence.
        self.assertEqual(NOTE.count("discovery route only"), 2)
        self.assertIn("claims above rest on the Hazy Research post", NOTE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
