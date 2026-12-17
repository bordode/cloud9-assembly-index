"""Worked experiment + guards for the warp-bubble analogue note.

What this computes
------------------
Keeps the original text guards (sections, escape figures,
prediction qualification, limits) and works the creator-reported
percentages the note states: escape ordering and trapped
complements across no-warp / slower-than-light / faster-than-
light, suppression factors between configurations, the second
machine's cross-check spread, prediction-versus-measured
differences for the original model (17.7% vs 5.9%) and the v3
companion (6.3% vs 5.9%) in percentage points and relative
terms, and the internal consistency of the broader accuracy
record (49 comparisons, mean absolute difference 2.55 points,
37 of 49 within 3 points, 48 saved before results, 29 formally
registered).  Inputs are parsed from the note text where stated.
Note text resolves repo-layout first (docs/<note> beside tests/),
then the sandbox sources/ fallback.  Stdlib only, deterministic,
no network -- the IBM job ID is format-checked, never looked up.

What this does NOT show
-----------------------
That the circuit ran as reported, that the percentages are
correct measurements, or anything about real warp bubbles,
propulsion, or faster-than-light travel.  The figures are
creator-reported (L2, no peer-reviewed paper, per the note);
this only checks their arithmetic and mutual consistency.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 ONE COMPARISON UNSAVED: 49 comparisons but only 48
    predictions "saved before results" -- one comparison has no
    pre-saved prediction, or the counts cover different sets;
    the note does not say which.
  * FLAG 2 NOT REPRODUCIBLE FROM THE NOTE: no link strengths,
    bubble-region width, or escape boundary are stated, so even
    the 74% no-warp baseline cannot be recomputed from the note;
    nor is it stated whether the 11.8-point original miss is
    inside the 49-comparison mean.
  * FLAG 3 CROSS-MACHINE SPREAD: the second machine's 11%
    faster-than-light escape differs from the headline 5.9% by
    5.1 points -- larger than the v3 prediction error (0.4) the
    reel headlines; "agree in kind" is the right strength.
"""

import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
NOTE_NAME = "warp-bubble-analogue-signal.md"


def _load(rel, fallback_name):
    for p in (_ROOT / rel, _ROOT / "sources" / fallback_name):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    return None


class WarpBubbleNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load(f"docs/{NOTE_NAME}", NOTE_NAME)
        assert cls.text is not None, f"note missing: {NOTE_NAME}"
        esc = re.findall(r"([\d.]+)% escaped", cls.text)
        # Order stated: no warp, slower-than-light, faster-than-
        # light (headline machine).
        cls.no_warp, cls.slow, cls.fast = (float(x) for x in esc[:3])
        cls.pred_original = float(re.search(
            r"original model predicted ([\d.]+)%",
            cls.text).group(1))
        cls.pred_v3 = float(re.search(
            r"simulator predicted ([\d.]+)%", cls.text).group(1))

    # --- original text guards (still valid) --------------------------
    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Reel check",
                        "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_states_escape_figures(self):
        self.assertIn("74% escaped", self.text)
        self.assertIn("42% escaped", self.text)
        self.assertIn("5.9% escaped", self.text)
        self.assertIn("dc2e6dqnj2vs73dgjpc0", self.text)

    def test_note_states_prediction_qualification(self):
        self.assertIn("17.7%", self.text)
        self.assertIn("6.3%", self.text)
        self.assertIn("v3 companion prediction", self.text)

    def test_note_states_limits(self):
        self.assertIn("creator-reported", self.text)
        self.assertIn("not a physical warp engine", self.text)
        self.assertIn("No assembly index was measured", self.text)

    # --- worked experiment from the stated figures -------------------
    def test_escape_ordering_and_trapped_complements(self):
        self.assertEqual((self.no_warp, self.slow, self.fast),
                         (74.0, 42.0, 5.9))
        self.assertGreater(self.no_warp, self.slow)
        self.assertGreater(self.slow, self.fast)
        trapped = [100 - x for x in
                   (self.no_warp, self.slow, self.fast)]
        self.assertEqual(trapped, [26.0, 58.0, 94.1])
        for esc, trap in zip((self.no_warp, self.slow, self.fast),
                             trapped):
            self.assertAlmostEqual(esc + trap, 100.0)

    def test_suppression_factors_between_configurations(self):
        # Escape as a fraction of the no-warp baseline, and the
        # fold-suppression the analogue wall produces.
        self.assertAlmostEqual(self.slow / self.no_warp, 0.568,
                               places=3)
        self.assertAlmostEqual(self.fast / self.no_warp, 0.0797,
                               places=4)
        self.assertAlmostEqual(self.no_warp / self.fast, 12.54,
                               places=2)
        self.assertAlmostEqual(self.fast / self.slow, 0.140,
                               places=3)
        self.assertAlmostEqual(self.slow / self.fast, 7.12,
                               places=2)
        # Percentage-point drops, for the record.
        self.assertEqual(self.no_warp - self.slow, 32.0)
        self.assertAlmostEqual(self.slow - self.fast, 36.1)

    def test_second_machine_agrees_in_kind_with_spread(self):
        m = re.search(r"(\d+)% escaped in the faster-than-light "
                      r"configuration against (\d+)% "
                      r"slower-than-light", self.text)
        fast2, slow2 = float(m.group(1)), float(m.group(2))
        self.assertEqual((fast2, slow2), (11.0, 43.0))
        self.assertLess(fast2, slow2)          # same direction
        self.assertAlmostEqual(fast2 / slow2, 0.256, places=3)
        self.assertEqual([100 - fast2, 100 - slow2], [89.0, 57.0])
        # FLAG 3: cross-machine FTL spread vs headline figures.
        self.assertAlmostEqual(fast2 - self.fast, 5.1)
        self.assertAlmostEqual(fast2 / self.fast, 1.86, places=2)
        self.assertGreater(fast2 - self.fast,
                           abs(self.pred_v3 - self.fast))
        self.assertIn("agree in kind", self.text)

    def test_prediction_versus_measured_differences(self):
        self.assertEqual((self.pred_original, self.pred_v3),
                         (17.7, 6.3))
        miss = abs(self.pred_original - self.fast)
        hit = abs(self.pred_v3 - self.fast)
        self.assertAlmostEqual(miss, 11.8)     # percentage points
        self.assertAlmostEqual(hit, 0.4)
        # The original prediction is exactly 3x the measurement.
        self.assertAlmostEqual(self.pred_original / self.fast, 3.0)
        self.assertAlmostEqual(miss / self.fast, 2.0)   # 200% rel.
        self.assertAlmostEqual(hit / self.fast, 0.0678, places=4)
        # v3 error is 29.5x smaller than the original miss.
        self.assertAlmostEqual(miss / hit, 29.5)
        # Both predictions overshoot: sign matters, not just size.
        self.assertGreater(self.pred_original, self.fast)
        self.assertGreater(self.pred_v3, self.fast)

    def test_accuracy_record_internal_consistency(self):
        m = re.search(r"(\d+) model-versus-hardware comparisons, "
                      r"mean absolute difference ([\d.]+) "
                      r"percentage points, (\d+) of (\d+) within "
                      r"3 points, (\d+) predictions saved before "
                      r"results with (\d+) formally registered",
                      self.text)
        n = int(m.group(1)); mad = float(m.group(2))
        within, n2 = int(m.group(3)), int(m.group(4))
        saved, registered = int(m.group(5)), int(m.group(6))
        self.assertEqual((n, mad, within, n2, saved, registered),
                         (49, 2.55, 37, 49, 48, 29))
        total = mad * n                        # total abs. error
        self.assertAlmostEqual(total, 124.95)
        self.assertAlmostEqual(within / n, 0.755, places=3)
        self.assertEqual(n - within, 12)       # outside 3 points
        # Feasibility: the 12 outside contribute >36 points, so the
        # 37 inside average < (124.95-36)/37 = 2.40 -- consistent
        # with each being <=3; and the 12 average at most
        # 124.95/12 = 10.41 if the 37 contributed nothing.
        self.assertLess((total - 36) / within, 3.0)
        self.assertAlmostEqual((total - 36) / within, 2.40,
                               places=2)
        self.assertAlmostEqual(total / (n - within), 10.41,
                               places=2)
        self.assertAlmostEqual(registered / saved, 0.604, places=3)
        self.assertEqual(saved - registered, 19)

    def test_circuit_geometry_bookkeeping(self):
        self.assertIn("Fifteen qubits", self.text)
        self.assertIn("after ten steps", self.text)
        # Ship in the middle of a 15-qubit line: index 7, seven
        # qubits each side; ten steps can in principle reach
        # either end (distance 7) -- so a 74% no-warp escape is
        # not forced to 100% by geometry alone, and the missing
        # link strengths (FLAG 2) are load-bearing.
        self.assertEqual((15 - 1) // 2, 7)
        self.assertGreater(10, 7)
        job = re.search(r"job ID \((\w+), (ibm_\w+)\)", self.text)
        self.assertEqual(job.group(1), "dc2e6dqnj2vs73dgjpc0")
        self.assertEqual(len(job.group(1)), 20)
        self.assertEqual(job.group(2), "ibm_kingston")
        self.assertIn("ibm_marrakesh", self.text)

    def test_timeline_arithmetic(self):
        self.assertIn("Alcubierre's 1994 warp metric", self.text)
        self.assertEqual(2026 - 1994, 32)
        self.assertIn("2026-11-29", self.text)   # reel
        self.assertIn("2026-12-14", self.text)   # note / shared
        # Nov 29 -> Dec 14 is 15 days.
        self.assertEqual((30 - 29) + 14, 15)

    # --- flags --------------------------------------------------------
    def test_flag1_one_comparison_without_presaved_prediction(self):
        # FLAG: 49 comparisons, 48 predictions saved before results.
        self.assertEqual(49 - 48, 1)
        self.assertNotRegex(self.text,
                            r"49 predictions saved|all 49.*saved")

    def test_flag2_circuit_parameters_not_stated(self):
        # FLAG: the quantities needed to recompute any escape
        # percentage are absent from the note.
        for absent in ("link strength of", "coupling",
                       "bubble region of", "qubits wide",
                       "shots"):
            self.assertNotIn(absent, self.text)
        self.assertIn("link strengths standing in for", self.text)
        # Whether the 11.8-point miss sits inside the 49-mean is
        # likewise unstated; if it were, it alone would be ~9.4%
        # of the total absolute-error budget.
        self.assertAlmostEqual(11.8 / 124.95, 0.094, places=3)


if __name__ == "__main__":
    unittest.main()
