"""Worked experiment + guards for docs/imap-heliosphere-filament-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): IMAP at Lagrange point 1 "a million miles from
Earth toward the Sun", launched 2025, first six months of data,
11-year solar cycle, phenomenon predicted as early as 2015,
cosmic rays "roughly three times more intense" outside the
boundary than deep within, NASA announcement December 8, 2026,
Daily Galaxy December 11, note December 12.  Recomputes the L1
distance in km / AU / light-seconds (standard constants, named
below), the shielding attenuation implied by the 3x figure
(fraction removed; optical-depth equivalent ln 3), six months
as a fraction of the solar cycle, the 2015->2026 prediction lag
in cycles, and the date arithmetic.  A deterministic scalloped-
boundary toy model, r(theta) = R(1 + eps cos k theta), shows by
numerical integration that scalloping raises boundary length
at (nearly) fixed enclosed area -- the geometric content of
"scalloped rather than smooth", with chosen eps/k labelled as
illustrative.  Files resolve repo-layout first
(parents[1]/docs/), then the sandbox sources/ fallback.
Stdlib only, deterministic, no network -- the old live-NASA
HEAD test is dropped for that reason; the URL remains guarded.

What this does NOT show
-----------------------
That the filament, vortices, or belt result are real -- early,
unrefereed agency-announcement results, origin unconfirmed, and
nothing is fetched here.  The scallop model is geometry, not
heliophysics: no solar-wind, ENA, or plasma physics, and eps/k
are not measured values.  Nothing about Assembly Theory; no
assembly index is computed.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 NO HELIOSPHERE SCALE IS EVER STATED: the only
    distance in the note is L1's million miles.  The windsock-
    vs-sphere and scalloping claims therefore carry no size,
    thickness, or filament dimension a reader could compute
    with -- the geometry below can only be relative.
  * FLAG 2 "THREE TIMES MORE INTENSE" IS AMBIGUOUS: read as
    3x as intense, the shield removes 66.7% (tau = ln 3);
    read literally, "3x more than" = 4x as intense, removing
    75% (tau = ln 4).  The note does not disambiguate, and the
    figure is Daily Galaxy's, not NASA's.
  * FLAG 3 LAUNCH-TO-ANNOUNCEMENT GAP UNEXPLAINED: launched
    sometime in 2025, "first six months" announced 2026-12-08
    implies 11-23 months elapsed, so the six months of data
    ended at least ~5 months before the announcement; the note
    gives no launch month or data window to close the gap.
Clean: a million miles is a fair rounding of L1 (~0.93M miles),
2015->2026 is 11 years = one full stated solar cycle, six
months is 4.5% of a cycle, Dec 8 -> 11 -> 12 date gaps are
3 and 1 days.
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "imap-heliosphere-filament-signal.md"
_CANDIDATES = [_HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]
NASA_URL = ("https://science.nasa.gov/science-research/heliophysics/"
            "filament-structure-found-at-solar-systems-edge-with-nasas-imap/")

MILE_KM = 1.609344            # exact definition
AU_KM = 149_597_870.7         # IAU nominal
C_KM_S = 299_792.458          # exact
L1_MILES = 1_000_000          # note's stated figure


def _load():
    for p in _CANDIDATES:
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NOTE)


class ImapFilamentNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()

    # --- kept text guards -------------------------------------------
    def test_note_has_announcement_date_and_url(self):
        self.assertIn("December 8, 2026", self.text)
        self.assertIn(NASA_URL, self.text)

    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Discovery check", "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_states_filament_finding(self):
        for s in ("filament", "scalloped", "11-year cycle",
                  "Lagrange point 1",
                  "first evidence of such a vortex",
                  "windsock-shaped", "energetic neutral atoms"):
            self.assertIn(s, self.text, s)

    def test_note_states_limits(self):
        for s in ("first six months", "origin is unconfirmed",
                  "No assembly index was measured",
                  "not yet a peer-reviewed paper",
                  "attributed to Daily Galaxy"):
            self.assertIn(s, self.text, s)

    # --- worked experiment: L1 geometry ------------------------------
    def test_l1_distance_conversions(self):
        self.assertIn("a million miles from Earth toward the Sun",
                      self.text)
        l1_km = L1_MILES * MILE_KM
        self.assertAlmostEqual(l1_km, 1_609_344, places=6)
        # ~1.08% of an AU sunward of Earth; ~5.4 light-seconds.
        self.assertAlmostEqual(l1_km / AU_KM, 0.01076, places=5)
        self.assertAlmostEqual(l1_km / C_KM_S, 5.37, places=2)
        # Fair rounding: true L1 ~1.5M km = 0.93M miles, so the
        # stated million overstates by ~7%, within "a million".
        self.assertAlmostEqual(1_500_000 / MILE_KM, 932_057, delta=1)
        self.assertAlmostEqual(L1_MILES / (1_500_000 / MILE_KM),
                               1.073, places=3)
        # Sun-Earth-L1 collinear: IMAP sits at 1 - 0.01076 AU.
        self.assertAlmostEqual(1 - l1_km / AU_KM, 0.98924, places=5)

    def test_flag1_no_heliosphere_scale_stated(self):
        # FLAG: scan every number-with-unit in the note; the only
        # distance is L1's.  No AU, km, or boundary radius at all.
        distances = re.findall(
            r"(?:[\d,.]+\s*|a )(?:million miles|miles|km|AU|astronomical)",
            self.text)
        self.assertEqual(distances, ["a million miles"])
        for unit in (" AU", "kilomet", "billion miles"):
            self.assertNotIn(unit, self.text)

    # --- worked experiment: shielding arithmetic ---------------------
    def test_flag2_cosmic_ray_three_times_ambiguous(self):
        self.assertIn("roughly three times more intense outside",
                      self.text)
        # Reading A, 3x as intense: inside/outside = 1/3.
        self.assertAlmostEqual(1 - 1 / 3, 0.667, places=3)
        self.assertAlmostEqual(math.log(3), 1.099, places=3)  # tau
        # FLAG: literal reading, "3x more than" = 4x as intense.
        self.assertAlmostEqual(1 - 1 / 4, 0.75, places=12)
        self.assertAlmostEqual(math.log(4), 1.386, places=3)
        # Either way most is kept out, but the note never says
        # which; and it attributes the figure to Daily Galaxy.
        finding = self.text.split("## The finding")[1]
        self.assertIn("Daily Galaxy's reporting adds", finding)
        self.assertLess(finding.index("Daily Galaxy"),
                        finding.index("three times"))

    def test_scalloped_boundary_lengthens_at_fixed_area(self):
        # Toy geometry for "scalloped rather than smooth":
        # r = 1 + eps cos(k theta), integrated numerically.
        def boundary(eps, k, n=60_000):
            per = area = 0.0
            dth = 2 * math.pi / n
            for i in range(n):
                th = i * dth
                r = 1 + eps * math.cos(k * th)
                dr = -eps * k * math.sin(k * th)
                per += math.hypot(r, dr) * dth
                area += 0.5 * r * r * dth
            return per / (2 * math.pi), area / math.pi

        per0, area0 = boundary(0.0, 8)
        self.assertAlmostEqual(per0, 1.0, places=9)   # smooth circle
        self.assertAlmostEqual(area0, 1.0, places=9)
        # Analytic area ratio is exactly 1 + eps^2/2.
        for eps, per_expected in ((0.05, 1.039), (0.10, 1.145)):
            per, area = boundary(eps, 8)
            self.assertAlmostEqual(area, 1 + eps ** 2 / 2, places=6)
            self.assertAlmostEqual(per, per_expected, places=3)
            # Length grows far more than area: a scalloped edge
            # is a longer interface enclosing ~the same bubble.
            self.assertGreater(per - 1, 10 * (area - 1))
        self.assertIn("scalloped and change over time", self.text)
        self.assertIn("rather than forming a smooth boundary", self.text)

    # --- worked experiment: cycle and date arithmetic ----------------
    def test_solar_cycle_fractions_and_prediction_lag(self):
        self.assertIn("predicted as early as 2015", self.text)
        # 2015 -> 2026 announcement: 11 years = one stated cycle.
        self.assertEqual(2026 - 2015, 11)
        self.assertEqual((2026 - 2015) / 11, 1.0)
        # First six months = 4.5% of an 11-year cycle.
        self.assertAlmostEqual(0.5 / 11, 0.0455, places=4)

    def test_date_gaps(self):
        nasa = date(2026, 12, 8)
        galaxy = date(2026, 12, 11)
        note = date(2026, 12, 12)
        self.assertEqual((galaxy - nasa).days, 3)
        self.assertEqual((note - galaxy).days, 1)
        self.assertIn("December 11, 2026", self.text)
        self.assertIn("2026-12-12", self.text)

    def test_flag3_launch_to_announcement_gap(self):
        self.assertIn("launched in 2025", self.text)
        announced = date(2026, 12, 8)
        # FLAG: any 2025 launch date leaves 11-23 months before
        # the announcement, so "first six months" of data ended
        # >=~5 months earlier; no launch month/window is stated.
        latest = (announced - date(2025, 12, 31)).days / 30.44
        earliest = (announced - date(2025, 1, 1)).days / 30.44
        self.assertTrue(11 < latest < 12)
        self.assertTrue(23 < earliest < 24)
        self.assertGreater(latest - 6, 5)
        self.assertIsNone(re.search(
            r"launched in (January|February|March|April|May|June|"
            r"July|August|September|October|November|December)",
            self.text))


if __name__ == "__main__":
    unittest.main()
