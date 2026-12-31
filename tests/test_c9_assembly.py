import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from c9_assembly import *  # noqa: F401,F403


class TestC9Assembly(unittest.TestCase):
    def test_trivial(self):
        self.assertEqual(assembly_index_exact("a"), 0)
        self.assertEqual(assembly_index_exact("ab"), 1)

    def test_reuse(self):
        self.assertEqual(assembly_index_exact("abab"), 2)
        self.assertEqual(assembly_index_exact("aaaa"), 2)
        self.assertEqual(assembly_index_exact("abcd"), 3)

    def test_upper_bounds_exact(self):
        for s in ["abracad", "aabbaabb", "abcabcab", "banana"]:
            self.assertGreaterEqual(assembly_index_upper(s), assembly_index_exact(s))

    def test_repeats_lower_than_random_like(self):
        self.assertLess(assembly_index_exact("abababab"), assembly_index_exact("abcdefgh"))

    def test_circuit_tokens(self):
        g = [("h", (1,)), ("cx", (1, 2)), ("cx", (0, 1)), ("h", (0,))]
        self.assertLessEqual(assembly_index_upper(circuit_tokens(g)), len(g) - 1)

    def test_causal_set_acyclic_and_chain(self):
        r = transitive_percolation(30, 0.2, seed=1)
        self.assertTrue(is_acyclic(r))
        self.assertGreaterEqual(longest_chain(r), 2)

    def test_cycle_detected(self):
        self.assertFalse(is_acyclic([[0, 1], [1, 0]]))


if __name__ == "__main__":
    unittest.main()
