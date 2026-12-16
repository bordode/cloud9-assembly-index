"""Worked experiment for research/fermi-paradox-toolkit/README.md.

What this computes
------------------
The README makes four kinds of checkable claim, and this test checks
each against the fetched sources in
../sources/fermi-paradox-toolkit/ (repo-layout fallback below):

1. Sandbox table: A_c = 0.84 / 0.67 / 0.48 / 0.31 against a >= 0.60
   pass threshold, "2 passed, 2 quarantined as fiction", collection
   mean 0.575.  Checked arithmetically and cross-checked against
   c9_collection_manifest_2026_0820.json and
   c9_audit_2026_0820_fermi_void.json.
2. Planck H1 mock test: null p=0.593, no false positives, injected
   signal not detected.  Checked against planck_h1_result.json
   (stored values only; the Monte Carlo itself is not rerun -- no
   code for it is in the folder).
3. Sonic Synthesis H/T/D/A pipeline (c9_sonic_synthesis_v1.py):
   README says "15-second synthetic test signal with 5 injected
   pulses, detected 3/5 (density coherence = 1.000, Fermi Score =
   0.457)".  The script's cores are reimplemented here (heartbeat
   envelope, spectral-flux pivot detection via a numpy STFT,
   density-stack cosine coherence, time-flip correlation, Fermi
   score weighting) and exercised on the script's own seeded demo
   signal and on constructed signals.
4. ASKAP J1935+2148 update: 83% state classification, Pulse 6 the
   only error, Kendall tau -0.701 true / -0.602 recovered, bright
   pulses cross-band coherent vs weak/quiet near zero.  Checked
   against j1935_discovery.json and j1935_enhanced_v2_2.json
   (stored per-pulse labels/SNRs/matrices; no v2.2 code is in the
   folder, only the v1 script, which has no Stokes/Kendall code).

What this does NOT show
-----------------------
Anything about SETI, the Fermi paradox, ASKAP sources, or the CMB.
The A_c scores are stored judgements, not quantities recomputed
here; the Planck test is a mock on a simplified grid (README says
so); the J1935 numbers come from stored JSON whose own manifest
entry calls the target a "RECONSTRUCTED/SYNTHETIC TARGET
REPRESENTATION; OBSERVATIONAL VALIDATION PENDING" -- which sits
awkwardly next to the README's "validated on real target" /
"recovered purely from amplitude and temporal density profiling"
wording (FLAGged below, true stored values asserted).  Likewise
the README's 15 s / 5-pulse / 3-detected / Fermi 0.457 result has
no stored data file and does not match the committed script's
demo (10 s, 4 pulses, seed 42); reimplementing the detector core
on that demo finds only 1 pivot above the 0.85 normalised-flux
threshold, and the headline "density coherence = 1.000" turns out
to be near-automatic: the coherence is a per-band cosine of
[rms, crest] vectors, and crest >> rms, so even random density
stacks score > 0.999.  Coherence 1.000 therefore evidences almost
nothing about non-random coordination.  Further script problems
FLAGged in-line: the advertised --input/--output CLI is ignored
(__main__ always runs the demo and writes sonic_analysis_demo.json),
d_bands=8 yields 7 bands, the heartbeat envelope repeats every
728 ms not the 833 ms implied by 72 BPM, flip_correlate correlates
each segment with its own reversal rather than the mirrored segment
(a globally palindromic signal scores ~0.17, not ~1), align_signal rolls the
signal so pivot samples are not in original-signal coordinates,
and TaaClickPivot.detect divides by max(flux) with no zero guard
(silence -> NaN flux).  Non-reproducing claims are asserted at
their true values with FLAG comments, never silently fixed.
"""

import json
import math
import unittest
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_SRC_DIRS = [
    _HERE.parent / "sources" / "fermi-paradox-toolkit",
    _HERE.parent / "research" / "fermi-paradox-toolkit",
    _HERE,
]

SR = 44100


def load_json(name):
    for directory in _SRC_DIRS:
        path = directory / name
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    return None


def have(*names):
    return all(load_json(n) is not None for n in names)


# --- Reimplemented cores of c9_sonic_synthesis_v1.py -----------------
# Same formulas/constants as the repo script; numpy FFT replaces
# scipy STFT/butter filters (density stacks are fed in directly
# where the coherence formula is what is being tested).

def heartbeat_envelope(duration_sec, sr=SR, syllable_ms=280.0):
    """CantoneseHeartbeat.generate_envelope, verbatim logic."""
    syllable = int(syllable_ms / 1000.0 * sr)
    total = int(duration_sec * sr)
    envelope = np.zeros(total)
    short = int(syllable * 0.6)
    long = int(syllable * 1.4)
    gap = int(syllable * 0.3)
    pattern = [short, gap, long, gap]
    pos = 0
    while pos < total:
        for i, dur in enumerate(pattern):
            if i % 2 == 0 and pos + dur < total:
                envelope[pos:pos + dur] = np.exp(
                    -0.5 * ((np.arange(dur) - dur // 2) / (dur / 4)) ** 2)
            pos += dur
    return envelope, pattern


def spectral_flux_pivots(audio, sr=SR, threshold=0.85):
    """TaaClickPivot.detect core: positive spectral flux, normalised
    by its max, peaks >= threshold, min separation 50 ms.
    Returns pivot times in seconds.  (scipy find_peaks replaced by
    an equivalent local-maximum scan.)"""
    hop, n_fft = 512, 2048
    window = np.hanning(n_fft)
    padded = np.pad(audio, n_fft // 2)
    frames = [np.abs(np.fft.rfft(padded[s:s + n_fft] * window))
              for s in range(0, len(padded) - n_fft + 1, hop)]
    stft = np.array(frames).T
    flux = np.maximum(0, np.diff(stft, axis=1)).sum(axis=0)
    flux_norm = flux / np.max(flux)  # script has no zero guard
    min_dist = int(0.05 * sr / hop)
    peaks = []
    for i in range(1, len(flux_norm) - 1):
        if (flux_norm[i] >= threshold and flux_norm[i] >= flux_norm[i - 1]
                and flux_norm[i] >= flux_norm[i + 1]):
            if not peaks or i - peaks[-1] >= min_dist:
                peaks.append(i)
            elif flux_norm[i] > flux_norm[peaks[-1]]:
                peaks[-1] = i
    return [p * hop / sr for p in peaks]


def coherence_score(density_a, density_b):
    """UbykhVerticalDensity.coherence_score, verbatim formula."""
    keys = sorted(density_a.keys())
    vec_a = np.array([[density_a[k]["rms"], density_a[k]["crest"]]
                      for k in keys], dtype=float)
    vec_b = np.array([[density_b[k]["rms"], density_b[k]["crest"]]
                      for k in keys], dtype=float)
    dot = np.sum(vec_a * vec_b, axis=1)
    norm = (np.linalg.norm(vec_a, axis=1)
            * np.linalg.norm(vec_b, axis=1) + 1e-10)
    return float(np.mean(dot / norm))


def flip_correlate(audio, sr=SR, window_ms=500.0):
    """AymaraTemporalFlip.flip_correlate, verbatim logic."""
    reversed_audio = audio[::-1]
    window = int(window_ms / 1000.0 * sr)
    correlations = []
    for i in range(0, len(audio) - window, window // 2):
        seg = audio[i:i + window]
        rev = reversed_audio[len(audio) - i - window:len(audio) - i]
        if len(seg) == len(rev):
            corr = np.corrcoef(seg, rev)[0, 1]
            correlations.append(0.0 if np.isnan(corr) else corr)
    return float(np.mean(correlations))


def fermi_score(n_pivots, coherence, flip_corr, flip_cons):
    """FermiVoidAnalyzer._compute_fermi_score, verbatim weights."""
    pivot_score = min(n_pivots / 50.0, 1.0)
    flip_interest = 1.0 - abs(flip_corr - 0.5) * 2.0
    return float(0.3 * pivot_score + 0.3 * coherence
                 + 0.2 * flip_interest + 0.2 * flip_cons)


def demo_signal(duration=10.0, pulse_times=(2.1, 4.3, 6.5, 8.2), seed=42):
    """The script __main__ demo signal, verbatim construction
    (pink-ish noise, seed 42, 880 Hz decaying pulses)."""
    np.random.seed(seed)
    noise = np.random.randn(int(duration * SR))
    freqs = np.fft.rfftfreq(len(noise), 1 / SR)
    fft = np.fft.rfft(noise)
    fft[1:] *= 1.0 / np.sqrt(freqs[1:] + 1e-10)
    void = np.fft.irfft(fft, n=len(noise))
    void = void / np.max(np.abs(void)) * 0.3
    for t in pulse_times:
        idx = int(t * SR)
        if idx + 1000 < len(void):
            void[idx:idx + 1000] += (
                np.sin(2 * np.pi * 880 * np.arange(1000) / SR)
                * np.exp(-np.arange(1000) / 200) * 0.5)
    return void


# --- 1. Sandbox table ------------------------------------------------

class TestSandboxTable(unittest.TestCase):
    SCORES = {"ASTRO-006": 0.84, "ENG-009": 0.67,
              "MATH-008": 0.48, "ASTRO-007": 0.31}

    def test_mean_and_threshold_split(self):
        values = list(self.SCORES.values())
        self.assertAlmostEqual(sum(values) / len(values), 0.575, places=12)
        passed = [k for k, v in self.SCORES.items() if v >= 0.60]
        fiction = [k for k, v in self.SCORES.items() if v < 0.60]
        self.assertEqual(sorted(passed), ["ASTRO-006", "ENG-009"])
        self.assertEqual(sorted(fiction), ["ASTRO-007", "MATH-008"])

    @unittest.skipUnless(
        have("c9_collection_manifest_2026_0820.json",
             "c9_audit_2026_0820_fermi_void.json"),
        "manifest/audit JSON not present")
    def test_manifest_and_audit_agree_with_readme_table(self):
        manifest = load_json("c9_collection_manifest_2026_0820.json")
        audit = load_json("c9_audit_2026_0820_fermi_void.json")
        by_id = {}
        for entry in manifest["entries"][:4]:
            code = entry["entry_id"].replace("C9-2026-", "").replace(
                "-FICTION", "")
            by_id[code] = entry
        for code, score in self.SCORES.items():
            self.assertAlmostEqual(by_id[code]["assembly_index"], score)
            self.assertEqual(by_id[code]["sandbox_pass"], score >= 0.60)
        stats = manifest["collection_stats"]
        self.assertAlmostEqual(
            stats["original_four_entry_mean_assembly_index"], 0.575)
        self.assertEqual(stats["original_four_entry_pass_count"], 2)
        self.assertEqual(stats["original_four_entry_fiction_count"], 2)
        audit_scores = {}
        for entry in audit["entries"]:
            if "assembly_index" in entry:
                code = entry["entry_id"].replace("C9-2026-", "")
                audit_scores[code] = entry["assembly_index"]
        for code, score in self.SCORES.items():
            self.assertAlmostEqual(audit_scores[code], score)


# --- 2. Planck H1 mock ----------------------------------------------

@unittest.skipUnless(have("planck_h1_result.json"),
                     "planck_h1_result.json not present")
class TestPlanckH1(unittest.TestCase):
    def test_stored_values_match_readme(self):
        data = load_json("planck_h1_result.json")
        self.assertAlmostEqual(data["p_value_null"], 0.593, places=12)
        self.assertTrue(data["false_positive_control"])
        self.assertFalse(data["detection"])  # injection not detected
        self.assertAlmostEqual(data["p_value_signal"], 0.861, places=12)
        self.assertEqual(data["n_monte_carlo"], 1000)
        # Both deviations sit below the 99.9% MC threshold, which is
        # exactly why neither null nor signal is a "detection".
        self.assertLess(data["null_max_deviation"],
                        data["mc_threshold_99_9"])
        self.assertLess(data["signal_max_deviation"],
                        data["mc_threshold_99_9"])
        # FLAG (sensitivity): the injected-signal deviation is
        # *smaller* than the null deviation, so as stored this mock
        # has no demonstrated sensitivity to its own injection --
        # README is honest about this ("not detected"), but
        # "pipeline is conservative" is only half the story.
        self.assertLess(data["signal_max_deviation"],
                        data["null_max_deviation"])


# --- 3. Sonic Synthesis pipeline cores -------------------------------

class TestHeartbeat(unittest.TestCase):
    def test_envelope_shape_and_bounds(self):
        envelope, pattern = heartbeat_envelope(2.0)
        self.assertEqual(len(envelope), 2 * SR)
        self.assertGreaterEqual(float(envelope.min()), 0.0)
        self.assertLessEqual(float(envelope.max()), 1.0)
        self.assertGreater(float(envelope.max()), 0.99)  # Gaussian peaks

    def test_envelope_period_is_not_the_72_bpm_period(self):
        # FLAG: config says h_bpm=72 -> period_samples = 36750
        # (833 ms), and that number is reported in the output, but
        # the generated short-gap-long-gap pattern repeats every
        # 2.6 syllables = 728 ms.  The two heartbeat periods in the
        # same class disagree; period_samples is never used to
        # generate the envelope.
        _, pattern = heartbeat_envelope(1.0)
        pattern_ms = sum(pattern) / SR * 1000.0
        self.assertAlmostEqual(pattern_ms, 728.0, delta=1.0)
        self.assertAlmostEqual(60.0 / 72.0 * 1000.0, 833.3, delta=0.1)
        self.assertGreater(abs(pattern_ms - 833.3), 100.0)


class TestPivotDetection(unittest.TestCase):
    def test_demo_signal_yields_one_pivot_not_three_of_five(self):
        # FLAG (non-reproducing headline): README claims 15 s /
        # 5 pulses / 3 detected / Fermi 0.457, but no data file
        # stores that run and the committed demo is 10 s / 4 pulses
        # (2.1, 4.3, 6.5, 8.2 s).  Reimplementing the detector core
        # on the demo signal finds exactly 1 pivot above the 0.85
        # normalised-flux threshold (near the 8.2 s pulse): because
        # flux is normalised by its own maximum, only pulses within
        # 15% of the strongest flux peak can ever pass, so multi-
        # pulse recovery is structurally throttled by the threshold.
        pivots = spectral_flux_pivots(demo_signal())
        self.assertEqual(len(pivots), 1)
        self.assertAlmostEqual(pivots[0], 8.2, delta=0.1)

    def test_no_pulses_no_pivots_and_strong_clicks_detected(self):
        self.assertEqual(spectral_flux_pivots(demo_signal(pulse_times=())), [])
        # Two equal, loud, isolated clicks in silence: both pass,
        # showing the detector itself works when flux peaks are
        # comparable (the demo's pink-noise background is what
        # makes three of its four pulses sub-threshold).
        audio = np.zeros(3 * SR)
        for t in (0.5, 2.0):
            idx = int(t * SR)
            audio[idx:idx + 1000] += (
                np.sin(2 * np.pi * 880 * np.arange(1000) / SR)
                * np.exp(-np.arange(1000) / 200))
        pivots = spectral_flux_pivots(audio)
        self.assertEqual(len(pivots), 2)
        self.assertAlmostEqual(pivots[0], 0.5, delta=0.1)
        self.assertAlmostEqual(pivots[1], 2.0, delta=0.1)

    def test_silence_flux_is_nan_in_script_formula(self):
        # FLAG: detect() divides by max(flux) with no guard; on
        # silence that is 0/0 = NaN (find_peaks then returns no
        # peaks, so it fails silently rather than crashing).
        flux = np.zeros(10)
        with np.errstate(invalid="ignore", divide="ignore"):
            normalised = flux / np.max(flux)
        self.assertTrue(bool(np.all(np.isnan(normalised))))


class TestDensityCoherence(unittest.TestCase):
    @staticmethod
    def _stack(rng, n_bands=7):
        # rms ~0.01-0.1, crest ~3-8: the ranges the script's
        # bandpass stack produces on audio-like contexts.
        return {f"band_{i}": {"rms": float(rng.uniform(0.01, 0.1)),
                              "crest": float(rng.uniform(3.0, 8.0)),
                              "zcr": float(rng.uniform(0.0, 0.5))}
                for i in range(n_bands)}

    def test_identical_stacks_coherence_one(self):
        stack = self._stack(np.random.default_rng(1))
        self.assertAlmostEqual(coherence_score(stack, stack), 1.0, places=9)

    def test_random_stacks_also_coherence_near_one(self):
        # FLAG (headline coherence = 1.000 is near-automatic): the
        # per-band vector is [rms, crest] with crest >> rms, so all
        # vectors point in nearly the same direction and their
        # cosine is ~1 regardless of coordination.  Independent
        # random stacks score > 0.999, i.e. the README's 1.000
        # cannot distinguish structured pulses from noise stacks.
        rng = np.random.default_rng(20261216)
        for _ in range(5):
            score = coherence_score(self._stack(rng), self._stack(rng))
            self.assertGreater(score, 0.999)
            self.assertLessEqual(score, 1.0 + 1e-9)

    def test_band_count_is_seven_not_eight(self):
        # FLAG: config d_bands=8 builds 8 log-spaced edges
        # (100 Hz..10 kHz) and zips consecutive pairs, giving
        # 7 bands, not 8.
        edges = np.logspace(2, 4, 8)
        self.assertEqual(len(list(zip(edges[:-1], edges[1:]))), 7)
        self.assertAlmostEqual(float(edges[0]), 100.0)
        self.assertAlmostEqual(float(edges[-1]), 10000.0)


class TestFlipAndFermiScore(unittest.TestCase):
    def test_flip_correlate_compares_segment_with_its_own_reversal(self):
        # FLAG (script bug): flip_correlate slices the reversed
        # signal at [len-i-window : len-i], which is exactly
        # audio[i:i+window][::-1] -- each segment correlated with
        # its OWN reversal, not with the mirrored segment from the
        # other end of the signal.  So a globally time-symmetric
        # (palindromic) signal, the thing the A-operator purports
        # to detect, scores ~0.17, while a cosine whose period
        # equals the 500 ms window (locally symmetric segments)
        # scores ~1.0.  Assert the true behaviour.
        rng = np.random.default_rng(3)
        half = rng.standard_normal(SR)
        palindrome = np.concatenate([half, half[::-1]])
        self.assertLess(flip_correlate(palindrome), 0.3)
        t = np.arange(2 * SR)
        window = int(0.5 * SR)
        self.assertGreater(
            flip_correlate(np.cos(2 * np.pi * t / window)), 0.99)
        noise = rng.standard_normal(2 * SR)
        self.assertLess(abs(flip_correlate(noise)), 0.3)

    def test_fermi_score_weights_and_readme_value_plausibility(self):
        # Weights sum to 1; saturation at 50 pivots; flip_interest
        # peaks at flip_corr = 0.5.
        self.assertAlmostEqual(fermi_score(50, 1.0, 0.5, 1.0), 1.0)
        self.assertAlmostEqual(fermi_score(0, 0.0, 0.0, 0.0), 0.0)
        self.assertGreater(fermi_score(3, 1.0, 0.5, 0.0),
                           fermi_score(3, 1.0, 1.0, 0.0))
        # README's 0.457 with 3 pivots and coherence 1.000 is
        # arithmetically reachable (range 0.318..0.718 as the flip
        # terms vary) but, per the pivot test above, the 3-pivot
        # input itself does not reproduce from the committed demo,
        # and no stored run documents the flip values that would
        # pin 0.457 down.
        low = fermi_score(3, 1.0, 0.0, 0.0)
        high = fermi_score(3, 1.0, 0.5, 1.0)
        self.assertAlmostEqual(low, 0.318, places=9)
        self.assertAlmostEqual(high, 0.718, places=9)
        self.assertLess(low, 0.457)
        self.assertLess(0.457, high)


# --- 4. J1935+2148 update --------------------------------------------

@unittest.skipUnless(
    have("j1935_discovery.json", "j1935_enhanced_v2_2.json",
         "c9_collection_manifest_2026_0820.json"),
    "J1935 JSON not present")
class TestJ1935(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.discovery = load_json("j1935_discovery.json")
        cls.enhanced = load_json("j1935_enhanced_v2_2.json")
        cls.manifest = load_json("c9_collection_manifest_2026_0820.json")

    def test_accuracy_five_of_six_pulse6_only_error(self):
        for data in (self.discovery, self.enhanced):
            results = data["results"]
            self.assertEqual(len(results), 6)
            correct = [r for r in results
                       if r["true_state"] == r["detected_state"]]
            self.assertEqual(len(correct), 5)
            self.assertAlmostEqual(data["accuracy"], 5 / 6, places=12)
            self.assertAlmostEqual(data["accuracy"] * 100, 83.3, delta=0.05)
            errors = [r for r in results
                      if r["true_state"] != r["detected_state"]]
            self.assertEqual(len(errors), 1)
            self.assertEqual(errors[0]["pulse"], 6)
            self.assertEqual(errors[0]["true_state"], "QUIET")
            self.assertEqual(errors[0]["detected_state"], "WEAK")

    def test_period_and_tau_rounding(self):
        period = self.discovery["period_sec"]
        self.assertAlmostEqual(period, 3225.3, delta=0.05)   # README 3225.3s
        self.assertAlmostEqual(period / 60.0, 53.76, delta=0.01)
        self.assertAlmostEqual(self.enhanced["true_kendall_tau"],
                               -0.701, delta=0.001)
        self.assertAlmostEqual(self.enhanced["detected_kendall_tau"],
                               -0.602, delta=0.001)
        # Recovered tau is attenuated toward zero, as expected for
        # a noisy decay estimate; sign and rough magnitude survive.
        self.assertLess(abs(self.enhanced["detected_kendall_tau"]),
                        abs(self.enhanced["true_kendall_tau"]))

    def test_bright_cross_band_coherence_exceeds_weak_and_quiet(self):
        by_state = {}
        for r in self.enhanced["results"]:
            by_state.setdefault(r["true_state"], []).append(
                r["mean_cross_band_coherence"])
        bright = float(np.mean(by_state["BRIGHT"]))
        weak = float(np.mean(by_state["WEAK"]))
        quiet = float(np.mean(by_state["QUIET"]))
        self.assertGreater(bright, 5 * weak)
        self.assertGreater(bright, 5 * quiet)
        # FLAG (wording): "near-zero off-diagonal coherence" for
        # weak/quiet is relative -- stored means are ~0.02, and
        # even bright means are only ~0.12-0.14, carried largely
        # by one near-unity band pair (see matrix test).
        self.assertLess(bright, 0.15)
        self.assertGreater(weak, 0.01)

    def test_coherence_matrices_symmetric_unit_diagonal(self):
        matrices = self.enhanced["coherence_matrices"]
        self.assertEqual(len(matrices), 6)
        for matrix in matrices:
            m = np.array(matrix)
            self.assertEqual(m.shape, (5, 5))  # README: 5-band matrix
            self.assertTrue(bool(np.allclose(m, m.T, atol=1e-12)))
            self.assertTrue(bool(np.allclose(np.diag(m), 1.0)))
            self.assertTrue(bool(np.all(np.abs(m) <= 1.0 + 1e-12)))
        # Bright pulses (1, 2, 4) each have one off-diagonal pair
        # > 0.99; weak/quiet pulses (3, 5, 6) max out below 0.07.
        for idx in (0, 1, 3):
            m = np.array(matrices[idx])
            off = m[~np.eye(5, dtype=bool)]
            self.assertGreater(float(off.max()), 0.99)
        for idx in (2, 4, 5):
            m = np.array(matrices[idx])
            off = m[~np.eye(5, dtype=bool)]
            self.assertLess(float(off.max()), 0.07)

    def test_manifest_qualifies_readme_real_target_wording(self):
        # FLAG (provenance): README says the pipeline was "applied
        # to a genuine ... transient", "validated on real target",
        # accuracy "recovered purely from amplitude and temporal
        # density profiling".  The collection manifest's own J1935
        # entry says the opposite about provenance: reconstructed/
        # synthetic representation, observational validation
        # pending, date_validated null.  Assert the manifest's
        # stored qualification, which is the more careful claim.
        entry = [e for e in self.manifest["entries"]
                 if e["entry_id"] == "C9-2026-ASTRO-011"][0]
        self.assertIn("RECONSTRUCTED/SYNTHETIC", entry["status"])
        self.assertIn("OBSERVATIONAL VALIDATION PENDING", entry["status"])
        self.assertIsNone(entry["date_validated"])
        self.assertIn("does not establish 83% accuracy on raw ASKAP",
                      entry["key_finding"])


# --- 5. Cross-cutting README arithmetic ------------------------------

class TestReadmeArithmetic(unittest.TestCase):
    def test_j1832_period_minutes(self):
        # 2634 s = 43.9 min, README's "44-minute periodicity".
        self.assertAlmostEqual(2634 / 60.0, 43.9, places=9)
        self.assertAlmostEqual(2634 / 60.0, 44, delta=0.5)

    def test_audio_asset_sizes_plausible(self):
        # 15 s mono 44.1 kHz 16-bit = 1.323 MB (README: 1.3 MB);
        # 4 h at 1 kHz 16-bit mono = 28.8 MB = 27.5 MiB
        # (README: 27.5 MB -- MiB labelled MB, harmless).
        self.assertAlmostEqual(15 * 44100 * 2 / 1e6, 1.3, delta=0.05)
        self.assertAlmostEqual(4 * 3600 * 1000 * 2 / 2**20, 27.5, delta=0.1)


if __name__ == "__main__":
    unittest.main()
