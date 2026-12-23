"""Toy check for the Kinome note: shortlist shrinkage and abstention.

Illustrates the note's two claims in miniature, using only the reported
figures (top 12 vs top 33 of 372; Very Low trust = abstain). It tests the
arithmetic of the reading, not the model itself.
"""
import unittest

def shortlist_cut(baseline=33, model=12):
    return 1 - model / baseline

def decide(trust_tier, ranked_candidates):
    if trust_tier == "Very Low":
        return "abstain"
    return ranked_candidates[:12]

class SignalTests(unittest.TestCase):

    def test_shortlist_cut_nearly_two_thirds(self, ):
        assert 0.60 < shortlist_cut() < 0.70
        assert 12 < 33 < 372

    def test_abstention_beats_weak_guess(self, ):
        candidates = list(range(372))
        assert decide("Very Low", candidates) == "abstain"
        assert decide("Very High", candidates) == list(range(12))


if __name__ == "__main__":
    unittest.main()
