"""Worked experiment + guards for docs/weight-space-programming-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16; note dated 2026-12-01, reporting the MIT CSAIL blog
post of 2026-11-02): the reading result (17,253 weights, four
same-shape game networks, 4/4 named without being told the
options); the writing scores against PPO-500M (Breakout 517.4 vs
25.3, Asterix 53.2 vs 55.2, Seaquest 53.1 vs 88.9 and its stated
"60%"); the repair edit arithmetic (64 output columns in each of
layers 15 and 19 = 131,072 weights = a stated 0.016% of
Qwen3.5-0.8B, implying the per-column size and the model size the
percentage assumes); and the benchmark moves (MATH-500 7.9% ->
48.1%, GSM8K 13.8% -> 67.1%, IFEval 21.0% -> 62.3%, token-limit
answers 93% -> 33.1%) as percentage-point and ratio changes.
Two labelled worked toys illustrate the mechanisms in miniature:
reading a label off same-shape weight vectors by where their mass
concentrates, and subtracting one direction from selected output
columns (component along the direction removed, orthogonal part
and unedited columns untouched).  Provenance dates are checked
for internal consistency.  Note text resolves ../docs/<file>
first, then ../sources/<file>.  Stdlib only, deterministic, no
network.

What this does NOT show
-----------------------
That GPT-6 Astra (as named in the note) can in fact read or
write weights, that any score or percentage is correct, or that
the repair generalises: the note's source is an early blog post,
not a peer-reviewed paper, and no source text, weights, seeds,
or trial counts are fetched or available here.  The toys use
chosen vectors; they show the arithmetic shape of "mass
concentration is readable" and "subtract one direction", not an
LLM doing either, and no assembly index is computed.  Where the
note gives a percentage without a denominator (all three
benchmarks, the token-limit rate) or a comparison without the
compared scores (PPO-100M, Gemma), this file asserts that
absence plainly rather than inventing counts.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 MATH-500 PERCENTAGES ARE NOT COUNTS OUT OF 500:
    7.9% and 48.1% of 500 are 39.5 and 240.5 -- non-integer.
    Either the denominator is not 500, or the figures average
    multiple samples/runs; the note states neither, and gives
    no denominator for GSM8K, IFEval, or the token-limit rate
    either, so no correct-answer counts can be recovered.
  * FLAG 2 "BEAT PPO-100M IN ALL THREE" IS UNCHECKABLE FROM
    THE NOTE: no PPO-100M score is stated for any game, only
    PPO-500M scores -- against which the written networks are
    in fact below in two of three games (Asterix, Seaquest).
    The note states those below-500M figures plainly; the flag
    is only that the headline 100M comparison carries no
    numbers to recompute.
Clean: Seaquest 53.1/88.9 = 59.7% rounds to the stated 60%;
131,072 = 2 layers x 64 columns x 1,024 weights per column, and
0.016% implies an 819.2M-parameter model, consistent with the
"0.8B" name (131,072/800M = 0.0164%, rounding to 0.016%).
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "weight-space-programming-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]


def _load():
    for p in _CANDIDATES:
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NOTE)


class WeightSpaceProgrammingNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()

    # --- framing guards: lane, limits, attribution ------------------
    def test_lane_and_epistemic_framing(self):
        t = self.text
        self.assertIn("# Weight-space programming: weights read and "
                      "edited like a program", t)
        self.assertIn("Lane: L2 (early reported result, failures "
                      "retained)", t)
        self.assertIn("an early blog post, not a peer-reviewed paper", t)
        self.assertIn("evidence for an emerging capability, not as a "
                      "method", t)
        self.assertIn("The Cloud-9 reading is interpretive and marked "
                      "as such", t)
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("not evidence of recursive self-improvement", t)
        self.assertIn("does not create parts that were never built", t)

    def test_limits_and_baseline_caveats_retained(self):
        t = self.text
        self.assertIn("The scaled experiments used tools and limited "
                      "forward passes", t)
        self.assertIn("the baselines test each experiment's narrow "
                      "claim rather than ranking methods on equal terms", t)
        self.assertIn("still limited by context length and harnesses", t)
        # Writing experiment's no-tools claim must not bleed into the
        # scaled/repair experiments, which used a Python kernel.
        self.assertIn("no data, loss, gradients, tools, or rollouts", t)
        self.assertIn("with a Python kernel over the weights", t)
        self.assertIn("a budget of 50 forward passes on practice "
                      "problems", t)

    def test_attribution_and_discovery_route(self):
        t = self.text
        self.assertIn("Takehi, Teoh, Zhang, and Khattab", t)
        self.assertIn("MIT CSAIL", t)
        self.assertIn("Cloud-9 Research Collective. Research note "
                      "prepared by Ari for Dean Bordode.", t)
        self.assertIn("reported, not presented as peer-reviewed", t)
        self.assertIn("DfSuY3kuBl8", t)
        self.assertIn("The reel is the discovery route only; claims "
                      "above rest on the blog report.", t)

    def test_provenance_dates_consistent(self):
        t = self.text
        self.assertIn("Research note — 2026-12-01", t)
        self.assertIn("Blog post, 2 November 2026 (response to comments "
                      "added 12 November 2026), read directly 2026-12-01", t)
        blog, response, read = (date(2026, 11, 2), date(2026, 11, 12),
                                date(2026, 12, 1))
        self.assertEqual((response - blog).days, 10)
        self.assertEqual((read - blog).days, 29)
        self.assertEqual((read - response).days, 19)

    # --- reading experiment -----------------------------------------
    def test_reading_four_of_four_no_chance_baseline(self):
        t = self.text
        self.assertIn("17,253 raw weights of four same-shape game "
                      "networks", t)
        self.assertIn("named the right game for all four, without "
                      "being told the options", t)
        self.assertEqual(4 / 4, 1.0)
        # Absence, plainly: with options not told and no candidate
        # set size stated, no chance level can be computed from
        # the note -- 4/4 must not be dressed up as e.g. (1/4)^4.
        self.assertNotIn("chance", t.lower())
        self.assertIsNone(re.search(r"1\s*/\s*4", t))
        # No architecture/shape breakdown of the 17,253 is given.
        self.assertIsNone(re.search(r"17,253\s*=\s*", t))

    # --- writing experiment -----------------------------------------
    def test_writing_scores_vs_ppo500m_recompute(self):
        t = self.text
        self.assertIn("517.4 in Breakout against 25.3 for PPO trained "
                      "for 500 million steps", t)
        self.assertIn("coming close in Asterix (53.2 vs 55.2)", t)
        self.assertIn("60% of the PPO-500M score in Seaquest "
                      "(53.1 vs 88.9)", t)
        # Breakout: ~20.5x the PPO-500M score.
        self.assertAlmostEqual(517.4 / 25.3, 20.45, places=2)
        self.assertAlmostEqual(517.4 - 25.3, 492.1, places=6)
        # Asterix: below PPO-500M, at 96.4% of it ("coming close").
        self.assertAlmostEqual(53.2 / 55.2 * 100, 96.38, places=2)
        self.assertLess(53.2, 55.2)
        # Seaquest: 59.7% rounds to the stated 60% -- clean.
        self.assertAlmostEqual(53.1 / 88.9 * 100, 59.73, places=2)
        self.assertEqual(round(53.1 / 88.9 * 100), 60)
        self.assertLess(53.1, 88.9)

    def test_beat_ppo100m_claim_has_no_scores_in_note(self):
        # FLAG 2: the 100M comparison is stated without any
        # PPO-100M score, so it cannot be recomputed here; only
        # the 500M scores above are checkable (and two of three
        # written networks sit below them).
        t = self.text
        self.assertIn("beat PPO trained for 100 million steps in all "
                      "three games", t)
        self.assertIn("beat PPO-100M in all three games", t)
        # No numeric score is attached to PPO-100M anywhere (the
        # scores in the same sentences are the written networks'
        # and PPO-500M's, e.g. "Breakout 517.4 vs PPO-500M 25.3").
        self.assertNotIn("PPO-100M score", t)
        self.assertIsNone(re.search(r"vs PPO-100M \d", t))
        self.assertIsNone(re.search(
            r"PPO trained for 100 million steps scored \d", t))

    # --- repair experiment ------------------------------------------
    def test_repair_edit_arithmetic(self):
        t = self.text
        self.assertIn("Qwen3.5-0.8B looped on most math answers", t)
        self.assertIn("one direction written by the MLPs of layers 15 "
                      "and 19", t)
        self.assertIn("subtracted it from 64 output columns in each — "
                      "131,072 weights, 0.016% of the model", t)
        # 2 layers x 64 columns: implied 1,024 weights per column.
        self.assertEqual(131_072 // (2 * 64), 1024)
        self.assertEqual(2 * 64 * 1024, 131_072)
        # Stated 0.016% implies an 819.2M-parameter model...
        self.assertAlmostEqual(131_072 / 0.00016, 819_200_000, delta=1)
        # ...consistent with the "0.8B" name once rounding is
        # allowed: exactly 800M would give 0.016384% -> 0.016%.
        self.assertAlmostEqual(131_072 / 800_000_000 * 100, 0.016384,
                               places=6)
        self.assertEqual(round(131_072 / 800_000_000 * 100, 3), 0.016)
        # The note never states the exact parameter count, so the
        # percentage cannot be verified beyond this consistency.
        self.assertIsNone(re.search(r"819|800 million|parameters", t))

    def test_benchmark_gains_recompute(self):
        t = self.text
        self.assertIn("MATH-500 rose from 7.9% to 48.1%", t)
        self.assertIn("GSM8K from 13.8% to 67.1%", t)
        self.assertIn("IFEval from 21.0% to 62.3%", t)
        for before, after, pp, ratio in (
                (7.9, 48.1, 40.2, 6.09),    # MATH-500
                (13.8, 67.1, 53.3, 4.86),   # GSM8K
                (21.0, 62.3, 41.3, 2.97)):  # IFEval
            self.assertAlmostEqual(after - before, pp, places=6)
            self.assertAlmostEqual(after / before, ratio, places=2)
            self.assertGreater(after, before)

    def test_token_limit_drop_recomputes(self):
        t = self.text
        self.assertIn("answers hitting the token limit falling from "
                      "93% to 33.1%", t)
        self.assertAlmostEqual(93 - 33.1, 59.9, places=6)   # pp drop
        self.assertAlmostEqual(33.1 / 93, 0.356, places=3)  # ~1/3 left
        self.assertAlmostEqual((93 - 33.1) / 93 * 100, 64.4, places=1)
        # Even after repair about a third of answers still hit the
        # limit: the numbers do not support "looping fixed".
        self.assertAlmostEqual(33.1, 100 / 3, delta=0.3)

    def test_benchmark_denominators_absent_math500_flag(self):
        # FLAG 1: if MATH-500's denominator were the 500 in its
        # name, both percentages give non-integer answer counts,
        # so they must be averages or a different denominator --
        # the note does not say.  Asserted at true state.
        from fractions import Fraction
        self.assertEqual(Fraction(79, 1000) * 500, Fraction(79, 2))
        self.assertEqual(Fraction(481, 1000) * 500, Fraction(481, 2))
        self.assertNotEqual((Fraction(79, 1000) * 500).denominator, 1)
        self.assertNotEqual((Fraction(481, 1000) * 500).denominator, 1)
        t = self.text
        # No denominator, sample size, seed, or uncertainty stated
        # for any benchmark or for the token-limit rate.
        for absent in ("out of", "n =", "seed", "confidence",
                       "standard error", "±", "runs"):
            self.assertNotIn(absent, t)
        self.assertIsNone(re.search(r"500 (problems|questions|examples)",
                                    t))

    # --- failures retained ------------------------------------------
    def test_failures_retained_without_invented_numbers(self):
        t = self.text
        self.assertIn("could not tell which of two fine-tuned models "
                      "was the sycophant; it succeeded only when "
                      "allowed to inspect attention patterns", t)
        self.assertIn("On Gemma 3 270M, a model that rarely loops, "
                      "Astra could not improve math performance", t)
        self.assertIn("the edit removed an obstacle in Qwen but added "
                      "no ability the model lacked", t)
        # Absence, plainly: no trial count for the sycophant test
        # (so no accuracy vs the 50% two-choice floor can be
        # computed) and no Gemma before/after scores at all.
        gemma = re.search(r"On Gemma[^.]*\.", t).group(0)
        self.assertIsNone(re.search(r"\d+\.\d+%", gemma))
        self.assertNotIn("trials", t)
        self.assertNotIn("accuracy", t.lower())

    # --- worked toys (labelled; chosen parameters, not the LLM) -----
    def test_toy_reading_label_off_weight_mass_concentration(self):
        # Worked toy: four same-shape (length-12) weight vectors,
        # each concentrating mass in a distinct block of 3 -- the
        # miniature of "which input channels concentrate where".
        # A block-mass argmax recovers all four labels; a uniform
        # vector (no concentration) carries no readable label.
        nets = []
        for label in range(4):
            w = [0.1] * 12
            for i in range(label * 3, label * 3 + 3):
                w[i] = 2.0
            nets.append(w)
        self.assertTrue(all(len(w) == 12 for w in nets))  # same shape
        recovered = []
        for w in nets:
            blocks = [sum(w[b * 3:(b + 1) * 3]) for b in range(4)]
            recovered.append(max(range(4), key=lambda b: blocks[b]))
        self.assertEqual(recovered, [0, 1, 2, 3])  # toy 4/4
        uniform = [1.0] * 12
        blocks = [sum(uniform[b * 3:(b + 1) * 3]) for b in range(4)]
        self.assertEqual(len(set(blocks)), 1)  # nothing to read

    def test_toy_subtracting_one_direction_from_columns(self):
        # Worked toy: output columns each = a*d + orthogonal part,
        # d a unit "looping direction".  Subtracting the projection
        # onto d (the repair's stated operation, in miniature)
        # zeroes the d-component, preserves the orthogonal part
        # exactly, and leaves unedited columns untouched.
        d = [1 / math.sqrt(2), 1 / math.sqrt(2), 0.0, 0.0]
        ortho = [0.3, -0.3, 0.7, -0.2]  # dot with d is 0
        self.assertAlmostEqual(sum(x * y for x, y in zip(d, ortho)), 0.0)
        columns = [[a * di + oi for di, oi in zip(d, ortho)]
                   for a in (2.0, -1.0, 0.5, 3.0)]
        edited = []
        for v in columns[:3]:  # edit 3 of 4 columns, like 64 of many
            proj = sum(x * y for x, y in zip(v, d))
            edited.append([x - proj * di for x, di in zip(v, d)])
        for v in edited:
            self.assertAlmostEqual(sum(x * y for x, y in zip(v, d)),
                                   0.0, places=12)
            for got, want in zip(v, ortho):
                self.assertAlmostEqual(got, want, places=12)
        # Unedited column keeps its full d-component (a = 3.0).
        self.assertAlmostEqual(
            sum(x * y for x, y in zip(columns[3], d)), 3.0, places=12)
        # Removing a component can only shrink the column's norm:
        # an obstacle removed, no new ability added (cf. Gemma).
        for before, after in zip(columns[:3], edited):
            self.assertLessEqual(math.sqrt(sum(x * x for x in after)),
                                 math.sqrt(sum(x * x for x in before)))


if __name__ == "__main__":
    unittest.main()
