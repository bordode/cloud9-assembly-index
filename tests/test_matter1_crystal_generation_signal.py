"""Worked experiment + guards for docs/matter1-crystal-generation-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): LeMat-GenBench (Betala et al., npj Computational
Materials, 28 Nov 2026) benchmarking 12 generative models on the
stable-unique-novel (SUN) fraction, with a stability vs
novelty/diversity trade-off and no model excelling on all
dimensions; Matterstack's matter-1 (announced 2 Dec 2026),
trained on over 100 million structures, reporting a 92.6%
discovery rate for stable, unique and new materials in "thinking
mode", plus stable auxetic candidates.  Recomputes: the 7.4%
complement of 92.6%; what a 92.6% joint SUN rate logically forces
on each marginal rate; which integer counts could round to 92.6%
(labelled toy -- the note gives no denominator); binomial standard
errors at hypothetical sample sizes (labelled toy); Frechet bounds
on a joint fraction from marginals (labelled toy illustrating the
trade-off arithmetic); the 28 Nov -> 2 Dec -> 3 Dec 2026
chronology; and the scale of "over 100 million".  Files resolve
repo-layout first (parents[1]/docs/), then the sandbox sources/
fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Whether matter-1 actually achieves 92.6%, or whether the
benchmark trade-off is as described.  No paper, announcement,
leaderboard, generated structure, or stability calculation is
fetched here.  The note states no denominator, no per-dimension
rates, no comparator-model rates, no uncertainty, no inference-
compute multiplier for "thinking mode", no auxetic count or
Poisson ratio, and no train/test-overlap discussion, so none of
those can be recomputed -- the tests assert those absences
plainly instead of filling them in.  No assembly index is
computed, matching the note's own limit.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 92.6% HAS NO DENOMINATOR OR COMPARATOR: no sample
    size, uncertainty, per-dimension (stable/unique/novel)
    split, baseline-model rate, or thinking-mode compute cost
    is stated.  92.6% is consistent with counts as small as
    25/27 and impossible for any count out of 100, so the
    precision of the decimal cannot be read as precision of
    the estimate.
  * FLAG 2 TRAIN/TEST OVERLAP UNADDRESSED: a model "trained on
    over 100 million structures" scored for novelty needs a
    deduplication / contamination statement against the
    benchmark's reference set; the note contains none, and
    "over 100 million" is a floor, not a count.
  * FLAG 3 TRADE-OFF AND AUXETIC CLAIMS UNQUANTIFIED: the
    stability-novelty/diversity trade-off carries no
    correlation, slope, or per-model numbers for the 12
    models; the auxetic candidates carry no count, named
    structural family, or Poisson-ratio value.  Neither can
    be checked from the note.
Clean: 92.6% complement and marginal-rate logic, chronology
(benchmark 28 Nov, announcement 4 days later, note next day),
and the framing (L2 lane with the company-reported half named,
interpretive marking, experimental-verification limit,
discovery-rate-is-not-an-assembly-index limit, attribution and
discovery-route separation).
"""

import datetime
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "matter1-crystal-generation-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

N_MODELS = 12
DISCOVERY_PCT = 92.6
TRAIN_FLOOR = 100_000_000


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["LeMat-GenBench", "npj Computational Materials",
                  "28 November 2026", "12 recent generative models",
                  "stable, unique and novel",
                  "announced matter-1 on 2 December 2026",
                  "over 100 million structures",
                  "92.6% discovery rate", "thinking mode",
                  "auxetic candidates",
                  "10.1038/s41524-026-02342-0",
                  "Research note — 2026-12-03"]:
            self.assertIn(s, t)

    def test_discovery_rate_complement(self):
        # 7.4% of generated structures fail at least one of
        # stable / unique / novel (on the company's definition).
        self.assertAlmostEqual(100.0 - DISCOVERY_PCT, 7.4, places=10)
        self.assertAlmostEqual(DISCOVERY_PCT / (100.0 - DISCOVERY_PCT),
                               12.5135, places=4)

    def test_joint_rate_forces_each_marginal(self):
        # SUN is an intersection, so each marginal rate (stable
        # alone, unique alone, novel alone) must be >= 92.6%,
        # and the joint rate can never exceed the smallest
        # marginal.  The headline therefore claims >=92.6% on
        # every dimension separately -- a strong claim the note
        # does not spell out.
        joint = DISCOVERY_PCT / 100.0
        for marginal in (0.926, 0.95, 0.99, 1.0):
            self.assertLessEqual(joint, marginal)
        self.assertGreater(joint, 0.90)

    def test_frechet_bounds_worked_toy(self):
        # Labelled toy (marginals NOT in the note): even with
        # 95% on each of stable/unique/novel, the joint SUN
        # fraction is only bounded to [85%, 95%]; independence
        # would give 85.7%.  A 92.6% joint rate thus needs both
        # high marginals and favourable overlap.
        m = 0.95
        self.assertAlmostEqual(max(0.0, 3 * m - 2), 0.85, places=10)
        self.assertAlmostEqual(m ** 3, 0.857375, places=6)
        self.assertLess(m ** 3, DISCOVERY_PCT / 100.0)

    def test_92_6_rounding_denominators_toy(self):
        # FLAG 1 / labelled toy: the note gives no denominator.
        # 92.6% (1 d.p.) is consistent with 25/27, 50/54, 63/68
        # or 926/1000 -- and with NO integer count out of 100.
        # The decimal place alone says nothing about sample size.
        def counts(n):
            return [k for k in range(n + 1)
                    if round(k / n * 100, 1) == DISCOVERY_PCT]
        self.assertEqual(counts(27), [25])
        self.assertEqual(counts(54), [50])
        self.assertEqual(counts(68), [63])
        self.assertEqual(counts(100), [])
        self.assertEqual(counts(1000), [926])

    def test_binomial_uncertainty_toy(self):
        # FLAG 1 / labelled toy: at p = 0.926 the binomial SE
        # is ~2.62 pp for N=100, ~0.83 pp for N=1,000 and
        # ~0.26 pp for N=10,000.  Without N, "92.6%" cannot be
        # compared against any rival model or prior result.
        p = DISCOVERY_PCT / 100.0
        for n, se_pp in [(100, 2.618), (1000, 0.828), (10000, 0.262)]:
            self.assertAlmostEqual(
                math.sqrt(p * (1 - p) / n) * 100, se_pp, places=3)
        t = note_text()
        self.assertNotRegex(t, r"92\.6%\s*(?:±|\+/-)")
        for s in ["confidence interval", "standard error",
                  "sample size", "denominator"]:
            self.assertNotIn(s, t)

    def test_training_scale_is_a_floor_not_a_count(self):
        # FLAG 2: "over 100 million" = >10^8, exact size and
        # deduplication unstated; it is a training-set size,
        # not a generated-candidate count, so 92.6% must not be
        # applied to it.
        self.assertEqual(math.log10(TRAIN_FLOOR), 8.0)
        t = note_text()
        self.assertIn("trained on over 100 million structures", t)
        self.assertNotRegex(t, r"trained on (?:exactly )?\d")
        for s in ["deduplicat", "contaminat", "overlap",
                  "held-out", "held out", "leakage"]:
            self.assertNotIn(s, t)

    def test_chronology(self):
        bench = datetime.date(2026, 11, 28)
        announce = datetime.date(2026, 12, 2)
        note = datetime.date(2026, 12, 3)
        self.assertEqual((announce - bench).days, 4)
        self.assertEqual((note - announce).days, 1)
        self.assertLess(bench, announce)
        self.assertLess(announce, note)
        t = note_text()
        self.assertIn("announcement of 2026-12-02", t)
        self.assertIn("read directly on 2026-12-03", t)

    def test_twelve_models_no_universal_winner_arithmetic(self):
        # "No model excelling across all dimensions" over 12
        # models and at least 3 named dimensions (stability,
        # novelty, diversity) is a Pareto statement; with no
        # per-model table it cannot be recomputed, only noted
        # that 12 models leave room for a different leader per
        # dimension.
        self.assertGreaterEqual(N_MODELS, 3)
        t = note_text()
        self.assertIn("no model excelling across all dimensions", t)
        self.assertIn("higher stability comes with lower novelty "
                      "and diversity on average", t)
        # FLAG 3: no correlation/slope/per-model values stated.
        for s in ["correlation", "Pearson", "Spearman", "r =",
                  "leaderboard score"]:
            self.assertNotIn(s, t)


class TestAbsences(unittest.TestCase):
    def test_no_comparator_compute_or_auxetic_numbers(self):
        # FLAGS 1 and 3: the load-bearing comparisons are
        # unquantified in the note.
        t = note_text()
        # No rival/prior discovery rate to set 92.6% against.
        pcts = re.findall(r"\d+(?:\.\d+)?%", t)
        self.assertEqual(set(pcts), {"92.6%"})
        # Test-time scaling: no compute multiplier or curve.
        self.assertIn("more inference compute", t)
        self.assertNotRegex(
            t, r"(?:compute|inference)[^.]*\d+\s*(?:x|×|times|GPU)")
        # Auxetic: no count, named family, or Poisson ratio.
        self.assertIn("widen when pulled", t)
        self.assertNotIn("Poisson", t)
        self.assertNotRegex(t, r"\d+\s+auxetic")
        self.assertIn("structural families where that behaviour "
                      "had not been reported", t)


class TestFramingGuards(unittest.TestCase):
    def test_lane_and_company_reported_marking(self):
        t = note_text()
        self.assertIn("Lane: L2 (peer-reviewed benchmark; "
                      "company-reported model result)", t)
        self.assertIn("## The finding (benchmark established; "
                      "model result company-reported)", t)
        self.assertIn("company-reported, not independently "
                      "verified", t)
        self.assertIn("no matter-1 paper was found", t)
        self.assertIn("not a peer-reviewed paper", t)
        self.assertIn("read through search results", t)
        self.assertIn("abstract was read directly", t)

    def test_verification_and_assembly_index_limits(self):
        t = note_text()
        self.assertIn("candidate structures still require "
                      "experimental verification", t)
        self.assertIn("before they are materials in hand", t)
        self.assertIn("A discovery rate is not an assembly-index "
                      "measurement, and this note does not treat "
                      "it as one", t)
        self.assertIn("will earn a stronger lane when its numbers "
                      "survive independent checking", t)
        self.assertIn("candidates survive synthesis", t)

    def test_interpretive_marking_and_attribution(self):
        t = note_text()
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("Cloud-9 Research Collective. Research note "
                      "prepared by Ari for Dean Bordode", t)
        self.assertIn("Benchmark claims are attributed to the "
                      "peer-reviewed paper as cited; matter-1 "
                      "figures are attributed to Matterstack's "
                      "announcement and are company-reported", t)
        # Reel is discovery route only, not evidence.
        self.assertIn("The reel is the discovery route only; "
                      "claims above rest on the sources cited", t)
        self.assertIn("@gianluigiballarani", t)


if __name__ == "__main__":
    unittest.main()
