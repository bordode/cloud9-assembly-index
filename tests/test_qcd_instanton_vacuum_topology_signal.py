"""Worked experiment for Cloud-9 note 14 (QCD instanton hint).

What this computes
------------------
What the note's headline number -- an observed significance of
3.5 sigma -- actually means in probability terms, and how fragile
that meaning is:

1. Sigma-to-p conversion. One-sided (excess-only, the particle-
   physics convention), 3.5 sigma is p = 2.33e-4: about one chance
   in 4,300 under the background-only hypothesis. Two-sided it is
   4.65e-4. The 5-sigma discovery convention is p = 2.87e-7, so
   the hint's p-value is about 812 times larger than a discovery's.

2. A seeded background-only simulation: 200,000 standard-normal
   pseudo-experiments, counting how often a fluctuation at least
   3.5 sigma appears by chance. The count lands near the analytic
   expectation (about 47), verifying the conversion by simulation
   rather than by formula alone.

3. A look-elsewhere illustration. If a 3.5-sigma excess were the
   best of N independent places looked, the global significance
   falls: N = 10 -> about 2.83 sigma, N = 100 -> about 2.00 sigma,
   N = 1000 -> about 0.81 sigma. This is an illustration of the
   effect's size, NOT a correction to the ATLAS result: the note
   does not state whether the reported 3.5 sigma is local or
   global, and ATLAS's own trial factors are theirs to state.

What this does NOT show
-----------------------
Nothing about instantons, isotropy, the DNN classifier, or the
1.6 nb^-1 dataset (no cross-section is stated in the note, so no
event count can be derived from the luminosity). The note's own
caution stands: background modelling limits the interpretation,
and 3.5 sigma is a hint, not a discovery -- this file quantifies
exactly how far from discovery that is. Stdlib only, seeded.
"""

import math
import random
import unittest
from statistics import NormalDist

NORMAL = NormalDist()
REPORTED_SIGMA = 3.5
DISCOVERY_SIGMA = 5.0


def one_sided_p(sigma):
    """P(Z >= sigma) for standard normal Z (excess-only)."""
    return 1.0 - NORMAL.cdf(sigma)


def sigma_from_one_sided_p(p):
    return NORMAL.inv_cdf(1.0 - p)


def global_sigma(local_sigma, trials):
    """Significance after N independent looks (illustration only)."""
    p_local = one_sided_p(local_sigma)
    p_global = 1.0 - (1.0 - p_local) ** trials
    return sigma_from_one_sided_p(p_global)


def simulated_exceedances(sigma=REPORTED_SIGMA, trials=200_000, seed=14):
    """Count background-only pseudo-experiments reaching >= sigma."""
    rng = random.Random(seed)
    return sum(1 for _ in range(trials) if rng.gauss(0.0, 1.0) >= sigma)


class QcdInstantonSignificanceTests(unittest.TestCase):
    def test_three_point_five_sigma_in_probability_terms(self):
        p = one_sided_p(REPORTED_SIGMA)
        self.assertAlmostEqual(p, 2.326e-4, delta=1e-6)
        self.assertAlmostEqual(1.0 / p, 4298, delta=20)  # 1 in ~4,300
        self.assertAlmostEqual(2 * p, 4.653e-4, delta=2e-6)  # two-sided

    def test_distance_from_the_discovery_convention(self):
        ratio = one_sided_p(REPORTED_SIGMA) / one_sided_p(DISCOVERY_SIGMA)
        self.assertAlmostEqual(one_sided_p(DISCOVERY_SIGMA), 2.867e-7,
                               delta=1e-9)
        # The hint is roughly 812x more probable under background
        # than a 5-sigma discovery would be.
        self.assertTrue(750 < ratio < 875)

    def test_background_only_simulation_matches_the_formula(self):
        trials = 200_000
        count = simulated_exceedances(trials=trials)
        expected = trials * one_sided_p(REPORTED_SIGMA)  # about 46.5
        # Poisson scatter on ~47 is about +-7; allow a wide band.
        self.assertTrue(0.55 * expected < count < 1.6 * expected)

    def test_look_elsewhere_erodes_a_hint_quickly(self):
        # Illustration only -- not an ATLAS correction (see docstring).
        self.assertAlmostEqual(global_sigma(3.5, 1), 3.5, places=6)
        self.assertAlmostEqual(global_sigma(3.5, 10), 2.83, delta=0.02)
        self.assertAlmostEqual(global_sigma(3.5, 100), 2.00, delta=0.02)
        self.assertAlmostEqual(global_sigma(3.5, 1000), 0.81, delta=0.02)
        # Even 10 independent looks cost two-thirds of a sigma.
        self.assertLess(global_sigma(3.5, 10), 3.5 - 0.6)

    def test_sigma_round_trip(self):
        for sigma in (1.0, 2.0, 3.5, 5.0):
            self.assertAlmostEqual(
                sigma_from_one_sided_p(one_sided_p(sigma)), sigma,
                places=9)
        self.assertTrue(math.isfinite(global_sigma(3.5, 1000)))


if __name__ == "__main__":
    unittest.main()
