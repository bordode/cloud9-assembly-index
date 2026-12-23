"""Toy experiments: (1) ink traces recovered only when layers are joined;
(2) a 1e-10 branching needs ~1e10 trials to see a handful of events."""
import unittest
import random


class SignalTests(unittest.TestCase):

    def test_joining_layers_recovers_text(self, ):
        rng = random.Random(3)
        text = [rng.choice([0, 1]) for _ in range(200)]
        # each of 5 layers alone is mostly noise; averaging recovers signal
        layers = [[bit if rng.random() < 0.65 else 1 - bit for bit in text] for _ in range(5)]
        joined = [1 if sum(layer[i] for layer in layers) >= 3 else 0 for i in range(200)]
        acc_joined = sum(a == b for a, b in zip(joined, text)) / 200
        acc_single = sum(a == b for a, b in zip(layers[0], text)) / 200
        assert acc_joined > acc_single
        assert acc_joined > 0.8


    def test_rare_decay_arithmetic(self, ):
        branching = 1.14e-10
        for trials in (10**9, 10**10, 10**11):
            expected = trials * branching
            assert abs(expected - trials * 1.14e-10) < 1e-9
        # a billion decays expect ~0.1 events: why it took decades
        assert 10**9 * branching < 1
        assert 10**11 * branching > 10


if __name__ == "__main__":
    unittest.main()
