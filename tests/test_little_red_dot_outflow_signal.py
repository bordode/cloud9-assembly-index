"""Worked experiment + guards for docs/little-red-dot-outflow-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): GLIMPSED-329380 at z = 6.64 (universe ~800 Myr old),
nine hours of JWST/NIRSpec, host broad [O III]/H-alpha at FWHM
~5,350 km/s, small (unquantified) mass loading; Singha et al.'s
null over 67 little red/blue dots drawn from 80,367 NIRSpec
spectra, and their two-narrow-systems-plus-offset-broad-base
reanalysis.  Recomputes: the Gaussian sigma and half-width implied
by the FWHM and both as fractions of c; the 1+z wavelength stretch
applied to the two named lines (rest wavelengths are standard
reference values, NOT in the note -- a labelled worked toy); the
67/80,367 selection share; what a 0/67 null does and does not
exclude (rule-of-three / exact binomial upper bound -- a labelled
toy, since the note states no confidence level or detection
threshold); 800 Myr against the 1.5 Gyr window in Singha's title;
and the Apr -> Nov -> Dec 2026 chronology implied by the arXiv
IDs and the note date.  Files resolve repo-layout first
(parents[1]/docs/), then the sandbox sources/ fallback.  Stdlib
only, deterministic, no network.

What this does NOT show
-----------------------
Whether the outflow is real.  No spectrum, fit, spatial map, or
source paper is fetched here; the note gives no uncertainty on
the 5,350 km/s, no mass-loading value, no offset distance, and no
detection threshold, so none of those can be recomputed -- the
tests assert those absences plainly instead of filling them in.
The sigma, wavelength, and null-bound calculations are arithmetic
on the stated inputs (plus labelled standard constants), not
evidence for either Korber et al. or Singha et al., and no
assembly index is computed.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 HEADLINE SPEED IS A FULL WIDTH, NOT A BULK SPEED:
    5,350 km/s is the line FWHM; the corresponding Gaussian
    sigma is ~2,272 km/s and the half-width at half maximum is
    2,675 km/s.  The note's "Despite the speed" / "moves fast"
    phrasing leans on the full width, though its closing line
    ("not headline speed") partly corrects for this.
  * FLAG 2 UNQUANTIFIED LOAD-BEARING CLAIMS: "mass loading is
    small" / "not expected to significantly affect the galaxy"
    carry no value, no outflow rate, and no star-formation-rate
    denominator; the broad base is "offset" with no distance;
    the missing velocity gradient has no magnitude.  None can
    be checked from the note.
  * FLAG 3 NULL STATED WITHOUT A LIMIT: 0 detections in 67
    sources excludes (toy, 95%) only wind incidence above
    ~4.4%; the note states no upper limit, sensitivity, or
    red/blue split of the 67, so "drive no superwinds" is
    stronger than the stated numbers alone support -- the note
    does attribute it as Singha et al.'s reading.
Clean: z = 6.64 / ~800 Myr sits inside the 1.5 Gyr window,
67/80,367 arithmetic, Apr (Korber) -> Nov (Singha) -> 2026-12-01
(note) chronology, and the claim-vs-check framing (L1 lane,
contested, interpretive marking, both if-branches kept open).
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "little-red-dot-outflow-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

Z = 6.64
AGE_MYR = 800.0
EXPOSURE_H = 9.0
FWHM_KMS = 5350.0
N_SOURCES = 67
N_SPECTRA = 80367
WINDOW_GYR = 1.5
C_KMS = 299792.458          # standard constant, not in the note
FWHM_PER_SIGMA = 2.354820045  # 2*sqrt(2*ln2), Gaussian identity


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["GLIMPSED-329380", "redshift 6.64",
                  "800 million years", "nine hours",
                  "JWST/NIRSpec", "5,350 km/s", "67 little red dots",
                  "80,367 NIRSpec spectra", "1.5 billion years",
                  "10.1051/0004-6361/202660316",
                  "arXiv:2604.08687", "arXiv:2611.34743"]:
            self.assertIn(s, t)

    def test_fwhm_sigma_and_half_width(self):
        # FLAG 1: 5,350 km/s is a full width.  Sigma and HWHM are
        # the characteristic speeds; both are ~half the headline.
        sigma = FWHM_KMS / FWHM_PER_SIGMA
        self.assertAlmostEqual(sigma, 2271.94, places=2)
        self.assertEqual(FWHM_KMS / 2, 2675.0)
        self.assertLess(sigma, FWHM_KMS / 2)
        self.assertIn("full-width-at-half-maximum velocity of "
                      "about 5,350 km/s", note_text())

    def test_speeds_as_fraction_of_light(self):
        self.assertAlmostEqual(FWHM_KMS / C_KMS, 0.01785, places=5)
        sigma = FWHM_KMS / FWHM_PER_SIGMA
        self.assertAlmostEqual(sigma / C_KMS, 0.00758, places=5)
        # Even the full width is under 2% of c: "extreme" is a
        # galaxy-outflow judgement, not a relativistic one.
        self.assertLess(FWHM_KMS / C_KMS, 0.02)

    def test_redshift_stretch_worked_toy(self):
        # Worked toy: rest wavelengths are standard values, NOT
        # stated in the note.  Only the 1+z factor is the note's.
        stretch = 1 + Z
        self.assertAlmostEqual(stretch, 7.64, places=10)
        oiii_obs_um = 5007 * stretch / 10000      # Angstrom -> um
        halpha_obs_um = 6562.8 * stretch / 10000
        self.assertAlmostEqual(oiii_obs_um, 3.825, places=3)
        self.assertAlmostEqual(halpha_obs_um, 5.014, places=3)
        self.assertNotIn("5007", note_text())
        self.assertNotIn("6563", note_text())

    def test_age_inside_singha_window(self):
        # 800 Myr is within "the first 1.5 billion years", just
        # past its midpoint; 700 Myr of the window remains.
        self.assertAlmostEqual(AGE_MYR / (WINDOW_GYR * 1000),
                               0.5333, places=4)
        self.assertEqual(WINDOW_GYR * 1000 - AGE_MYR, 700.0)
        self.assertLess(AGE_MYR, WINDOW_GYR * 1000)

    def test_age_cannot_be_recomputed_from_z_alone(self):
        # No cosmology (H0, Omega_m, ...) is stated, so z=6.64 ->
        # ~800 Myr is taken on trust from the source, not derived.
        t = note_text()
        for s in ["H0", "Hubble", "Omega", "cosmolog"]:
            self.assertNotIn(s, t)

    def test_selection_share_67_of_80367(self):
        share = N_SOURCES / N_SPECTRA
        self.assertAlmostEqual(share * 100, 0.08337, places=5)
        self.assertAlmostEqual(N_SPECTRA / N_SOURCES, 1199.51,
                               places=2)
        # The note gives no red/blue split of the 67 and no
        # selection criteria, so no per-class rate follows.
        t = note_text()
        self.assertNotRegex(t, r"\d+\s+(?:little\s+)?red dots and\s+\d+")

    def test_null_0_of_67_upper_bound_toy(self):
        # FLAG 3 / worked toy: the note states no confidence
        # level.  At 95%, 0/67 excludes incidence above ~4.4%
        # (rule of three 3/67 = 4.48%; exact 1-0.05^(1/67)).
        self.assertAlmostEqual(3 / N_SOURCES * 100, 4.478, places=3)
        exact = (1 - 0.05 ** (1 / N_SOURCES)) * 100
        self.assertAlmostEqual(exact, 4.373, places=3)
        # A true 1% incidence would still yield 0/67 about half
        # the time: the null cannot carry "no superwinds" alone.
        self.assertAlmostEqual(0.99 ** N_SOURCES, 0.510, places=3)
        self.assertIn("detect no [O III] wind", note_text())

    def test_exposure_arithmetic_and_absence_of_snr(self):
        self.assertEqual(EXPOSURE_H * 3600, 32400.0)
        # Toy only: SNR scales as sqrt(t); 9 h is 3x the SNR of
        # 1 h at fixed setup.  The note states no SNR at all.
        self.assertEqual(math.sqrt(EXPOSURE_H), 3.0)
        t = note_text()
        for s in ["signal-to-noise", "SNR", "sigma detection",
                  "significance"]:
            self.assertNotIn(s, t)

    def test_chronology_from_arxiv_ids_and_note_date(self):
        # arXiv YYMM: Korber 2604 = 2026-04, Singha 2611 =
        # 2026-11; the note is dated 2026-12-01, after both, and
        # the reanalysis postdates the claim by ~7 months.
        korber = (2026, 4)
        singha = (2026, 11)
        note = (2026, 12)
        self.assertLess(korber, singha)
        self.assertLess(singha, note)
        gap_months = (singha[0] - korber[0]) * 12 + singha[1] - korber[1]
        self.assertEqual(gap_months, 7)
        self.assertIn("Research note — 2026-12-01", note_text())
        self.assertIn("read directly on 2026-12-01", note_text())


class TestAbsences(unittest.TestCase):
    def test_no_uncertainty_or_denominators(self):
        # FLAG 2: the load-bearing quantities have no numbers.
        t = note_text()
        self.assertNotRegex(t, r"5,350\s*(?:±|\+/-)")
        self.assertIn("mass loading is small", t)
        self.assertNotRegex(t, r"mass loading[^.]*\d")
        self.assertNotRegex(t, r"offset[^.]*\d+\s*(?:kpc|pc|arcsec)")
        self.assertNotRegex(t, r"velocity gradient[^.]*\d")
        for s in ["upper limit", "detection threshold",
                  "black hole mass", "star formation rate",
                  "outflow rate"]:
            self.assertNotIn(s, t)


class TestFramingGuards(unittest.TestCase):
    def test_lane_contested_and_interpretive_marking(self):
        t = note_text()
        self.assertIn("Lane: L1 for the published measurements; "
                      "the outflow interpretation is contested", t)
        self.assertIn("The Cloud-9 reading is interpretive", t)
        self.assertIn("## The Cloud-9 reading (interpretive)", t)
        self.assertIn("## The finding (reported)", t)
        self.assertIn("presented as contested, not settled", t)

    def test_claim_vs_check_presented_honestly(self):
        t = note_text()
        # Both sides and both if-branches stay open; the deciding
        # evidence is named as separation/offset, not speed.
        self.assertIn("The interpretation is contested", t)
        self.assertIn("If the outflow is real", t)
        self.assertIn("If the reanalysis is right", t)
        self.assertIn("not headline speed", t)
        self.assertIn("two narrow [O III] systems plus a broad "
                      "base offset from the black hole", t)
        self.assertIn("neither the velocity gradient nor the "
                      "counterpart lines", t)
        # Korber's "Direct evidence" title is quoted as a title,
        # not adopted as the note's own verdict.
        self.assertIn("Direct evidence for a fast", t)
        self.assertNotIn("direct evidence shows", t.lower()
                         .replace("direct evidence for", ""))

    def test_attribution_and_source_roles(self):
        t = note_text()
        self.assertIn("attributed to Korber et al. and to "
                      "Singha et al.", t)
        self.assertIn("Candidate brought by Dean Bordode; "
                      "research note prepared by Ari", t)
        self.assertIn("Cloud-9 Research Collective", t)
        # Phys.org is the route to the paper only, not evidence.
        self.assertIn("used as the route to the paper only", t)
        self.assertIn("Astronomy & Astrophysics", t)


if __name__ == "__main__":
    unittest.main()
