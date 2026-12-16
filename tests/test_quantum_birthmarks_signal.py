"""Worked experiment for Cloud-9 note 4 (quantum birthmarks).

What this computes
------------------
Two miniature contrasts behind the note, neither of them the paper's
stadium wave-packet simulation:

1. Classical forgetting, as a chaotic-map proxy (the standard map,
   not stadium geometry). At kick strength K = 5 two trajectories
   starting 1e-8 apart separate to order-unity distance; at K = 0
   (integrable) the momentum is conserved exactly and the separation
   does not grow chaotically.

2. Quantum memory, as a finite-dimensional toy. A basis state evolves
   under a seeded random symmetric Hamiltonian (dimension 32). Its
   long-time-average probability of being found back in the initial
   state is sum_i p_i^2, where p_i are the overlaps with the energy
   eigenstates. That average is compared with (a) the uniform/ergodic
   value 1/32 and (b) the long-time-average probability of being found
   in a typical *other* basis state. The initial state keeps a
   several-fold excess that does not decay with averaging time --
   the same qualitative shape as the note's "at least twice as likely
   to be found back in its original condition", in miniature.

What this does NOT show
-----------------------
No stadium billiard, no wave packet, no Thouless time, no scarring,
and no test of Graf et al. (Physical Review X, 2026). The random-
Hamiltonian toy shows only that unitary evolution in a finite space
generically leaves a non-decaying return-probability excess (an
inverse-participation effect); it does not derive the paper's
universal memory factor or its symmetry dependence. Stdlib only,
seeded, runs in well under a second.
"""

import math
import random
import statistics
import unittest

DIMENSION = 32
SEED = 4


def standard_map_separations(kick, steps=60, epsilon=1e-8):
    """Separation of two standard-map trajectories epsilon apart.

    theta' = theta + p' (mod 2 pi), p' = p + K sin(theta).
    K = 0 is integrable (p conserved); K = 5 is strongly chaotic.
    """
    theta_a, p_a = 0.7, 0.3
    theta_b, p_b = theta_a + epsilon, p_a
    separations = []
    for _ in range(steps):
        p_a = p_a + kick * math.sin(theta_a)
        theta_a = (theta_a + p_a) % (2 * math.pi)
        p_b = p_b + kick * math.sin(theta_b)
        theta_b = (theta_b + p_b) % (2 * math.pi)
        d_theta = abs(theta_a - theta_b)
        d_theta = min(d_theta, 2 * math.pi - d_theta)
        separations.append(math.hypot(d_theta, p_a - p_b))
    return separations


def jacobi_eigendecomposition(matrix):
    """Eigenvalues and eigenvector columns of a symmetric matrix."""
    n = len(matrix)
    a = [row[:] for row in matrix]
    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(100):
        off = math.sqrt(sum(a[i][j] ** 2 for i in range(n)
                            for j in range(n) if i != j))
        if off < 1e-12:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-14:
                    continue
                tau = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = math.copysign(1.0, tau) / (abs(tau)
                                               + math.sqrt(1 + tau * tau))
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
                for k in range(n):
                    vkp, vkq = v[k][p], v[k][q]
                    v[k][p] = c * vkp - s * vkq
                    v[k][q] = s * vkp + c * vkq
    return [a[i][i] for i in range(n)], v


def quantum_return_statistics(seed=SEED, dimension=DIMENSION):
    """Long-time-average return vs other-state probabilities.

    Initial state is basis state 0. p_i = |<eigenstate i|initial>|^2.
    Long-time average return probability = sum_i p_i^2 (non-degenerate
    spectrum). For another basis state j it is sum_i p_i |V[j][i]|^2.
    Also returns the survival probability averaged over sampled times,
    as a check that the excess is not an artefact of the formula.
    """
    rng = random.Random(seed)
    h = [[0.0] * dimension for _ in range(dimension)]
    for i in range(dimension):
        h[i][i] = rng.gauss(0.0, 1.0)
        for j in range(i + 1, dimension):
            h[i][j] = h[j][i] = rng.gauss(0.0, 1.0 / math.sqrt(2.0))
    energies, vectors = jacobi_eigendecomposition(h)
    overlaps = [vectors[0][i] ** 2 for i in range(dimension)]
    return_average = sum(p * p for p in overlaps)
    other_averages = [
        sum(overlaps[i] * vectors[j][i] ** 2 for i in range(dimension))
        for j in range(1, dimension)
    ]
    # Survival probability |sum_i p_i exp(-i E_i t)|^2, time-sampled.
    sampled = []
    for step in range(400):
        t = 0.37 * step
        re = sum(p * math.cos(e * t) for p, e in zip(overlaps, energies))
        im = sum(p * math.sin(e * t) for p, e in zip(overlaps, energies))
        sampled.append(re * re + im * im)
    return {
        "return_average": return_average,
        "other_mean": statistics.mean(other_averages),
        "other_max": max(other_averages),
        "uniform": 1.0 / dimension,
        "sampled_mean": statistics.mean(sampled),
        "overlap_sum": sum(overlaps),
    }


class QuantumBirthmarksExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chaotic = standard_map_separations(kick=5.0)
        cls.integrable = standard_map_separations(kick=0.0)
        cls.quantum = quantum_return_statistics()

    def test_classical_chaos_erases_the_starting_point(self):
        # 1e-8 apart at the start; order-unity apart within 60 steps.
        self.assertGreater(max(self.chaotic), 0.5)
        self.assertGreater(max(self.chaotic), 1e6 * 1e-8)

    def test_integrable_motion_conserves_and_does_not_scramble(self):
        # K = 0: identical momenta, so the angular separation stays
        # at its initial 1e-8 forever -- no chaotic forgetting.
        self.assertLess(max(self.integrable), 1e-6)

    def test_quantum_return_excess_over_uniform(self):
        q = self.quantum
        self.assertAlmostEqual(q["overlap_sum"], 1.0, places=9)
        # The birthmark shape: return probability several times the
        # ergodic/uniform value, in the long-time average.
        self.assertGreater(q["return_average"], 2.0 * q["uniform"])

    def test_quantum_return_excess_over_other_states(self):
        q = self.quantum
        # And at least twice a typical other state's long-time
        # average -- the note's stated comparison, in miniature.
        self.assertGreater(q["return_average"], 2.0 * q["other_mean"])

    def test_excess_survives_time_sampling(self):
        # Averaging the actual survival probability over sampled
        # times lands near the analytic long-time average, still
        # well above uniform: the preference does not fade.
        q = self.quantum
        self.assertGreater(q["sampled_mean"], 1.8 * q["uniform"])
        self.assertAlmostEqual(q["sampled_mean"], q["return_average"],
                               delta=0.35 * q["return_average"])


if __name__ == "__main__":
    unittest.main()
