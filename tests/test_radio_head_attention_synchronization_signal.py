"""Worked experiment + guards for docs/radio-head-attention-synchronization-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): an unrefereed v1 preprint (arXiv:2611.13146,
submitted 9 Nov 2026) read via its abstract on 2026-12-03, a
secondary Pith machine review dated 11 Nov 2026, a two-phase
closed form (receiver locks and weights normalize above a
critical coupling; silent, weights sum to less than one, below
it), and a reported 10-20% deviation in the slow-head regime
outside the resolved-receiver regime where the closed form is
exact.  Recomputes: the Nov -> Dec chronology; the arithmetic of
the 10-20% band (retained fraction, midpoint, relative-vs-
absolute reading on a toy weight); and, as labelled worked toys
only (none of these formulas or values is in the note), softmax
weights summing to one vs a scaled silent phase summing below
one, the Kuramoto order parameter for aligned/cancelling/
near-aligned phases, the mean-field Lorentzian critical
coupling Kc = 2*gamma with r = sqrt(1 - Kc/K) above it, and a
linear age-drifted frequency read by a Lorentzian-tuned
receiver.  Files resolve repo-layout first (parents[1]/docs/),
then the sandbox sources/ fallback.  Stdlib only, deterministic,
no network.

What this does NOT show
-----------------------
Whether attention really emerges this way in trained networks.
No paper, abstract, spectrum of results, or training run is
fetched here; the note rests on the preprint abstract alone and
states no critical-coupling value or formula, no model size,
dataset, accuracy, training/test sequence lengths, head counts,
or select/abstain/count rates, so none of those can be
recomputed -- the tests assert those absences plainly instead
of filling them in.  The toys illustrate what the note's words
(normalize, sum below one, lock, drift, tune) mean
arithmetically; they are not the paper's model and are not
evidence for it, and no assembly index is computed.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 HEADLINE EXTRAPOLATION UNQUANTIFIED: "keep reading
    far beyond the training length" carries no training length,
    no test length, and no ratio, so "far" cannot be checked
    from the note; likewise select/abstain/count and "fail
    where the theory predicts" carry no rates or accuracies.
  * FLAG 2 DEVIATION BAND WITHOUT A METRIC: "10-20% deviation"
    does not say relative or absolute, of what quantity, or
    over what average.  On a toy exact weight of 0.5 the two
    readings differ materially (relative: 0.40-0.60 at 20%;
    absolute points: 0.30-0.70), so the band's size cannot be
    interpreted from the note alone.  The note itself flags
    the regime mismatch (exact only for resolved receivers;
    headline results from slow heads), which is to its credit.
  * FLAG 3 ABSTRACT-ONLY, SMALL-SCALE, STRONG VERB: findings
    are "summarized from the arXiv preprint abstract" of an
    unrefereed v1 with "small-scale" (unquantified) training
    evidence, yet the finding opens "show that attention ...
    can emerge".  The L2 lane and on-face cautions mitigate,
    but no number in the note lets a reader weigh the claim.
Clean: 9 Nov -> 11 Nov -> 3 Dec 2026 chronology and arXiv YYMM,
the two-phase weight logic (normalize vs sum < 1), and the
framing guards (L2 lane, unrefereed, machine review labelled
not checked by a person, interpretive marking, assembly index
vs order parameter kept as different quantities, reel as
discovery route only).
"""

import cmath
import math
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "radio-head-attention-synchronization-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

DEV_LO, DEV_HI = 10.0, 20.0        # percent, as stated
SUBMITTED = date(2026, 11, 9)
PITH = date(2026, 11, 11)
NOTE_DATE = date(2026, 12, 3)


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


def order_parameter(thetas):
    """Kuramoto r = |mean exp(i*theta)| -- toy, not in the note."""
    return abs(sum(cmath.exp(1j * t) for t in thetas) / len(thetas))


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["arXiv:2611.13146", "v1, submitted 9 Nov 2026",
                  "Pith, 11 Nov 2026", "10–20% deviation",
                  "weights sum to less than one",
                  "above a critical coupling",
                  "exact only for resolved receivers",
                  "slow heads outside that regime",
                  "far beyond the training length",
                  "small-scale", "Kuramoto"]:
            self.assertIn(s, t)

    def test_chronology_and_arxiv_id(self):
        # arXiv 2611 = 2026-11, matching the 9 Nov submission;
        # Pith review 2 days later; note 24 days after submission
        # and 22 days after the machine review.
        self.assertEqual((PITH - SUBMITTED).days, 2)
        self.assertEqual((NOTE_DATE - SUBMITTED).days, 24)
        self.assertEqual((NOTE_DATE - PITH).days, 22)
        self.assertIn("Research note — 2026-12-03", note_text())
        self.assertIn("abstract read directly on 2026-12-03",
                      note_text())

    def test_deviation_band_arithmetic(self):
        # 10-20%: midpoint 15%, width 10 points, top is 2x the
        # bottom; the retained/agreeing fraction is 80-90%.
        self.assertEqual((DEV_LO + DEV_HI) / 2, 15.0)
        self.assertEqual(DEV_HI - DEV_LO, 10.0)
        self.assertEqual(DEV_HI / DEV_LO, 2.0)
        self.assertEqual((100 - DEV_HI, 100 - DEV_LO), (80.0, 90.0))

    def test_deviation_reading_ambiguity_toy(self):
        # FLAG 2 / worked toy: the note does not say relative or
        # absolute.  For an exact weight of 0.5, a 20% relative
        # deviation gives 0.40-0.60; 20 absolute points gives
        # 0.30-0.70 -- a materially different claim.
        exact = 0.5
        self.assertAlmostEqual(exact * (1 - DEV_HI / 100), 0.40)
        self.assertAlmostEqual(exact * (1 + DEV_HI / 100), 0.60)
        self.assertAlmostEqual(exact - DEV_HI / 100, 0.30)
        self.assertAlmostEqual(exact + DEV_HI / 100, 0.70)
        t = note_text()
        for s in ["relative", "absolute", "RMSE", "mean squared",
                  "percentage points"]:
            self.assertNotIn(s, t)


class TestWorkedToys(unittest.TestCase):
    def test_softmax_normalizes_silent_phase_does_not(self):
        # Worked toy (logits invented here; "softmax" is not in
        # the note): ordinary attention weights sum to exactly
        # one; scaling the locked solution by s < 1 -- the
        # silent phase in miniature -- sums to s, below one,
        # leaving 1 - s as unassigned/abstained mass.
        logits = [2.0, 1.0, 0.0, -1.0]
        raw = [math.exp(x) for x in logits]
        weights = [x / sum(raw) for x in raw]
        self.assertAlmostEqual(sum(weights), 1.0, places=12)
        self.assertAlmostEqual(weights[0], 0.6439, places=4)
        for s in (0.9, 0.5, 0.1):
            silent = [w * s for w in weights]
            self.assertAlmostEqual(sum(silent), s, places=12)
            self.assertLess(sum(silent), 1.0)
            self.assertAlmostEqual(1.0 - sum(silent), 1.0 - s,
                                   places=12)
        self.assertNotIn("softmax", note_text().lower())

    def test_order_parameter_toy(self):
        # Worked toy: r = 1 for aligned phases, 0 for cancelling
        # phases, near 1 for small spread -- the "phase
        # coherence" the note names but never values.
        self.assertAlmostEqual(order_parameter([0, 0, 0, 0]), 1.0)
        self.assertAlmostEqual(order_parameter([0, math.pi]), 0.0,
                               places=12)
        self.assertAlmostEqual(
            order_parameter([0, math.pi / 2, math.pi,
                             3 * math.pi / 2]), 0.0, places=12)
        self.assertAlmostEqual(
            order_parameter([0, 0.1, -0.1, 0.2]), 0.9938, places=4)

    def test_critical_coupling_threshold_toy(self):
        # Worked toy (mean-field Kuramoto, Lorentzian frequency
        # spread gamma -- neither formula nor gamma is in the
        # note): Kc = 2*gamma; r = 0 at/below Kc and
        # sqrt(1 - Kc/K) above it, so locking is a threshold
        # with a square-root onset, not a gradual ramp from zero
        # coupling.  This illustrates "above/below a critical
        # coupling"; it does not reproduce the paper's receiver.
        gamma = 0.5
        kc = 2 * gamma
        self.assertEqual(kc, 1.0)

        def r_of(k):
            return math.sqrt(1 - kc / k) if k > kc else 0.0

        self.assertEqual(r_of(0.5), 0.0)
        self.assertEqual(r_of(1.0), 0.0)
        self.assertAlmostEqual(r_of(1.25), 0.4472, places=4)
        self.assertAlmostEqual(r_of(2.0), 0.7071, places=4)
        self.assertAlmostEqual(r_of(4.0), 0.8660, places=4)
        self.assertLess(r_of(2.0), r_of(4.0))
        t = note_text()
        for s in ["Kc", "K_c", "gamma", "Lorentzian", "sqrt"]:
            self.assertNotIn(s, t)

    def test_age_drift_and_tuning_toy(self):
        # Worked toy (drift law invented here; the note states
        # only that frequency "drifts with its age" and position
        # selection sets "the receiver's tuning frequency"):
        # f(age) = 10 - 0.5*age, tuned to 8, Lorentzian response
        # width 0.5.  Exactly one age (4) is on tune; neighbours
        # fall to half response, so tuning picks an age band,
        # not a single token, unless the width is narrow.
        def response(age):
            f = 10.0 - 0.5 * age
            return 1.0 / (1.0 + ((f - 8.0) / 0.5) ** 2)

        self.assertEqual(response(4), 1.0)
        self.assertEqual(response(3), 0.5)
        self.assertEqual(response(5), 0.5)
        self.assertAlmostEqual(response(2), 0.2, places=12)
        self.assertAlmostEqual(response(0), 0.0588, places=4)
        # Symmetric in age around the tuned age in this toy.
        for d in (1, 2, 3, 4):
            self.assertAlmostEqual(response(4 - d),
                                   response(4 + d), places=12)


class TestAbsences(unittest.TestCase):
    def test_no_training_or_extrapolation_numbers(self):
        # FLAG 1 + FLAG 3: no lengths, sizes, or rates behind
        # "far beyond", "select, abstain and count", "fail where
        # the theory predicts", or "small-scale".
        t = note_text()
        self.assertNotRegex(t, r"training length[^.]*\d")
        self.assertNotRegex(t, r"\d+\s*(?:tokens|parameters|heads)\b")
        for s in ["accuracy", "dataset", "benchmark", "perplexity",
                  "error bar", "confidence interval", "±"]:
            self.assertNotIn(s, t)

    def test_no_coupling_or_regime_definitions(self):
        # "Critical coupling", "resolved receivers", and "slow
        # heads" are named without values or defining thresholds,
        # so the exact-vs-deviating regime boundary cannot be
        # located from the note.
        t = note_text()
        self.assertNotRegex(t, r"critical coupling[^.]*\d")
        self.assertNotRegex(t, r"resolved[^.,;]*\d")
        self.assertNotRegex(t, r"slow heads?[^.,;]*\d")
        self.assertIn("theoretical guarantee for the signature "
                      "claims is not established", t)


class TestFramingGuards(unittest.TestCase):
    def test_lane_and_cautions_on_face(self):
        t = note_text()
        self.assertIn("Lane: L2 (preprint; secondary machine "
                      "review)", t)
        self.assertIn("The preprint is unrefereed", t)
        self.assertIn("not checked by a person", t)
        self.assertIn("secondary caution", t)
        self.assertIn("## The finding (as reported in the "
                      "preprint abstract)", t)
        self.assertIn("summarized from the arXiv preprint "
                      "abstract", t)

    def test_interpretive_marking_and_no_assembly_index(self):
        t = note_text()
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        # Assembly index vs order parameter: explicitly different
        # quantities, neither evidence for the other; no index
        # value is stated or computed in the note.
        self.assertIn("These are different quantities, and this "
                      "note does not treat one as evidence for "
                      "the other", t)
        self.assertNotRegex(t, r"assembly index[^.]*\d")

    def test_attribution_and_discovery_route(self):
        t = note_text()
        self.assertIn("Arola-Fernández, Khadraoui and Arenas", t)
        self.assertIn("Cloud-9 Research Collective", t)
        self.assertIn("Research note prepared by Ari for Dean "
                      "Bordode", t)
        self.assertIn("Scientific claims are attributed to the "
                      "preprint abstract", t)
        # Reel is the route only; claims rest on the abstract.
        self.assertIn("The reel is the discovery route only; "
                      "claims above rest on the preprint "
                      "abstract", t)
        self.assertIn("@realrobertgutierrez", t)


if __name__ == "__main__":
    unittest.main()
