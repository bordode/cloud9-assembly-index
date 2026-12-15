"""Worked experiment for Cloud-9 note 39 (spatial patterning).

What this computes
------------------
A seeded integer-chemistry toy in the spirit of the note's model
(molecules as integers, reactions as addition). A molecule of size n
carries the assembly-index proxy a(n) = floor(log2 n) + popcount(n) - 1
(the binary-method joining-step count; a(1) = 0). Two things are
measured honestly, including a negative result:

1. Locality alone does not help. On a lattice where only neighbouring
   molecules can join, the mean assembly index ends up *below* the
   well-mixed case, because neighbours are usually small and the
   high-plus-high joins that well-mixing allows are rare.
2. Retention does help. When spatial structure retains intermediates
   (low washout, as in an ordered lattice/pore) instead of washing them
   out (well-mixed dilution), the assembly-index distribution shifts
   upward -- while high-index molecules remain a minority of the pool,
   echoing the note's "enhanced complexity, lowest detectable amounts"
   constraint. The index also stays bounded by the size cap: no
   arbitrary complexity.

What this does NOT show
-----------------------
This is not the Champagne-Ruel, Kempes & Mathis (PNAS Nexus, 2026)
model: no diffusion on their lattice topologies, no subtraction
reactions, no fitted parameters. The retention contrast in (2) encodes
an assumption -- spatial structure keeps intermediates available for
reuse -- and shows what that assumption does to the index distribution;
it does not derive the paper's result or measure any real chemistry.
Result (1) is kept on purpose: a naive lattice toy does not reproduce
the upward shift, so the shift cannot be credited to locality alone.
Stdlib only, seeded, runs in seconds.
"""

import random
import statistics
import unittest

POOL_SIZE = 32
SIZE_CAP = 64
STEPS = 800
REPLICATES = 20


def assembly_index_proxy(n):
    """Binary-method joining steps for integer n built from 1s."""
    if n <= 1:
        return 0
    return (n.bit_length() - 1) + (bin(n).count("1") - 1)


def _summarise(pool):
    indices = [assembly_index_proxy(x) for x in pool]
    return (statistics.mean(indices), max(indices),
            sum(1 for x in pool if x >= 16))


def run_retention(washout_probability, seed):
    """Joining pool where intermediates may be washed out to monomer.

    Each step joins two random molecules (sum capped); the partner slot
    is refilled with monomer. With `washout_probability`, one random
    slot is additionally reset to monomer -- intermediates lost to
    dilution before they can be reused. Low washout models retention in
    an ordered spatial structure; high washout models well-mixed loss.
    """
    rng = random.Random(seed)
    pool = [1] * POOL_SIZE
    for _ in range(STEPS):
        i, j = rng.sample(range(POOL_SIZE), 2)
        if pool[i] + pool[j] <= SIZE_CAP:
            pool[i] = pool[i] + pool[j]
            pool[j] = 1
        if rng.random() < washout_probability:
            pool[rng.randrange(POOL_SIZE)] = 1
    return _summarise(pool)


def run_neighbour_lattice(seed, steps=20000, side=8):
    """Naive lattice: only neighbouring molecules on a torus can join."""
    rng = random.Random(seed)
    pool = [1] * (side * side)
    for _ in range(steps):
        i = rng.randrange(side * side)
        x, y = i % side, i // side
        dx, dy = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        j = ((y + dy) % side) * side + ((x + dx) % side)
        if pool[i] + pool[j] <= SIZE_CAP:
            pool[i] = pool[i] + pool[j]
            pool[j] = 1
    return _summarise(pool)


def run_well_mixed(seed, steps=20000, side=8):
    """Same pool size and step count, but any pair can join."""
    rng = random.Random(seed)
    pool = [1] * (side * side)
    for _ in range(steps):
        i, j = rng.sample(range(side * side), 2)
        if pool[i] + pool[j] <= SIZE_CAP:
            pool[i] = pool[i] + pool[j]
            pool[j] = 1
    return _summarise(pool)


def _average(fn, *args, replicates=REPLICATES, seed_base=600):
    rows = [fn(*args, seed_base + k) for k in range(replicates)]
    return tuple(statistics.mean(column) for column in zip(*rows))


class SpatialPatterningExperimentTests(unittest.TestCase):
    def test_index_proxy_values(self):
        self.assertEqual([assembly_index_proxy(n) for n in (1, 2, 3, 4, 7, 16)],
                         [0, 1, 2, 2, 4, 4])

    def test_locality_alone_does_not_shift_index_up(self):
        # Negative result, asserted as found: neighbour-only joining
        # underperforms well-mixing in this toy.
        lattice_mean, _, _ = _average(run_neighbour_lattice, replicates=8,
                                      seed_base=400)
        mixed_mean, _, _ = _average(run_well_mixed, replicates=8,
                                    seed_base=400)
        self.assertLess(lattice_mean, mixed_mean)

    def test_retention_shifts_index_distribution_up(self):
        retained_mean, _, retained_high = _average(run_retention, 0.02)
        washed_mean, _, washed_high = _average(run_retention, 0.20)
        self.assertGreater(retained_mean, washed_mean + 0.5)
        self.assertGreater(retained_high, washed_high)

    def test_high_index_stays_a_minority_and_bounded(self):
        # Even with retention, molecules of size >= 16 are under half
        # the pool, and the index cannot exceed the cap's index --
        # complexity is enhanced, not arbitrary, and amounts stay low.
        _, max_index, high_count = _average(run_retention, 0.02)
        self.assertLess(high_count, POOL_SIZE / 2)
        self.assertLessEqual(max_index, assembly_index_proxy(SIZE_CAP - 1))


if __name__ == "__main__":
    unittest.main()
