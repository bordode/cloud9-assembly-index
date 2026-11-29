"""Unit tests for the three-estimator KSG implementation module."""
import unittest

import numpy as np

from research.validation.ksg_three_estimator_implementations import (
    brute_force_references,
    historical_h_raw_diagnostic,
    ksg_type_i,
    ksg_type_ii,
)


class ThreeEstimatorKSGTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(20261129)
        z = rng.multivariate_normal(
            [0.0, 0.0], [[1.0, 0.45], [0.45, 1.0]], size=48
        )
        self.x, self.y = z[:, 0], z[:, 1]

    def test_type_i_matches_independent_pairwise_reference(self):
        actual = ksg_type_i(self.x, self.y, k=3)
        reference = brute_force_references(self.x, self.y, k=3)["type_i"]
        self.assertAlmostEqual(actual["raw_nats"], reference["raw_nats"], places=12)
        np.testing.assert_array_equal(actual["nx_other"], reference["nx_other"])
        np.testing.assert_array_equal(actual["ny_other"], reference["ny_other"])
        np.testing.assert_allclose(actual["kth_radius"], reference["kth_radius"], rtol=0, atol=1e-12)

    def test_type_ii_matches_independent_pairwise_reference(self):
        actual = ksg_type_ii(self.x, self.y, k=3)
        reference = brute_force_references(self.x, self.y, k=3)["type_ii"]
        self.assertAlmostEqual(actual["raw_nats"], reference["raw_nats"], places=12)
        np.testing.assert_array_equal(actual["nx_inclusive"], reference["nx_inclusive"])
        np.testing.assert_array_equal(actual["ny_inclusive"], reference["ny_inclusive"])
        np.testing.assert_allclose(actual["eps_x"], reference["eps_x"], rtol=0, atol=1e-12)
        np.testing.assert_allclose(actual["eps_y"], reference["eps_y"], rtol=0, atol=1e-12)

    def test_type_ii_uses_separate_projection_maxima(self):
        # The seed is frozen. For anchor 0 and k=2, the maximum X projection
        # and maximum Y projection are supplied by different joint neighbours.
        rng = np.random.default_rng(55)
        z = rng.normal(size=(12, 2))
        actual = ksg_type_ii(z[:, 0], z[:, 1], k=2)
        dx = np.abs(z[0, 0] - z[:, 0])
        dy = np.abs(z[0, 1] - z[:, 1])
        joint = np.maximum(dx, dy)
        joint[0] = np.inf
        selected = np.argsort(joint, kind="stable")[:2]
        self.assertNotEqual(
            int(selected[np.argmax(dx[selected])]),
            int(selected[np.argmax(dy[selected])]),
        )
        self.assertAlmostEqual(actual["eps_x"][0], float(np.max(dx[selected])), places=14)
        self.assertAlmostEqual(actual["eps_y"][0], float(np.max(dy[selected])), places=14)

    def test_both_complete_estimators_are_permutation_invariant(self):
        order = np.random.default_rng(8).permutation(self.x.size)
        self.assertAlmostEqual(
            ksg_type_i(self.x, self.y, 3)["raw_nats"],
            ksg_type_i(self.x[order], self.y[order], 3)["raw_nats"],
            places=12,
        )
        self.assertAlmostEqual(
            ksg_type_ii(self.x, self.y, 3)["raw_nats"],
            ksg_type_ii(self.x[order], self.y[order], 3)["raw_nats"],
            places=12,
        )

    def test_type_ii_rejects_ambiguous_kth_boundary_ties_without_jitter(self):
        x = np.array([0.0, 1.0, 0.0, 2.0, -2.0])
        y = np.array([0.0, 0.0, 1.0, 2.0, -2.0])
        with self.assertRaisesRegex(ValueError, "ambiguous kth-neighbour tie"):
            ksg_type_ii(x, y, k=2)

    def test_duplicate_data_is_not_silently_jittered(self):
        x = np.array([0.0, 0.0, 1.0, 2.0, 3.0, 4.0])
        y = np.array([0.0, 0.0, 1.2, 1.8, 3.4, 4.2])
        with self.assertRaisesRegex(ValueError, "zero kth radius"):
            ksg_type_i(x, y, k=1)
        with self.assertRaises(ValueError):
            ksg_type_ii(x, y, k=1)

    def test_historical_diagnostic_preserves_early_return_and_clipping(self):
        early = historical_h_raw_diagnostic(
            np.array([0.0, 1.0, 2.0, 3.0]), np.array([1.0, 0.0, 2.0, 4.0]), k=3
        )
        self.assertTrue(early["early_return"])
        self.assertEqual(early["raw_nats"], 0.0)
        self.assertEqual(early["clipped_nats"], 0.0)
        self.assertEqual(early["bits"], 0.0)

        result = historical_h_raw_diagnostic(self.x, self.y, k=3)
        self.assertFalse(result["early_return"])
        self.assertGreaterEqual(result["clipped_nats"], 0.0)
        self.assertAlmostEqual(
            result["bits"], result["clipped_nats"] / np.log(2.0), places=14
        )

    def test_historical_diagnostic_returns_bits_not_nats(self):
        result = historical_h_raw_diagnostic(self.x, self.y, k=3)
        self.assertAlmostEqual(
            result["bits"] * np.log(2.0), result["clipped_nats"], places=14
        )


if __name__ == "__main__":
    unittest.main()
