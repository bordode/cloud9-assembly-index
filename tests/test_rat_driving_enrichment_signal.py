"""Worked experiment + guards for docs/rat-driving-enrichment-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): Crawford et al., Behavioural Brain Research 378,
112309 (2020; Epub 2019), PubMed abstract read directly
2026-12-04; male rats, enriched-housed vs standard-housed,
trained to drive a rodent operated vehicle (ROV) forward and
steer in more complex navigational patterns; enriched rats
showed more robust learning, interest persisted through
extinction trials, and fecal DHEA/CORT metabolite ratios
increased with training in all animals.  The note states
almost no numbers, so most recomputation is labelled toys
built on its qualitative claims: a two-group effect-size
sensitivity toy, exponential learning-curve and extinction-
decay toys, DHEA/CORT ratio arithmetic (including why a ratio
rise in *all* animals is not an enriched-vs-standard
difference), component-count combinatorics for the 4 task
functions and 5 skill components the note lists, the
Epub-2019 -> 2020 -> note-2026 chronology bounds, and the
DOI/article-number identifier match.  Files resolve
repo-layout docs/ first (parents[1]/repo-layout/docs/), then
parents[1]/docs/ (real repo layout), then the sandbox
../sources/ fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Whether enriched rats actually learned better, persisted
longer, or were more emotionally resilient.  No sample size,
group sizes, ages, enrichment protocol, training duration or
trial count, driving scores, learning rates, extinction
counts, DHEA or CORT values, effect size, or significance
test is stated in the note, and no source paper is fetched
here; the tests assert those absences plainly instead of
filling them in.  Every curve/ratio/combinatorial number
below is a labelled toy illustrating what the qualitative
words could mean, not a value from the paper, and no
assembly index is computed (the note says none was measured).

Flags found (asserted at their true values, not fudged):
  * FLAG 1 NO QUANTITATIVE RESULT IS REPRODUCIBLE FROM THE
    NOTE: "more robust learning", "persisted through
    extinction trials", and ratios that "increased" carry no
    N, means, spreads, rates, trial counts, durations,
    effect sizes, or p-values.  Direction only; magnitude is
    underdetermined (see the effect-size toy: the same words
    fit d = 0.2 and d = 2.0).
  * FLAG 2 DHEA/CORT RISE IS NOT A GROUP DIFFERENCE: the
    ratio "increased in accordance with training in all
    animals" -- enriched and standard alike as written.  The
    note never states the enriched group's ratio was higher,
    and a ratio rise alone cannot say whether DHEA rose,
    CORT fell, or both moved.  It therefore cannot, from the
    note, explain the enriched group's better learning.
  * FLAG 3 L1 / READ-FIRSTHAND SCOPE IS ABSTRACT-ONLY: the
    L1 lane rests on the PubMed abstract read directly, not
    the full paper's methods/results, so design details a
    reader would need to check the claim (N, housing,
    scoring, statistics) are absent by construction.
  * FLAG 4 THE TWO COMPONENT LISTS DO NOT MATCH: the task
    "incorporating cognitive, motor, visuospatial and
    temporal functions" (4) vs the skill that "joins
    perception, motor control, spatial navigation, timing
    and reward" (5).  Reward appears only in the second,
    interpretive list; no mapping is stated.  Neither count
    is an assembly index.
Clean: two-group direction as reported, male-only /
laboratory-task / marker-not-proof limits, DOI suffix
matching article number 112309, Epub-2019/2020 -> 2026 note
chronology bounds, and the framing (interpretive Cloud-9
reading, no assembly index measured, reel credited as
discovery only with its racing-league framing not adopted).
"""

import datetime
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "rat-driving-enrichment-signal.md"
_CANDIDATES = [_HERE.parent / "repo-layout" / "docs" / _NOTE,
               _HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

TASK_FUNCTIONS = ["cognitive", "motor", "visuospatial", "temporal"]
SKILL_COMPONENTS = ["perception", "motor control",
                    "spatial navigation", "timing", "reward"]


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["Crawford et al.", "*Behavioural Brain Research*",
                  "(2020; Epub 2019)",
                  "rodent operated vehicle (ROV)",
                  "Male rats housed in an enriched environment",
                  "compared with standard-housed rats",
                  "more robust learning in driving performance",
                  "interest in the ROV persisted through "
                  "extinction trials",
                  "Dehydroepiandrosterone/corticosterone "
                  "(DHEA/CORT) metabolite ratios in fecal samples",
                  "increased in accordance with training in "
                  "all animals",
                  "10.1016/j.bbr.2019.112309", "PMID 31629004"]:
            self.assertIn(s, t)

    def test_two_groups_direction_only_effect_size_toy(self):
        # FLAG 1: exactly two housing groups are compared and
        # only the direction (enriched more robust) is stated.
        # Worked toy, NOT note values: a 10-point mean gap is
        # d = 2.0 at SD 5 but d = 0.2 at SD 50 -- "more robust"
        # fits both, so no magnitude follows from the note.
        self.assertEqual(10 / 5, 2.0)
        self.assertEqual(10 / 50, 0.2)
        t = note_text()
        self.assertIn("no group sizes, means, spreads, effect "
                      "sizes, or p-values are given here", t)
        self.assertNotIn("%", t)
        self.assertNotRegex(t, r"p\s*[<=>]")

    def test_learning_curve_toy(self):
        # Worked toy, NOT note values: performance
        # P(t) = 1 - exp(-k t).  Doubling k (0.15 -> 0.30 per
        # session) halves sessions to an 80% criterion
        # (10.73 -> 5.36) and lifts session-5 performance
        # 0.528 -> 0.777.  The note states no k, score, session
        # count, or criterion, so "more robust learning" and
        # the paper title's "accelerates" cannot be checked
        # or distinguished (faster vs higher asymptote) here.
        for k, t80, p5 in [(0.30, 5.3648, 0.7769),
                           (0.15, 10.7296, 0.5276)]:
            self.assertAlmostEqual(-math.log(0.2) / k, t80,
                                   places=4)
            self.assertAlmostEqual(1 - math.exp(-k * 5), p5,
                                   places=4)
        t = note_text()
        self.assertIn("accelerates rodent driving skills", t)
        for s in ["sessions", "criterion", "learning rate",
                  "asymptote", "trials to"]:
            self.assertNotIn(s, t)

    def test_extinction_persistence_decay_toy(self):
        # Worked toy, NOT note values: interest decaying as
        # exp(-t/tau) with tau 8 vs 4 trials leaves 36.8% vs
        # 13.5% at trial 8 (half-lives 5.55 vs 2.77 trials).
        # "Persisted through extinction trials" states neither
        # a tau, a trial count, nor a standard-group decay, so
        # how much sharper the persistence was is unknown.
        for tau, at8, half in [(8, 0.3679, 5.5452),
                               (4, 0.1353, 2.7726)]:
            self.assertAlmostEqual(math.exp(-8 / tau), at8,
                                   places=4)
            self.assertAlmostEqual(tau * math.log(2), half,
                                   places=4)
        t = note_text()
        self.assertNotRegex(t, r"\d+\s+(?:extinction\s+)?trials")
        self.assertNotIn("half-life", t)

    def test_dhea_cort_ratio_arithmetic_ambiguity_toy(self):
        # Worked toy, NOT note values: from a baseline ratio
        # of 1/1 = 1, the ratio doubles to 2 via DHEA doubling
        # (2/1), CORT halving (1/0.5), or both rising unevenly
        # (3/1.5).  A ratio increase alone -- all the note
        # states -- cannot identify which hormone moved.
        self.assertEqual(1 / 1, 1.0)
        for dhea, cort in [(2, 1), (1, 0.5), (3, 1.5)]:
            self.assertEqual(dhea / cort, 2.0)
            self.assertEqual((dhea / cort) / (1 / 1), 2.0)
        t = note_text()
        self.assertNotRegex(t, r"DHEA[^.]*\d")
        self.assertNotRegex(t, r"CORT[^.]*\d")

    def test_ratio_rise_in_all_animals_is_not_group_difference(self):
        # FLAG 2: the ratio rose "in all animals".  Toy: both
        # groups rising 1 -> 2 is a training effect with a
        # group difference of exactly 0; the note never states
        # an enriched > standard ratio, so the marker cannot
        # from the note explain the learning gap.  The
        # resilience reading is the authors', hedged.
        enriched_rise = standard_rise = 2.0 - 1.0
        self.assertEqual(enriched_rise - standard_rise, 0.0)
        t = note_text()
        self.assertIn("increased in accordance with training "
                      "in all animals", t)
        self.assertIn("which the authors read as suggesting "
                      "enhanced markers of emotional resilience",
                      t)
        self.assertNotRegex(
            t, r"enriched[^.]*DHEA/CORT[^.]*"
               r"(?:higher|greater|more)")

    def test_component_count_combinatorics_toy(self):
        # Worked toy, NOT a note claim: the 5 listed skill
        # components have 5! = 120 orderings and 31 non-empty
        # subsets; the 4 task functions have 24 and 15.  This
        # only sizes the lists -- the note computes no assembly
        # index and no ordering/subset count.
        self.assertEqual(math.factorial(len(SKILL_COMPONENTS)),
                         120)
        self.assertEqual(2 ** len(SKILL_COMPONENTS) - 1, 31)
        self.assertEqual(math.factorial(len(TASK_FUNCTIONS)), 24)
        self.assertEqual(2 ** len(TASK_FUNCTIONS) - 1, 15)
        t = note_text()
        self.assertIn("perception, motor control, spatial "
                      "navigation, timing and reward", t)
        for s in ["120", "31 subsets", "orderings"]:
            self.assertNotIn(s, t)

    def test_two_component_lists_do_not_match(self):
        # FLAG 4: 4 task functions vs 5 skill components;
        # "reward" appears only in the interpretive list and
        # "cognitive" only in the finding list.  No mapping
        # between the lists is stated.
        self.assertEqual(len(TASK_FUNCTIONS), 4)
        self.assertEqual(len(SKILL_COMPONENTS), 5)
        t = note_text()
        self.assertIn("cognitive, motor, visuospatial and "
                      "temporal functions", t)
        finding, _, reading = t.partition(
            "## The Cloud-9 reading (interpretive)")
        self.assertNotIn("reward", finding)
        self.assertIn("reward", reading)

    def test_chronology_bounds(self):
        # Epub sometime in 2019 (no month stated) -> volume
        # 2020 -> note 2026-12-04: the Epub-to-note gap is
        # bounded at 2,530-2,894 days; even from 2020-01-01 it
        # is 2,529 days (~6.9 years).  No exact lag is stated.
        note_day = datetime.date(2026, 12, 4)
        self.assertEqual(
            (note_day - datetime.date(2019, 12, 31)).days, 2530)
        self.assertEqual(
            (note_day - datetime.date(2019, 1, 1)).days, 2894)
        self.assertEqual(
            (note_day - datetime.date(2020, 1, 1)).days, 2529)
        t = note_text()
        self.assertIn("Research note — 2026-12-04", t)
        self.assertIn("read directly on 2026-12-04", t)
        self.assertNotRegex(t, r"Epub \d{4}-\d{2}")

    def test_identifier_match_doi_and_article_number(self):
        # Clean: DOI 10.1016/j.bbr.2019.112309 embeds the 2019
        # Epub year and article number 112309, matching the
        # citation "*Behavioural Brain Research*, 378, 112309".
        t = note_text()
        self.assertIn("*Behavioural Brain Research*, 378, "
                      "112309", t)
        doi = re.search(r"10\.1016/j\.bbr\.(\d{4})\.(\d+)", t)
        self.assertIsNotNone(doi)
        self.assertEqual(doi.group(1), "2019")
        self.assertEqual(doi.group(2), "112309")


class TestAbsences(unittest.TestCase):
    def test_unquantified_claims_have_no_values(self):
        # FLAG 1/3: no design or statistics detail at all --
        # consistent with an abstract-only read.
        t = note_text()
        for s in ["more robust learning", "persisted through "
                  "extinction", "long-term behavioural training",
                  "more complex navigational patterns"]:
            self.assertIn(s, t)
        self.assertNotRegex(t, r"\bn\s*=")
        self.assertNotRegex(t, r"\d+\s+(?:rats|animals|weeks|"
                               r"days|months|sessions)")
        for s in ["sample size", "standard deviation",
                  "confidence interval", "female",
                  "strain", "randomi", "blind", "housing size",
                  "toys", "running wheel"]:
            self.assertNotIn(s, t)
        self.assertNotRegex(t, r"\bage\b")


class TestFramingGuards(unittest.TestCase):
    def test_lane_and_abstract_only_scope(self):
        # FLAG 3: L1 rests on the PubMed abstract only.
        t = note_text()
        self.assertIn("Lane: L1 for the peer-reviewed "
                      "behavioural result as reported", t)
        self.assertIn("PubMed abstract read directly on "
                      "2026-12-04", t)
        self.assertIn("Abstract read directly 2026-12-04", t)
        for s in ["full text", "methods", "results section"]:
            self.assertNotIn(s, t)
        # The authors' conclusion is reported as bounded.
        self.assertIn("Their conclusion is bounded: enriched "
                      "environments help prepare animals to "
                      "engage in complex behavioural tasks", t)

    def test_interpretive_marking_and_no_assembly_index(self):
        t = note_text()
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("any transfer to assembly index, agency, "
                      "or consciousness is interpretive and was "
                      "not measured", t)
        self.assertIn("No assembly index was measured, and "
                      "behavioural complexity here is not "
                      "molecular assembly complexity", t)
        self.assertIn("Persistence through extinction trials is "
                      "the sharper signal", t)

    def test_scope_limits_stated_plainly(self):
        t = note_text()
        self.assertIn("The limits stay plain", t)
        self.assertIn("male rats in a laboratory driving task, "
                      "not road driving", t)
        self.assertIn("DHEA/CORT ratios are markers, not proof "
                      "of happiness, agency, or consciousness",
                      t)
        self.assertIn("no human treatment is demonstrated", t)
        self.assertIn("Reel language about racing leagues or "
                      "joy rides goes beyond the paper", t)

    def test_attribution_and_discovery_route(self):
        t = note_text()
        self.assertIn("Cloud-9 Research Collective", t)
        self.assertIn("Research note prepared by Ari for "
                      "Dean Bordode", t)
        self.assertIn("Findings are attributed to Crawford "
                      "et al. as cited", t)
        # The reel is discovery only; its framing not adopted.
        self.assertIn("The discovery-route reel "
                      "(@thatgoodnewsgirl, 2026-12-04) is "
                      "credited as discovery only; its "
                      "racing-league framing is not adopted", t)


if __name__ == "__main__":
    unittest.main()
