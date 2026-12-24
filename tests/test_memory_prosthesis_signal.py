"""Worked experiment + guards for docs/memory-prosthesis-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): a nonlinear multi-input, multi-output (MIMO) model of
hippocampal CA3 and CA1 firing predicting CA1 patterns during
encoding in a delayed match-to-sample task; model-derived CA1
stimulation facilitating short-term/working memory by 37% and
improving both short-term and longer-term retention of visual
information by 35%; 22 patients with medically refractory focal
epilepsy enrolled, eight receiving model-based stimulation
(Hampson et al., Journal of Neural Engineering 2018).
Recomputes: the stimulated / not-stimulated split (8 of 22,
14 of 22); what 37% and 35% mean under relative-gain vs
percentage-point readings at labelled toy baselines, and the
baseline ceilings each reading implies; the 2-point gap and
ratio between the two gains and their rounding ranges; one
subject's weight in an eight-subject mean and a leave-one-out
sensitivity toy (labelled -- no per-subject values are in the
note); a nonlinear CA3 -> CA1 MIMO replay toy (labelled -- no
firing pattern, weight, or prediction accuracy is in the note);
and the 2018 paper -> 2026-12-04 reel/note chronology and
citation form.  Files resolve repo-layout docs/ first
(parents[1]/repo-layout/docs/), then the sandbox ../sources/
fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Whether the prosthesis really aids recall, by how much in
absolute terms, or for anyone beyond the eight stimulated
epilepsy patients.  No baseline accuracy, trial count, variance,
confidence interval, p-value, per-subject result, model
prediction accuracy, stimulation parameter, control/sham
condition, delay interval, or source paper is fetched here; the
note states none of those, so none can be recomputed -- the
tests assert those absences plainly instead of filling them in.
The toys illustrate the arithmetic and the read-out/write-in
distinction only, and no assembly index is computed (the note
never claims one is measured).

Flags found (asserted at their true values, not fudged):
  * FLAG 1 GAIN PERCENTAGES HAVE NO BASELINE OR UNIT: "by 37%"
    and "35% improvement" do not say relative gain vs percentage
    points, and no baseline score is stated.  At a toy 50%
    baseline the readings differ widely (68.5% vs 87% for the
    37% figure); a relative reading also caps the baseline at
    ~73.0% / ~74.1% before the result would exceed 100%.  The
    absolute gain cannot be recovered from the note.
  * FLAG 2 EIGHT STIMULATED SUBJECTS, NO UNCERTAINTY: one
    subject is 12.5% of the stimulated sample, yet no variance,
    interval, p-value, trial count, or per-subject result is
    stated, so how much of the 37% / 35% could be one or two
    strong responders cannot be checked.  Why the other 14 of
    22 enrolled patients were not stimulated is also unstated.
  * FLAG 3 OVERLAPPING, UNDEFINED OUTCOMES: short-term memory
    appears in both figures (37% "short-term/working memory
    during the task", 35% "both short-term and longer-term
    retention"), with no task score, delay interval for
    "longer-term", or separate short vs longer values -- the
    single 35% for "both" reads as rounded or pooled, and
    whether the two percentages measure the same thing twice
    cannot be told from the note.  Rounded to whole percents,
    the true gap could be 1-3 points, not exactly 2.
  * FLAG 4 MODEL AND CONTROL DETAILS ABSENT: "nonlinear MIMO"
    and "predicts CA1 activation patterns" carry no prediction
    accuracy, electrode count, stimulation parameter, or
    sham/control comparison; "first successful implementation
    in humans" is stated with no comparator.  None can be
    checked from the note.
Clean: 8-of-22 / 14-of-22 arithmetic, the 37-vs-35 gap and
ratio at face value, citation form, chronology, and the framing
(L1 lane for the reported result, proof-of-concept and
epilepsy-sample limits, interpretive Cloud-9 reading, no
dementia patients treated, attribution, reel as discovery only
with its "perfect memory" framing explicitly not adopted).
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "memory-prosthesis-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "repo-layout" / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

N_ENROLLED = 22
N_STIMULATED = 8
GAIN_TASK = 0.37       # short-term/working memory, during task
GAIN_RETENTION = 0.35  # short-term and longer-term retention


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["nonlinear multi-input, multi-output (MIMO) model",
                  "hippocampal CA3 and CA1 firing",
                  "delayed match-to-sample memory task",
                  "facilitated short-term/working memory by 37%",
                  "35% improvement in both short-term and "
                  "longer-term retention of visual information",
                  "22 patients with medically refractory focal "
                  "epilepsy",
                  "eight received the model-based stimulation",
                  "DOI 10.1088/1741-2552/aaaed7"]:
            self.assertIn(s, t)

    def test_stimulated_split_8_of_22(self):
        # FLAG 2 (in part): only 8 of 22 enrolled patients were
        # stimulated; the note gives no reason for the other 14.
        self.assertEqual(N_ENROLLED - N_STIMULATED, 14)
        self.assertAlmostEqual(N_STIMULATED / N_ENROLLED * 100,
                               36.36, places=2)
        self.assertAlmostEqual(14 / N_ENROLLED * 100, 63.64,
                               places=2)
        t = note_text()
        self.assertIn("Eight stimulated subjects", t)
        for s in ["excluded", "ineligible", "withdrew",
                  "did not receive", "remaining 14"]:
            self.assertNotIn(s, t)

    def test_gain_percentages_relative_vs_points_toy(self):
        # FLAG 1 / worked toy: the note states no baseline and
        # does not say relative vs percentage points.  At a toy
        # 50% baseline the two readings are far apart.
        baseline = 0.50  # toy only, NOT in the note
        self.assertAlmostEqual(baseline * (1 + GAIN_TASK), 0.685)
        self.assertAlmostEqual(baseline + GAIN_TASK, 0.87)
        self.assertAlmostEqual(baseline * (1 + GAIN_RETENTION),
                               0.675)
        self.assertAlmostEqual(baseline + GAIN_RETENTION, 0.85)
        t = note_text()
        self.assertIn("do not say whether they are relative gains "
                      "or percentage-point gains", t)
        self.assertIn("no baseline recall rate is given", t)
        self.assertNotRegex(t, r"baseline[^.]*\d")
        for s in ["accuracy", "chance"]:
            self.assertNotIn(s, t)

    def test_gain_ceiling_bounds_on_baseline(self):
        # FLAG 1 continued: IF the gains are relative and the
        # score is capped at 100%, the baseline cannot exceed
        # ~73.0% (37% gain) or ~74.1% (35% gain); IF they are
        # percentage points, it cannot exceed 63% / 65%.  The
        # note states no baseline to test either bound against.
        self.assertAlmostEqual(1 / (1 + GAIN_TASK) * 100, 72.99,
                               places=2)
        self.assertAlmostEqual(1 / (1 + GAIN_RETENTION) * 100,
                               74.07, places=2)
        self.assertAlmostEqual((1 - GAIN_TASK) * 100, 63.0)
        self.assertAlmostEqual((1 - GAIN_RETENTION) * 100, 65.0)

    def test_gap_and_ratio_between_the_two_gains(self):
        # At face value: 2 points apart, 37 is ~5.7% larger
        # than 35.  FLAG 3: whole-percent rounding alone lets
        # the true gap be anywhere in (1, 3) points.
        self.assertAlmostEqual((GAIN_TASK - GAIN_RETENTION) * 100,
                               2.0, places=10)
        self.assertAlmostEqual(GAIN_TASK / GAIN_RETENTION,
                               1.0571, places=4)
        self.assertAlmostEqual(
            (GAIN_TASK - GAIN_RETENTION) / GAIN_RETENTION * 100,
            5.71, places=2)
        low = (36.5 - 35.5)   # smallest gap consistent w/ rounding
        high = (37.5 - 34.5)  # largest
        self.assertEqual((low, high), (1.0, 3.0))

    def test_one_subject_weight_and_leave_one_out_toy(self):
        # FLAG 2 / worked toy: one subject is 12.5% of the
        # stimulated sample.  Toy per-subject gains averaging
        # exactly the stated 37% swing to ~32.9% or ~40.9% when
        # the strongest / weakest responder is dropped -- the
        # note gives no per-subject values, so the real
        # sensitivity is unknown.
        self.assertAlmostEqual(1 / N_STIMULATED * 100, 12.5)
        gains = [10, 20, 30, 35, 40, 45, 50, 66]  # toy, sums 296
        self.assertEqual(len(gains), N_STIMULATED)
        self.assertAlmostEqual(sum(gains) / len(gains), 37.0)
        self.assertAlmostEqual((sum(gains) - max(gains)) / 7,
                               32.86, places=2)
        self.assertAlmostEqual((sum(gains) - min(gains)) / 7,
                               40.86, places=2)
        t = note_text()
        self.assertNotRegex(t, r"\d+ (?:stimulated )?trials")
        for s in ["confidence interval", "p-value", "p <", "±",
                  "standard error", "standard deviation",
                  "per-subject"]:
            self.assertNotIn(s, t)

    def test_ca3_to_ca1_mimo_replay_toy(self):
        # Worked toy, NOT in the note: a nonlinear (tanh) MIMO
        # map from a 4-unit CA3 pattern to a 3-unit CA1 pattern.
        # Replaying the modelled CA1 pattern lands exactly on
        # target; a scrambled replay or no stimulation does not.
        # This shows the read-out/write-in arithmetic only, not
        # Hampson et al.'s model or its accuracy.
        ca3 = [1.0, 0.0, 1.0, 0.0]
        weights = [[1.2, 0.0, 0.0, 0.0],
                   [0.0, 1.2, 0.0, 0.0],
                   [0.0, 0.0, -1.2, 0.0]]
        ca1 = [math.tanh(sum(w * x for w, x in zip(row, ca3)))
               for row in weights]
        self.assertAlmostEqual(ca1[0], 0.8337, places=4)
        self.assertEqual(ca1[1], 0.0)
        self.assertAlmostEqual(ca1[2], -0.8337, places=4)
        # Nonlinear: doubling the input does not double output.
        self.assertNotAlmostEqual(math.tanh(2.0),
                                  2 * math.tanh(1.0), places=3)
        self.assertEqual(math.dist(ca1, ca1), 0.0)  # modelled replay
        self.assertAlmostEqual(math.dist(list(reversed(ca1)), ca1),
                               2.3579, places=4)     # scrambled
        self.assertAlmostEqual(math.dist([0.0, 0.0, 0.0], ca1),
                               1.1790, places=4)     # no stimulation
        t = note_text()
        self.assertIn("replaying the modelled pattern", t)
        self.assertIn("read out of one stage", t)

    def test_citation_form_and_chronology(self):
        t = note_text()
        self.assertIn("*Journal of Neural Engineering*, 15(3), "
                      "036014", t)
        self.assertIn("Hampson, R. E. et al. (2018)", t)
        self.assertRegex(t, r"10\.1088/1741-2552/[0-9a-f]{6}\b")
        # Paper 2018 -> note/reel 2026-12-04: 8 calendar years;
        # reel and note share a date (0 days apart).  No month
        # is stated for the paper, so no finer span is claimed.
        self.assertEqual(2026 - 2018, 8)
        self.assertIn("Research note — 2026-12-04", t)
        self.assertIn("read directly on 2026-12-04", t)
        self.assertIn("(@hasantoxr, 2026-12-04)", t)
        # Sources line repeats both gains and both sample sizes.
        sources = t.split("## Sources")[1].split("## Attribution")[0]
        for s in ["37%", "35%", "22 epilepsy patients enrolled",
                  "eight stimulated"]:
            self.assertIn(s, sources)


class TestAbsences(unittest.TestCase):
    def test_no_model_or_control_details(self):
        # FLAG 4: prediction, stimulation, and control claims
        # carry no numbers; "first" carries no comparator.
        t = note_text()
        self.assertIn("first successful implementation in humans", t)
        self.assertIn("predicts CA1 activation patterns", t)
        for s in ["prediction accuracy", "electrodes were",
                  "sham", "control condition", "blinded",
                  "adverse", "stimulation current", "frequency",
                  "compared with", "previous attempt"]:
            self.assertNotIn(s, t)

    def test_outcomes_undefined_and_overlapping(self):
        # FLAG 3: "short-term" is in both gain figures, and no
        # delay, score definition, or separate short/longer
        # values are stated anywhere in the note.
        t = note_text()
        self.assertEqual(t.count("short-term"), 3)  # 2 finding + 1 sources
        self.assertIn("longer-term retention", t)
        for s in ["seconds", "minutes", "hours", "days later",
                  "delay of", "match-to-sample accuracy",
                  "separately"]:
            self.assertNotIn(s, t)
        # No assembly index is claimed or measured.
        self.assertNotIn("assembly index", t)


class TestFramingGuards(unittest.TestCase):
    def test_lane_and_interpretive_marking(self):
        t = note_text()
        self.assertIn("Lane: L1 for the peer-reviewed result as "
                      "reported", t)
        self.assertIn("any transfer to dementia treatment is "
                      "interpretive", t)
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("It does not show that memory is only a "
                      "code", t)

    def test_limits_stated_plainly(self):
        t = note_text()
        self.assertIn("proof of concept in epilepsy patients with "
                      "clinically implanted electrodes", t)
        self.assertIn("not as a working treatment", t)
        self.assertIn("not restored everyday memory", t)
        self.assertIn("no Alzheimer's, stroke, or dementia "
                      "patients were treated", t)
        self.assertIn("no practical implantable device is "
                      "demonstrated", t)
        self.assertIn("laboratory image-recognition tests", t)

    def test_attribution_and_discovery_route(self):
        t = note_text()
        self.assertIn("attributed to Hampson et al.", t)
        self.assertIn("Cloud-9 Research Collective", t)
        self.assertIn("prepared by Ari for Dean Bordode", t)
        # The reel is discovery only; its framing is rejected,
        # in the limits paragraph and again in Attribution.
        self.assertIn("credited as discovery only", t)
        self.assertEqual(t.count('"perfect memory"'), 2)
        self.assertIn("go well beyond the paper", t)
        self.assertIn("is not adopted", t)


if __name__ == "__main__":
    unittest.main()
