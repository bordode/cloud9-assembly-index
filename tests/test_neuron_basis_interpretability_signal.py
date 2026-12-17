"""Worked experiment + guards for docs/neuron-basis-interpretability-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): weakest 92.2% of MoE neuron activations ablated per
forward pass (so 7.8% retained), 1.2-2.2 points of log-likelihood
degradation, a 91M SFT + 9M RL token fine-tune said to be under
0.001% of original training, a dominant mode at >=90% of causal
effect for the majority of neurons, and description results of
95% firing-prediction accuracy, 73% of restorable ablation damage
recovered in simulation, and 94% of tested neurons activated
beyond the maximum in a 10B-token corpus.  Recomputes retained /
complement shares, range width and midpoint, token total and split,
the original-training size implied by "under 0.001%", dominant-mode
remainder and ratio bounds, and error / unrecovered / non-exceeding
complements.  Two labelled worked toys illustrate (not reproduce)
the note's mechanism: a heavy-tailed activation distribution where
the retained strongest 7.8% carry most of the total activation, and
a rotating per-token retained set whose union over tokens is far
larger than 7.8% -- why dynamic ablation is not static deletion.
Note text resolves ../docs/<file> first, then ../sources/<file>.
Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
That any Goodfire figure is correct: no source article, model,
benchmark, neuron count, or trial count is available here, and the
note itself marks the work company-reported, single-model, and not
peer-reviewed.  The toys use chosen distributions / rotations, not
Qwen3.6-35B-A3B activations.  No assembly index is computed and
nothing here bears on consciousness, as the note also states.

Flags found (asserted at their true state, not silently fixed):
  * FLAG 1 PERCENTAGES WITHOUT DENOMINATORS: 92.2%, "majority",
    >=90%, 95%, 73% and 94% are stated with no neuron count,
    tested-neuron count, trial count, or damage magnitude in the
    note, so none can be recomputed from counts here.
  * FLAG 2 "UNDER 0.001%" IMPLIES >10 TRILLION ORIGINAL TOKENS:
    100M / 0.001% = 10T, so the claim needs original training
    above 10T tokens; that denominator is never stated in the
    note and cannot be checked from it.
  * FLAG 3 95% ACCURACY HAS NO BASE RATE: with no firing
    prevalence, class balance, or chance baseline stated, accuracy
    alone is uninterpretable -- in a labelled toy where 5% of
    cases fire, an always-"no" predictor also scores 95%.
  * FLAG 4 DEGRADATION / RESTORATION WITHOUT SCORES: the
    1.2-2.2 "points" name no benchmark or scale, and "restored
    reasoning performance" gives no before/after scores, so
    neither magnitude can be verified from the note.
Clean: complements and splits (7.8% retained; 100M tokens =
91% SFT / 9% RL; <=10% non-dominant causal effect, >=9:1 ratio;
5% / 27% / 6% complements) all reproduce, and every headline
number is restated identically in Sources.
"""

import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "neuron-basis-interpretability-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

ABLATED_PCT = 92.2          # weakest activations, per forward pass
DEGRADE_LO, DEGRADE_HI = 1.2, 2.2   # points, log-likelihood benchmarks
SFT_TOKENS = 91_000_000
RL_TOKENS = 9_000_000
FINETUNE_PCT_CEILING = 0.001        # percent of original training
DOMINANT_PCT = 90.0                 # at least, of causal effect
JUDGE_ACCURACY_PCT = 95.0
RECOVERY_PCT = 73.0                 # of *restorable* ablation damage
EXCEED_PCT = 94.0                   # of tested neurons
CORPUS_TOKENS = 10_000_000_000


def _load():
    for p in _CANDIDATES:
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NOTE)


class NeuronBasisNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()

    # --- framing guards ---------------------------------------------
    def test_sections_lane_and_provenance(self):
        for section in ("## The finding (reported)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources", "## Attribution"):
            self.assertIn(section, self.text)
        self.assertIn("Research note — 2026-12-01", self.text)
        self.assertIn("Lane: L2 (reported result, single-model scope)",
                      self.text)
        self.assertIn("company-reported work on a single model, "
                      "not a peer-reviewed paper", self.text)
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", self.text)
        self.assertIn("MLP neurons of Qwen3.6-35B-A3B, a "
                      "mixture-of-experts model", self.text)
        self.assertIn("sparsification, attribution tools, and "
                      "research agents", self.text)
        self.assertIn("Three reported results carry the claim",
                      self.text)

    # --- functional sparsity ----------------------------------------
    def test_ablation_complement_is_retained_share(self):
        self.assertAlmostEqual(100.0 - ABLATED_PCT, 7.8, places=10)
        # Per 1,000 activations on a forward pass (counting toy):
        self.assertEqual(round(1000 * ABLATED_PCT / 100), 922)
        self.assertEqual(1000 - 922, 78)
        self.assertIn("ablating the weakest 92.2% of MoE neuron "
                      "activations on each forward pass", self.text)

    def test_degradation_range_arithmetic_and_scope(self):
        self.assertAlmostEqual(DEGRADE_HI - DEGRADE_LO, 1.0, places=10)
        self.assertAlmostEqual((DEGRADE_LO + DEGRADE_HI) / 2, 1.7,
                               places=10)
        self.assertAlmostEqual(DEGRADE_HI / DEGRADE_LO, 11 / 6,
                               places=10)
        self.assertIn("only 1.2–2.2 points of degradation on "
                      "log-likelihood benchmarks that do not require "
                      "generated reasoning", self.text)
        # FLAG 4: no benchmark is named and no score/scale is given,
        # so "points" and "close to the original" cannot be checked.
        self.assertIn("left a sparse model close to the original",
                      self.text)
        self.assertNotRegex(self.text, r"(?i)benchmark[s]? (?:of|at|"
                                       r"scor\w+|:)\s*\d")

    def test_finetune_tokens_total_split_and_implied_denominator(self):
        total = SFT_TOKENS + RL_TOKENS
        self.assertEqual(total, 100_000_000)
        self.assertAlmostEqual(SFT_TOKENS / total, 0.91, places=10)
        self.assertAlmostEqual(RL_TOKENS / total, 0.09, places=10)
        self.assertIn("91M SFT tokens plus 9M RL tokens", self.text)
        self.assertIn("under 0.001% of the model's original training",
                      self.text)
        # FLAG 2: 0.001% = 1e-5 as a fraction, so "under" it forces
        # original training above 100M / 1e-5 = 10 trillion tokens.
        # That denominator is absent from the note (asserted plainly).
        implied_floor = total / (FINETUNE_PCT_CEILING / 100)
        self.assertEqual(implied_floor, 10_000_000_000_000)
        self.assertNotRegex(self.text, r"original training of [\d.]+"
                                       r"\s*(?:T|trillion|B|billion)")
        # Restoration is claimed without before/after scores (FLAG 4).
        self.assertIn("restored reasoning performance across the "
                      "reported benchmarks", self.text)

    # --- few modes ----------------------------------------------------
    def test_dominant_mode_bounds(self):
        self.assertAlmostEqual(100.0 - DOMINANT_PCT, 10.0, places=10)
        # >=90% dominant vs <=10% everything else is at least 9:1.
        self.assertGreaterEqual(DOMINANT_PCT / (100.0 - DOMINANT_PCT),
                                9.0)
        self.assertIn("a single dominant mode responsible for at "
                      "least 90% of the neuron's causal effect",
                      self.text)
        # Labelled toy split satisfying the bound (not study data):
        modes = [92.0, 5.0, 3.0]
        self.assertAlmostEqual(sum(modes), 100.0, places=10)
        self.assertGreaterEqual(max(modes), DOMINANT_PCT)

    def test_majority_is_unquantified(self):
        self.assertIn("for the majority of neurons, Goodfire found "
                      "either one computational mode or a single "
                      "dominant mode", self.text)
        # FLAG 1: "majority" gives only a >50% bound; no exact share
        # and no neuron denominator appear anywhere in the note.
        self.assertNotRegex(self.text, r"majority[^\n]{0,40}\d+(?:\.\d+)?%")
        self.assertNotRegex(self.text, r"\b\d[\d,]*\s+(?:MLP\s+)?neurons\b")

    # --- descriptions that work ---------------------------------------
    def test_judge_accuracy_complement_and_missing_base_rate(self):
        self.assertAlmostEqual(100.0 - JUDGE_ACCURACY_PCT, 5.0,
                               places=10)
        self.assertAlmostEqual(JUDGE_ACCURACY_PCT /
                               (100.0 - JUDGE_ACCURACY_PCT), 19.0,
                               places=10)  # 19:1 correct-to-error
        self.assertIn("predict firing with 95% accuracy against "
                      "random text", self.text)
        # FLAG 3: no prevalence / balance / chance baseline / N.
        for absent in ("base rate", "chance", "balanced",
                       "prevalence"):
            self.assertNotIn(absent, self.text.lower())
        # Labelled ambiguity toy: if 5% of 1,000 cases fire, always
        # predicting "does not fire" also scores exactly 95%.
        fires, cases = 50, 1000
        self.assertAlmostEqual((cases - fires) / cases * 100,
                               JUDGE_ACCURACY_PCT, places=10)

    def test_simulation_recovery_complement_and_qualifier(self):
        self.assertAlmostEqual(100.0 - RECOVERY_PCT, 27.0, places=10)
        self.assertIn("recover 73% of the restorable ablation damage",
                      self.text)
        # The qualifier matters: 73% of the *restorable* part, not
        # of all damage; the damage magnitude itself is unstated.
        self.assertNotIn("73% of the ablation damage", self.text)
        # Labelled toy in arbitrary damage units (not study data):
        restorable = 200.0
        self.assertAlmostEqual(restorable * RECOVERY_PCT / 100, 146.0,
                               places=10)
        self.assertAlmostEqual(restorable * 0.27, 54.0, places=10)

    def test_synthesis_exceedance_complement_and_corpus(self):
        self.assertAlmostEqual(100.0 - EXCEED_PCT, 6.0, places=10)
        self.assertIn("activates 94% of tested neurons beyond the "
                      "maximum found in a 10B-token corpus", self.text)
        self.assertEqual(CORPUS_TOKENS, 10 * 10**9)
        # FLAG 1: "tested neurons" is never counted in the note.
        self.assertNotRegex(self.text, r"\b\d[\d,]*\s+tested neurons\b")
        # Labelled toy: 94 of 100 tested neurons exceed, 6 do not.
        self.assertEqual(100 - 94, 6)

    # --- worked toys: the stated mechanism ----------------------------
    def test_toy_strong_firings_carry_the_load(self):
        # WORKED TOY (chosen Zipf-like distribution, not model data):
        # 1,000 activations a_k = 1/k, strongest first.  Retaining the
        # strongest 7.8% (78) keeps most of the total activation even
        # though 92.2% of activations are ablated.
        acts = [1.0 / k for k in range(1, 1001)]
        kept, ablated = acts[:78], acts[78:]
        self.assertEqual((len(kept), len(ablated)), (78, 922))
        share = sum(kept) / sum(acts)
        self.assertGreater(share, 0.60)          # ~66% by computation
        self.assertLess(sum(ablated) / sum(acts), 0.40)
        # Mean retained firing dwarfs mean ablated firing (>20x here):
        self.assertGreater((sum(kept) / len(kept)) /
                           (sum(ablated) / len(ablated)), 20.0)

    def test_toy_dynamic_ablation_is_not_static_deletion(self):
        # WORKED TOY: 1,000 neurons, each token retains a rotating
        # strongest-78 set (7.8% per token, as in the note).  Over
        # 10 tokens the union of retained neurons is 780 = 78% of
        # all neurons -- per-token sparsity does not license
        # deleting 92.2% of neurons, exactly the note's limit.
        union = set()
        for token in range(10):
            start = token * 78
            union.update(range(start, start + 78))
        self.assertEqual(len(union), 780)
        self.assertAlmostEqual(len(union) / 1000, 0.78, places=10)
        self.assertIn("dynamic, per-token ablation of weak "
                      "activations, not evidence that 92.2% of "
                      "neurons can be deleted from the model",
                      self.text)

    # --- limits, reading, attribution ---------------------------------
    def test_limits_stated_on_the_face_of_the_result(self):
        self.assertIn("The limits belong on the face of the result",
                      self.text)
        for limit in ("one MoE model",
                      "reported by the company that sells "
                      "interpretability tooling",
                      "descriptions are agent-written and judge-tested",
                      "synthesis test covers each neuron's primary mode",
                      "some neurons are genuinely polysemantic",
                      "some behaviour remains unexplained"):
            self.assertIn(limit, self.text)

    def test_cloud9_reading_is_interpretive_and_bounded(self):
        self.assertIn("parts whose joins concentrate at their "
                      "extremes", self.text)
        self.assertIn("measure a part where it joins the whole, not "
                      "where it idles", self.text)
        self.assertIn("interpretability result about one model family",
                      self.text)
        self.assertIn("it does not measure a Cloud-9 assembly index "
                      "and says nothing about consciousness",
                      self.text)

    def test_sources_restate_numbers_and_attribution(self):
        # Every headline number appears in both body and Sources,
        # identically (clean internal consistency).
        for token in ("92.2%", "1.2–2.2", "91M", "9M", "90%",
                      "95%", "73%", "94%", "10B-token"):
            self.assertGreaterEqual(self.text.count(token), 2, token)
        self.assertIn("Goodfire (2026). Neurons as an Interpretable "
                      "Basis", self.text)
        self.assertIn("read directly 2026-12-01", self.text)
        # Discovery route is credited as route only, not as evidence.
        self.assertIn("Andrew Tang (@ml.swe), Instagram reel "
                      "Dfm2g7-u_Ov", self.text)
        self.assertIn("The reel is the discovery route only; claims "
                      "above rest on the Goodfire article", self.text)
        self.assertIn("Cloud-9 Research Collective. Research note "
                      "prepared by Ari for Dean Bordode", self.text)
        self.assertIn("reported, not presented as peer-reviewed",
                      self.text)
        # No stray percentages beyond the stated set.
        pcts = {float(p) for p in
                re.findall(r"(\d+(?:\.\d+)?)%", self.text)}
        self.assertEqual(pcts, {92.2, 0.001, 90.0, 95.0, 73.0, 94.0})


if __name__ == "__main__":
    unittest.main()
