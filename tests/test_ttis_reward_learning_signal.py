"""Worked experiment for Cloud-9 note 40 (temporal interference, tTIS).

What this computes
------------------
The signal physics underneath the note, numerically. Two high-frequency
carriers (illustrative 2000 Hz and 2000 + df Hz; the note does not state
carrier frequencies) are summed and sampled. Squaring the sum exposes a
cross term at the difference frequency df, and a Goertzel scan over
1-20 Hz recovers that envelope frequency from the samples alone: df = 10
Hz is found at 10 Hz, df = 5 Hz at 5 Hz. A single carrier produces no
comparable low-frequency component. The envelope modulation depth at the
overlap (both carriers equal) is full -- envelope swings between 0 and
twice the carrier amplitude -- while a point reached by only one carrier
has no low-frequency modulation at all. That is the "assembled at the
overlap" join the note describes.

What this does NOT show
-----------------------
Nothing biological. No head model, no vmPFC or ventral striatum, no
reward learning, no depression scores. Whether a 10 Hz envelope helps
where 5 Hz does not is Wang et al.'s empirical result (Science
Translational Medicine, 2026; subclinical cohort, 7-day follow-up) and
cannot be checked with signal arithmetic. This file only verifies that
the envelope mechanism the intervention relies on does what is claimed
for it: two fast carriers, one slow beat, only where they overlap.
Stdlib only, deterministic, runs in seconds.
"""

import math
import unittest

SAMPLE_RATE = 20000  # Hz
DURATION = 2.0       # seconds
CARRIER = 2000.0     # Hz, illustrative


def summed_carriers(delta_f, second_amplitude=1.0):
    """Samples of sin(2 pi f t) + A sin(2 pi (f + df) t)."""
    samples = []
    for t in range(int(SAMPLE_RATE * DURATION)):
        phase = 2 * math.pi * t / SAMPLE_RATE
        samples.append(math.sin(CARRIER * phase)
                       + second_amplitude * math.sin((CARRIER + delta_f) * phase))
    return samples


def goertzel_power(samples, frequency):
    """Power at one frequency (Goertzel), mean removed."""
    mean = sum(samples) / len(samples)
    coefficient = 2 * math.cos(2 * math.pi * frequency / SAMPLE_RATE)
    s_prev = s_prev2 = 0.0
    for x in samples:
        s = (x - mean) + coefficient * s_prev - s_prev2
        s_prev2, s_prev = s_prev, s
    return s_prev ** 2 + s_prev2 ** 2 - coefficient * s_prev * s_prev2


def envelope_peak(samples, f_min=1.0, f_max=20.0, step=0.25):
    """Strongest low frequency in the squared signal: the beat envelope."""
    squared = [x * x for x in samples]
    best_frequency, best_power = None, -1.0
    frequency = f_min
    while frequency <= f_max + 1e-9:
        power = goertzel_power(squared, frequency)
        if power > best_power:
            best_frequency, best_power = frequency, power
        frequency += step
    return best_frequency, best_power


def envelope_extremes(delta_f):
    """Max/min of the analytic envelope 2|cos(pi df t)| over the window."""
    values = [abs(2 * math.cos(math.pi * delta_f * t / SAMPLE_RATE))
              for t in range(int(SAMPLE_RATE * DURATION))]
    return max(values), min(values)


class TtisEnvelopeExperimentTests(unittest.TestCase):
    def test_ten_hz_envelope_recovered_from_samples(self):
        peak_frequency, peak_power = envelope_peak(summed_carriers(10.0))
        self.assertAlmostEqual(peak_frequency, 10.0, delta=0.25)
        self.assertGreater(peak_power, 1e6)

    def test_five_hz_envelope_recovered_from_samples(self):
        peak_frequency, peak_power = envelope_peak(summed_carriers(5.0))
        self.assertAlmostEqual(peak_frequency, 5.0, delta=0.25)
        self.assertGreater(peak_power, 1e6)

    def test_single_carrier_has_no_low_frequency_envelope(self):
        # A point reached by only one carrier: the strongest 1-20 Hz
        # component of the squared signal is negligible next to the
        # overlap case -- the slow rhythm exists only at the join.
        _, single_power = envelope_peak(
            summed_carriers(10.0, second_amplitude=0.0))
        _, overlap_power = envelope_peak(summed_carriers(10.0))
        self.assertLess(single_power, overlap_power / 1e6)

    def test_envelope_modulation_is_full_at_overlap(self):
        for delta_f in (10.0, 5.0):
            envelope_max, envelope_min = envelope_extremes(delta_f)
            self.assertAlmostEqual(envelope_max, 2.0, places=6)
            self.assertLess(envelope_min, 0.01)


if __name__ == "__main__":
    unittest.main()
