"""Worked experiment for docs/practical-obscurity-assembly-cost-signal.md.

What this computes
------------------
Recomputes the note's quantitative claims from the inputs stated in
Paleka et al., arXiv:2612.02638: the investigator/agent cost ratio at
matched benchmark score ($284 vs $16, reported 17.9x, 95% CI
13.6-24.5x), investigator spend from rate x time ($72/h, ~4 h),
participant counts implied by reported percentages of 89 completers
(80% shocked, 27% high harm, 12% no-person-could, 97% found an
error), the dossier cost comparison (~$100 compute vs the 30-hour
median human estimate priced at the study's $72/h), completion rate
(89 of ~140), and the recall/precision gaps (78% vs 55%, 80% vs 64%).
Also guards the note's framing: review-only header, lane and limits on
the face, consent stated, error record present, no operational method.

What this does NOT show
-----------------------
It does not verify the study itself: the preprint's raw data, agent,
and dossiers are not available to this test, and the implementation
is withheld by the authors. Percentages of 89 are rounded in the
paper, so implied counts are checked to the nearest person, not
exactly. The 30-hour figure is participants' subjective median
estimate, not a measured human time. Nothing here measures an
assembly index, and nothing here is a method for profiling anyone.
"""

import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE_CANDIDATES = [
    _HERE.parent / "docs" / "practical-obscurity-assembly-cost-signal.md",
    _HERE.parent.parent / "docs" / "practical-obscurity-assembly-cost-signal.md",
]

# Stated inputs from the paper (see note Sources).
AGENT_MATCH_COST = 16        # USD to reach investigators' final score
PI_AVG_SPEND = 284           # USD average investigator spend
PI_RATE = 72                 # USD per hour
PI_HOURS = 4                 # approx. hours to 55% recall
REPORTED_RATIO = 17.9
CI_LOW, CI_HIGH = 13.6, 24.5
COMPLETERS = 89
RECRUITED = 140              # "about 140"
DOSSIER_COST = 100           # approx. USD compute per dossier
MEDIAN_HUMAN_HOURS = 30      # participants' median estimate
AGENT_RECALL, PI_RECALL = 78, 55
AGENT_PRECISION, PI_PRECISION = 80, 64


def note_text():
    for path in _NOTE_CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise FileNotFoundError("note draft not found in expected locations")


class TestCostCollapseArithmetic(unittest.TestCase):
    def test_ratio_recomputes(self):
        ratio = PI_AVG_SPEND / AGENT_MATCH_COST
        self.assertAlmostEqual(ratio, 17.75, places=2)
        # Reported 17.9x from unrounded spend; within rounding of inputs.
        self.assertAlmostEqual(ratio, REPORTED_RATIO, delta=0.2)

    def test_ratio_inside_reported_ci(self):
        ratio = PI_AVG_SPEND / AGENT_MATCH_COST
        self.assertLessEqual(CI_LOW, ratio)
        self.assertLessEqual(ratio, CI_HIGH)

    def test_pi_spend_from_rate_and_time(self):
        # $72/h x ~4 h = $288, against $284 average reported spend.
        self.assertAlmostEqual(PI_RATE * PI_HOURS, PI_AVG_SPEND, delta=8)

    def test_dossier_cost_vs_human_estimate(self):
        human_priced = MEDIAN_HUMAN_HOURS * PI_RATE  # $2,160
        self.assertEqual(human_priced, 2160)
        # Full dossier ~$100 is ~21.6x cheaper than the priced estimate;
        # distinct from the $16 benchmark-match figure.
        self.assertAlmostEqual(human_priced / DOSSIER_COST, 21.6, places=1)
        self.assertGreater(DOSSIER_COST, AGENT_MATCH_COST)

    def test_recall_and_precision_gaps(self):
        self.assertEqual(AGENT_RECALL - PI_RECALL, 23)
        self.assertEqual(AGENT_PRECISION - PI_PRECISION, 16)


class TestParticipantPercentages(unittest.TestCase):
    def implied(self, pct):
        return pct / 100 * COMPLETERS

    def test_shocked_count(self):
        # 80% of 89 = 71.2, i.e. about 71 participants.
        self.assertAlmostEqual(self.implied(80), 71.2, places=1)

    def test_high_harm_and_no_person_counts(self):
        self.assertAlmostEqual(self.implied(27), 24.0, delta=0.5)
        self.assertAlmostEqual(self.implied(12), 10.7, delta=0.5)

    def test_found_an_error_count(self):
        # 97% of 89 = 86.3: nearly everyone found at least one error.
        self.assertAlmostEqual(self.implied(97), 86.3, delta=0.5)
        self.assertGreater(self.implied(97), self.implied(80))

    def test_completion_rate(self):
        self.assertAlmostEqual(COMPLETERS / RECRUITED, 0.636, delta=0.01)


class TestNoteFraming(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = note_text()

    def test_lane_and_limits_on_face(self):
        self.assertIn("Lane: L2", self.text)
        self.assertIn("not yet peer-reviewed", self.text)
        self.assertIn("No assembly index was measured", self.text)

    def test_consent_and_error_record_present(self):
        self.assertIn("consenting volunteers", self.text)
        self.assertIn("ethics-approved", self.text)
        self.assertIn("3% of dossier claims were wrong", self.text)

    def test_defensive_no_method(self):
        self.assertIn("no method for investigating any person", self.text)
        # No operational technique detail from the paper's examples.
        for term in ("subdomain", "brute-forc", "EXIF", "maiden name one character"):
            self.assertNotIn(term, self.text)

    def test_reel_check_omissions_named(self):
        self.assertIn("## Reel check", self.text)
        self.assertIn("breach-lookup", self.text)
        self.assertIn("arXiv:2612.02638", self.text)


if __name__ == "__main__":
    unittest.main()
