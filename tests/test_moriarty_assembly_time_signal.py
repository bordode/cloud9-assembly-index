"""Worked experiment for Cloud-9 note 35 (Moriarty's time objection).

What this computes
------------------
The note's distinction, made numerical. Moriarty's objection, as
the note states it, hits the move from a dimensionless step count
to clock time -- not the step count itself. Three computations:

1. The missing constant, by dimensions. A step count is
   dimensionless ([steps] = 1); a duration has dimension T. Any
   conversion time = steps / rate needs a rate with dimension
   T^-1 that the step count does not supply. Numerically: the
   same 20-step object takes 20,000 s at a rate of 1e-3 steps/s
   and 0.02 s at 1e3 steps/s -- a factor of a million, from a
   constant nobody has stated. The step count alone fixes no time.

2. A finite-time threshold flips with the unstated rate. Against
   a one-hour deadline, a 20-step object is "spontaneous" at
   1e3 steps/s and hopelessly over time at 1e-3 steps/s. A
   threshold separating spontaneous from selected in finite time
   therefore inherits the rate assumption in full -- the note's
   quarantine point, computed.

3. What survives untouched: descriptive ordering. For ANY positive
   rate, ordering objects by step count gives the same ordering
   as ordering by converted time, and step-count ratios are
   rate-independent. Dimensionless counts as descriptive
   organisation measures -- the work the note calls unaffected --
   do not depend on the missing constant at all. A small exact
   count anchors the descriptive side: joining n distinct parts
   pairwise takes n - 1 joining steps however it is bracketed,
   while the number of bracketings is the Catalan number
   C(n-1) -- steps and pathways are different counts, both
   dimensionless, neither a duration.

What this does NOT show
-----------------------
No assembly index is measured for any real object, no rate is
estimated, and nothing here adjudicates Cronin & Walker vs
Moriarty beyond the note's own assessment. The rates and the
20-step object are illustrative values chosen to expose the
dimensional gap, not figures from either paper (the note states
none). Stdlib only, deterministic.
"""

import math
import unittest

ILLUSTRATIVE_STEPS = 20
SLOW_RATE = 1e-3    # steps per second, illustrative
FAST_RATE = 1e3     # steps per second, illustrative
DEADLINE_SECONDS = 3600.0


def time_for_steps(steps, rate_per_second):
    """The conversion that needs the unstated constant."""
    return steps / rate_per_second


def passes_finite_time_threshold(steps, rate_per_second,
                                 deadline=DEADLINE_SECONDS):
    return time_for_steps(steps, rate_per_second) <= deadline


def catalan(n):
    return math.comb(2 * n, n) // (n + 1)


def joining_steps(n_parts):
    """Pairwise joins to assemble n parts: n - 1, any bracketing."""
    return n_parts - 1


class MoriartyAssemblyTimeTests(unittest.TestCase):
    def test_same_step_count_any_duration(self):
        slow = time_for_steps(ILLUSTRATIVE_STEPS, SLOW_RATE)
        fast = time_for_steps(ILLUSTRATIVE_STEPS, FAST_RATE)
        self.assertAlmostEqual(slow, 20000.0, places=6)
        self.assertAlmostEqual(fast, 0.02, places=9)
        # A million-fold spread in duration, zero change in steps:
        # the count alone carries no clock information.
        self.assertAlmostEqual(slow / fast, 1e6, delta=1.0)

    def test_finite_time_threshold_flips_with_the_rate(self):
        self.assertTrue(passes_finite_time_threshold(
            ILLUSTRATIVE_STEPS, FAST_RATE))
        self.assertFalse(passes_finite_time_threshold(
            ILLUSTRATIVE_STEPS, SLOW_RATE))
        # The flip happens exactly where rate crosses steps/deadline.
        critical_rate = ILLUSTRATIVE_STEPS / DEADLINE_SECONDS
        self.assertTrue(passes_finite_time_threshold(
            ILLUSTRATIVE_STEPS, critical_rate * 1.01))
        self.assertFalse(passes_finite_time_threshold(
            ILLUSTRATIVE_STEPS, critical_rate * 0.99))

    def test_descriptive_ordering_is_rate_independent(self):
        step_counts = [3, 7, 12, 20, 35]
        for rate in (SLOW_RATE, 1.0, FAST_RATE):
            by_steps = sorted(step_counts)
            by_time = sorted(step_counts,
                             key=lambda s: time_for_steps(s, rate))
            self.assertEqual(by_steps, by_time)
        # Ratios of counts are likewise untouched by any rate.
        self.assertAlmostEqual(
            time_for_steps(20, SLOW_RATE) / time_for_steps(10, SLOW_RATE),
            2.0, places=12)

    def test_steps_and_pathways_are_distinct_dimensionless_counts(self):
        # n parts: always n-1 joins, but Catalan-many bracketings.
        self.assertEqual([joining_steps(n) for n in range(2, 8)],
                         [1, 2, 3, 4, 5, 6])
        self.assertEqual([catalan(n - 1) for n in range(2, 8)],
                         [1, 2, 5, 14, 42, 132])
        # Pathways explode while steps grow linearly -- and neither
        # number is a time until a rate is supplied from outside.
        self.assertGreater(catalan(19), 10 ** 9)
        self.assertEqual(joining_steps(20), 19)


if __name__ == "__main__":
    unittest.main()
