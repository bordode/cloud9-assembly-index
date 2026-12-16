"""Worked experiment for Cloud-9 note 6 (two families of exoplanets).

What this computes
------------------
Arithmetic and statistics on the figures the note itself reports,
plus one clearly-labelled synthetic check of the valley statistic:

1. The family boundaries in Earth masses. log10(NSM) = -3.602 and
   -2.927, times the Sun/Earth mass ratio, land at about 83 and
   394 Earth masses -- the note's "≲80" and "≳400" around a
   Sun-like star. The Solar System's stated -2.872 converts to
   about 447 Earth masses, just over the high-family line, as the
   note says. The uncertain middle spans a factor of about 4.7
   in mass between the two boundaries.

2. The sandbox replication's histogram counts (left peak 91, valley
   minimum 8, right peak 20, from 1,063 systems). The valley sits
   at 8/91 = 0.088 of the left peak and 8/20 = 0.40 of the right.
   Against a crude no-dip expectation (geometric mean of the peaks,
   about 43), 8 is a deep deficit. The 70/22/8 percent family split
   is converted to counts and binomial standard errors at n = 1,063.

3. A synthetic validation of the dip statistic: seeded samples of
   1,063 from a bimodal mixture vs a single Gaussian, histogrammed
   the same way, showing the valley/peak ratio separates the two
   shapes. The mixture parameters are illustrative, NOT fitted to
   the exoplanet data (the note does not state peak locations).

4. The metallicity peak of about 0.2 dex is 10^0.2 = 1.58 times
   solar, matching the note's "roughly 1.5x solar".

What this does NOT show
-----------------------
No NASA Exoplanet Archive data are touched and the bimodality is
not re-derived; the counts above are the note's own reported
replication counts. The geometric-mean valley expectation is a
back-of-envelope dip measure, not the paper's KS/AD tests, and bin
widths are not stated in the note, so no formal significance is
claimed for it. Stdlib only, seeded, runs in well under a second.
"""

import math
import random
import statistics
import unittest

# Figures stated in the note.
LOWER_BOUNDARY_LOG_NSM = -3.602
UPPER_BOUNDARY_LOG_NSM = -2.927
SOLAR_SYSTEM_LOG_NSM = -2.872
LEFT_PEAK, VALLEY, RIGHT_PEAK = 91, 8, 20
N_SYSTEMS = 1063
FAMILY_FRACTIONS = (0.70, 0.22, 0.08)  # lower / high / uncertain
METALLICITY_PEAK_DEX = 0.2
SUN_TO_EARTH_MASS = 332946.0  # standard constant, for the conversion


def earth_masses(log_nsm):
    """Total planetary mass in Earth masses around a Sun-like star."""
    return (10.0 ** log_nsm) * SUN_TO_EARTH_MASS


def valley_peak_ratios():
    return VALLEY / LEFT_PEAK, VALLEY / RIGHT_PEAK


def no_dip_expectation():
    """Crude interpolated valley count if there were no dip."""
    return math.sqrt(LEFT_PEAK * RIGHT_PEAK)


def family_counts_and_errors():
    counts = [round(f * N_SYSTEMS) for f in FAMILY_FRACTIONS]
    errors = [math.sqrt(f * (1 - f) / N_SYSTEMS) for f in FAMILY_FRACTIONS]
    return counts, errors


def histogram_valley_ratio(samples, bins=24):
    """Valley/peak ratio of a histogram, valley searched between peaks.

    Splits the range at the median, finds each half's peak bin, then
    the minimum bin between them. Returns min/mean-of-peaks.
    """
    lo, hi = min(samples), max(samples)
    width = (hi - lo) / bins
    counts = [0] * bins
    for x in samples:
        counts[min(bins - 1, int((x - lo) / width))] += 1
    half = bins // 2
    left_peak = max(range(half), key=lambda i: counts[i])
    right_peak = max(range(half, bins), key=lambda i: counts[i])
    valley = min(counts[left_peak:right_peak + 1])
    return valley / ((counts[left_peak] + counts[right_peak]) / 2.0)


def synthetic_valley_ratios(seed=6, replicates=12):
    """Dip statistic on synthetic bimodal vs unimodal samples.

    Illustrative parameters only: a 70/30 mixture of unit Gaussians
    centred 3.5 apart, vs one Gaussian of matched overall spread.
    Nothing here is fitted to the exoplanet sample.
    """
    rng = random.Random(seed)
    bimodal, unimodal = [], []
    for _ in range(replicates):
        mixture = [rng.gauss(-1.75, 1.0) if rng.random() < 0.7
                   else rng.gauss(1.75, 1.0) for _ in range(N_SYSTEMS)]
        single = [rng.gauss(0.0, 2.0) for _ in range(N_SYSTEMS)]
        bimodal.append(histogram_valley_ratio(mixture))
        unimodal.append(histogram_valley_ratio(single))
    return statistics.mean(bimodal), statistics.mean(unimodal)


class TwoFamiliesExperimentTests(unittest.TestCase):
    def test_boundaries_convert_to_the_notes_earth_masses(self):
        self.assertAlmostEqual(earth_masses(LOWER_BOUNDARY_LOG_NSM),
                               83.2, delta=2.0)   # note: ≲80
        self.assertAlmostEqual(earth_masses(UPPER_BOUNDARY_LOG_NSM),
                               393.9, delta=8.0)  # note: ≳400

    def test_solar_system_sits_just_over_the_high_line(self):
        solar = earth_masses(SOLAR_SYSTEM_LOG_NSM)
        self.assertAlmostEqual(solar, 447.1, delta=5.0)
        self.assertGreater(solar, earth_masses(UPPER_BOUNDARY_LOG_NSM))
        # But only just: within 20% of the boundary mass.
        self.assertLess(solar / earth_masses(UPPER_BOUNDARY_LOG_NSM), 1.2)

    def test_uncertain_middle_spans_a_wide_mass_factor(self):
        factor = 10.0 ** (UPPER_BOUNDARY_LOG_NSM - LOWER_BOUNDARY_LOG_NSM)
        self.assertAlmostEqual(factor, 4.73, delta=0.05)

    def test_reported_valley_is_deep_against_both_peaks(self):
        left_ratio, right_ratio = valley_peak_ratios()
        self.assertAlmostEqual(left_ratio, 0.088, delta=0.002)
        self.assertAlmostEqual(right_ratio, 0.40, delta=0.01)
        # Crude no-dip expectation ~43 in the valley bin vs 8 seen:
        # a deficit of more than 5 Poisson sigmas on that crude model.
        expected = no_dip_expectation()
        self.assertAlmostEqual(expected, 42.7, delta=0.2)
        self.assertGreater((expected - VALLEY) / math.sqrt(expected), 5.0)

    def test_family_split_counts_and_sampling_errors(self):
        counts, errors = family_counts_and_errors()
        self.assertEqual(sum(counts), N_SYSTEMS)
        self.assertEqual(counts, [744, 234, 85])
        # At n = 1,063 the percentages carry ~1-1.4 point errors;
        # the 70/22 split is far outside sampling noise of itself.
        self.assertTrue(all(0.005 < e < 0.02 for e in errors))

    def test_dip_statistic_separates_synthetic_shapes(self):
        bimodal_ratio, unimodal_ratio = synthetic_valley_ratios()
        self.assertLess(bimodal_ratio, 0.65)
        self.assertGreater(unimodal_ratio, bimodal_ratio + 0.2)

    def test_metallicity_peak_in_linear_units(self):
        self.assertAlmostEqual(10.0 ** METALLICITY_PEAK_DEX, 1.585,
                               delta=0.005)  # note: roughly 1.5x solar


if __name__ == "__main__":
    unittest.main()
