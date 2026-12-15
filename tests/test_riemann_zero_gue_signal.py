"""Worked experiment for Cloud-9 note 15 (Riemann zeros and GUE).

What this computes
------------------
A seeded random-matrix toy. Eigenvalues are drawn from the Gaussian
Unitary Ensemble (GUE) via the Dumitriu-Edelman tridiagonal model
(beta = 2), unfolded to unit mean spacing in the bulk, and their
nearest-neighbour spacings are compared with Poisson (exponential)
spacings, which is what uncorrelated levels would give. The headline
signature is level repulsion: GUE spacings almost never come out tiny,
while Poisson spacings often do. Montgomery's conjectured pair
correlation 1 - (sin(pi u)/(pi u))^2 is also evaluated directly.

What this does NOT show
-----------------------
No zeta zeros are computed here, and nothing here tests the
Montgomery-Odlyzko correspondence against actual zero data, let alone
the Riemann Hypothesis. It demonstrates, in miniature, the spacing
statistics the note attributes to GUE, so the contrast the note relies
on (repelling levels vs independent marks) can be checked numerically.
The note's claims rest on Montgomery (1973) and Odlyzko (1987), not on
this toy. Stdlib only, seeded, runs in a few seconds.
"""

import math
import random
import statistics
import unittest


def jacobi_eigenvalues(matrix):
    """Eigenvalues of a real symmetric matrix by cyclic Jacobi rotation."""
    n = len(matrix)
    a = [row[:] for row in matrix]
    for _ in range(100):
        off = math.sqrt(sum(a[i][j] ** 2 for i in range(n)
                            for j in range(n) if i != j))
        if off < 1e-10:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-14:
                    continue
                app, aqq, apq = a[p][p], a[q][q], a[p][q]
                tau = (aqq - app) / (2 * apq)
                t = math.copysign(1.0, tau) / (abs(tau) + math.sqrt(1 + tau * tau))
                c = 1.0 / math.sqrt(1 + t * t)
                s = t * c
                for k in range(n):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p] = c * akp - s * akq
                    a[k][q] = s * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k] = c * apk - s * aqk
                    a[q][k] = s * apk + c * aqk
    return sorted(a[i][i] for i in range(n))


def gue_bulk_spacings(rng, size=36, trials=40):
    """Unfolded bulk spacings from the beta=2 tridiagonal model.

    Diagonal entries are standard normal; the i-th off-diagonal is
    chi_{2*(size-1-i)} / sqrt(2) (Dumitriu-Edelman). That ensemble has
    exactly the GUE eigenvalue distribution. Spacings are taken from
    the middle half of each spectrum and scaled to unit mean.
    """
    spacings = []
    for _ in range(trials):
        a = [[0.0] * size for _ in range(size)]
        for i in range(size):
            a[i][i] = rng.gauss(0.0, 1.0)
        for i in range(size - 1):
            dof = 2 * (size - 1 - i)
            chi = math.sqrt(rng.gammavariate(dof / 2.0, 2.0))
            a[i][i + 1] = a[i + 1][i] = chi / math.sqrt(2.0)
        eigenvalues = jacobi_eigenvalues(a)
        bulk = eigenvalues[size // 4: 3 * size // 4]
        gaps = [bulk[i + 1] - bulk[i] for i in range(len(bulk) - 1)]
        mean_gap = statistics.mean(gaps)
        spacings.extend(gap / mean_gap for gap in gaps)
    return spacings


def pair_correlation(u):
    """Montgomery's conjectured pair correlation 1 - (sin(pi u)/(pi u))^2."""
    if u == 0:
        return 0.0
    x = math.pi * u
    return 1.0 - (math.sin(x) / x) ** 2


class RiemannZeroGueExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = random.Random(15)
        cls.gue = gue_bulk_spacings(rng)
        cls.poisson = [rng.expovariate(1.0) for _ in range(len(cls.gue))]

    def test_unfolding_gives_unit_mean_spacing(self):
        self.assertAlmostEqual(statistics.mean(self.gue), 1.0, places=6)
        self.assertGreater(len(self.gue), 500)

    def test_level_repulsion_few_tiny_spacings(self):
        gue_tiny = sum(s < 0.2 for s in self.gue) / len(self.gue)
        poisson_tiny = sum(s < 0.2 for s in self.poisson) / len(self.poisson)
        # Poisson theory: 1 - exp(-0.2) = 0.181. GUE theory: under 0.02.
        self.assertGreater(poisson_tiny, 0.12)
        self.assertLess(gue_tiny, 0.04)
        self.assertLess(gue_tiny, poisson_tiny / 4)

    def test_gue_spacings_are_far_less_variable(self):
        # Poisson variance is 1 at unit mean; GUE Wigner-surmise
        # variance is about 0.18.
        self.assertGreater(statistics.pvariance(self.poisson), 0.7)
        self.assertLess(statistics.pvariance(self.gue), 0.35)
        self.assertLess(statistics.pvariance(self.gue),
                        statistics.pvariance(self.poisson) / 2)

    def test_pair_correlation_vanishes_at_zero_separation(self):
        # The analytic face of repulsion: no pairs at zero separation,
        # rising to 1 at one mean spacing.
        self.assertEqual(pair_correlation(0.0), 0.0)
        self.assertAlmostEqual(pair_correlation(1.0), 1.0, places=12)
        self.assertLess(pair_correlation(0.1), 0.05)
        self.assertGreater(pair_correlation(0.5), 0.5)


if __name__ == "__main__":
    unittest.main()
