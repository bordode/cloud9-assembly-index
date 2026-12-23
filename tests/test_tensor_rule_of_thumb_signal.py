"""Toy check for the tensor rule-of-thumb note: one product, many sources.

Illustrates the note's reading in miniature using the paper's stated rule,
P_h = 96 * <beta*alpha>^2. Different (alpha, beta) pairs with the same
product give the same spectrum (the trace forgets which parts made it),
and doubling the product quadruples the power. It tests the arithmetic of
the stated rule, not the cosmology.
"""
import unittest

def power(beta_alpha):
    return 96 * beta_alpha ** 2

class SignalTests(unittest.TestCase):

    def test_same_product_same_spectrum(self):
        # alpha=0.1, beta=0.2 and alpha=0.05, beta=0.4: distinct
        # factor pairs with the same product, hence the same P_h.
        assert (0.1, 0.2) != (0.05, 0.4)
        assert power(0.1 * 0.2) == power(0.05 * 0.4)

    def test_doubling_product_quadruples_power(self):
        assert power(0.04) == 4 * power(0.02)


if __name__ == "__main__":
    unittest.main()
