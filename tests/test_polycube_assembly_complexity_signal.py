"""Worked experiment for Cloud-9 note 36 (polycube assembly complexity).

What this computes
------------------
Exact enumeration of polycubes up to n = 6 cubes: fixed polycubes
(distinct up to translation only), one-sided polycubes (up to rotation),
and free polycubes (up to rotation and reflection). The reduction from
fixed to one-sided counts is expressed in bits -- a concrete, countable
version of "symmetry/reuse lowers the information needed to specify a
structure". For n = 5 it also computes a joining-step assembly index
for every one-sided pentacube (minimum number of distinct joining steps
in a pathway, reusing subassemblies for free, subassemblies required to
be connected) together with each shape's rotational symmetry order, and
checks the note's caveat directly: shapes with the same symmetry order
can carry different assembly indices.

What this does NOT show
-----------------------
The note reports Agrawal, Bohlin & Louis (arXiv:2611.05301, preprint):
assembly *rule* probability falls exponentially with assembly
complexity in a programmable-binding lattice model. This file does not
sample rule sets, does not measure rule probabilities, and its
joining-step index is the molecular assembly-theory notion the note
explicitly distinguishes from the paper's assembly complexity. It
verifies the combinatorial substrate (counts, symmetry reduction,
symmetry-does-not-determine-index) exactly, nothing more. Stdlib only,
deterministic, runs in a few seconds.
"""

import itertools
import math
import unittest
from collections import defaultdict

DIRECTIONS = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0),
              (0, 0, 1), (0, 0, -1)]


def _transforms(reflections):
    """The 24 rotations of the cube, or all 48 orthogonal symmetries."""
    out = []
    for perm in itertools.permutations(range(3)):
        inversions = sum(1 for i in range(3) for j in range(i + 1, 3)
                         if perm[i] > perm[j])
        for signs in itertools.product([1, -1], repeat=3):
            determinant = (-1) ** inversions * signs[0] * signs[1] * signs[2]
            if reflections or determinant == 1:
                out.append((perm, signs))
    return out


ROTATIONS = _transforms(reflections=False)
FULL_SYMMETRY = _transforms(reflections=True)


def normalize(cells):
    mins = [min(c[i] for c in cells) for i in range(3)]
    return tuple(sorted(tuple(c[i] - mins[i] for i in range(3))
                        for c in cells))


def _apply(cells, transform):
    perm, signs = transform
    return normalize([tuple(signs[i] * c[perm[i]] for i in range(3))
                      for c in cells])


def canonical(cells, group):
    return min(_apply(cells, t) for t in group)


def rotational_symmetry_order(cells):
    orbit = len({_apply(cells, t) for t in ROTATIONS})
    return len(ROTATIONS) // orbit


def fixed_polycubes(max_n):
    """All fixed polycubes for n = 1..max_n, grown one cube at a time."""
    levels = {1: {((0, 0, 0),)}}
    for n in range(2, max_n + 1):
        grown = set()
        for shape in levels[n - 1]:
            occupied = set(shape)
            candidates = set()
            for cell in shape:
                for d in DIRECTIONS:
                    neighbour = tuple(cell[i] + d[i] for i in range(3))
                    if neighbour not in occupied:
                        candidates.add(neighbour)
            for neighbour in candidates:
                grown.add(normalize(shape + (neighbour,)))
        levels[n] = grown
    return levels


def _connected(cells):
    cell_set = set(cells)
    stack, seen = [cells[0]], set()
    while stack:
        cell = stack.pop()
        if cell in seen:
            continue
        seen.add(cell)
        for d in DIRECTIONS:
            neighbour = tuple(cell[i] + d[i] for i in range(3))
            if neighbour in cell_set:
                stack.append(neighbour)
    return len(seen) == len(cells)


_PATHWAY_MEMO = {}


def best_pathway(shape):
    """Smallest set of distinct joining steps that builds `shape`.

    `shape` is a one-sided canonical form. A step joins two connected
    subassemblies; reusing an already-built subassembly costs nothing,
    which is where reuse lowers the index below n - 1.
    """
    if len(shape) == 1:
        return frozenset()
    if shape in _PATHWAY_MEMO:
        return _PATHWAY_MEMO[shape]
    cells = list(shape)
    best = None
    rest = cells[1:]
    for mask in range(1 << len(rest)):
        part_a = [cells[0]] + [rest[i] for i in range(len(rest))
                               if mask >> i & 1]
        part_b = [c for c in cells if c not in set(part_a)]
        if not part_b or not _connected(part_a) or not _connected(part_b):
            continue
        pathway = (best_pathway(canonical(part_a, ROTATIONS))
                   | best_pathway(canonical(part_b, ROTATIONS))
                   | {shape})
        if best is None or len(pathway) < len(best):
            best = pathway
    _PATHWAY_MEMO[shape] = best
    return best


def assembly_index(shape):
    return len(best_pathway(shape))


class PolycubeAssemblyExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.levels = fixed_polycubes(6)
        cls.one_sided = {n: {canonical(s, ROTATIONS) for s in shapes}
                         for n, shapes in cls.levels.items()}
        cls.free = {n: {canonical(s, FULL_SYMMETRY) for s in shapes}
                    for n, shapes in cls.levels.items()}

    def test_exact_enumeration_counts(self):
        # Known sequences (fixed / one-sided / free polycubes).
        self.assertEqual([len(self.levels[n]) for n in range(1, 7)],
                         [1, 3, 15, 86, 534, 3481])
        self.assertEqual([len(self.one_sided[n]) for n in range(1, 7)],
                         [1, 1, 2, 8, 29, 166])
        self.assertEqual([len(self.free[n]) for n in range(1, 7)],
                         [1, 1, 2, 7, 23, 112])

    def test_symmetry_reduction_is_worth_bits_of_specification(self):
        # Specifying a hexacube up to rotation instead of as a fixed
        # placement saves log2(3481/166) ~ 4.4 bits; the saving grows
        # with n over this range.
        savings = [math.log2(len(self.levels[n]) / len(self.one_sided[n]))
                   for n in range(2, 7)]
        self.assertGreater(savings[-1], 4.0)
        self.assertEqual(savings, sorted(savings))

    def test_reuse_lowers_joining_steps_below_n_minus_1(self):
        straight_pentacube = canonical(
            [(i, 0, 0) for i in range(5)], ROTATIONS)
        # Dimer, dimer+dimer tetramer, tetramer+monomer: 3 steps, not 4.
        self.assertEqual(assembly_index(straight_pentacube), 3)
        indices = [assembly_index(s) for s in self.one_sided[5]]
        self.assertTrue(all(3 <= i <= 4 for i in indices))

    def test_symmetry_alone_does_not_determine_the_index(self):
        # The note's caveat, computed: at n = 5, shapes sharing the
        # maximum rotational symmetry order (8) carry indices 3 and 4.
        by_symmetry = defaultdict(set)
        for shape in self.one_sided[5]:
            by_symmetry[rotational_symmetry_order(shape)].add(
                assembly_index(shape))
        self.assertEqual(by_symmetry[8], {3, 4})
        self.assertTrue(any(len(v) > 1 for v in by_symmetry.values()))


if __name__ == "__main__":
    unittest.main()
