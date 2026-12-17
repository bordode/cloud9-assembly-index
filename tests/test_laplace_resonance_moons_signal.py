"""Worked experiment for docs/laplace-resonance-moons-signal.md.

What this computes
------------------
From the periods stated in the note (Io 1.769 d, Europa 3.551 d,
Ganymede 7.155 d, parsed from the text): the three pairwise period
ratios and their deviations from 2:1 / 4:1; the Laplace mean-motion
combination n_Io - 3 n_Europa + 2 n_Ganymede and whether its small
non-zero residual is explained by the periods' 3-decimal rounding
(error propagation); why a Laplace angle librating about 180 deg
forbids a triple conjunction (algebra plus an idealised 4:2:1
phase simulation); and the sonification arithmetic -- frequencies
at the stated fifty-million-fold acceleration, their octave
deviations in cents, and their distance from the film's E4/E3/E2.
Keeps the original text guards (sections, figures, limits).
Note resolves repo-layout first (docs/<note> beside tests/), then
the sandbox sources/ fallback.  Stdlib only, deterministic, no
network.

What this does NOT show
-----------------------
That the real moons librate (no ephemeris here -- the simulation
assumes the ideal lock), anything about tidal heating, forced
eccentricity or Europa's ocean, or that the film used exactly the
stated periods/speed.  No assembly index is measured.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 SONIFICATION PITCH IS APPROXIMATE AT THE STATED SPEED:
    50,000,000x on the stated periods gives 327.14 / 162.97 /
    80.88 Hz, i.e. about 13 / 19 / 32 cents flat of E4/E3/E2
    (329.63 / 164.81 / 82.41 Hz), and the three are not exact
    octaves of each other (period ratios are 2.007 and 4.045, not
    2 and 4).  Exact E4 for Io needs ~50.38 million-fold.  The
    note already calls the E notes the film's chosen transposition
    and the ratios approximate, so this is consistent with its
    caveats -- but "fifty million times ... E4, E3, and E2" does
    not reproduce exactly from the stated inputs.
Clean: "about 4.04 laps" and "about 2.01" reproduce (4.0447,
2.0149); the mean-motion combination is -0.0059 deg/day from the
rounded periods, well inside the +/-0.107 deg/day worst-case
rounding envelope, so "= 0" is consistent with the stated inputs.
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "laplace-resonance-moons-signal.md"


def _load():
    for p in (_ROOT / "docs" / _NAME, _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _cents(ratio):
    return 1200.0 * math.log2(ratio)


class LaplaceResonanceNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"periods are ([\d.]+) days for Io, ([\d.]+) "
                      r"days for Europa, and ([\d.]+) days for "
                      r"Ganymede", cls.text)
        assert m, "stated periods not found"
        cls.p = dict(zip(("Io", "Europa", "Ganymede"),
                         (float(x) for x in m.groups())))

    # --- original text guards (kept) -------------------------------
    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Reel check", "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_states_resonance_figures(self):
        self.assertIn("4:2:1", self.text)
        for v in ("1.769", "3.551", "7.155"):
            self.assertIn(v, self.text)
        self.assertIn("n_Io − 3n_Europa + 2n_Ganymede = 0",
                      self.text)
        self.assertEqual(self.p, {"Io": 1.769, "Europa": 3.551,
                                  "Ganymede": 7.155})

    def test_note_states_limits(self):
        self.assertIn("the moons make no sound", self.text)
        self.assertIn("No assembly index was measured", self.text)
        self.assertIn("full paper not read", self.text)

    # --- worked experiment: ratios ---------------------------------
    def test_period_ratios_and_deviations(self):
        p = self.p
        r_ei = p["Europa"] / p["Io"]      # laps of Io per Europa lap
        r_gi = p["Ganymede"] / p["Io"]
        r_ge = p["Ganymede"] / p["Europa"]
        self.assertAlmostEqual(r_ei, 2.0073, places=4)
        self.assertAlmostEqual(r_gi, 4.0447, places=4)
        self.assertAlmostEqual(r_ge, 2.0149, places=4)
        # Note's rounded claims reproduce.
        self.assertIn("about 4.04 laps per Ganymede lap", self.text)
        self.assertIn("Europa about 2.01", self.text)
        self.assertEqual(round(r_gi, 2), 4.04)
        self.assertEqual(round(r_ge, 2), 2.01)
        # Deviations from exact integers: +0.37%, +1.12%, +0.75%.
        self.assertAlmostEqual(r_ei / 2 - 1, 0.00367, places=4)
        self.assertAlmostEqual(r_gi / 4 - 1, 0.01116, places=4)
        self.assertAlmostEqual(r_ge / 2 - 1, 0.00746, places=4)
        # Internal consistency: r_gi == r_ei * r_ge exactly.
        self.assertAlmostEqual(r_gi, r_ei * r_ge, places=12)
        # Exact 4:2:1 anchored on Io would predict other periods;
        # stated Europa/Ganymede are longer by 0.013 d / 0.079 d.
        self.assertAlmostEqual(p["Europa"] - 2 * p["Io"], 0.013,
                               places=3)
        self.assertAlmostEqual(p["Ganymede"] - 4 * p["Io"], 0.079,
                               places=3)

    def test_mean_motion_combination_zero_within_rounding(self):
        n = {k: 360.0 / v for k, v in self.p.items()}  # deg/day
        combo = n["Io"] - 3 * n["Europa"] + 2 * n["Ganymede"]
        # FLAG-adjacent but clean: not exactly 0 from rounded
        # periods -- it is -0.0059 deg/day, 2.9e-5 of n_Io.
        self.assertAlmostEqual(combo, -0.00594, places=4)
        self.assertLess(abs(combo) / n["Io"], 3e-5)
        # Worst-case error from +/-0.0005 d rounding of each period:
        # |dn/dP| = 360/P^2, coefficients 1, 3, 2.
        envelope = sum(c * 360.0 / self.p[k] ** 2 * 0.0005
                       for k, c in (("Io", 1), ("Europa", 3),
                                    ("Ganymede", 2)))
        self.assertAlmostEqual(envelope, 0.107, places=3)
        self.assertLess(abs(combo), envelope / 10)
        # Drift timescale of the residual: 360 deg in ~166 years,
        # i.e. the rounded inputs cannot distinguish lock from a
        # very slow circulation -- the note's "= 0" rests on the
        # cited ephemeris work, not on these 3-decimal periods.
        self.assertAlmostEqual(360.0 / abs(combo) / 365.25, 166,
                               delta=2)

    def test_laplace_angle_forbids_triple_conjunction(self):
        self.assertIn("librates tightly around 180°", self.text)
        self.assertIn("triple conjunction", self.text)
        # Algebra: all longitudes equal L gives L-3L+2L = 0, never
        # 180 (mod 360), so exact triple conjunction is excluded
        # for any libration amplitude < 180 deg.
        for L in range(0, 360, 7):
            self.assertEqual((L - 3 * L + 2 * L) % 360, 0)
        # Idealised simulation: exact 4:2:1 motions, phases chosen
        # so the Laplace angle is 180; sample 200k instants over
        # 10 Ganymede periods and confirm the three longitudes
        # never coincide (min max-pairwise separation bounded > 0)
        # and the angle stays exactly 180 by construction.
        speeds = (4.0, 2.0, 1.0)          # laps per Ganymede lap
        phases = (180.0, 0.0, 0.0)        # angle = 180-0+0
        min_spread = 360.0
        for i in range(200000):
            t = 10.0 * i / 200000
            lam = [(ph + 360.0 * s * t) % 360.0
                   for ph, s in zip(phases, speeds)]
            angle = (lam[0] - 3 * lam[1] + 2 * lam[2]) % 360.0
            self.assertAlmostEqual(angle, 180.0, places=6)
            spread = max(min(abs(a - b), 360 - abs(a - b))
                         for a in lam for b in lam)
            min_spread = min(min_spread, spread)
        # Closest approach of the configuration still leaves two
        # moons >= ~60 deg apart (sampled; exact bound is > 0).
        self.assertGreater(min_spread, 50.0)

    def test_flag1_sonification_pitch_approximate(self):
        self.assertIn("fifty million times", self.text)
        self.assertIn("E4, E3, and E2", self.text)
        freq = {k: 50e6 / (v * 86400.0) for k, v in self.p.items()}
        self.assertAlmostEqual(freq["Io"], 327.14, places=2)
        self.assertAlmostEqual(freq["Europa"], 162.97, places=2)
        self.assertAlmostEqual(freq["Ganymede"], 80.88, places=2)
        e_notes = {"Io": 329.6276, "Europa": 164.8138,
                   "Ganymede": 82.4069}   # E4, E3, E2 (A440)
        # FLAG: all three land flat of the named E, by 13-32 cents
        # (a semitone is 100 cents -- close, not exact).
        for k in freq:
            dev = _cents(freq[k] / e_notes[k])
            self.assertTrue(-35 < dev < -10, (k, dev))
        # Nor are they exact octaves of each other: Io/Europa is
        # 6.4 cents wide of 2:1, Io/Ganymede 19.2 cents wide of 4:1.
        self.assertAlmostEqual(
            _cents(freq["Io"] / freq["Europa"] / 2), 6.36, places=1)
        self.assertAlmostEqual(
            _cents(freq["Io"] / freq["Ganymede"] / 4), 19.2, places=1)
        # Speed that would put Io exactly on E4: ~50.38 million.
        speed = e_notes["Io"] * self.p["Io"] * 86400.0
        self.assertAlmostEqual(speed / 1e6, 50.38, places=2)
        # The note's own caveats cover this; assert they are present.
        self.assertIn("chosen transposition", self.text)
        self.assertIn("approximately, not exactly, 4:2:1", self.text)


if __name__ == "__main__":
    unittest.main()
