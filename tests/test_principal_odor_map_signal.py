"""Worked experiment + guards for docs/principal-odor-map-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): a graph neural network Principal Odor Map (POM)
trained on roughly 5,000 semantically labeled molecules, a
256-dimensional map, prospective validation on 400 selected novel
odorants evaluated on 323 after exclusions, a trained panel of at
least 15 people, a 55-word odor lexicon, and the model coming
closer to the panel mean than the median panelist for 53% of
molecules vs 41% for the fingerprint-based random-forest baseline
(Lee et al., Science 2023).  Recomputes: the exclusion count and
share (77 of 400); the molecule counts implied by 53% / 41% of
323 and their rounding ambiguity; the 12-percentage-point gap in
absolute, count, and relative terms; binomial sampling-error toys
(labelled -- the note states no confidence interval, p-value, or
paired counts, and the two models were scored on the same
molecules, so an independent-samples error is only a scale);
training molecules per map dimension and dimensions per lexicon
word; a bag-of-fragments vs joined-graph distance toy and a
median-panelist toy (both labelled worked toys -- no molecule,
rating, or embedding is in the note); the citation page span; and
the 2023 paper -> 3 Nov 2026 reel -> 2026-11-30 note chronology.
Files resolve repo-layout first (parents[1]/docs/), then the
sandbox sources/ fallback.  Stdlib only, deterministic, no
network.

What this does NOT show
-----------------------
Whether the POM really preserves perceptual distances, or
generalizes, better than fingerprints.  No embedding, rating,
distance-preservation metric, correlation, or source paper is
fetched here; the note gives no exact training count, no metric
behind "better" / "lose much of that structure", no uncertainty
on 53% vs 41%, and no per-reason exclusion counts, so none of
those can be recomputed -- the tests assert those absences
plainly instead of filling them in.  The toys illustrate the
arithmetic and the bag-vs-joins distinction only, and no
assembly index is computed (the note says the POM does not
measure one).

Flags found (asserted at their true values, not fudged):
  * FLAG 1 HEADLINE PERCENTAGES ARE ROUNDED, COUNTS NOT
    RECOVERABLE: 53% of 323 = 171.19 and 41% of 323 = 132.43,
    neither an integer; 170, 171, or 172 molecules all round to 53%,
    and 131-134 all round to 41%.  The note states no counts.
  * FLAG 2 NO UNCERTAINTY ON THE 53% vs 41% GAP: a binomial toy
    puts one standard error near 2.8 percentage points at
    n = 323, and 53% sits only ~1.1 toy standard errors above
    the 50% "as close as the median panelist" reference, so
    "at human-panel level" reads as roughly median-panelist
    parity, not clear superiority to a panelist.  The 12-point
    gap over the baseline is larger (~3.1 independent-samples
    toy SEs), but the comparison is paired on the same 323
    molecules and the note gives no paired counts, interval, or
    p-value, so significance cannot be verified from the note.
  * FLAG 3 UNQUANTIFIED COMPARATIVE CLAIMS: "preserved ...
    better", fingerprints "lose much of that structure",
    "simple transformations ... generalized", group ratings
    "stable" -- no metric, effect size, or task score is stated
    for any of them; "roughly 5,000" has no exact count or
    train/test split.  None can be checked from the note.
  * FLAG 4 EXCLUSIONS NOT BROKEN DOWN: 77 of 400 selected
    odorants (19.25%) were excluded for four named reasons with
    no per-reason counts, so how much was contamination vs low
    intensity etc. cannot be checked; the 53%/41% figures apply
    to the retained 323, not the selected 400.
Clean: 400 -> 323 arithmetic, the 12-point / ~29% relative gap
over the baseline, citation span, chronology, and the framing
(L1 lane with caveats, interpretive marking, single-odorant /
mixture / impurity limits, no-assembly-index limit, attribution,
reel as discovery route only).
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "principal-odor-map-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

N_TRAIN = 5000        # "roughly", per the note
DIM = 256
N_SELECTED = 400
N_EVAL = 323
PANEL_MIN = 15
LEXICON = 55
P_MODEL = 0.53
P_BASELINE = 0.41


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["Principal Odor Map (POM)",
                  "roughly 5,000 semantically labeled molecules",
                  "256-dimensional map",
                  "400 novel odorants",
                  "at least 15 people",
                  "55-word odor lexicon",
                  "remaining 323 molecules without retraining",
                  "53% of molecules", "41%",
                  "fingerprint-based random-forest baseline",
                  "doi:10.1126/science.ade4401"]:
            self.assertIn(s, t)

    def test_exclusions_400_to_323(self):
        # FLAG 4: 77 excluded (19.25%); only 80.75% retained, and
        # the headline percentages are on the retained set.
        excluded = N_SELECTED - N_EVAL
        self.assertEqual(excluded, 77)
        self.assertAlmostEqual(excluded / N_SELECTED * 100, 19.25)
        self.assertAlmostEqual(N_EVAL / N_SELECTED * 100, 80.75)
        t = note_text()
        for reason in ["low intensity", "redundancy",
                       "mistaken inclusion", "contamination"]:
            self.assertIn(reason, t)
        # No per-reason count is stated for any of the four.
        self.assertNotRegex(
            t, r"(?:low intensity|redundancy|mistaken inclusion"
               r"|contamination)\s*\(\d")

    def test_percentages_imply_noninteger_counts(self):
        # FLAG 1: 53% / 41% of 323 are not whole molecules, and
        # several integer counts round to each stated percentage.
        self.assertAlmostEqual(P_MODEL * N_EVAL, 171.19, places=2)
        self.assertAlmostEqual(P_BASELINE * N_EVAL, 132.43,
                               places=2)
        self.assertEqual([k for k in range(N_EVAL + 1)
                          if round(k / N_EVAL * 100) == 53],
                         [170, 171, 172])
        self.assertEqual([k for k in range(N_EVAL + 1)
                          if round(k / N_EVAL * 100) == 41],
                         [131, 132, 133, 134])
        self.assertNotRegex(note_text(), r"\b17[012] molecules\b")

    def test_gap_over_baseline_absolute_and_relative(self):
        gap_pp = (P_MODEL - P_BASELINE) * 100
        self.assertAlmostEqual(gap_pp, 12.0, places=10)
        # ~39 more molecules of 323 at the stated percentages.
        self.assertAlmostEqual(gap_pp / 100 * N_EVAL, 38.76,
                               places=2)
        self.assertAlmostEqual(P_MODEL / P_BASELINE, 1.2927,
                               places=4)
        self.assertAlmostEqual((P_MODEL - P_BASELINE)
                               / P_BASELINE * 100, 29.27, places=2)

    def test_binomial_uncertainty_toy(self):
        # FLAG 2 / worked toy: the note states no interval.  At
        # n = 323 one binomial SE is ~2.8 points, so 53% is only
        # ~1.1 SE above the 50% median-panelist-parity reference;
        # "human-panel level" is parity, not clear superiority.
        se_model = math.sqrt(P_MODEL * (1 - P_MODEL) / N_EVAL)
        self.assertAlmostEqual(se_model * 100, 2.78, places=2)
        se_null = math.sqrt(0.5 * 0.5 / N_EVAL)
        self.assertAlmostEqual((P_MODEL - 0.5) / se_null, 1.08,
                               places=2)
        self.assertIn("at human-panel level", note_text())
        # The 12-point baseline gap is ~3.1 SEs on an
        # independent-samples toy, but scoring was paired on the
        # same molecules; no paired counts are given to do it
        # properly.
        se_diff = math.sqrt(P_MODEL * (1 - P_MODEL) / N_EVAL
                            + P_BASELINE * (1 - P_BASELINE)
                            / N_EVAL)
        self.assertAlmostEqual(se_diff * 100, 3.90, places=2)
        self.assertAlmostEqual(0.12 / se_diff, 3.08, places=2)
        t = note_text()
        for s in ["confidence interval", "p-value", "p <", "±",
                  "standard error"]:
            self.assertNotIn(s, t)

    def test_scale_ratios_training_dim_lexicon(self):
        # ~19.5 (rough) training molecules per map dimension;
        # ~4.65 dimensions per lexicon word.  "Roughly 5,000"
        # makes the first ratio approximate by construction.
        self.assertAlmostEqual(N_TRAIN / DIM, 19.53125, places=5)
        self.assertAlmostEqual(DIM / LEXICON, 4.6545, places=4)
        # Evaluated set is ~6.5% of the rough training count.
        self.assertAlmostEqual(N_EVAL / N_TRAIN * 100, 6.46,
                               places=2)

    def test_panel_and_lexicon_arithmetic_bounds(self):
        # Worked bound only: IF every panelist rated every
        # evaluated molecule, that is >= 4,845 molecule-ratings;
        # the note does not say all rated all, so this is a floor
        # on a hypothetical, not a stated count.
        self.assertEqual(PANEL_MIN * N_EVAL, 4845)
        self.assertEqual(PANEL_MIN * N_SELECTED, 6000)
        # Median of an odd panel is one panelist; "at least 15"
        # leaves the actual panel size (and median definition
        # for an even panel) unstated.
        self.assertIn("median panelist", note_text())
        self.assertNotRegex(note_text(),
                            r"panel of (?:exactly )?\d+ people"
                            r"(?! using)")

    def test_bag_vs_joins_distance_toy(self):
        # Worked toy, NOT in the note: two "molecules" with the
        # same fragment counts (bag distance 0) but different
        # joins (joined-graph feature distance > 0).  This is
        # the distinction the note's reading rests on; it shows
        # the arithmetic possibility, not Lee et al.'s result.
        bag_a, bag_b = (2, 1, 1), (2, 1, 1)
        join_a, join_b = (1, 0, 1), (0, 1, 1)  # which joins exist
        bag_dist = math.dist(bag_a, bag_b)
        join_dist = math.dist(join_a, join_b)
        self.assertEqual(bag_dist, 0.0)
        self.assertAlmostEqual(join_dist, math.sqrt(2), places=10)
        self.assertIn("not as a bag of fragments", note_text())
        self.assertIn("joined graph", note_text())

    def test_median_panelist_toy(self):
        # Worked toy, NOT in the note: panel ratings on one
        # lexicon word; the model can beat the median panelist's
        # distance to the panel mean while still missing the
        # mean -- "closer than the median panelist" is a relative
        # win, not exactness.
        ratings = [1, 2, 3, 4, 10]          # toy panel of 5
        mean = sum(ratings) / len(ratings)
        median = sorted(ratings)[len(ratings) // 2]
        self.assertEqual(mean, 4.0)
        self.assertEqual(median, 3)
        model = 3.6
        self.assertLess(abs(model - mean), abs(median - mean))
        self.assertGreater(abs(model - mean), 0)

    def test_citation_span_and_chronology(self):
        # Science 381(6661):999-1006 is 8 pages inclusive.
        self.assertEqual(1006 - 999 + 1, 8)
        t = note_text()
        self.assertIn("*Science* 381(6661):999–1006", t)
        self.assertIn("Lee B. K. et al. (2023)", t)
        # Reel 3 Nov 2026 -> note 2026-11-30 is 27 days; the
        # paper predates both by ~3 years.
        self.assertIn("3 November 2026", t)
        self.assertIn("Research note — 2026-11-30", t)
        self.assertIn("read directly on 2026-11-30", t)
        self.assertEqual(30 - 3, 27)


class TestAbsences(unittest.TestCase):
    def test_no_metrics_behind_comparative_claims(self):
        # FLAG 3: every comparative claim lacks its metric.
        t = note_text()
        self.assertIn("preserved perceptual distances and "
                      "hierarchies better than", t)
        self.assertIn("which lose much of that structure", t)
        self.assertIn("simple transformations of the POM "
                      "generalized", t)
        self.assertIn("group-averaged ratings are stable", t)
        for s in ["correlation", "R²", "R2", "accuracy", "AUC",
                  "distance-preservation", "train/test",
                  "training set of", "held-out"]:
            self.assertNotIn(s, t)
        # The Sources line repeats 53% but drops the 41%
        # baseline figure.
        sources = t.split("## Sources")[1].split("## Attribution")[0]
        self.assertIn("53%", sources)
        self.assertNotIn("41%", sources)


class TestFramingGuards(unittest.TestCase):
    def test_lane_and_interpretive_marking(self):
        t = note_text()
        self.assertIn("Lane: L1 (established, peer-reviewed), "
                      "with the validation caveats stated below", t)
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", t)
        self.assertIn("## The finding (established)", t)
        self.assertIn("## The Cloud-9 reading (interpretive)", t)

    def test_limits_and_no_assembly_index(self):
        t = note_text()
        # Caveats on the face of the note, and the explicit
        # no-assembly-index limit.
        self.assertIn("Human panels remain the gold standard", t)
        self.assertIn("single odorants under controlled panel "
                      "conditions, not the mixtures", t)
        self.assertIn("contaminants contributed to or caused "
                      "the perceived odor", t)
        self.assertIn("does not measure a Cloud-9 assembly "
                      "index", t)
        self.assertIn("does not digitize smell in full", t)
        self.assertIn("does not solve mixture perception", t)
        self.assertIn("should not be overstated", t)

    def test_attribution_and_discovery_route(self):
        t = note_text()
        self.assertIn("attributed to Lee et al.", t)
        self.assertIn("Cloud-9 Research Collective", t)
        self.assertIn("prepared by Ari for Dean Bordode", t)
        # The reel is the discovery route only, twice over.
        self.assertEqual(t.count("discovery route only"), 2)
        self.assertIn("scientific claims rest on the Science "
                      "paper", t)


if __name__ == "__main__":
    unittest.main()
