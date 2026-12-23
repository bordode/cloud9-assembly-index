"""Toy check for the bubble-wall entropy note: production carries the speed.

Illustrates the note's reading in miniature. LTE assumes zero entropy
production; the paper's method matches the flux discontinuity to the
entropy actually produced, interpolating between the LTE limit (none)
and the ballistic limit (maximal). A one-parameter interpolation between
the two limits moves monotonically, and the LTE endpoint is the special
case, not the general one. It tests the shape of the argument, not the
hydrodynamics.
"""
import unittest

def entropy_production(fraction_from_lte, ballistic_max=1.0):
    # fraction 0 = LTE (no production), 1 = ballistic (maximal)
    return fraction_from_lte * ballistic_max

class SignalTests(unittest.TestCase):

    def test_lte_is_the_zero_production_endpoint(self, ):
        assert entropy_production(0.0) == 0.0
        assert entropy_production(1.0) == 1.0

    def test_interpolation_is_monotonic_between_limits(self, ):
        values = [entropy_production(f / 10) for f in range(11)]
        assert values == sorted(values)
        assert 0.0 < entropy_production(0.5) < 1.0


if __name__ == "__main__":
    unittest.main()
