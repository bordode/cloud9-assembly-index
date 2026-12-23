import unittest
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "experiments"))
from cinemap_previs_funnel import shots_per_day, usable_shots, attempts_for_usable, cost_per_usable

class SignalTests(unittest.TestCase):

    def test_cycle(self, ):
        assert shots_per_day(3, 5, 2) == 48

    def test_usable(self, ):
        assert usable_shots(100, 0.25) == 25

    def test_attempts_inverse(self, ):
        assert attempts_for_usable(10, 0.5) == 20
        assert attempts_for_usable(10, 0.1) == 100

    def test_cost_swing(self, ):
        # 9x swing in cost per usable between 10% and 90% keep rate
        assert abs(cost_per_usable(1, 0.1) / cost_per_usable(1, 0.9) - 9) < 1e-9

    def test_perfect_keep(self, ):
        assert cost_per_usable(2, 1.0) == 2
        assert attempts_for_usable(7, 1.0) == 7

    def test_review_bottleneck(self, ):
        # Halving sketch time matters less than review+generate dominating cycle
        assert shots_per_day(1.5, 5, 2) / shots_per_day(3, 5, 2) < 1.2

    def test_monotonic(self, ):
        assert attempts_for_usable(10, 0.2) > attempts_for_usable(10, 0.8)


if __name__ == "__main__":
    unittest.main()
