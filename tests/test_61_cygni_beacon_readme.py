"""Worked experiment for research/61-cygni-beacon/README.md.

What this computes
------------------
Checks the quantitative claims in the 61 Cygni simulated-beacon
README against its own stated inputs and against the three sibling
files fetched with it (beacon_61cyg_report.pdf,
beacon_61cyg_timeseries.csv, beacon_61cyg_sonified.wav).  Files are
read repo-layout first (../research/61-cygni-beacon/... relative to
this test file, i.e. tests/ at the repo root) with fallback to the
fetched copies under ../sources/61-cygni-beacon/ preserving
repo-relative paths.  The directory listing fetched 2026-12-16 held
exactly those four files (README 2049 B, PDF 3388 B, CSV 13579 B,
WAV 640044 B); no generating code is in the directory, so every
core is reimplemented here in stdlib only and no repo code is run.

Recomputed from stated inputs: pc<->ly distance, received flux
density from EIRP = 3e10 W at 3.496 pc, the radiometer detection
floor and post-integration SNR for SEFD = 10 Jy over 300 s in 1 Hz,
orbital velocity from a = 0.39 AU and the 108-day period, maximum
orbital Doppler drift from centripetal acceleration, the 300 s
frequency sweep, the CSV's 300 one-second cells (frequency step,
span, excess-power-sigma statistics and stacked SNR), the PDF's
printed numbers (text extracted with stdlib ASCII85+Flate), and
the WAV's format, 1 s on/off gating, and drifting carrier (own
radix-2 FFT).

What this does NOT show
-----------------------
Anything about a real signal from 61 Cygni: the README itself
labels this a SIMULATION of a hypothetical beacon, and these tests
only check internal arithmetic.  The planet, its 0.39 AU orbit,
tidal locking, the GBT-class SEFD, and the Breakthrough Listen
floor are taken as stated, not verified against external data.
The linked docs/61-cygni-thermodynamic-horizon.md was outside the
fetched directory and is not checked.  Where a printed number does
not reproduce from the stated inputs (coherent-sim SNR 140, the
CSV sigma level, Kardashev K = 0.50, 37 channels), the true value
is asserted and the gap is flagged in a FLAG comment, never
absorbed into a tolerance.
"""

import base64
import csv
import io
import math
import re
import statistics
import unittest
import wave
import zlib
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first: this file in <repo>/tests/, note in
# <repo>/research/61-cygni-beacon/.  Sandbox fallback: fetched
# copies under ../sources/61-cygni-beacon/ with the same
# repo-relative paths.
_CANDIDATE_ROOTS = [_HERE.parent,
                    _HERE.parent / "sources" / "61-cygni-beacon"]
DIR_REL = Path("research") / "61-cygni-beacon"

# Directory listing fetched 2026-12-16 (name -> size in bytes).
FETCHED_FILES = {
    "README.md": 2049,
    "beacon_61cyg_report.pdf": 3388,
    "beacon_61cyg_sonified.wav": 640044,
    "beacon_61cyg_timeseries.csv": 13579,
}

# Stated inputs (README Scenario / Key numbers).
DIST_PC = 3.496
EIRP_W = 3e10
FREQ_HZ = 1420.405751e6
BW_HZ = 1.0
SEFD_JY = 10.0
T_INT_S = 300.0
A_AU = 0.39
PERIOD_D = 108.0

# Physical constants (SI, exact/standard values).
C = 299792458.0
PC_M = 3.0856775814913673e16
LY_M = 9460730472580800.0
AU_M = 149597870700.0
JY = 1e-26  # W m^-2 Hz^-1
G = 6.67430e-11
MSUN_KG = 1.98847e30


def load_bytes(name):
    rel = DIR_REL / name
    for root in _CANDIDATE_ROOTS:
        path = root / rel
        if path.is_file():
            return path.read_bytes()
    raise FileNotFoundError(
        "%s not found under: %s"
        % (rel, ", ".join(str(r) for r in _CANDIDATE_ROOTS)))


def pdf_text(data):
    """Extract Tj strings from the ReportLab PDF (ASCII85+Flate)."""
    out = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", data, re.S):
        try:
            content = zlib.decompress(
                base64.a85decode(m.group(1).strip(), adobe=True))
        except Exception:
            continue
        for s in re.findall(rb"\((?:\\.|[^()\\])*\)\s*Tj", content):
            text = s[1:s.rindex(b")")]
            text = text.replace(b"\\(", b"(").replace(b"\\)", b")")
            out.append(text.decode("latin-1"))
    return "\n".join(out)


def fft_peak_freq(samples, sample_rate, f_lo=500.0, f_hi=1100.0):
    """Dominant frequency in [f_lo, f_hi] via an own radix-2 FFT."""
    n = 1
    while n < len(samples):
        n *= 2
    x = [complex(v * (0.5 - 0.5 * math.cos(
        2 * math.pi * i / (len(samples) - 1))), 0.0)
        for i, v in enumerate(samples)] + [0j] * (n - len(samples))
    # Bit-reversal permutation.
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j |= bit
        if i < j:
            x[i], x[j] = x[j], x[i]
    length = 2
    while length <= n:
        ang = -2 * math.pi / length
        wlen = complex(math.cos(ang), math.sin(ang))
        for i in range(0, n, length):
            w = 1 + 0j
            half = length // 2
            for k in range(half):
                u = x[i + k]
                v = x[i + k + half] * w
                x[i + k] = u + v
                x[i + k + half] = u - v
                w *= wlen
        length *= 2
    lo = int(f_lo * n / sample_rate)
    hi = int(f_hi * n / sample_rate)
    best = max(range(lo, hi + 1), key=lambda i: abs(x[i]))
    return best * sample_rate / n


class Test61CygniBeaconReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_bytes("README.md").decode("utf-8")
        cls.pdf = pdf_text(load_bytes("beacon_61cyg_report.pdf"))
        rows = list(csv.DictReader(io.StringIO(
            load_bytes("beacon_61cyg_timeseries.csv").decode("utf-8"))))
        cls.rows = rows
        cls.t = [float(r["t_s"]) for r in rows]
        cls.freq_mhz = [float(r["peak_freq_MHz"]) for r in rows]
        cls.offset = [float(r["freq_offset_Hz"]) for r in rows]
        cls.sigma = [float(r["excess_power_sigma"]) for r in rows]

    # -- framing / schema guards ----------------------------------------

    def test_simulation_disclaimer_and_scenario(self):
        self.assertIn("Status: SIMULATION", self.readme)
        self.assertIn("not a detection of any signal from 61 Cygni",
                      self.readme)
        self.assertIn("0.39 AU", self.readme)
        self.assertIn("1420.405751 MHz", self.readme)
        self.assertIn("EIRP = 3e10 W", self.readme)
        self.assertIn("SEFD 10 Jy", self.readme)
        self.assertIn("300 s integration", self.readme)
        # The linked horizon doc is outside the fetched directory;
        # only the link's presence is guarded, not its contents.
        self.assertIn("docs/61-cygni-thermodynamic-horizon.md",
                      self.readme)

    def test_fetched_file_sizes(self):
        for name, size in FETCHED_FILES.items():
            self.assertEqual(len(load_bytes(name)), size, name)
            if name != "README.md":
                self.assertIn("`%s`" % name, self.readme)
        # FLAG (reproducibility gap): no generating code, seed, or
        # method for the CSV/WAV/coherent sim is in the directory
        # or the README, so those artifacts can be checked for
        # consistency but not regenerated.
        self.assertNotIn("seed", self.readme.lower())
        self.assertNotIn(".py", self.readme)

    # -- link budget -----------------------------------------------------

    def test_distance_pc_to_ly(self):
        self.assertIn("3.496 pc / 11.4 ly", self.readme)
        ly = DIST_PC * PC_M / LY_M
        self.assertAlmostEqual(ly, 11.402427, places=6)
        self.assertAlmostEqual(ly, 11.4, places=1)  # as printed

    def test_hydrogen_line_wavelength(self):
        # 1420.405751 MHz really is the ~21 cm line.
        lam_cm = C / FREQ_HZ * 100
        self.assertAlmostEqual(lam_cm, 21.106114, places=6)

    def test_received_flux_density(self):
        # S = EIRP / (4 pi d^2), spread over the 1 Hz beacon width.
        d = DIST_PC * PC_M
        flux_jy = EIRP_W / (4 * math.pi * d * d) / BW_HZ / JY
        self.assertAlmostEqual(flux_jy, 20.514808, places=6)
        self.assertIn("20.5 Jy in 1 Hz", self.readme)
        self.assertAlmostEqual(flux_jy, 20.5, places=1)

    def test_detection_floor_needs_two_polarisations(self):
        self.assertIn("~4.1 Jy", self.readme)
        # Radiometer: sigma = SEFD / sqrt(n_pol * BW * t).
        # The printed 4.1 Jy floor reproduces ONLY for dual
        # polarisation (n_pol = 2), which the README never states.
        floor2 = 10 * SEFD_JY / math.sqrt(2 * BW_HZ * T_INT_S)
        self.assertAlmostEqual(floor2, 4.082483, places=6)
        self.assertAlmostEqual(floor2, 4.1, places=1)
        # FLAG (unstated assumption): single-polarisation would
        # give a 5.77 Jy floor and SNR 35.5, not 4.1 Jy / 50.
        floor1 = 10 * SEFD_JY / math.sqrt(1 * BW_HZ * T_INT_S)
        self.assertAlmostEqual(floor1, 5.773503, places=6)
        self.assertNotIn("polaris", self.readme.lower())
        self.assertNotIn("polariz", self.readme.lower())

    def test_post_integration_snr_and_five_times_floor(self):
        snr = 20.5 / (SEFD_JY / math.sqrt(2 * BW_HZ * T_INT_S))
        self.assertAlmostEqual(snr, 50.214540, places=6)
        self.assertIn("Post-integration SNR | 50", self.readme)
        self.assertAlmostEqual(20.5 / 4.1, 5.0, places=9)
        self.assertIn("five times the GBT 10-sigma floor",
                      self.readme)
        # Wording tension, noted not resolved: the Scenario calls
        # this EIRP "near the ... detection floor" while the same
        # numbers put it 5x above the 10-sigma floor (SNR 50).
        self.assertIn("near the Breakthrough Listen GBT detection "
                      "floor", self.readme)

    def test_coherent_sim_snr_140_does_not_reproduce(self):
        self.assertIn("coherent sim mean 140", self.readme)
        # FLAG (non-reproducing claim): 140 is 2.8x the README's
        # own link-budget SNR of 50, with no method, code, or
        # definition of "coherent" given.  Nothing in the stated
        # inputs yields it: it would need e.g. flux 57.2 Jy
        # (EIRP 8.4e10 W) or SEFD 3.6 Jy at the stated flux, or
        # 2352 s of integration instead of 300 s.  The CSV stack
        # (next tests) gives 71.9 -- neither 50 nor 140.
        self.assertAlmostEqual(140 / 50, 2.8, places=9)
        sigma_jy = SEFD_JY / math.sqrt(2 * BW_HZ * T_INT_S)
        self.assertAlmostEqual(140 * sigma_jy, 57.1548, places=4)
        self.assertAlmostEqual(T_INT_S * (140 / 50) ** 2, 2352.0,
                               places=9)
        self.assertIn("conservative model margin", self.pdf)

    def test_kardashev_k_does_not_reproduce(self):
        self.assertIn("Kardashev K≈0.5", self.readme)
        self.assertIn("Kardashev K = 0.50", self.pdf)
        # FLAG (non-reproducing claim): on the standard Sagan
        # interpolation K = (log10 P - 6)/10, even crediting the
        # full EIRP as total power gives K = 0.448, not 0.50;
        # K = 0.50 needs P = 1e11 W, 3.33x the stated EIRP.  And
        # EIRP is not total power -- with any antenna gain the
        # transmitter power, hence K, is lower still.  K is
        # underdetermined by the stated inputs.
        k = (math.log10(EIRP_W) - 6) / 10
        self.assertAlmostEqual(k, 0.447712, places=6)
        self.assertAlmostEqual(10 ** (10 * 0.5 + 6), 1e11, places=0)
        self.assertAlmostEqual(1e11 / EIRP_W, 3.333333, places=6)

    # -- orbit / Doppler --------------------------------------------------

    def test_orbital_velocity_from_a_and_period(self):
        self.assertIn("39.3 km/s", self.readme)
        self.assertIn("108-day orbit", self.readme)
        v = 2 * math.pi * A_AU * AU_M / (PERIOD_D * 86400)
        self.assertAlmostEqual(v / 1000, 39.285509, places=6)
        self.assertAlmostEqual(v / 1000, 39.3, places=1)
        # Implied stellar mass from v^2 a / G: 0.678 Msun, a
        # plausible K-dwarf mass -- a and P are mutually
        # consistent (external stellar parameters not checked).
        m = v * v * A_AU * AU_M / G / MSUN_KG
        self.assertAlmostEqual(m, 0.678469, places=6)

    def test_max_doppler_drift(self):
        v = 2 * math.pi * A_AU * AU_M / (PERIOD_D * 86400)
        accel = v * v / (A_AU * AU_M)  # centripetal, m/s^2
        self.assertAlmostEqual(accel, 0.026453, places=6)
        drift = -FREQ_HZ * accel / C
        self.assertAlmostEqual(drift, -0.125333, places=6)
        self.assertIn("0.125 Hz/s", self.readme)
        self.assertAlmostEqual(abs(drift), 0.125, places=3)

    def test_frequency_sweep_and_channel_count(self):
        self.assertIn("37.5 Hz across 37 fine channels", self.readme)
        sweep = 0.125 * T_INT_S
        self.assertAlmostEqual(sweep, 37.5, places=9)
        # FLAG (minor, as printed): at the only channel width the
        # note states (the 1 Hz beacon width), 37.5 Hz spans 37.5
        # channels, not 37; "37" is a truncation, and no fine-
        # channel width is ever defined.
        self.assertAlmostEqual(sweep / BW_HZ, 37.5, places=9)
        self.assertNotIn("channel width", self.readme.lower())

    def test_drift_is_maximum_not_steady(self):
        # FLAG (interpretation overstatement): -0.125 Hz/s is the
        # MAXIMUM line-of-sight drift (edge-on orbit, planet at
        # conjunction).  Over the 108-day orbit the drift varies
        # sinusoidally and reverses sign for half the period, so
        # "a steady -0.125 Hz/s drift ... repeating identically
        # each period" holds only for a 300 s window near the
        # same phase each period, not throughout.  Inclination is
        # never stated; any tilt scales the drift by sin(i).
        self.assertIn("steady", self.readme)
        max_drift = 0.125333
        for phase_deg, expect in ((0, -max_drift), (90, 0.0),
                                  (180, max_drift), (270, 0.0)):
            drift = -max_drift * math.cos(math.radians(phase_deg))
            self.assertAlmostEqual(drift, expect, places=6)
        # At quadrature the drift vanishes but the Doppler OFFSET
        # is maximal: +-186 kHz, which the CSV never shows (it
        # starts exactly at rest frequency -- consistent only
        # with the conjunction phase).
        v = 2 * math.pi * A_AU * AU_M / (PERIOD_D * 86400)
        self.assertAlmostEqual(FREQ_HZ * v / C / 1000, 186.133313,
                               places=6)
        self.assertNotIn("inclination", self.readme.lower())

    def test_tidal_locking_rotation_contribution(self):
        # Rotation period = orbital period if tidally locked.
        # Planet radius is unstated; for an Earth-radius planet
        # (illustrative only) equatorial speed is 4.29 m/s and
        # the rotational-acceleration drift is 1.4e-5 Hz/s,
        # ~10000x below the orbital drift -- "almost nothing"
        # is fair, but it rests on an unstated radius.
        r_earth = 6371000.0
        v_rot = 2 * math.pi * r_earth / (PERIOD_D * 86400)
        self.assertAlmostEqual(v_rot, 4.289928, places=6)
        drift_rot = FREQ_HZ * (v_rot ** 2 / r_earth) / C
        self.assertAlmostEqual(drift_rot, 1.368624e-05, places=11)
        self.assertLess(drift_rot, 0.125333 / 1000)
        self.assertNotIn("radius", self.readme.lower())

    # -- CSV timeseries ---------------------------------------------------

    def test_csv_schema(self):
        self.assertIn("300 one-second cells", self.readme)
        self.assertEqual(len(self.rows), 300)
        self.assertEqual(self.t, [float(i) for i in range(300)])
        self.assertEqual(list(self.rows[0].keys()),
                         ["t_s", "freq_offset_Hz", "peak_freq_MHz",
                          "excess_power_sigma"])

    def test_csv_frequency_step_and_span(self):
        steps = [(self.freq_mhz[i + 1] - self.freq_mhz[i]) * 1e6
                 for i in range(299)]
        mean_step = statistics.fmean(steps)
        # Per-second step matches the drift claim closely...
        self.assertAlmostEqual(mean_step, -0.125083, places=6)
        self.assertLess(max(steps) - min(steps), 1e-6)
        # ...but the 300 cells t=0..299 span 299 intervals:
        # -37.400 Hz end to end, not the -37.5 Hz sweep (which
        # needs the full 300 s / 300 intervals: -37.525 Hz at
        # the CSV's own step).  Minor off-by-one in span terms.
        span = (self.freq_mhz[-1] - self.freq_mhz[0]) * 1e6
        self.assertAlmostEqual(span, -37.399796, places=6)
        self.assertAlmostEqual(mean_step * 300, -37.524879, places=6)
        self.assertAlmostEqual(self.freq_mhz[0], 1420.405751,
                               places=9)

    def test_csv_offset_column_mislabelled(self):
        # FLAG (schema defect): freq_offset_Hz is byte-for-byte
        # the peak_freq_MHz column -- absolute MHz values, not a
        # Hz offset.  A true offset column would run 0 to
        # -37.400 Hz.  Any consumer trusting the header gets
        # values ~1.42e9 times too large in the wrong quantity.
        self.assertEqual(self.offset, self.freq_mhz)
        true_offsets = [(f - self.freq_mhz[0]) * 1e6
                        for f in self.freq_mhz]
        self.assertAlmostEqual(true_offsets[0], 0.0, places=9)
        self.assertAlmostEqual(true_offsets[-1], -37.399796, places=6)

    def test_csv_sigma_statistics(self):
        self.assertAlmostEqual(statistics.fmean(self.sigma), 4.153,
                               places=9)
        self.assertAlmostEqual(statistics.median(self.sigma), 4.2,
                               places=9)
        self.assertAlmostEqual(statistics.pstdev(self.sigma),
                               0.514481, places=6)
        self.assertEqual(min(self.sigma), -0.1)
        self.assertEqual(max(self.sigma), 5.3)
        # Only five cells below 2 sigma, all in the first six
        # seconds (a ramp-in, plus t=5 at 1.6); one cell above 5.
        below = [(int(self.t[i]), s) for i, s in enumerate(self.sigma)
                 if s < 2]
        self.assertEqual(below, [(0, -0.1), (1, 0.5), (2, 0.9),
                                 (3, 1.9), (5, 1.6)])
        above = [(int(self.t[i]), s) for i, s in enumerate(self.sigma)
                 if s > 5]
        self.assertEqual(above, [(111, 5.3)])
        # All values carry exactly one decimal place.
        for r in self.rows:
            self.assertRegex(r["excess_power_sigma"], r"^-?\d+\.\d$")

    def test_csv_sigma_vs_link_budget(self):
        # FLAG (non-reproducing claim): per 1 s, 1 Hz cell the
        # link budget predicts excess sigma = 20.5 / (10/sqrt(2))
        # = 2.90 (dual-pol, as the floor requires).  The CSV
        # mean is 4.153 -- 1.43x higher, implying 29.4 Jy
        # received (EIRP 4.3e10 W) or SEFD 7.0 Jy.  Stacked,
        # sum(sigma)/sqrt(300) = 71.9, matching neither the
        # printed SNR 50 nor the coherent-sim 140.  The three
        # SNR figures in the note are mutually inconsistent.
        per_cell = 20.5 / (SEFD_JY / math.sqrt(2 * BW_HZ * 1.0))
        self.assertAlmostEqual(per_cell, 2.899138, places=6)
        mean_sigma = statistics.fmean(self.sigma)
        self.assertAlmostEqual(mean_sigma / per_cell, 1.432495,
                               places=6)
        self.assertAlmostEqual(mean_sigma * SEFD_JY / math.sqrt(2),
                               29.366145, places=6)
        stacked = sum(self.sigma) / math.sqrt(300)
        self.assertAlmostEqual(stacked, 71.932070, places=6)
        self.assertGreater(abs(stacked - 50), 20)
        self.assertGreater(abs(stacked - 140), 60)

    # -- PDF report --------------------------------------------------------

    def test_pdf_matches_readme_numbers(self):
        for token in ("3.496 pc / 11.4 ly", "1420.405751 MHz",
                      "3e10 W", "20.5 Jy in 1 Hz", "~4.1 Jy",
                      "39.3 km/s", "-0.125 Hz/s", "-37.5 Hz",
                      "37 fine channels", "140"):
            self.assertIn(token, self.pdf)
        self.assertIn("Simulated Targeted Beacon from 61 Cygni",
                      self.pdf)
        self.assertIn("detection = rock-solid", self.pdf)
        # The WAV recipe (880 Hz carrier, drift x60, gating) is
        # stated only in the PDF; the README just says "Sonified
        # beacon signal".
        self.assertIn("880 Hz carrier, drift scaled x60", self.pdf)
        self.assertIn("1s-on/1s-off beacon gating", self.pdf)
        self.assertNotIn("880", self.readme)

    # -- WAV sonification ---------------------------------------------------

    def _wav_samples(self):
        data = load_bytes("beacon_61cyg_sonified.wav")
        with wave.open(io.BytesIO(data)) as w:
            params = (w.getnchannels(), w.getsampwidth(),
                      w.getframerate(), w.getnframes())
            frames = w.readframes(w.getnframes())
        samples = [int.from_bytes(frames[i:i + 2], "little",
                                  signed=True) / 32768.0
                   for i in range(0, len(frames), 2)]
        return params, samples

    def test_wav_format(self):
        (channels, width, rate, nframes), samples = self._wav_samples()
        self.assertEqual((channels, width, rate), (1, 2, 16000))
        self.assertEqual(nframes, 320000)
        self.assertAlmostEqual(nframes / rate, 20.0, places=9)
        self.assertEqual(len(samples), 320000)
        self.assertLessEqual(max(abs(s) for s in samples), 0.61)

    def test_wav_gating(self):
        # 1 s on / 1 s off: even seconds carry tone+noise
        # (RMS ~0.214), odd seconds noise only (RMS ~0.080).
        _, samples = self._wav_samples()
        rate = 16000
        for sec in range(20):
            seg = samples[sec * rate:(sec + 1) * rate]
            rms = math.sqrt(statistics.fmean([s * s for s in seg]))
            if sec % 2 == 0:
                self.assertGreater(rms, 0.20, "sec %d" % sec)
                self.assertLess(rms, 0.22, "sec %d" % sec)
            else:
                self.assertGreater(rms, 0.07, "sec %d" % sec)
                self.assertLess(rms, 0.09, "sec %d" % sec)

    def test_wav_carrier_drift_scaled_x60(self):
        # PDF recipe: 880 Hz carrier, drift scaled x60, i.e.
        # -0.125 * 60 = -7.5 Hz/s.  FFT peak of each on-second
        # (centre of that second) must step down 15 Hz per
        # on-second (2 s apart), starting near 880 - 3.75.
        _, samples = self._wav_samples()
        rate = 16000
        peaks = []
        for sec in range(0, 20, 2):
            seg = samples[sec * rate:(sec + 1) * rate]
            peaks.append(fft_peak_freq(seg, rate))
        self.assertAlmostEqual(peaks[0], 876.0, delta=2.0)
        self.assertAlmostEqual(peaks[-1], 741.0, delta=2.0)
        steps = [peaks[i + 1] - peaks[i] for i in range(len(peaks) - 1)]
        for step in steps:
            self.assertAlmostEqual(step, -15.0, delta=2.0)
        # Slope over the 18 s between first and last on-second
        # centres: -7.5 Hz/s, the x60-scaled orbital drift.
        slope = (peaks[-1] - peaks[0]) / 18.0
        self.assertAlmostEqual(slope, -7.5, delta=0.2)
        self.assertAlmostEqual(-0.125 * 60, -7.5, places=9)


if __name__ == "__main__":
    unittest.main()
