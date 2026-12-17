"""Worked-experiment tests for Cloud-9 note #27,
docs/cellgemma-cell-sentence-signal.md
("CellGemma: a cell read as a sentence, response read as a departure").

What this computes
------------------
Recomputes every quantitative claim the note states with enough inputs to
check: the 32/32 benchmark sweep as a rate, what "nearly 50% more signal"
means arithmetically on a labelled toy baseline, one-sixth of the stated
27B predecessor, and the screen arithmetic behind "over a million virtual
simulations" (nearly 20,000 genes + 15,000 drugs). Worked toys illustrate
the two design ideas the note describes in words only -- a cell as an
ordered sentence of one-token-per-gene units, and residual prediction
(only the genes departing from the average response). Where the note
gives a number with no denominator, metric, or inputs (the 50% signal
figure, "several" drugs, tumor-cell elimination), the tests assert that
absence plainly instead of inventing reference values. Framing guards pin
the lane, limits, attribution, and interpretive marking.

What this does NOT show
-----------------------
Nothing here validates CellGemma itself. The note is L2
(company-reported, preprint): the benchmarks are DeepMind's own, the
study is not peer-reviewed, and the lab result is a cell-line proof of
concept, not a clinical finding. These tests check only the note's
internal arithmetic and that its stated limits stay attached to its
claims. Toy numbers are labelled as toys and are not DeepMind data.
"""

import re
import unittest
from datetime import date
from pathlib import Path

NOTE_NAME = "cellgemma-cell-sentence-signal.md"


def load_note():
    """Resolve the note text: ../docs/<file> first, then ../sources/<file>."""
    here = Path(__file__).resolve().parent
    for candidate in (here.parent / "docs" / NOTE_NAME,
                      here.parent / "sources" / NOTE_NAME):
        if candidate.is_file():
            return candidate.read_text(encoding="utf-8")
    raise FileNotFoundError(
        f"{NOTE_NAME} not found under ../docs/ or ../sources/ relative to {here}")


NOTE = load_note()


class TestBenchmarkAndSignalClaims(unittest.TestCase):
    def test_all_32_benchmarks_is_a_complete_sweep(self):
        self.assertIn("beat the population-average baseline across all 32 "
                      "benchmark evaluations", NOTE)
        beaten, total = 32, 32
        self.assertEqual(beaten / total, 1.0)
        # "Only model" is a uniqueness claim with no stated denominator:
        # the note never says how many comparator models were in the study.
        self.assertIn("the only model in its study", NOTE)
        self.assertIsNone(re.search(r"\b\d+\s+(?:other\s+)?models\b", NOTE))
        # Nor any per-benchmark margin: the only percentage in the note is
        # the 50% signal figure checked below, stated twice (body and
        # sources line) and nowhere else.
        self.assertEqual(NOTE.count("%"), 2)
        self.assertEqual(NOTE.count("50%"), 2)

    def test_nearly_50_percent_more_signal_toy(self):
        self.assertIn("capturing nearly 50% more true biological signal "
                      "than a simple statistical average", NOTE)
        # Worked toy (labelled): the note gives no absolute signal values
        # and does not define the signal metric, so only the ratio can be
        # recomputed. On a toy baseline of 0.40 units, exactly 50% more
        # would be 0.60; "nearly" puts the reported value just under that.
        baseline = 0.40
        exactly_fifty_more = baseline * 1.50
        self.assertAlmostEqual(exactly_fifty_more, 0.60)
        nearly = baseline * 1.48  # illustrative reading of "nearly 50%"
        self.assertLess(nearly, exactly_fifty_more)
        self.assertGreater(nearly, baseline)
        # FLAG: the 50% figure cannot be reproduced from the note -- no
        # baseline value, no model value, no metric definition, and no
        # statement of whether it is averaged over the 32 benchmarks.
        self.assertNotIn("correlation", NOTE.lower())
        self.assertNotIn("r²", NOTE)
        self.assertIsNone(re.search(r"averaged (?:over|across) the 32", NOTE))

    def test_one_sixth_of_27b(self):
        self.assertIn("at one-sixth the size of its 27B model from last year",
                      NOTE)
        self.assertIn("built on the Gemma 4 E4B architecture", NOTE)
        # The stated inputs do recompute: one-sixth of 27B is 4.5B.
        self.assertAlmostEqual(27.0 / 6.0, 4.5)
        # FLAG: the note never states CellGemma's own parameter count, so
        # the implied ~4.5B cannot be cross-checked inside the note, and
        # the "E4B" in the architecture name is not decoded there either.
        self.assertIsNone(re.search(r"\b\d+(?:\.\d+)?B\b(?!\s+model from)",
                                    NOTE.replace("27B model from", "")))
        self.assertNotIn("parameters", NOTE.lower())


class TestScreenArithmetic(unittest.TestCase):
    def test_over_a_million_simulations_does_not_follow_from_screen_sizes(self):
        self.assertIn("ran over a million virtual simulations", NOTE)
        self.assertIn("a genome-wide screen of nearly 20,000 human genes "
                      "and a chemical screen of 15,000 drugs", NOTE)
        genes, drugs = 20_000, 15_000  # "nearly 20,000" taken at face value
        # FLAG: the two named screens sum to 35,000 items, which is not
        # over a million. Reaching 1,000,000 from 35,000 needs a further
        # multiplier above 28.57x (cell contexts, doses, combinations,
        # replicates) that the note never states. Asserted at true state;
        # the claim may be right in the source, but it does not reproduce
        # from the inputs the note gives.
        self.assertEqual(genes + drugs, 35_000)
        self.assertLess(genes + drugs, 1_000_000)
        self.assertGreater(1_000_000 / (genes + drugs), 28.5)
        # The pairwise product would overshoot the other way (300M), and
        # the note does not claim gene-by-drug combinations were simulated.
        self.assertEqual(genes * drugs, 300_000_000)
        self.assertNotIn("combinations of genes and drugs", NOTE)

    def test_screen_composition_ratios(self):
        # Ratios of the two stated screen sizes (the note itself states
        # neither ratio; these just fix the relative scale it reports).
        genes, drugs = 20_000, 15_000
        self.assertAlmostEqual(drugs / genes, 0.75)
        self.assertAlmostEqual(genes / (genes + drugs), 4 / 7)
        # The gene-screen size matches the gene-token vocabulary size:
        # the same "nearly 20,000" figure does both jobs in the note.
        self.assertEqual(NOTE.count("nearly 20,000"), 3)  # tokens, genes, source line

    def test_training_scale_has_no_split_or_composition(self):
        self.assertIn("trained on more than 564 million cell states", NOTE)
        # Labelled toy ratio only: 564M states over a ~20k gene vocabulary
        # is 28,200 states per gene token. The note does not state this,
        # and it is not a per-gene training count -- it only fixes scale.
        self.assertEqual(564_000_000 // 20_000, 28_200)
        # No denominator or composition is given: no cell-type count, no
        # train/test split, no donor or dataset count.
        for absent in ("cell types", "train/test", "held-out", "donors"):
            self.assertNotIn(absent, NOTE.lower())


class TestDesignIdeaToys(unittest.TestCase):
    def test_cell_sentence_one_token_per_gene_toy(self):
        self.assertIn("nearly 20,000 dedicated tokens give each human gene "
                      "a single whole unit", NOTE)
        self.assertIn('a "cell sentence" — an ordered sequence of its '
                      "active genes", NOTE)
        # Worked toy (labelled): with one whole token per gene, a cell
        # sentence's length is exactly its active-gene count, and order
        # is part of the representation (a permutation is a different
        # sentence). No active-gene count per cell is stated in the note.
        active = ["GPNMB", "TP53", "EGFR", "MYC"]
        sentence = list(active)  # one token per gene, order preserved
        self.assertEqual(len(sentence), len(active))
        self.assertNotEqual(sentence, list(reversed(sentence)))
        self.assertIsNone(re.search(r"\d[\d,]* active genes per cell", NOTE))

    def test_residual_prediction_toy(self):
        self.assertIn("predicts only the genes that shift upward or "
                      "downward relative to the expected average response",
                      NOTE)
        self.assertIn("rather than spending capacity on unchanged "
                      "background genes", NOTE)
        # Worked toy (labelled): average response vs this cell's response;
        # the residual is nonzero only where the cell departs from the
        # average, and only those genes need predicting.
        average = [0.10, -0.20, 0.00, 0.30, 0.05]
        this_cell = [0.10, 0.60, 0.00, -0.40, 0.05]
        residual = [round(c - a, 10) for c, a in zip(this_cell, average)]
        shifted = [i for i, r in enumerate(residual) if r != 0.0]
        self.assertEqual(shifted, [1, 3])
        self.assertAlmostEqual(residual[1], 0.80)   # upward departure
        self.assertAlmostEqual(residual[3], -0.70)  # downward departure
        # Sparsity illustration (toy): 2 of 5 genes carry the prediction.
        self.assertAlmostEqual(len(shifted) / len(average), 0.4)
        # The note states no shifted-gene count or fraction for real cells.
        self.assertIsNone(re.search(r"\d[\d,]* genes shift", NOTE))

    def test_four_treatment_categories_listed(self):
        # The note enumerates four input kinds; count them as stated.
        for kind in ("a small-molecule drug",
                     "a cytokine immune signal",
                     "a CRISPR genetic perturbation (including combinations)",
                     "a real-world treatment from patient tumor datasets"):
            self.assertIn(kind, NOTE)
        # Context pairing is stated per kind, in words only.
        self.assertIn("molecular structure for chemical drugs", NOTE)
        self.assertIn("local protein networks for gene and cytokine targets",
                      NOTE)


class TestLabProofOfConceptLimits(unittest.TestCase):
    def test_gpnmb_result_has_no_counts_or_rates(self):
        self.assertIn("raise expression of the antigen GPNMB on tumor cells",
                      NOTE)
        self.assertIn("Several prioritized drugs increased GPNMB expression "
                      "in thyroid cancer cell lines with low or "
                      "undetectable GPNMB", NOTE)
        self.assertIn("eliminated the tumor cells where CAR T cells alone "
                      "could not", NOTE)
        # Asserted absence: "several" has no count, the lab follow-up has
        # no denominator (how many prioritized drugs were tested), and
        # elimination has no percentage, replicate count, or effect size.
        # (The note's only percentages are the two 50% benchmark figures.)
        self.assertNotIn("hit rate", NOTE.lower())
        self.assertIsNone(re.search(r"\b\d+\s+of\s+(?:the\s+)?\d+\b", NOTE))
        self.assertIsNone(re.search(r"\breplicates?\b", NOTE.lower()))
        self.assertIsNone(re.search(r"\bfold[- ]change\b", NOTE.lower()))

    def test_not_clinical_not_medical_decision_making(self):
        self.assertIn("This is a cell-line result in a dish; no patient "
                      "was involved", NOTE)
        self.assertIn("the model is for research prioritization, not "
                      "medical decision-making", NOTE)
        self.assertIn("the lab result is a proof of concept in cell "
                      "lines, not a clinical finding", NOTE)
        self.assertIn("released under an Apache 2.0 licence for research use",
                      NOTE)


class TestFramingGuards(unittest.TestCase):
    def test_lane_and_source_limits(self):
        self.assertIn("Lane: L2 (company-reported, preprint)", NOTE)
        self.assertIn("The underlying study is a preprint and the "
                      "benchmarks are DeepMind's own", NOTE)
        self.assertIn("Findings are summarized from Google DeepMind's "
                      "launch post read directly on 2026-12-02", NOTE)
        self.assertIn("not peer-reviewed", NOTE)
        self.assertIn("reported, not presented as peer-reviewed", NOTE)

    def test_dates_order(self):
        # Introduced 1 December 2026; note dated and source read 2026-12-02,
        # one day later -- no claim predates its source.
        self.assertIn("introduced CellGemma on 1 December 2026", NOTE)
        self.assertIn("Research note — 2026-12-02", NOTE)
        self.assertEqual((date(2026, 12, 2) - date(2026, 12, 1)).days, 1)

    def test_interpretive_marking_and_attribution(self):
        self.assertIn("The Cloud-9 reading is interpretive and marked as such",
                      NOTE)
        self.assertIn("## The Cloud-9 reading (interpretive)", NOTE)
        self.assertIn("## The finding (reported)", NOTE)
        self.assertIn("Azizi & Barral, Google DeepMind (2026)", NOTE)
        self.assertIn("Cloud-9 Research Collective. Research note prepared "
                      "by Ari for Dean Bordode.", NOTE)
        # The reel is discovery route only; claims rest on the DeepMind post.
        self.assertIn("@creativelyange, Instagram reel DgcMibVha1B", NOTE)
        self.assertIn("The reel is the discovery route only; claims above "
                      "rest on the DeepMind post.", NOTE)
        self.assertIn("The Instagram reel is credited as the discovery "
                      "route only.", NOTE)


if __name__ == "__main__":
    unittest.main()
