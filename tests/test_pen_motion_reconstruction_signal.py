"""Worked experiment for the pen-motion reconstruction note.

What this computes
------------------
A toy model of the note's claim: a written word leaves a motion trace
(here, a sequence of pen-direction steps), and recovering the word is
an inversion problem whose difficulty depends on how much of the trace
is observed and how much search (compute) is spent. With the full
trace, decoding is exact. With a degraded trace (only step lengths,
directions hidden -- the analogue of seeing the pen barrel but not the
tip), multiple dictionary words fit, and only additional constraints
(language priors, more compute) can separate them.

What this does NOT show
-----------------------
Anything about GPT-6.3 Astra, real handwriting, or The Verge's test.
The toy alphabet and traces are invented here; the experiment only
illustrates why a motion trace can contain the text in encoded form
and why decoding cost, not page visibility, is the protection.
"""

import unittest

# Toy letter shapes: each letter is a sequence of (dx, dy) pen steps.
LETTERS = {
    "a": [(1, 1), (1, -1), (-1, 0)],
    "b": [(0, 2), (1, -1), (-1, -1)],
    "c": [(-1, 1), (-1, -1), (1, -1)],
    "e": [(-1, 1), (-1, -1), (1, 0)],
    "l": [(0, 2), (0, -2)],
    "n": [(0, 2), (1, -2), (0, 2)],
    "o": [(1, 1), (1, -1), (-1, -1), (-1, 1)],
    "p": [(0, 2), (1, 0), (-1, -1)],
    "s": [(1, 1), (-1, 0), (1, -1)],
    "t": [(0, 2), (0, -1), (1, 0)],
}

DICTIONARY = ["pen", "open", "note", "top", "stop", "post", "tape", "nest", "pat", "pet"]


def trace(word):
    steps = []
    for ch in word:
        steps.extend(LETTERS[ch])
        steps.append((2, 0))  # pen lift / advance to next letter
    return steps


def degraded(steps):
    """Only step lengths survive -- directions hidden."""
    return [abs(dx) + abs(dy) for dx, dy in steps]


class TestPenMotionReconstruction(unittest.TestCase):
    def test_full_trace_decodes_exactly(self):
        traces = {w: trace(w) for w in DICTIONARY}
        # Every dictionary word has a distinct full trace.
        self.assertEqual(len(set(map(tuple, traces.values()))), len(DICTIONARY))

    def test_degraded_trace_is_ambiguous(self):
        # With directions hidden, at least one pair of different words
        # produces the identical observed trace: the page is hidden,
        # yet the trace still narrows the possibilities to a small set.
        seen = {}
        collisions = 0
        for w in DICTIONARY:
            key = tuple(degraded(trace(w)))
            if key in seen and seen[key] != w:
                collisions += 1
            seen.setdefault(key, w)
        self.assertGreaterEqual(collisions, 1)

    def test_trace_contains_more_than_nothing(self):
        # Even degraded, the trace length alone separates short from
        # long words: information leaks before any decoding.
        lengths = {w: len(degraded(trace(w))) for w in DICTIONARY}
        self.assertLess(lengths["pen"], lengths["open"])
        self.assertNotEqual(lengths["pen"], lengths["stop"])


if __name__ == "__main__":
    unittest.main()
