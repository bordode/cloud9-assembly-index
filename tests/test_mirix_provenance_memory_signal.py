"""Worked experiment + guards for docs/mirix-provenance-memory-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): MIRIX-2.0, arXiv:2611.12068v1 submitted 9 November
2026, note dated 2026-12-02; six typed memory agents; complete
records as system of record; provenance hypergraph with n-ary
frames citing source rows; budgeted retrieval; AutoDream anchor
merges outside the write path.  Reported scores: most accurate
on four of five QA benchmarks, 91.4% LoCoMo, 72.6%
LongMemEval-S leading the strongest baseline by 14.3 points,
AutoDream-disabled gains of 31.0 / 22.0 points over HyperMem on
single-/multi-hop document QA, faster than HyperMem on all five
timed benchmarks, highest mean success on ALFWorld and WebShop,
49.2% on MetaClaw-Bench.  Recomputes: the implied strongest-
baseline score (72.6 - 14.3), points vs relative percent vs
error reduction, residual error rates, 4/5 and 5/5 shares,
bounds the 31.0/22.0 gains place on HyperMem's unstated scores,
the 23-day preprint-to-note gap and arXiv YYMM consistency, and
labelled toys for budgeted retrieval (fixed budget, growing
history) and binomial sampling error (no n is stated).  Files
resolve repo-layout first (parents[1]/docs/), then the sandbox
sources/ fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Whether MIRIX-2.0 actually achieves any of these scores.  No
preprint, code, benchmark data, or baseline run is fetched
here; the note states no question counts, uncertainties,
latencies, budget size, ALFWorld/WebShop scores, or HyperMem
absolute scores, so none of those can be recomputed -- the
tests assert those absences plainly instead of filling them
in.  The arithmetic is on the stated inputs (plus labelled
toys), not evidence for the system, and no assembly index is
computed (the note computes none either).

Flags found (asserted at their true values, not fudged):
  * FLAG 1 CAUSAL / "SAFER" READING NOT ISOLATED: the
    interpretive section says the discipline is "not only
    safer but faster -- the whole works better because the
    parts were not dissolved".  The note reports no safety
    metric, no latency magnitude, and no ablation isolating
    record-wholeness or the provenance hypergraph from the
    other bundled components (six agents, budgeted retrieval,
    AutoDream); the only ablation stated disables AutoDream.
    "Suggest" hedges it, but the because-clause outruns the
    stated evidence.
  * FLAG 2 UNQUANTIFIED WINS: "four of five" (the lost
    benchmark and all margins but one unstated), "faster ...
    on all five timed benchmarks" (no times), "highest mean
    success" on ALFWorld/WebShop (no scores), and 31.0/22.0-
    point gains with no absolute scores on either side.  No
    n, confidence interval, or variance is stated for any
    percentage, so no gap's significance can be checked.
  * FLAG 3 49.2% WITHOUT A DENOMINATOR OR BASELINE:
    MetaClaw-Bench success is below half (50.8% failure) and
    the note gives no baseline, task count, or chance level
    to judge it against; "reaches" carries no comparison.
Clean: 72.6 - 14.3 = 58.3 implied baseline, 14.3 correctly
stated in points (24.5% relative, 34.3% error reduction),
4/5 = 80%, 9 Nov -> 2 Dec 2026 = 23 days with arXiv 2611
matching November 2026, and the framing (L2 lane, unrefereed,
authors' own runs, no independent reproduction, interpretive
marking, reel as discovery route only).
"""

import math
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "mirix-provenance-memory-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

LOCOMO = 91.4
LONGMEM = 72.6
LEAD_POINTS = 14.3
SINGLE_HOP_GAIN = 31.0
MULTI_HOP_GAIN = 22.0
METACLAW = 49.2
QA_WINS, QA_TOTAL = 4, 5
TIMED_WINS, TIMED_TOTAL = 5, 5
N_AGENTS = 6


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["MIRIX-2.0", "arXiv:2611.12068v1",
                  "9 November 2026", "Six typed memory agents",
                  "provenance hypergraph", "n-ary frames",
                  "AutoDream", "four of five QA benchmarks",
                  "91.4% on LoCoMo", "72.6% on LongMemEval-S",
                  "14.3 points", "31.0 and 22.0 points",
                  "HyperMem", "all five timed benchmarks",
                  "ALFWorld", "WebShop", "49.2% on MetaClaw-Bench",
                  "no fine-tuning"]:
            self.assertIn(s, t)

    def test_implied_strongest_baseline(self):
        # The one baseline score recoverable from the note.
        baseline = LONGMEM - LEAD_POINTS
        self.assertAlmostEqual(baseline, 58.3, places=10)
        self.assertIn("leading the strongest baseline by 14.3 "
                      "points on the latter", note_text())
        # The baseline system is never named.
        self.assertNotIn("58.3", note_text())

    def test_points_vs_relative_percent_vs_error_reduction(self):
        # Clean: "14.3 points" is points, not percent.  Relative
        # gain and error reduction are both larger numbers.
        baseline = LONGMEM - LEAD_POINTS
        self.assertAlmostEqual(LEAD_POINTS / baseline * 100,
                               24.528, places=3)
        err_new, err_base = 100 - LONGMEM, 100 - baseline
        self.assertAlmostEqual(err_new, 27.4, places=10)
        self.assertAlmostEqual(err_base, 41.7, places=10)
        self.assertAlmostEqual((err_base - err_new) / err_base * 100,
                               34.293, places=3)
        self.assertNotIn("14.3%", note_text())

    def test_residual_error_rates_and_score_gap(self):
        self.assertAlmostEqual(100 - LOCOMO, 8.6, places=10)
        self.assertAlmostEqual(100 - LONGMEM, 27.4, places=10)
        self.assertAlmostEqual(LOCOMO - LONGMEM, 18.8, places=10)
        # FLAG 3: MetaClaw is below half; failure exceeds success.
        self.assertAlmostEqual(100 - METACLAW, 50.8, places=10)
        self.assertLess(METACLAW, 50.0)

    def test_win_shares(self):
        self.assertEqual(QA_WINS / QA_TOTAL, 0.8)
        self.assertEqual(TIMED_WINS / TIMED_TOTAL, 1.0)
        # FLAG 2: the one QA benchmark not won is never named,
        # and no margin is given for LoCoMo or the other wins.
        t = note_text()
        self.assertNotRegex(t, r"(?i)second|runner-up|lost|trail")

    def test_hypermem_gains_bound_unstated_scores(self):
        # FLAG 2: gains without absolutes.  If MIRIX-2.0 (AutoDream
        # off) scores at most 100, HyperMem is at most 69.0 /
        # 78.0; its actual scores are unrecoverable from the note.
        self.assertEqual(100 - SINGLE_HOP_GAIN, 69.0)
        self.assertEqual(100 - MULTI_HOP_GAIN, 78.0)
        self.assertEqual(SINGLE_HOP_GAIN - MULTI_HOP_GAIN, 9.0)
        self.assertAlmostEqual(SINGLE_HOP_GAIN / MULTI_HOP_GAIN,
                               1.409, places=3)
        # Worked toy only: HyperMem at 40.0 would mean 71.0/62.0.
        self.assertEqual(40.0 + SINGLE_HOP_GAIN, 71.0)
        self.assertEqual(40.0 + MULTI_HOP_GAIN, 62.0)
        self.assertIn("with AutoDream disabled it still gains",
                      note_text())

    def test_budgeted_retrieval_toy(self):
        # Worked toy: the note states no budget size.  A fixed
        # budget B inspects a shrinking share B/N as history N
        # grows -- the note's "does not grow with the history".
        budget = 10
        shares = [budget / n * 100 for n in (100, 1000, 10000)]
        self.assertEqual(shares, [10.0, 1.0, 0.1])
        t = note_text()
        self.assertIn("evidence a question inspects does not grow "
                      "with the history", t)
        self.assertNotRegex(t, r"budgets?\s+(?:of\s+)?\d")

    def test_sampling_error_toy_no_n_stated(self):
        # Worked toy: binomial SE needs an n the note never gives.
        # At n=100 the LongMemEval-S SE alone is ~4.5 points; at
        # n=1000, ~1.4 -- so the 14.3-point lead's significance
        # cannot be checked from the note (FLAG 2).
        for p, se100, se1000 in [(0.914, 2.804, 0.887),
                                 (0.726, 4.460, 1.410),
                                 (0.492, 4.999, 1.581)]:
            self.assertAlmostEqual(
                math.sqrt(p * (1 - p) / 100) * 100, se100, places=3)
            self.assertAlmostEqual(
                math.sqrt(p * (1 - p) / 1000) * 100, se1000, places=3)
        t = note_text()
        for s in ["confidence interval", "standard error",
                  "variance", "±", "questions", "tasks"]:
            self.assertNotIn(s, t)

    def test_chronology_and_arxiv_id(self):
        # arXiv 2611 = 2026-11, matching 9 November 2026; the
        # note follows 23 days later, read the same day.
        gap = (date(2026, 12, 2) - date(2026, 11, 9)).days
        self.assertEqual(gap, 23)
        self.assertEqual((2026, 11), (2000 + 26, 11))
        t = note_text()
        self.assertIn("Research note — 2026-12-02", t)
        self.assertIn("read directly on 2026-12-02", t)
        self.assertIn("shared 2026-12-02", t)


class TestAbsences(unittest.TestCase):
    def test_no_latencies_scores_or_ablation(self):
        # FLAGS 1-2: speed, procedural wins, and the causal
        # reading have no numbers or isolating ablation behind
        # them in the note.
        t = note_text()
        for s in ["latency", "seconds", "milliseconds", "ablation",
                  "safety metric", "chance level"]:
            self.assertNotIn(s, t)
        self.assertIn("answers faster than HyperMem on all five "
                      "timed benchmarks", t)
        self.assertIn("highest mean success among compared memory "
                      "methods on ALFWorld and WebShop", t)
        # The only % in that sentence is MetaClaw's 49.2%.
        self.assertNotRegex(t, r"\d+\.?\d*\s*%\s+on ALFWorld")
        self.assertNotRegex(t, r"\d+\.?\d*\s*%\s+on WebShop")
        self.assertIn("reaches 49.2% on MetaClaw-Bench", t)

    def test_six_agents_not_enumerated(self):
        # The six typed agents are counted, never listed; only
        # episodic/semantic record types are named.
        t = note_text()
        self.assertIn("Six typed memory agents keep complete "
                      "records as the system of record", t)
        self.assertIn("indexes episodic and semantic records", t)
        self.assertEqual(N_AGENTS, 6)
        for s in ["episodic agent", "semantic agent",
                  "procedural agent"]:
            self.assertNotIn(s, t)


class TestFramingGuards(unittest.TestCase):
    def test_lane_limits_and_interpretive_marking(self):
        t = note_text()
        self.assertIn("Lane: L2 (preprint result, author-reported "
                      "benchmarks)", t)
        self.assertIn("The benchmark results are the authors' own "
                      "and the preprint is unrefereed", t)
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", t)
        self.assertIn("## The finding (reported)", t)
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("no independent reproduction is reported "
                      "in the preprint", t)
        self.assertIn("their chosen baselines", t)

    def test_causal_reading_flagged_at_true_strength(self):
        # FLAG 1 asserted plainly: the because-clause and
        # "safer" are present, hedged only by "suggest".
        t = note_text()
        self.assertIn("The reported gains suggest the discipline "
                      "is not only safer but faster", t)
        self.assertIn("the whole works better because the parts "
                      "were not dissolved to make it", t)
        self.assertIn("keep the parts whole, let the joins carry "
                      "the organization", t)

    def test_attribution_and_no_assembly_index(self):
        t = note_text()
        self.assertIn("Huang, Zhang, Nan, Xia & Wang (2026)", t)
        self.assertIn("Cloud-9 Research Collective", t)
        self.assertIn("Research note prepared by Ari for Dean "
                      "Bordode", t)
        self.assertIn("reported, not presented as peer-reviewed", t)
        self.assertIn("The reel is the discovery route only", t)
        self.assertIn("@dankaipapers", t)
        # No assembly index is computed or claimed.
        self.assertNotIn("assembly index", t.lower())


if __name__ == "__main__":
    unittest.main()
