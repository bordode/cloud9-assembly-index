"""Worked experiment + guards for docs/early-childhood-meg-network-specialisation-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): Rhodes et al., Communications Biology (2026),
DOI 10.1038/s42003-026-11041-x, published 2026-10-09, abstract
read 2026-12-05; 111 children aged 1-5 years, 163 datasets
combining cross-sectional and longitudinal data; aperiodic
slope and offset increased (greatest in temporo-parietal
regions); theta decreased while alpha and beta increased;
global connectivity decreased (driven by a broadband bilateral
parietal and frontal network) while task-relevant occipital
connections increased.  Recomputes: datasets per child and the
52-dataset excess over one per child; the 4-year age span and
why 111 cannot split uniformly over five integer ages; the
57-day publication-to-reading interval; the 5-up / 2-down sign
tally of the seven directional claims; and three labelled
worked toys (band-weight shift, aperiodic slope/offset
crossover, subset-vs-global connectivity) whose reference
values are invented here because the note states none.  Files
resolve repo-layout docs/ first, then docs/ (repo placement),
then the sandbox ../sources/ fallback.  Stdlib only,
deterministic, no network.

What this does NOT show
-----------------------
Anything about any individual child's brain, cognition, or
diagnosis.  The note reports directions of group-level change
only: no slope, offset, band-power, or connectivity values, no
frequencies, effect sizes, or significance levels, so no
trajectory can be recomputed from it -- the tests assert those
absences plainly.  Functional connectivity is a synchrony
measure, not proof physical wiring was lost.  No assembly
index was measured, developmental specialisation is not
molecular assembly complexity, and the study does not diagnose
autism or establish a clinical test, exactly as the note says.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 REPEAT STRUCTURE UNDERDETERMINED: 163 datasets from
    111 children leaves 52 datasets beyond one per child, but
    the note gives no cross-sectional / longitudinal split and
    no per-child counts, so the number of children measured
    more than once could be anywhere from 1 to 52.
  * FLAG 2 DIRECTIONS WITHOUT MAGNITUDES: all seven changes
    are sign-only.  With slope and offset both increasing, even
    the sign of the power change at a given frequency is
    undetermined without their values (crossover toy below).
  * FLAG 3 "GREATEST" / "DRIVEN BY" UNQUANTIFIED: no regional
    ranking values, region count, or contribution fraction
    backs "greatest changes in temporo-parietal regions" or
    "driven by a broadband bilateral parietal and frontal
    network" in the note.
  * FLAG 4 ABSTRACT-ONLY PROVENANCE: the L1 lane rests on the
    abstract read directly, as the note states, not a full
    read of the paper; methods detail (per-age counts, exact
    age bounds, exclusions) is therefore absent.
Clean: 163/111 arithmetic, age-span and chronology arithmetic,
sign tally, repeated 111 / 163 counts, and framing (L1 lane,
interpretive marking, synchrony / assembly-index / autism
limits, reel as discovery route only).
"""

import math
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "early-childhood-meg-network-specialisation-signal.md"
_CANDIDATES = [_HERE.parent / "repo-layout" / "docs" / _NOTE,
               _HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

N_CHILDREN = 111
N_DATASETS = 163
AGE_MIN, AGE_MAX = 1, 5
PUBLISHED = date(2026, 10, 9)
READ = date(2026, 12, 5)


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["Rhodes and colleagues",
                  "optically pumped magnetometer-based "
                  "magnetoencephalography (OPM-MEG)",
                  "111 children aged 1–5 years",
                  "163 datasets",
                  "cross-sectional and longitudinal data",
                  "Communications Biology",
                  "10.1038/s42003-026-11041-x",
                  "Published 2026-10-09",
                  "Research note — 2026-12-05"]:
            self.assertIn(s, t)
        # Counts repeat in the repeat-structure caveat and
        # identically in the Sources line.
        self.assertEqual(t.count("111 children"), 3)
        self.assertEqual(t.count("163 datasets"), 3)

    def test_datasets_per_child_and_excess(self):
        self.assertEqual(N_DATASETS - N_CHILDREN, 52)
        self.assertAlmostEqual(N_DATASETS / N_CHILDREN,
                               1.4684684684684686)
        # More datasets than children, as a longitudinal
        # component requires; less than two per child on average.
        self.assertTrue(N_CHILDREN < N_DATASETS < 2 * N_CHILDREN)

    def test_age_span_and_no_uniform_integer_split(self):
        self.assertEqual(AGE_MAX - AGE_MIN, 4)
        self.assertEqual(AGE_MAX / AGE_MIN, 5.0)
        integer_ages = list(range(AGE_MIN, AGE_MAX + 1))
        self.assertEqual(len(integer_ages), 5)
        # Labelled toy: a uniform split over five integer ages
        # would need 22.2 children per age -- impossible exactly,
        # and the note states no per-age counts at all.
        self.assertAlmostEqual(N_CHILDREN / len(integer_ages), 22.2)
        self.assertNotEqual(N_CHILDREN % len(integer_ages), 0)
        self.assertNotIn("per age", note_text())
        self.assertNotIn("mean age", note_text())

    def test_chronology_publication_to_reading(self):
        self.assertEqual((READ - PUBLISHED).days, 57)
        t = note_text()
        self.assertIn("abstract read directly on 2026-12-05", t)
        self.assertIn("abstract read directly 2026-12-05", t)

    def test_seven_directional_claims_five_up_two_down(self):
        t = note_text()
        ups = ["aperiodic slope and offset increased",
               "alpha and beta increased",
               "task-relevant occipital connections increased"]
        downs = ["theta oscillations decreased with age",
                 "Global connectivity decreased from ages 1–5"]
        for s in ups + downs:
            self.assertIn(s, t)
        # Slope, offset, alpha, beta, occipital = 5 increases;
        # theta, global connectivity = 2 decreases.  The
        # specialisation pattern is the opposed pair: global
        # down while occipital up.
        signs = {"slope": +1, "offset": +1, "alpha": +1,
                 "beta": +1, "occipital": +1,
                 "theta": -1, "global": -1}
        self.assertEqual(len(signs), 7)
        self.assertEqual(sum(1 for v in signs.values() if v > 0), 5)
        self.assertEqual(sum(1 for v in signs.values() if v < 0), 2)
        self.assertLess(signs["global"] * signs["occipital"], 0)


class TestWorkedToys(unittest.TestCase):
    def test_band_shift_weighted_index_toy(self):
        # Labelled toy: ordinal band indices theta < alpha < beta
        # and invented weights (the note states no frequencies in
        # Hz and no band powers).  Only the direction is the
        # note's: theta weight down, alpha/beta weights up.
        self.assertIn("Periodic power shifted toward higher "
                      "frequencies", note_text())
        self.assertNotIn("Hz", note_text())
        index = {"theta": 1, "alpha": 2, "beta": 3}
        young = {"theta": 0.5, "alpha": 0.3, "beta": 0.2}
        older = {"theta": 0.2, "alpha": 0.4, "beta": 0.4}
        for weights in (young, older):
            self.assertAlmostEqual(sum(weights.values()), 1.0)
        mean = lambda w: sum(index[b] * w[b] for b in index)
        self.assertAlmostEqual(mean(young), 1.7)
        self.assertAlmostEqual(mean(older), 2.2)
        self.assertGreater(mean(older), mean(young))

    def test_aperiodic_slope_offset_crossover_toy(self):
        # Labelled toy: log-power = offset - slope * ln(f), with
        # invented increases d_offset=0.3, d_slope=0.2 (the note
        # states neither value).  Both increasing does not mean
        # power rises everywhere: the change flips sign at the
        # crossover ln(f) = d_offset / d_slope = 1.5.
        d_offset, d_slope = 0.3, 0.2
        delta = lambda f: d_offset - d_slope * math.log(f)
        self.assertAlmostEqual(delta(1.0), 0.3)
        self.assertAlmostEqual(math.exp(d_offset / d_slope),
                               4.4816890703380645)
        self.assertAlmostEqual(delta(math.exp(1.5)), 0.0)
        self.assertLess(delta(10.0), 0.0)
        self.assertAlmostEqual(delta(10.0), -0.16051701859880916)

    def test_occipital_up_global_down_connectivity_toy(self):
        # Labelled toy: invented occipital weight and changes
        # (the note states no connectivity values).  A subset
        # rising while the global mean falls is arithmetically
        # consistent iff the rest falls far enough:
        # d_rest < -(w / (1 - w)) * d_occipital.
        w, d_occ, d_global = 0.25, 0.20, -0.10
        d_rest = (d_global - w * d_occ) / (1 - w)
        self.assertAlmostEqual(d_rest, -0.20)
        self.assertLess(d_rest, -(w / (1 - w)) * d_occ)
        self.assertAlmostEqual(w * d_occ + (1 - w) * d_rest,
                               d_global)


class TestAbsencesAndFlags(unittest.TestCase):
    def test_flag1_repeat_structure_underdetermined(self):
        # FLAG 1: 52 excess datasets, but no split or per-child
        # counts.  Assuming every child contributes at least one
        # dataset, children measured more than once number
        # between 1 (all repeats concentrated) and 52 (one extra
        # dataset each); the note cannot narrow that range.
        excess = N_DATASETS - N_CHILDREN
        self.assertEqual((1, excess), (1, 52))
        t = note_text()
        for s in ["longitudinal subset", "followed up",
                  "two timepoints", "sessions per child"]:
            self.assertNotIn(s, t)
        self.assertNotRegex(t, r"\b\d+\s+(?:children|datasets) "
                               r"(?:were|was) longitudinal")

    def test_flag2_directions_without_magnitudes_or_stats(self):
        # FLAG 2: sign-only claims; nothing to recompute a
        # trajectory, rate per year, or significance from.
        t = note_text()
        for s in ["%", "p <", "p =", "effect size",
                  "confidence interval", "standard deviation",
                  "per year"]:
            self.assertNotIn(s, t)
        self.assertNotRegex(t, r"slope (?:of|was|=)\s*\d")
        self.assertNotRegex(t, r"connectivity (?:of|was|=)\s*\d")

    def test_flag3_greatest_and_driven_by_unquantified(self):
        # FLAG 3: superlative / driver language with no ranking
        # values, region count, or contribution fraction.
        t = note_text()
        self.assertIn("greatest changes in temporo-parietal "
                      "regions", t)
        self.assertIn("driven by a broadband bilateral parietal "
                      "and frontal network", t)
        self.assertNotRegex(t, r"\b\d+\s+(?:regions|networks|"
                               r"connections)\b")
        self.assertNotIn("accounted for", t)

    def test_flag4_abstract_only_provenance(self):
        # FLAG 4: L1 rests on the abstract as reported, stated
        # plainly; exact age bounds and exclusions are absent,
        # so "1-5 years" cannot be read as precise endpoints.
        t = note_text()
        self.assertIn("abstract read directly on 2026-12-05", t)
        self.assertIn("Lane: L1 for the peer-reviewed "
                      "developmental result as reported", t)
        for s in ["months", "excluded", "full text"]:
            self.assertNotIn(s, t)


class TestFramingGuards(unittest.TestCase):
    def test_lane_interpretive_marking_and_limits(self):
        t = note_text()
        self.assertIn("any transfer to assembly index or autism "
                      "identification is interpretive and was not "
                      "demonstrated by this study", t)
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("specialisation rather than simple "
                      "accumulation", t)
        # Synchrony is not wiring loss; no index was measured.
        self.assertIn("Functional connectivity is a synchrony "
                      "measure, not direct proof that physical "
                      "wiring was lost", t)
        self.assertIn("No assembly index was measured, and "
                      "developmental network specialisation is "
                      "not molecular assembly complexity", t)
        self.assertNotRegex(t, r"assembly index (?:is|of|=)\s*\d")

    def test_autism_limit_and_reel_framing_not_adopted(self):
        t = note_text()
        self.assertIn("it does not by itself diagnose autism or "
                      "establish a clinical test", t)
        self.assertIn("Reel language about an “autism quantum "
                      "leap” goes beyond the paper", t)
        # No diagnostic accuracy quantities anywhere.
        for s in ["sensitivity", "specificity", "accuracy",
                  "false positive"]:
            self.assertNotIn(s, t)

    def test_attribution_and_discovery_route_only(self):
        t = note_text()
        self.assertIn("Cloud-9 Research Collective. Research "
                      "note prepared by Ari for Dean Bordode", t)
        self.assertIn("Findings are attributed to Rhodes et al. "
                      "as cited", t)
        self.assertIn("The discovery-route reel "
                      "(@dr.rickpescatore, 2026-12-05) is credited "
                      "as discovery only; its autism-leap framing "
                      "is not adopted", t)
        self.assertIn("foundational information for understanding "
                      "the neural underpinnings of maturing "
                      "cognitive abilities", t)


if __name__ == "__main__":
    unittest.main()
