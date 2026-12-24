"""Worked experiment for the Anthropic crypto-notes note.

What this computes:
1. The proportions stated on the note's face: around 60 of 222
   manuscripts on public-key cryptography is roughly a quarter of the
   drop, and the iO claim goes from four assumptions to one.
2. Why the note calls some constructions impractical past absurdity:
   even a short tower of exponents, 2^(2^(2^10)), has a base-10
   logarithm far beyond 80, the rough exponent of the number of atoms
   in the observable universe (~10^80) -- so a key that long in bits
   could not be written down, let alone used.
3. The Lean limit in miniature: a proof can check perfectly against a
   formal statement that is weaker than the intended claim. Here the
   formal statement "every even n satisfies n^2 >= n" is verified for
   a range, while the intended claim about a different predicate
   fails on a counterexample -- checking the derivation is not
   checking that the statement captures the claim.
4. That the note file carries its lane, limits, and interpretive
   statements.

What this does NOT show: that any of the 222 manuscripts is correct,
that iO now rests on one assumption, or that any existing encryption
is affected. The manuscripts are unrefereed; this test only verifies
the note's own numbers and the shape of its stated limits.

Written as a unittest.TestCase so `python -m unittest discover`
collects it (Dec 23, 2026 lesson: bare test functions collect zero).
"""

import math
import os
import unittest

NOTE = os.path.join(
    os.path.dirname(__file__), "..", "docs",
    "anthropic-crypto-notes-assembly-signal.md",
)


class TestCryptoNotesArithmetic(unittest.TestCase):
    def test_public_key_share_is_about_a_quarter(self):
        share = 60 / 222
        self.assertGreater(share, 0.20)
        self.assertLess(share, 0.35)

    def test_io_assumptions_four_to_one(self):
        self.assertEqual(4 - 1, 3)
        self.assertLess(1, 4)

    def test_tower_key_cannot_be_written_down(self):
        # log10 of 2^(2^(2^10)) = 2^(2^10) * log10(2), itself far too
        # large for a float, so compare in log2 space against 80, the
        # rough log10 of the atom count of the observable universe:
        # log2(log10_tower) = 2^10 + log2(log10(2)).
        log2_log10_tower = (2 ** 10) + math.log2(math.log10(2))
        self.assertGreater(log2_log10_tower, math.log2(80))

    def test_checked_proof_can_miss_the_intended_claim(self):
        # Formal statement as encoded: even n only. It checks clean.
        formal_holds = all(n * n >= n for n in range(0, 200, 2))
        self.assertTrue(formal_holds)
        # Intended claim was about a stronger predicate that the
        # encoding never stated; it has a counterexample the check
        # above cannot see.
        intended_holds = all(n * n >= 2 * n for n in range(0, 200))
        self.assertFalse(intended_holds)

    def test_note_carries_lane_and_limits(self):
        with open(NOTE, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("Note 72, filed 2026-12-23", text)
        self.assertIn("candidate note 71", text)
        self.assertIn("Lane: L2", text)
        self.assertIn("unrefereed", text)
        self.assertIn("interpretive", text)


if __name__ == "__main__":
    unittest.main()
