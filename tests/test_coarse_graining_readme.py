"""Worked experiment for research/coarse-graining/README.md.

What this computes
------------------
Reimplements, from the README/script text, the synthetic multi-scale
coarse-graining harness: a seeded 1,000-point 1D density field with a
sinusoid at each scale lambda in {2, 5, 10, 20, 50} plus 48 sharp
Gaussian "subhalo" peaks, binned at each lambda; the Shannon entropy
(bits) of the binned mass distribution; and the same quantity for a
permutation surrogate (identical one-point distribution, spatial
structure destroyed).  It checks the README's headline result: the
normalized entropy drop (H_null - H_field) / H_null stays around
1-2% at every scale, far below the configured 0.85 phase-transition
threshold, so no transition is declared on the synthetic field.
Config values are read from the fetched cloud9_assembly.json copy
under ../sources/coarse-graining/ (repo-layout fallback included).

What this does NOT show
-----------------------
Anything about real dwarf-galaxy/subhalo candidates, JWST Little Red
Dots, muonium, or a physical phase transition.  Those are
configuration parameters / motivation in the README, not data
processed here; the field is synthetic and seeded.  It also does not
validate the 0.85 threshold itself (borrowed from phase-coherence
work on real halo stacks) or the Cosmological Assembly Index A_c,
neither of which this harness computes.  A small entropy drop versus
a permutation null only says binning this synthetic field retains
slightly more spatial concentration than binning a shuffled copy.
"""

import json
import math
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_CONFIG_CANDIDATES = [
    _HERE.parent / "sources" / "coarse-graining" / "cloud9_assembly.json",
    _HERE.parent / "research" / "coarse-graining" / "cloud9_assembly.json",
    _HERE / "cloud9_assembly.json",
]


def load_config():
    for path in _CONFIG_CANDIDATES:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    raise FileNotFoundError(
        "cloud9_assembly.json not found in: "
        + ", ".join(str(p) for p in _CONFIG_CANDIDATES)
    )


def generate_multiscale_field(n_points, scales, seed=42):
    """Reimplementation of coarse_grain_test.generate_multiscale_field."""
    rng = np.random.default_rng(seed)
    x = np.linspace(0.0, 1.0, n_points)
    field = rng.normal(0.0, 0.1, size=n_points)
    for lam in scales:
        freq = n_points / (4.0 * lam)
        phase = rng.uniform(0.0, 2.0 * np.pi)
        field += 0.8 * np.sin(2.0 * np.pi * freq * x + phase)
    centers = rng.uniform(0.0, 1.0, size=48)
    widths = rng.choice(np.array(scales, dtype=float) / n_points, size=48)
    for c, w in zip(centers, widths):
        field += 2.0 * np.exp(-((x - c) ** 2) / (2.0 * w**2 + 1e-12))
    field -= field.min()
    field /= field.sum() + 1e-12
    return field


def shannon_entropy_bits(probs):
    probs = np.asarray(probs, dtype=float)
    probs = probs[probs > 0]
    return float(-(probs * np.log2(probs)).sum())


def coarse_grain(field, lam):
    """Bin into n_bins = len(field)//lam contiguous bins, averaged.

    (For the configured n=1000 and scales, every lambda divides n,
    so this is exactly the script's trimmed reshape/mean.)
    """
    n = len(field)
    n_bins = max(1, n // int(lam))
    trimmed = field[: n_bins * (n // n_bins)]
    return trimmed.reshape(n_bins, -1).mean(axis=1)


# Exact seeded values reproduced from the script's algorithm
# (field seed 42, surrogate seed 7): lambda -> (H_field, H_null, drop).
EXPECTED = {
    2: (8.818440, 8.893652, 0.008457),
    5: (7.505869, 7.613202, 0.014098),
    10: (6.517378, 6.628537, 0.016770),
    20: (5.528040, 5.638504, 0.019591),
    50: (4.241921, 4.319995, 0.018073),
}


class TestCoarseGrainingReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_config()
        cfg = cls.config["coarse_graining_config"]
        cls.n = cfg["sample_points"]
        cls.scales = cfg["scales"]
        cls.threshold = cfg["phase_transition_threshold"]
        cls.field = generate_multiscale_field(cls.n, cls.scales)
        cls.surrogate = np.random.default_rng(7).permutation(cls.field)
        cls.results = {}
        for lam in cls.scales:
            cg_f = coarse_grain(cls.field, lam)
            cg_s = coarse_grain(cls.surrogate, lam)
            h_f = shannon_entropy_bits(cg_f / cg_f.sum())
            h_s = shannon_entropy_bits(cg_s / cg_s.sum())
            cls.results[lam] = (len(cg_f), h_f, h_s, (h_s - h_f) / h_s)

    def test_config_matches_readme(self):
        self.assertEqual(self.config["metadata"]["version"], "1.4.0")
        self.assertEqual(self.n, 1000)
        self.assertEqual(self.scales, [2, 5, 10, 20, 50])
        self.assertEqual(self.threshold, 0.85)
        ghost = self.config["astrophysics_correlations"]["ghost_galaxies"]
        self.assertEqual(ghost["detected_count"], 48)

    def test_entropy_and_binning_sanity(self):
        self.assertAlmostEqual(shannon_entropy_bits([0.5, 0.5]), 1.0)
        self.assertAlmostEqual(shannon_entropy_bits([0.25] * 4), 2.0)
        self.assertAlmostEqual(shannon_entropy_bits([1.0, 0.0]), 0.0)
        np.testing.assert_allclose(
            coarse_grain(np.arange(6.0), 2), [0.5, 2.5, 4.5]
        )

    def test_field_is_positive_density_and_surrogate_is_permutation(self):
        self.assertEqual(len(self.field), self.n)
        self.assertGreaterEqual(self.field.min(), 0.0)
        self.assertAlmostEqual(float(self.field.sum()), 1.0, places=12)
        # Permutation null: same one-point distribution, order destroyed.
        np.testing.assert_allclose(
            np.sort(self.field), np.sort(self.surrogate)
        )
        self.assertFalse(np.array_equal(self.field, self.surrogate))

    def test_bin_counts_and_entropy_bounds(self):
        for lam in self.scales:
            n_bins, h_f, h_s, _ = self.results[lam]
            self.assertEqual(n_bins, self.n // lam)
            # Entropy of n_bins outcomes cannot exceed log2(n_bins) bits.
            self.assertLessEqual(h_f, math.log2(n_bins) + 1e-12)
            self.assertLessEqual(h_s, math.log2(n_bins) + 1e-12)
            self.assertGreater(h_f, 0.0)

    def test_seeded_entropies_reproduce(self):
        for lam, (exp_f, exp_s, exp_drop) in EXPECTED.items():
            _, h_f, h_s, drop = self.results[lam]
            self.assertAlmostEqual(h_f, exp_f, places=5, msg=f"lambda={lam}")
            self.assertAlmostEqual(h_s, exp_s, places=5, msg=f"lambda={lam}")
            self.assertAlmostEqual(drop, exp_drop, places=5, msg=f"lambda={lam}")
            # Structured field is always slightly more concentrated
            # (lower entropy) than its shuffled surrogate.
            self.assertLess(h_f, h_s, msg=f"lambda={lam}")

    def test_headline_drop_around_1_to_2_percent_no_transition(self):
        drops = [self.results[lam][3] for lam in self.scales]
        # FLAG (minor): README says the drop "at every scale remains
        # ~1-2%".  That holds as an approximation, but strictly the
        # lambda=2 drop is 0.846%, just under 1%; the rest are
        # 1.41%-1.96%.  Assert the true range, not a strict 1% floor.
        self.assertGreaterEqual(min(drops), 0.008)
        self.assertLessEqual(max(drops), 0.020)
        self.assertLess(self.results[2][3], 0.01)
        for lam in self.scales[1:]:
            self.assertGreaterEqual(self.results[lam][3], 0.01)
            self.assertLessEqual(self.results[lam][3], 0.02)
        # Headline negative result: far below 0.85 at every scale,
        # so the harness declares no phase transition.
        transitions = [lam for lam in self.scales
                       if self.results[lam][3] >= self.threshold]
        self.assertEqual(transitions, [])
        self.assertLess(max(drops), self.threshold / 40)


if __name__ == "__main__":
    unittest.main()
