"""Worked experiment for docs/neptune-pluto-fifth-signal.md.

What this computes
------------------
From the periods stated in the note (Neptune ~164.8 yr, Pluto
~247.9 yr, parsed from the text): the period/frequency ratio and
its deviation from 3:2, in percent and in musical cents against a
just perfect fifth; Kepler consistency -- the semi-major-axis
ratio the stated periods imply (a ~ P^(2/3)), versus the exact-3:2
value; the resonant-angle geometry (3 lambda_Pluto -
2 lambda_Neptune - varpi_Pluto librating about 180 deg with
80-86 deg amplitude) worked through for conjunction and for
Pluto's perihelion passage, showing Neptune is kept ~90 deg away
in longitude at perihelion and conjunctions fall near aphelion;
and the stated time fractions (two decades inside Neptune's
orbit per 248-yr circuit; 1979-1999 in Sources).  Keeps the
original text guards.  Note resolves repo-layout first
(docs/<note> beside tests/), then the sandbox sources/ fallback.
Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
That the real system librates, is stable, or keeps 16-17 AU
separation: periods alone carry no eccentricity, inclination or
semi-major axis, so the minimum-separation and libration
amplitude/period figures cannot be reproduced from the stated
inputs and are asserted only as stated.  No ephemeris, no
N-body integration, no assembly index.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 "PURE PERFECT FIFTH" IS APPROXIMATE FROM STATED
    PERIODS: the frequency ratio is 1.50425, not 1.5 -- 706.9
    cents, i.e. 4.9 cents wide of a just fifth (702.0 cents) and
    6.9 cents wide of the equal-tempered fifth (700).  The note
    caveats "approximately, not exactly, 3:2" in its limits, so
    this is consistent with the caveat; "pure" in the finding
    overstates what the stated periods give.
  * FLAG 2 UNREPRODUCIBLE-FROM-STATED-INPUTS FIGURES: minimum
    separation "roughly 16-17 AU", libration amplitude 80-86 deg
    and ~20,000-yr libration period appear with no eccentricity
    or semi-major axis anywhere in the note, so no reader can
    check them from the note alone; they rest entirely on the
    cited excerpts (full papers not read, as the note says).
Clean: ratio deviation is only +0.28%; 3 Neptune periods vs 2
Pluto periods differ by 1.4 yr in ~495; Kepler axis ratio from
stated periods 1.3128 vs 1.3104 for exact 3:2 (0.19% apart);
"248-year circuit" and "roughly two decades" match 247.9 yr and
1979-1999 (20 yr = 8.1% of the circuit).
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "neptune-pluto-fifth-signal.md"


def _load():
    for p in (_ROOT / "docs" / _NAME, _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


class NeptunePlutoFifthNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"Neptune's orbital period is about ([\d.]+) "
                      r"years and Pluto's about ([\d.]+) years",
                      cls.text)
        assert m, "stated periods not found"
        cls.p_neptune, cls.p_pluto = (float(x) for x in m.groups())

    # --- original text guards (kept) -------------------------------
    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Reel check", "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_states_resonance_figures(self):
        self.assertIn("3:2", self.text)
        self.assertIn("164.8", self.text)
        self.assertIn("247.9", self.text)
        self.assertIn("16–17 AU", self.text)
        self.assertEqual((self.p_neptune, self.p_pluto),
                         (164.8, 247.9))

    def test_note_states_limits(self):
        self.assertIn("approximately, not exactly, 3:2", self.text)
        self.assertIn("not a sound either planet emits", self.text)
        self.assertIn("no assembly index was measured", self.text)
        self.assertIn("full paper not read", self.text)
        self.assertNotIn("Review-only", self.text)

    # --- worked experiment: ratio, fifth, Kepler -------------------
    def test_period_ratio_deviation_from_3_to_2(self):
        ratio = self.p_pluto / self.p_neptune
        self.assertAlmostEqual(ratio, 1.50425, places=5)
        self.assertAlmostEqual(ratio / 1.5 - 1, 0.00283, places=5)
        # "close to one and a half times" reproduces; exact 3:2
        # would predict Pluto period 247.2 yr, 0.7 yr short.
        self.assertIn("close to one and a half times", self.text)
        self.assertAlmostEqual(1.5 * self.p_neptune, 247.2, places=1)
        self.assertAlmostEqual(self.p_pluto - 247.2, 0.7, places=1)
        # Common cycle: 3 Neptune laps vs 2 Pluto laps.
        self.assertAlmostEqual(3 * self.p_neptune, 494.4, places=1)
        self.assertAlmostEqual(2 * self.p_pluto, 495.8, places=1)
        self.assertAlmostEqual(2 * self.p_pluto
                               - 3 * self.p_neptune, 1.4, places=1)
        # Frequency ratio (Neptune faster) is the same number.
        self.assertAlmostEqual((1 / self.p_neptune)
                               / (1 / self.p_pluto), ratio, places=12)

    def test_flag1_fifth_in_cents(self):
        self.assertIn("pure perfect fifth", self.text)
        ratio = self.p_pluto / self.p_neptune
        cents = 1200.0 * math.log2(ratio)
        just_fifth = 1200.0 * math.log2(1.5)
        self.assertAlmostEqual(cents, 706.85, places=2)
        self.assertAlmostEqual(just_fifth, 701.96, places=2)
        # FLAG: 4.9 cents wide of just, 6.9 of equal-tempered --
        # near-pure, not pure, from the stated periods.
        self.assertAlmostEqual(cents - just_fifth, 4.90, places=2)
        self.assertAlmostEqual(cents - 700.0, 6.85, places=2)
        # Contrast with note 49's octave: a fifth is not an octave
        # multiple; ratio is nowhere near 2 (493 cents short).
        self.assertAlmostEqual(1200.0 - cents, 493.15, places=2)

    def test_kepler_consistency_of_stated_periods(self):
        # Kepler III (same central mass): a_Pluto/a_Neptune =
        # (P_Pluto/P_Neptune)^(2/3).  Note states no axes, so this
        # is the implied geometry, checked for internal sense.
        ratio = self.p_pluto / self.p_neptune
        a_ratio = ratio ** (2.0 / 3.0)
        self.assertAlmostEqual(a_ratio, 1.31284, places=5)
        exact = 1.5 ** (2.0 / 3.0)
        self.assertAlmostEqual(exact, 1.31037, places=5)
        self.assertAlmostEqual(a_ratio / exact - 1, 0.00189,
                               places=5)
        # Round-trip: axis ratio back to period ratio.
        self.assertAlmostEqual(a_ratio ** 1.5, ratio, places=12)
        # Mean-motion combination for 3:2, 3 n_Pluto - 2 n_Neptune,
        # is small but non-zero from rounded periods: -0.01234
        # deg/yr, a full turn in ~29,200 yr -- same order as (not
        # equal to) the stated ~20,000-yr libration period, which
        # is a dynamical quantity periods alone cannot give.
        combo = 3 * 360.0 / self.p_pluto - 2 * 360.0 / self.p_neptune
        self.assertAlmostEqual(combo, -0.01234, places=5)
        self.assertAlmostEqual(360.0 / abs(combo), 29200,
                               delta=300)
        self.assertIn("20,000 years", self.text)

    # --- worked experiment: resonant-angle geometry ----------------
    def test_resonant_angle_geometry_protects_perihelion(self):
        self.assertIn("3λ_Pluto − 2λ_Neptune − ϖ_Pluto", self.text)
        self.assertIn("librates around 180°", self.text)
        m = re.search(r"amplitude of about (\d+)–(\d+)°", self.text)
        self.assertEqual(m.groups(), ("80", "86"))
        amp = 86.0  # worst case stated
        # Angle range [94, 266] deg never reaches 0/360.
        self.assertGreater(180.0 - amp, 0.0)
        self.assertLess(180.0 + amp, 360.0)
        # At conjunction (lambda_P = lambda_N = L): angle = L-varpi
        # = 180 +/- amp, so conjunction longitude sits within amp
        # of aphelion longitude (varpi+180), never at perihelion.
        for angle in (180 - amp, 180, 180 + amp):
            offset_from_aphelion = abs(angle - 180)
            self.assertLessEqual(offset_from_aphelion, amp)
            self.assertGreater(180 - offset_from_aphelion, 90)
        # At Pluto perihelion (lambda_P = varpi): angle =
        # 2(varpi - lambda_N) = 180 +/- amp, so Neptune's longitude
        # is 90 -/+ amp/2 deg from perihelion longitude -- i.e.
        # 47 to 133 deg away, never near Pluto.  This is the
        # note's "Neptune is well away", quantified.
        for angle in (180 - amp, 180.0, 180 + amp):
            separation = abs(angle) / 2.0
            self.assertTrue(47.0 <= separation <= 133.0, separation)
        # Toy sweep: ideal 3:2 motions with angle pinned at 180
        # (varpi = 0 wlog); whenever Pluto is within 10 deg of
        # perihelion, Neptune is >60 deg away in longitude.
        worst = 360.0
        for i in range(200000):
            t = i / 200000 * 2 * self.p_pluto  # two Pluto laps
            lam_p = (360.0 * t / self.p_pluto) % 360.0
            # lambda_N from angle constraint: 3 lam_P - 2 lam_N
            # = 180 (mod 360); pick branch continuous-ish via
            # lam_N = (3 lam_P - 180)/2 mod 180 -- both branches
            # checked by taking the nearer-to-Pluto one.
            base = ((3 * lam_p - 180.0) / 2.0) % 360.0
            for lam_n in (base, (base + 180.0) % 360.0):
                d_peri = min(lam_p, 360.0 - lam_p)
                if d_peri < 10.0:
                    sep = abs(lam_p - lam_n)
                    sep = min(sep, 360.0 - sep)
                    worst = min(worst, sep)
        self.assertGreater(worst, 60.0)

    def test_crossing_time_fraction(self):
        self.assertIn("roughly two decades of each 248-year circuit",
                      self.text)
        self.assertIn("1979–1999", self.text)
        self.assertEqual(round(self.p_pluto), 248)
        self.assertEqual(1999 - 1979, 20)
        frac = 20.0 / self.p_pluto
        self.assertAlmostEqual(frac, 0.0807, places=4)  # ~8.1%

    def test_flag2_figures_not_derivable_from_note_inputs(self):
        # FLAG: no eccentricity / semi-major axis / inclination is
        # stated anywhere, so 16-17 AU, 80-86 deg and 20,000 yr
        # cannot be checked from the note; asserted as stated only.
        for term in ("eccentricity", "semi-major", "inclination",
                     "AU from the Sun"):
            self.assertNotIn(term, self.text, term)
        self.assertIn("roughly 16–17 AU", self.text)
        self.assertIn("excerpt read 2026-12-15", self.text)


if __name__ == "__main__":
    unittest.main()
