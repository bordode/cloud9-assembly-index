"""Unit tests for the three-estimator KSG implementation module."""
import ast
from pathlib import Path
import unittest

import numpy as np
from scipy.spatial import cKDTree
from scipy.special import digamma

from research.validation.ksg_three_estimator_implementations import (
    brute_force_references,
    brute_force_type_i,
    brute_force_type_ii,
    historical_h_raw_diagnostic,
    ksg_type_i,
    ksg_type_ii,
)


def load_untouched_historical_function():
    """Load only the original function AST, avoiding unrelated module imports."""
    source = (
        Path(__file__).resolve().parents[1]
        / "research" / "null-ensemble" / "cloud9_null_ensemble_v3.py"
    )
    tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
    function = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "ksg_mi_2d"
    )
    namespace = {"np": np, "digamma": digamma, "cKDTree": cKDTree}
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(source), "exec"), namespace)
    return namespace["ksg_mi_2d"]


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
        rng = np.random.default_rng(1)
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
        x = np.array([0.0, 1.0, 0.0, -1.0, 2.0, -2.0])
        y = np.array([0.0, 0.0, 1.0, 0.0, 2.0, -2.0])
        with self.assertRaisesRegex(ValueError, "ambiguous kth-neighbour tie"):
            ksg_type_ii(x, y, k=2)

    def test_duplicate_data_is_not_silently_jittered(self):
        x = np.array([0.0, 0.0, 1.0, 2.0, 3.0, 4.0])
        y = np.array([0.0, 0.0, 1.2, 1.8, 3.4, 4.2])
        with self.assertRaisesRegex(ValueError, "zero kth radius"):
            ksg_type_i(x, y, k=1)
        with self.assertRaises(ValueError):
            ksg_type_ii(x, y, k=1)
        with self.assertRaisesRegex(ValueError, "zero kth radius"):
            brute_force_type_i(x, y, k=1)
        with self.assertRaises(ValueError):
            brute_force_type_ii(x, y, k=1)

    # ------------------------------------------------------------------
    # Section-7 deterministic fixtures: exact marginal boundaries,
    # anchor inclusion/exclusion, and Type-I kth-distance tie behaviour.
    # Expected counts below are hand-computed literals for the anchor
    # index 0, not oracle-derived from either implementation.
    # ------------------------------------------------------------------

    def test_exact_marginal_boundary_and_anchor_inclusion_fixture(self):
        # Anchor A=(0,0); B=(1,0) C=(2,1) D=(3,0.5) E=(0.5,2.6)
        # F=(-1.5,0.5) G=(-2.5,-1) H=(-1.5,3). k=2, joint max-norm.
        # From A the joint distances are B 1, F 1.5, C 2, G 2.5, E 2.6,
        # D 3, H 3: kth(A) = 1.5 (F), next 2 (C), so no ambiguous tie.
        # F and H sit exactly on the X marginal boundary (|dx| = 1.5):
        # Type I is strict, so both are excluded from nx_other(A);
        # Type II is inclusive and its eps_x(A) = 1.5 is set by F, so
        # both are included in nx_inclusive(A), the anchor included.
        x = np.array([0.0, 1.0, 2.0, 3.0, 0.5, -1.5, -2.5, -1.5])
        y = np.array([0.0, 0.0, 1.0, 0.5, 2.6, 0.5, -1.0, 3.0])

        type_i = ksg_type_i(x, y, k=2)
        self.assertAlmostEqual(float(type_i["kth_radius"][0]), 1.5, places=14)
        # strict < 1.5 keeps only B (dx 1) and E (dx 0.5); F and H at
        # exactly 1.5 are excluded. Inclusion of either would give 4.
        self.assertEqual(int(type_i["nx_other"][0]), 2)
        # strict < 1.5 in Y keeps B (0), C (1), D (0.5), F (0.5), G (1).
        self.assertEqual(int(type_i["ny_other"][0]), 5)
        ref_i = brute_force_type_i(x, y, k=2)
        self.assertAlmostEqual(type_i["raw_nats"], ref_i["raw_nats"], places=12)
        np.testing.assert_array_equal(type_i["nx_other"], ref_i["nx_other"])
        np.testing.assert_array_equal(type_i["ny_other"], ref_i["ny_other"])

        type_ii = ksg_type_ii(x, y, k=2)
        self.assertAlmostEqual(float(type_ii["eps_x"][0]), 1.5, places=14)
        self.assertAlmostEqual(float(type_ii["eps_y"][0]), 0.5, places=14)
        # inclusive <= 1.5 keeps A (0), B (1), E (0.5), F (1.5), H (1.5):
        # the boundary points F and H are counted, and the anchor itself
        # is counted. Excluding either boundary point would give 3.
        self.assertEqual(int(type_ii["nx_inclusive"][0]), 5)
        # inclusive <= 0.5 keeps A (0), B (0), D (0.5), F (0.5).
        self.assertEqual(int(type_ii["ny_inclusive"][0]), 4)
        ref_ii = brute_force_type_ii(x, y, k=2)
        self.assertAlmostEqual(type_ii["raw_nats"], ref_ii["raw_nats"], places=12)
        np.testing.assert_array_equal(type_ii["nx_inclusive"], ref_ii["nx_inclusive"])
        np.testing.assert_array_equal(type_ii["ny_inclusive"], ref_ii["ny_inclusive"])

        # Anchor-inclusion semantics across the whole fixture: every
        # Type-II marginal count includes the anchor itself (>= 1), and
        # the two boundary points F (index 5) and H (index 7) that Type I
        # excludes from nx_other(0) are exactly the points Type II adds.
        self.assertTrue(np.all(type_ii["nx_inclusive"] >= 1))
        self.assertTrue(np.all(type_ii["ny_inclusive"] >= 1))
        boundary = (5, 7)
        self.assertTrue(all(abs(x[0] - x[j]) == 1.5 for j in boundary))

    def test_type_i_y_marginal_boundary_fixture_k_equals_one(self):
        # Anchor A=(0,0); B=(0.4,0.3) C=(0.2,1.5) P=(0.5,0.4) Q=(5.0,0.3).
        # k=1: kth(A) = 0.4 (B), next 0.5 (P), no ambiguous tie.
        # P sits exactly on Type-I's Y marginal boundary (|dy| = 0.4):
        # excluded from ny_other(A) under the strict inequality.
        # B sits exactly on Type-II's X boundary (|dx| = eps_x = 0.4) and
        # Q exactly on Type-II's Y boundary (|dy| = eps_y = 0.3, set by
        # B): both are included under the inclusive inequality.
        x = np.array([0.0, 0.4, 0.2, 0.5, 5.0])
        y = np.array([0.0, 0.3, 1.5, 0.4, 0.3])

        type_i = ksg_type_i(x, y, k=1)
        self.assertAlmostEqual(float(type_i["kth_radius"][0]), 0.4, places=14)
        # strict < 0.4 in X keeps only C (0.2); B at exactly 0.4 is excluded.
        self.assertEqual(int(type_i["nx_other"][0]), 1)
        # strict < 0.4 in Y keeps B (0.3) and Q (0.3); P at exactly 0.4
        # is excluded. Excluding Q as well would give 1.
        self.assertEqual(int(type_i["ny_other"][0]), 2)
        ref_i = brute_force_type_i(x, y, k=1)
        self.assertAlmostEqual(type_i["raw_nats"], ref_i["raw_nats"], places=12)
        np.testing.assert_array_equal(type_i["nx_other"], ref_i["nx_other"])
        np.testing.assert_array_equal(type_i["ny_other"], ref_i["ny_other"])

        type_ii = ksg_type_ii(x, y, k=1)
        self.assertAlmostEqual(float(type_ii["eps_x"][0]), 0.4, places=14)
        self.assertAlmostEqual(float(type_ii["eps_y"][0]), 0.3, places=14)
        # inclusive <= 0.4 in X keeps A (0), B (0.4 boundary), C (0.2).
        self.assertEqual(int(type_ii["nx_inclusive"][0]), 3)
        # inclusive <= 0.3 in Y keeps A (0), B (0.3 boundary), Q (0.3
        # boundary). A strict reading would give 1.
        self.assertEqual(int(type_ii["ny_inclusive"][0]), 3)
        ref_ii = brute_force_type_ii(x, y, k=1)
        self.assertAlmostEqual(type_ii["raw_nats"], ref_ii["raw_nats"], places=12)
        np.testing.assert_array_equal(type_ii["nx_inclusive"], ref_ii["nx_inclusive"])
        np.testing.assert_array_equal(type_ii["ny_inclusive"], ref_ii["ny_inclusive"])

    def test_type_i_kth_distance_tie_policy_is_separate_from_type_ii(self):
        # Anchor A=(0,0); P=(1,0) Q=(2,0) R=(0,2) S=(3,3) T=(-1,-1). k=2.
        # From A the joint distances are P 1, T 1, Q 2, R 2, S 3: the kth
        # distance itself is tied (P and T both at 1). P and T also sit
        # exactly on Type-I's marginal boundary, so both are excluded
        # from the strict counts. Type I therefore succeeds on kth ties:
        # its estimate depends only on the kth radius value and the
        # strict counts, not on which tied point is ordered first.
        x = np.array([0.0, 1.0, 2.0, 0.0, 3.0, -1.0])
        y = np.array([0.0, 0.0, 0.0, 2.0, 3.0, -1.0])

        type_i = ksg_type_i(x, y, k=2)
        self.assertAlmostEqual(float(type_i["kth_radius"][0]), 1.0, places=14)
        # strict < 1 in X keeps only R (0); P and T at exactly 1 are on
        # the boundary and excluded.
        self.assertEqual(int(type_i["nx_other"][0]), 1)
        # strict < 1 in Y keeps P (0) and Q (0).
        self.assertEqual(int(type_i["ny_other"][0]), 2)
        ref_i = brute_force_type_i(x, y, k=2)
        self.assertAlmostEqual(type_i["raw_nats"], ref_i["raw_nats"], places=12)
        np.testing.assert_array_equal(type_i["nx_other"], ref_i["nx_other"])
        np.testing.assert_array_equal(type_i["ny_other"], ref_i["ny_other"])

        # The same sample is rejected by Type II, whose selected k-set
        # becomes ambiguous where a kth-boundary tie exists (anchor Q's
        # kth distance 2 is tied with its next distance). Type-I's
        # tolerance is not applied to Type II, and Type-II's rejection
        # is not applied to Type I.
        with self.assertRaisesRegex(ValueError, "ambiguous kth-neighbour tie"):
            ksg_type_ii(x, y, k=2)
        with self.assertRaisesRegex(ValueError, "ambiguous kth-neighbour tie"):
            brute_force_type_ii(x, y, k=2)

    def test_reference_path_does_not_share_production_helpers(self):
        # The O(N^2) reference arms must validate their own inputs rather
        # than calling the production helpers.
        source = (
            Path(__file__).resolve().parents[1]
            / "research" / "validation" / "ksg_three_estimator_implementations.py"
        )
        tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("brute_force"):
                names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
                self.assertFalse(
                    names & {"_paired_float64", "_validate_k"},
                    f"{node.name} must not call production validation helpers",
                )

    def test_historical_diagnostic_matches_untouched_function(self):
        original = load_untouched_historical_function()
        for x, y, k in (
            (self.x, self.y, 3),
            (self.x[:4], self.y[:4], 3),
        ):
            diagnostic = historical_h_raw_diagnostic(x, y, k=k)
            self.assertAlmostEqual(diagnostic["bits"], original(x, y, k=k), places=14)
            self.assertAlmostEqual(
                diagnostic["bits"] * np.log(2.0),
                diagnostic["clipped_nats"],
                places=14,
            )
        early = historical_h_raw_diagnostic(self.x[:4], self.y[:4], k=3)
        self.assertTrue(early["early_return"])
        self.assertEqual(early["raw_nats"], 0.0)
        self.assertEqual(early["clipped_nats"], 0.0)
        self.assertEqual(early["bits"], 0.0)


if __name__ == "__main__":
    unittest.main()
