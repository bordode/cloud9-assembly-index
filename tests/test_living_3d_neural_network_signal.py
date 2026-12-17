"""Worked experiment + guards for docs/living-3d-neural-network-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): around 70,000 biological neurons, "dozens" of
microscopic electrodes, tracking for more than six months, and
two pattern-distinction tests (spatial pairs, temporal patterns);
paper 23 April 2026, Princeton report 27 April 2026, note
2026-12-02.  Recomputes: the neurons-per-electrode ratio across
the range "dozens" can mean (a labelled worked toy, since no
exact electrode count is stated); consistency of "tens of
thousands" with 70,000; the binary chance level for a pair
distinction and for both tests together (a labelled toy, since
no trial count or accuracy is stated); and the Apr -> Dec 2026
chronology.  Files resolve repo-layout first (parents[1]/docs/),
then the sandbox sources/ fallback.  Stdlib only, deterministic,
no network.

What this does NOT show
-----------------------
Whether the device works as described.  No paper, Princeton
report, electrode count, accuracy, trial count, energy figure,
or spatial resolution is fetched or stated here, so none can be
recomputed -- the tests assert those absences plainly instead of
filling them in.  The ratio and chance calculations are
arithmetic on the stated inputs, not evidence about the device,
and no assembly index is computed (the note computes none).

Flags found (asserted at their true values, not fudged):
  * FLAG 1 "DOZENS" IS THE ONLY ELECTRODE COUNT: at 70,000
    neurons, 24-96 electrodes means ~729-2,917 neurons per
    electrode -- a 4x spread from one vague word.  The interface
    samples/manipulates well under 0.14% as many sites as there
    are neurons, which the "instrumented from inside" framing
    does not quantify.
  * FLAG 2 NO ACCURACY OR TRIAL COUNT: "correctly distinguished"
    carries no % correct, no number of trials, and no chance
    level.  For a pair, chance is 50% per trial (toy); without
    trials/accuracy the strength of the demonstrated computation
    cannot be checked from the note.
  * FLAG 3 NETWORK VS ALGORITHM NOT SEPARATED: the note says the
    team "trained an algorithm that recognizes patterns" and
    also that "the system correctly distinguished" them, while
    the Cloud-9 reading locates capability in the living joins.
    How much distinction is the network's vs the trained
    decoder's is not stated, so the interpretive claim rests on
    an unseparated contribution.
  * FLAG 4 UNQUANTIFIED COMPARISONS: "much finer scale than past
    approaches" (no pitch/resolution), brain power as "a tiny
    fraction" of AI power (no watts, no fraction), connections
    "strengthening and weakening" (no magnitude), "more than six
    months" (lower bound only, no viability/survival fraction).
    The note honestly marks energy as motivation, not measured.
  * FLAG 5 SECOND-HAND SOURCE UNDER AN "ESTABLISHED" HEADING:
    findings are "summarized from Princeton's report" of the
    paper, read directly; the paper itself is not stated to have
    been read.  Lane L1 / "established" therefore rests on an
    institutional report of a peer-reviewed result.
Clean: "tens of thousands" vs 70,000, 23 Apr -> 27 Apr (4 days)
-> 2026-12-02 chronology, narrow-scope framing (pattern
distinction, not general-purpose computing), energy-as-motivation
marking, interpretive marking, and attribution/discovery-route
separation.
"""

import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "living-3d-neural-network-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

NEURONS = 70_000
DOZEN = 12
PATTERN_KINDS = 2          # spatial, temporal
PAIR_SIZE = 2              # "pairs of distinct spatial patterns"


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["around 70,000 biological neurons",
                  "dozens of microscopic electrodes",
                  "tens of thousands of neurons",
                  "more than six months",
                  "pairs of distinct spatial patterns",
                  "distinct temporal patterns",
                  "23 April 2026",
                  "10.1038/s41928-026-01608-1",
                  "27 April 2026", "2026-12-02"]:
            self.assertIn(s, t)

    def test_tens_of_thousands_consistent_with_70000(self):
        self.assertEqual(NEURONS // 10_000, 7)   # seven tens of thousands
        self.assertTrue(10_000 <= NEURONS < 100_000)

    def test_neurons_per_electrode_dozens_toy(self):
        # FLAG 1 / worked toy: "dozens" is not a count.  Across
        # 2-8 dozen electrodes the loading spans a factor of 4,
        # and electrode sites are <0.14% of the neuron count.
        loadings = {d: NEURONS / (d * DOZEN) for d in (2, 3, 4, 5, 8)}
        self.assertAlmostEqual(loadings[2], 2916.67, places=2)
        self.assertAlmostEqual(loadings[4], 1458.33, places=2)
        self.assertAlmostEqual(loadings[8], 729.17, places=2)
        self.assertAlmostEqual(loadings[2] / loadings[8], 4.0, places=10)
        for d in loadings:
            self.assertLess(d * DOZEN / NEURONS * 100, 0.14)
        # No exact electrode count anywhere in the note.
        self.assertNotRegex(note_text(), r"\b\d+\s+(?:microscopic\s+)?electrodes\b")

    def test_no_uncertainty_on_neuron_count(self):
        t = note_text()
        self.assertNotRegex(t, r"70,000\s*(?:±|\+/-)")
        self.assertNotRegex(t, r"between\s+[\d,]+\s+and\s+[\d,]+\s+neurons")

    def test_pair_distinction_chance_level_toy(self):
        # FLAG 2 / worked toy: distinguishing a pair has a 50%
        # chance level per trial; both tests correct on one trial
        # each would happen 25% of the time by chance.  The note
        # gives no trial count or accuracy to beat this with.
        self.assertEqual(1 / PAIR_SIZE, 0.5)
        self.assertEqual((1 / PAIR_SIZE) ** PATTERN_KINDS, 0.25)
        t = note_text()
        self.assertIn("correctly distinguished among the patterns "
                      "in both tests", t)
        self.assertNotRegex(t, r"\d+(?:\.\d+)?\s*(?:%|percent)")
        self.assertNotRegex(t, r"\b\d+\s+trials?\b")
        for s in ["accuracy", "chance level", "confusion"]:
            self.assertNotIn(s, t)

    def test_two_pattern_kinds_only(self):
        t = note_text()
        self.assertIn("two kinds of pattern, distinguished correctly", t)
        self.assertIn("not general-purpose computing", t)
        self.assertIn("simple pattern distinction", t)

    def test_chronology_paper_report_note(self):
        paper = date(2026, 4, 23)
        report = date(2026, 4, 27)
        note = date(2026, 12, 2)
        self.assertEqual((report - paper).days, 4)
        self.assertEqual((note - paper).days, 223)
        self.assertEqual((note - report).days, 219)
        self.assertLess(paper, report)
        self.assertLess(report, note)

    def test_six_months_is_lower_bound_only(self):
        # FLAG 4: ">6 months" is >~182 days with no upper bound,
        # end date, or surviving fraction; it also predates the
        # April 2026 paper, so it cannot be checked against the
        # note date.
        self.assertGreater(6 * 365.25 / 12, 182)
        t = note_text()
        self.assertNotRegex(t, r"\b\d+\s+months\b")
        for s in ["viability", "survived", "still alive at"]:
            self.assertNotIn(s, t)


class TestAbsences(unittest.TestCase):
    def test_energy_unquantified_but_marked_motivation(self):
        # FLAG 4, honestly marked: no watts, no fraction, and the
        # note says so itself.
        t = note_text()
        self.assertIn("a tiny fraction of the power", t)
        self.assertIn("does not report a measured energy-efficiency "
                      "comparison", t)
        self.assertIn("energy advantage is motivation, not a "
                      "measured efficiency result", t)
        self.assertNotRegex(t, r"\b\d+(?:\.\d+)?\s*(?:W|watts?|mW)\b")

    def test_finer_scale_and_plasticity_unquantified(self):
        # FLAG 4: comparative/magnitude claims with no numbers.
        t = note_text()
        self.assertIn("much finer scale than past approaches", t)
        self.assertIn("strengthening and weakening connections", t)
        self.assertNotRegex(t, r"\b\d+(?:\.\d+)?\s*(?:µm|um|microns?|mm)\b")
        for s in ["electrode pitch", "spatial resolution",
                  "synaptic weight", "firing rate"]:
            self.assertNotIn(s, t)

    def test_network_vs_algorithm_not_separated(self):
        # FLAG 3: both agents of distinction are named; their
        # contributions are not separated anywhere.
        t = note_text()
        self.assertIn("trained an algorithm that recognizes "
                      "patterns of electrical pulses", t)
        self.assertIn("the system correctly distinguished", t)
        self.assertIn("capability sits in the organization of "
                      "living parts", t)
        for s in ["decoder", "readout", "control", "ablation",
                  "shuffled"]:
            self.assertNotIn(s, t)

    def test_no_assembly_index_computed(self):
        t = note_text()
        # Only the repo name carries the phrase; no index value,
        # assembly space, or join count is computed for the device.
        self.assertNotRegex(t, r"assembly index (?:of|is|=)\s*\d")
        for s in ["assembly space", "join operation"]:
            self.assertNotIn(s, t)


class TestFramingGuards(unittest.TestCase):
    def test_lane_interpretive_and_scope_marking(self):
        t = note_text()
        self.assertIn("Lane: L1 (peer-reviewed device result, "
                      "narrow task scope)", t)
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", t)
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("## The finding (established)", t)
        self.assertIn("the honest scope is narrow", t)
        self.assertIn("must be kept alive to keep working", t)

    def test_source_is_report_of_paper_not_paper(self):
        # FLAG 5: provenance is stated plainly, but it is the
        # Princeton report that was read directly.
        t = note_text()
        self.assertIn("summarized from Princeton's report of the "
                      "peer-reviewed paper, read directly on "
                      "2026-12-02", t)
        self.assertIn("as reported by Princeton's Omenn-Darling "
                      "Bioengineering Institute", t)
        self.assertIn("claims above rest on the Princeton report "
                      "of the paper", t)

    def test_attribution_and_discovery_route(self):
        t = note_text()
        self.assertIn("Mritunjay, Sturm and Fu (Princeton)", t)
        self.assertIn("Nature Electronics", t)
        self.assertIn("Cloud-9 Research Collective", t)
        self.assertIn("prepared by Ari for Dean Bordode", t)
        # Reel is discovery route only, not evidence.
        self.assertIn("The reel is the discovery route only", t)
        self.assertIn("credited as the discovery route only", t)


if __name__ == "__main__":
    unittest.main()
