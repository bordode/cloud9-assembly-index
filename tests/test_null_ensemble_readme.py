"""Worked experiment for research/null-ensemble/README.md.

What this computes
------------------
The README's headline is: N=100 synthetic null halos, KSG temporal
mutual information, null mean mu=58.06 bits, sigma=3.39 bits, and
Cloud-9 A_c=87.3 bits giving z=8.62 sigma, empirical p<0.01.  The
script (cloud9_null_ensemble_v3.py) defines A_c for one halo as the
sum, over 15 consecutive snapshot pairs (16 steps, z=20 to z=0.05),
of the Kraskov-Stogbauer-Grassberger (KSG, k=3) mutual information
in bits between the z-scored densities at 1,200 sampled cells at
time t and at t+1, in a synthetic 32^3 semi-analytic halo evolver.

This test reimplements that estimator core faithfully (same KSG
formula, Chebyshev/max norm, eps = distance to k-th neighbour,
counts within eps, clip at 0, nats -> bits) with brute-force numpy
distances instead of scipy's cKDTree/digamma, and checks it at
reduced deterministic scale (N=200-800 samples instead of 1,200,
seeded RNG): independent/shuffled pairs give MI ~ 0, correlated
Gaussian pairs recover the analytic MI -0.5*log2(1-rho^2) and grow
monotonically with rho, and a 16-snapshot toy series summed over its
15 intervals (the A_c aggregation) is large for a temporally
correlated series and ~0 after shuffling.  It also checks the
arithmetic of the fetched results JSON
(../sources/null-ensemble/cloud9_null_ensemble_v3.json): member
count/seeds, A_c = sum of the 15 per-step MI values, mean/median/
min/max, no member reaching 87.3, and the stored z-score.  The full
100-halo ensemble is NOT rerun: that is 100 x 16 steps of 32^3 FFT
field generation plus 1,200-sample KSG, run under multiprocessing
and writing the JSON file, which is outside a unit test's budget.

What this does NOT show
-----------------------
Anything about the real Cloud-9 object or real halos.  The null is a
synthetic semi-analytic model, not IllustrisTNG/Gadget-4 evolution
(the README and script both say so), and 87.3 bits is an input
constant here, not a quantity this test measures.  So z=8.62 is an
exploratory comparison against this synthetic null, not a discovery
significance.  Two further cautions the numbers themselves expose:
(1) the per-step MI starts at ~7.85 bits and declines monotonically
to ~0.87 bits, with the first 4 of 15 steps supplying ~54% of A_c;
near-identical successive (normalised) fields saturate the KSG
estimator at a value that grows ~log2(N_samples), as checked below,
so A_c depends materially on the chosen 1,200 samples and 16 steps,
not only on halo physics.  (2) The stored sigma=3.3906 is the
population std (ddof=0) of the 100 members, whereas the committed
script computes std with ddof=1, which gives 3.4076 and z=8.58, not
8.62; the JSON's extra/renamed fields (disclaimer, reproducibility)
also show it was not written by the script exactly as committed.
The test asserts the true values and flags this rather than
asserting the README numbers blindly.
"""

import json
import math
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_JSON_CANDIDATES = [
    _HERE.parent / "sources" / "null-ensemble" / "cloud9_null_ensemble_v3.json",
    _HERE.parent / "research" / "null-ensemble" / "cloud9_null_ensemble_v3.json",
    _HERE / "cloud9_null_ensemble_v3.json",
]

CLOUD9_A_C = 87.3  # input constant in script and README, not measured here
_EULER_GAMMA = 0.5772156649015329


def _digamma_positive_int(n):
    """digamma(n) for positive integers n: H_{n-1} - gamma.

    KSG only needs digamma at integers (k, N, n_x+1, n_y+1), so this
    replaces scipy.special.digamma exactly.
    """
    n = np.asarray(n, dtype=int)
    harmonic = np.zeros(int(n.max()) + 1)
    harmonic[1:] = np.cumsum(1.0 / np.arange(1, int(n.max()) + 1))
    return harmonic[n - 1] - _EULER_GAMMA


def ksg_mi_bits(x, y, k=3):
    """Reimplementation of the script's ksg_mi_2d (KSG algorithm 1).

    Same formula and conventions as the repo script: Chebyshev
    (max) norm, eps_i = distance to the k-th neighbour (+1e-12),
    n_x/n_y count other points within eps_i in each margin,
    MI = digamma(k) - <digamma(n_x+1) + digamma(n_y+1)> + digamma(N),
    clipped at 0 and converted from nats to bits.  Brute-force
    O(N^2) distances replace cKDTree; used here at N <= 800.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)
    if n < k + 2:
        return 0.0
    dx = np.abs(x[:, None] - x[None, :])
    dy = np.abs(y[:, None] - y[None, :])
    joint = np.maximum(dx, dy)
    eps = np.sort(joint, axis=1)[:, k] + 1e-12  # column 0 is self
    n_x = np.sum(dx <= eps[:, None], axis=1) - 1
    n_y = np.sum(dy <= eps[:, None], axis=1) - 1
    mi_nats = (
        float(_digamma_positive_int(np.array([k]))[0])
        - float(np.mean(_digamma_positive_int(n_x + 1)
                        + _digamma_positive_int(n_y + 1)))
        + float(_digamma_positive_int(np.array([n]))[0])
    )
    return max(0.0, mi_nats) / math.log(2.0)


def growth_factor_lcdm(z, omega_m=0.315, omega_l=0.685):
    """Reimplementation of the script's growth_factor_LCDM."""
    def _d(a):
        if a <= 1e-10:
            return 0.0
        denom = omega_m + omega_l * a ** 3
        om = omega_m / denom
        ol = omega_l * a ** 3 / denom
        return a * 2.5 * om / (om ** (4.0 / 7.0) - ol
                               + (1 + 0.5 * om) * (1 + ol / 70.0))

    return _d(1.0 / (1.0 + z)) / _d(1.0)


def load_results():
    for path in _JSON_CANDIDATES:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    return None


class TestKsgEstimator(unittest.TestCase):
    """Estimator behaviour at reduced scale: N=800, k=3, seeded."""

    def setUp(self):
        self.rng = np.random.default_rng(20261216)
        self.x = self.rng.standard_normal(800)

    def _correlated(self, rho):
        return rho * self.x + math.sqrt(1.0 - rho ** 2) * \
            self.rng.standard_normal(len(self.x))

    def test_independent_pair_mi_near_zero(self):
        y = self.rng.standard_normal(len(self.x))
        self.assertLess(ksg_mi_bits(self.x, y), 0.05)

    def test_shuffled_correlated_pair_mi_near_zero(self):
        y = self._correlated(0.9)
        self.assertGreater(ksg_mi_bits(self.x, y), 0.8)
        self.assertLess(ksg_mi_bits(self.x, self.rng.permutation(y)), 0.05)

    def test_gaussian_mi_matches_analytic_and_is_monotonic(self):
        estimates = []
        for rho in (0.0, 0.5, 0.9, 0.99):
            estimate = ksg_mi_bits(self.x, self._correlated(rho))
            estimates.append(estimate)
            if rho > 0:
                analytic = -0.5 * math.log2(1.0 - rho ** 2)
                self.assertAlmostEqual(estimate, analytic, delta=0.25)
        self.assertEqual(estimates, sorted(estimates))

    def test_identical_series_saturates_and_grows_with_n(self):
        # Why the ensemble's early per-step MI is ~7.85 bits at
        # N=1,200: near-identical successive fields saturate KSG at
        # a sample-size-dependent ceiling (~log2 N), not a physical
        # constant.  Quadrupling N adds roughly 2 bits.
        rng = np.random.default_rng(11)
        x = rng.standard_normal(800)
        mi_200 = ksg_mi_bits(x[:200], x[:200])
        mi_800 = ksg_mi_bits(x, x)
        self.assertGreater(mi_200, 4.0)
        self.assertGreater(mi_800 - mi_200, 1.5)
        self.assertLess(mi_800 - mi_200, 2.5)


class TestTemporalSumAggregation(unittest.TestCase):
    """A_c aggregation: sum of KSG MI over 15 snapshot intervals.

    Reduced scale: 16 snapshots of N=400 samples with successive
    correlation declining 0.99 -> 0.70 (qualitatively like the
    ensemble's declining per-step MI), instead of the 32^3 halo
    evolver.  The toy total is not expected to equal 58.06 bits;
    that value depends on the evolver, N=1,200 and the saturation
    effect above.
    """

    def test_correlated_series_sum_dwarfs_shuffled(self):
        rng = np.random.default_rng(7)
        current = rng.standard_normal(400)
        snapshots = [current]
        for rho in np.linspace(0.99, 0.70, 15):
            current = rho * current + math.sqrt(1.0 - rho ** 2) * \
                rng.standard_normal(400)
            snapshots.append(current)
        self.assertEqual(len(snapshots), 16)

        mi_values = [ksg_mi_bits(snapshots[i], snapshots[i + 1])
                     for i in range(15)]
        shuffled = [ksg_mi_bits(snapshots[i], rng.permutation(snapshots[i + 1]))
                    for i in range(15)]
        self.assertTrue(all(mi > 0.2 for mi in mi_values))
        self.assertGreater(mi_values[0], mi_values[-1])  # declining, as in JSON
        self.assertGreater(sum(mi_values), 5.0)
        self.assertLess(sum(shuffled), 0.5)


class TestGrowthFactor(unittest.TestCase):
    def test_growth_factor_normalised_and_monotonic(self):
        self.assertAlmostEqual(growth_factor_lcdm(0.0), 1.0, places=12)
        values = [growth_factor_lcdm(z) for z in (20.0, 5.0, 1.0, 0.05)]
        self.assertEqual(values, sorted(values))
        self.assertAlmostEqual(values[0], 0.0605, delta=0.005)   # z=20
        self.assertAlmostEqual(values[-1], 0.9744, delta=0.005)  # z=0.05


@unittest.skipUnless(load_results() is not None,
                     "fetched cloud9_null_ensemble_v3.json not present")
class TestResultsJsonArithmetic(unittest.TestCase):
    """Headline claims checked against the fetched ensemble JSON."""

    @classmethod
    def setUpClass(cls):
        cls.data = load_results()
        cls.members = cls.data["ensemble_members"]
        cls.values = np.array([m["A_c_bits"] for m in cls.members])

    def test_ensemble_shape_and_seeds(self):
        self.assertEqual(self.data["n_halos"], 100)
        self.assertEqual(len(self.members), 100)
        self.assertEqual([m["seed"] for m in self.members],
                         list(range(1000, 1100)))
        self.assertEqual(self.data["n_time_steps"], 16)
        self.assertEqual(self.data["n_samples_per_step"], 1200)

    def test_a_c_is_sum_of_15_per_step_mi_values(self):
        for member in self.members:
            self.assertEqual(len(member["mi_values"]), 15)
            self.assertAlmostEqual(sum(member["mi_values"]),
                                   member["A_c_bits"], places=9)

    def test_headline_mean_median_range_reproduce(self):
        stored = self.data["null_distribution"]
        self.assertAlmostEqual(float(np.mean(self.values)), 58.06, delta=0.01)
        self.assertAlmostEqual(float(np.mean(self.values)),
                               stored["mean"], delta=1e-3)
        self.assertAlmostEqual(float(np.median(self.values)),
                               stored["median"], delta=1e-3)
        self.assertAlmostEqual(float(np.min(self.values)),
                               stored["min"], delta=1e-3)
        self.assertAlmostEqual(float(np.max(self.values)),
                               stored["max"], delta=1e-3)

    def test_stored_sigma_is_population_not_sample_std(self):
        # Discrepancy flagged, true values asserted: the JSON/README
        # sigma=3.39 is ddof=0, but the committed script computes
        # np.std(..., ddof=1).  Hence stored z=8.62 vs 8.58 on the
        # script's own convention.
        stored = self.data["null_distribution"]
        self.assertAlmostEqual(float(np.std(self.values, ddof=0)),
                               stored["std"], delta=1e-3)
        self.assertAlmostEqual(float(np.std(self.values, ddof=0)), 3.3906,
                               delta=1e-3)
        self.assertAlmostEqual(float(np.std(self.values, ddof=1)), 3.4076,
                               delta=1e-3)
        mean = float(np.mean(self.values))
        self.assertAlmostEqual((CLOUD9_A_C - mean)
                               / float(np.std(self.values, ddof=0)),
                               8.62, delta=0.01)
        self.assertAlmostEqual((CLOUD9_A_C - mean)
                               / float(np.std(self.values, ddof=1)),
                               8.58, delta=0.01)
        self.assertAlmostEqual(self.data["cloud9_comparison"]["z_score"],
                               8.6233, delta=1e-3)

    def test_empirical_p_below_one_percent(self):
        # No null member reaches Cloud-9's 87.3; with the usual
        # (count+1)/(N+1) correction p = 1/101 = 0.0099 < 0.01.
        exceedances = int(np.sum(self.values >= CLOUD9_A_C))
        self.assertEqual(exceedances, 0)
        self.assertLess((exceedances + 1) / (len(self.values) + 1), 0.01)

    def test_per_step_mi_declines_and_early_steps_dominate(self):
        mi = np.array([m["mi_values"] for m in self.members])
        per_step_mean = mi.mean(axis=0)
        self.assertTrue(bool(np.all(np.diff(per_step_mean) < 0)))
        self.assertAlmostEqual(float(per_step_mean[0]), 7.85, delta=0.05)
        self.assertAlmostEqual(float(per_step_mean[-1]), 0.87, delta=0.05)
        # First 4 of 15 intervals supply over half of mean A_c.
        self.assertGreater(float(per_step_mean[:4].sum()
                                 / self.values.mean()), 0.5)


if __name__ == "__main__":
    unittest.main()
