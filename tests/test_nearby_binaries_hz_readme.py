"""Worked experiment for research/nearby-binaries-hz-screening/README.md.

What this computes
------------------
Checks the joint 61 Cyg AB + 70 Oph AB habitable-zone screening grid
for internal consistency, against the README and the two CSVs fetched
verbatim from research/nearby-binaries-hz-screening/ on 2026-12-16
(README.md 1334 B, planet_grid_2systems.csv 2376 B,
eccentricity_test_2systems.csv 570 B; the whole directory, 3 files).
Files are read repo-layout first (../research/... relative to this
test file, i.e. tests/ at the repo root) with fallback to the fetched
copies under ../sources/nearby-binaries-hz/ preserving repo-relative
paths.  No repo code is run; no network.

The README states no stellar inputs, so they are recovered from the
grid itself: S_eff = L/a^2 gives L = 0.53/0.15/0.153/0.085 Lsun,
Kepler's third law on period_days gives M = 0.88/0.75/0.677/0.63
Msun, and T_eq = 255 * S_eff**0.25 K throughout.  Zone labels are
then checked against flux thresholds, HZ edges recomputed as
sqrt(L/S_threshold), and the Kozai-Lidov table against
e_max = sqrt(1 - (5/3) cos^2 i) and Kepler time-weighted
time-in-habitable-flux fractions.

What this does NOT show
-----------------------
Anything about whether planets exist in either system, whether the
recovered luminosities/masses match the real stars, or whether the
cited Li et al. / arXiv:2608.13243 results hold -- those sources were
not fetched, and the sibling research/70-ophuchi/ and
research/61-cygni-beacon/ packages the README points to were not
fetched in this batch (cross-consistency with them is unverified).
The Kozai cycle times cannot be recomputed: no binary separation,
period, or companion mass is stated anywhere in the package.
"""

import csv
import io
import math
import unittest
from collections import Counter, defaultdict
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CANDIDATE_ROOTS = [_HERE.parent, _HERE.parent / "sources" / "nearby-binaries-hz"]
_PKG = Path("research") / "nearby-binaries-hz-screening"
README_REL = _PKG / "README.md"
GRID_REL = _PKG / "planet_grid_2systems.csv"
ECC_REL = _PKG / "eccentricity_test_2systems.csv"

STARS = ("70 Oph A", "70 Oph B", "61 Cyg A", "61 Cyg B")
# Recovered from the grid (see module docstring); asserted below.
LUMINOSITY = {"70 Oph A": 0.53, "70 Oph B": 0.15,
              "61 Cyg A": 0.153, "61 Cyg B": 0.085}
MASS = {"70 Oph A": 0.88, "70 Oph B": 0.75,
        "61 Cyg A": 0.677, "61 Cyg B": 0.63}


def load_source(rel):
    for root in _CANDIDATE_ROOTS:
        path = root / rel
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "%s not found under: %s"
        % (rel, ", ".join(str(r) for r in _CANDIDATE_ROOTS)))


def time_habitable_pct(e, s_mid=1.0, lo=0.32, hi=1.0):
    """Kepler time-weighted % of an eccentric orbit with flux in
    [lo, hi], for semi-major axis flux s_mid.  r/a = 1 - e cos E,
    time weight via mean anomaly M = E - e sin E."""
    if e == 0.0:
        return 100.0 if lo <= s_mid <= hi else 0.0
    r_min, r_max = math.sqrt(s_mid / hi), math.sqrt(s_mid / lo)
    c_hi = max(-1.0, min(1.0, (1.0 - r_max) / e))  # cos E lower bound
    c_lo = max(-1.0, min(1.0, (1.0 - r_min) / e))  # cos E upper bound
    e1, e2 = math.acos(c_lo), math.acos(c_hi)
    if e2 <= e1:
        return 0.0
    d_m = (e2 - e * math.sin(e2)) - (e1 - e * math.sin(e1))
    return 2.0 * d_m / (2.0 * math.pi) * 100.0


class TestNearbyBinariesHzReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_REL)
        cls.grid = list(csv.DictReader(io.StringIO(load_source(GRID_REL))))
        cls.ecc = list(csv.DictReader(io.StringIO(load_source(ECC_REL))))
        cls.by_star = defaultdict(list)
        for row in cls.grid:
            cls.by_star[row["system"]].append(row)

    # -- README claims / schema ------------------------------------------

    def test_readme_claims_and_caveats(self):
        self.assertIn("61 Cyg AB + 70 Oph AB", self.readme)
        self.assertIn("generated October 10-11, 2026", self.readme)
        self.assertIn("ruled out giant planets in the habitable zones",
                      self.readme)
        self.assertIn("flux criteria 0.2–1.1 S⊕", self.readme)
        self.assertIn("not full N-body integration", self.readme)
        self.assertIn("No planets have been detected in either system",
                      self.readme)
        # Sibling packages are pointed to but were not fetched in
        # this batch: cross-consistency is unverified, and the
        # README itself carries no numbers from them to check.
        self.assertIn("[`research/70-ophuchi/`](../70-ophuchi/)", self.readme)
        self.assertIn("[`research/61-cygni-beacon/`](../61-cygni-beacon/)",
                      self.readme)

    def test_no_stellar_inputs_or_distances_stated(self):
        # FLAG (underivable as printed): "two nearest Sun-like binary
        # systems" and the quoted "Just 16 Light-Years Away" headline
        # come with no distance, luminosity, mass, or Teff anywhere in
        # the package, so none of them can be checked from it.  All
        # stellar inputs below had to be reverse-engineered.
        for token in ("light-year", "parsec", "Lsun", "Msun",
                      "luminosity", "mass"):
            if token == "light-year":
                continue  # appears only inside the quoted headline
            self.assertNotIn(token, self.readme)
        self.assertEqual(self.readme.count("Light-Years"), 1)

    def test_grid_schema_and_counts(self):
        self.assertEqual(list(self.grid[0]),
                         ["system", "a_AU", "S_eff", "T_eq_K",
                          "period_days", "zone"])
        self.assertEqual(len(self.grid), 46)
        self.assertEqual({s: len(self.by_star[s]) for s in STARS},
                         {"70 Oph A": 18, "70 Oph B": 11,
                          "61 Cyg A": 9, "61 Cyg B": 8})
        zones = Counter(r["zone"] for r in self.grid)
        self.assertEqual(zones["habitable zone"], 26)
        self.assertEqual(zones["too hot (> recent Venus)"], 15)
        self.assertEqual(zones["too cold (< early Mars)"], 5)
        # Uniform 0.05 AU step for every star.
        for star in STARS:
            a = [float(r["a_AU"]) for r in self.by_star[star]]
            self.assertEqual(a, sorted(a))
            for x, y in zip(a, a[1:]):
                self.assertAlmostEqual(y - x, 0.05, places=9)

    def test_ecc_schema_and_counts(self):
        self.assertEqual(list(self.ecc[0]),
                         ["system", "mid_HZ_AU", "mutual_incl_deg",
                          "e_max", "time_habitable_pct", "kozai_cycle_kyr"])
        self.assertEqual(len(self.ecc), 16)  # 4 stars x 4 inclinations
        for star in STARS:
            rows = [r for r in self.ecc if r["system"] == star]
            self.assertEqual([int(r["mutual_incl_deg"]) for r in rows],
                             [0, 30, 45, 60])

    # -- recovered stellar inputs / grid physics -------------------------

    def test_recovered_luminosities(self):
        # S_eff * a^2 is constant per star = L/Lsun, to CSV rounding.
        for star in STARS:
            for r in self.by_star[star]:
                implied = float(r["S_eff"]) * float(r["a_AU"]) ** 2
                self.assertAlmostEqual(implied, LUMINOSITY[star], delta=0.001)

    def test_recovered_masses_kepler(self):
        # a^3 / P_yr^2 constant per star = M/Msun, to CSV rounding.
        for star in STARS:
            for r in self.by_star[star]:
                p_yr = float(r["period_days"]) / 365.25
                implied = float(r["a_AU"]) ** 3 / p_yr ** 2
                self.assertAlmostEqual(implied, MASS[star], delta=0.002)

    def test_teq_law(self):
        # T_eq = 255 * S_eff**0.25 for every row (Earth's equilibrium
        # temperature normalisation; no albedo/greenhouse stated).
        for r in self.grid:
            self.assertAlmostEqual(float(r["T_eq_K"]),
                                   255.0 * float(r["S_eff"]) ** 0.25,
                                   delta=0.15)

    def test_monotonic_grid(self):
        for star in STARS:
            rows = self.by_star[star]
            s = [float(r["S_eff"]) for r in rows]
            t = [float(r["T_eq_K"]) for r in rows]
            p = [float(r["period_days"]) for r in rows]
            self.assertTrue(all(x > y for x, y in zip(s, s[1:])))
            self.assertTrue(all(x > y for x, y in zip(t, t[1:])))
            self.assertTrue(all(x < y for x, y in zip(p, p[1:])))

    # -- HZ classification vs thresholds ---------------------------------

    def test_zone_thresholds_are_1p0_and_0p32(self):
        # Labels are exactly S_eff > 1.0 hot, S_eff < 0.32 cold:
        # tightest brackets are 0.986 habitable / 1.011 hot and
        # 0.339 habitable / 0.315 cold.
        for r in self.grid:
            s = float(r["S_eff"])
            expected = ("too hot (> recent Venus)" if s > 1.0 else
                        "too cold (< early Mars)" if s < 0.32 else
                        "habitable zone")
            self.assertEqual(r["zone"], expected, r)
        hab = [float(r["S_eff"]) for r in self.grid
               if r["zone"] == "habitable zone"]
        self.assertEqual(max(hab), 0.986)
        self.assertEqual(min(hab), 0.339)

    def test_cited_flux_criteria_do_not_match_grid(self):
        # FLAG (non-reproducing): README cites the arXiv source's
        # flux criteria 0.2-1.1 S_earth, but the grid classifies with
        # ~1.0/0.32 (recent-Venus/early-Mars style).  7 of 46 rows
        # change verdict under the cited criteria, e.g. 70 Oph A
        # 0.70 AU S=1.082 is "too hot" though < 1.1, and 70 Oph A
        # 1.35 AU S=0.291 is "too cold" though > 0.2.
        disagree = []
        for r in self.grid:
            s = float(r["S_eff"])
            cited_hab = 0.2 <= s <= 1.1
            if cited_hab != (r["zone"] == "habitable zone"):
                disagree.append(r)
        self.assertEqual(len(disagree), 7)
        self.assertTrue(all(0.2 <= float(r["S_eff"]) <= 1.1
                            for r in disagree))

    def test_hz_edges_recomputed(self):
        # Inner edge sqrt(L/1.0), outer sqrt(L/0.32); each star's
        # habitable rows must lie inside, hot/cold rows outside.
        edges = {"70 Oph A": (0.728, 1.287), "70 Oph B": (0.387, 0.685),
                 "61 Cyg A": (0.391, 0.691), "61 Cyg B": (0.292, 0.515)}
        for star in STARS:
            inner = math.sqrt(LUMINOSITY[star] / 1.0)
            outer = math.sqrt(LUMINOSITY[star] / 0.32)
            self.assertAlmostEqual(inner, edges[star][0], places=3)
            self.assertAlmostEqual(outer, edges[star][1], places=3)
            for r in self.by_star[star]:
                a = float(r["a_AU"])
                if r["zone"] == "habitable zone":
                    self.assertTrue(inner <= a <= outer, r)
                elif "hot" in r["zone"]:
                    self.assertLess(a, inner, r)
                else:
                    self.assertGreater(a, outer, r)

    def test_61cyg_a_grid_truncated(self):
        # FLAG (incomplete screening): 61 Cyg A's grid stops at
        # 0.61 AU, inside its own HZ (outer edge 0.691 AU), so it is
        # the only star with no "too cold" row and its outer HZ is
        # never screened.  The other three grids bracket both edges.
        a_max = max(float(r["a_AU"]) for r in self.by_star["61 Cyg A"])
        self.assertEqual(a_max, 0.61)
        self.assertLess(a_max, math.sqrt(LUMINOSITY["61 Cyg A"] / 0.32))
        for star in ("70 Oph A", "70 Oph B", "61 Cyg B"):
            zones = {r["zone"] for r in self.by_star[star]}
            self.assertEqual(len(zones), 3, star)
        self.assertEqual(len({r["zone"] for r in self.by_star["61 Cyg A"]}), 2)

    def test_habitable_row_counts_and_spans(self):
        spans = {"70 Oph A": (11, 0.75, 1.25), "70 Oph B": (6, 0.39, 0.64),
                 "61 Cyg A": (5, 0.41, 0.61), "61 Cyg B": (4, 0.34, 0.49)}
        for star in STARS:
            hab = [float(r["a_AU"]) for r in self.by_star[star]
                   if r["zone"] == "habitable zone"]
            self.assertEqual((len(hab), min(hab), max(hab)), spans[star])

    # -- Kozai-Lidov table ------------------------------------------------

    def test_kozai_emax_formula(self):
        # e_max = sqrt(1 - (5/3) cos^2 i) for initially circular
        # orbits (assumption nowhere stated in the package);
        # critical inclination acos(sqrt(3/5)) = 39.23 deg, so the
        # 0/30 deg rows correctly show no excitation.
        self.assertAlmostEqual(
            math.degrees(math.acos(math.sqrt(3.0 / 5.0))), 39.232, places=3)
        for r in self.ecc:
            i = math.radians(int(r["mutual_incl_deg"]))
            v = 1.0 - (5.0 / 3.0) * math.cos(i) ** 2
            expected = math.sqrt(v) if v > 0 else 0.0
            self.assertAlmostEqual(float(r["e_max"]), expected, places=3)

    def test_mid_hz_is_actually_inner_edge(self):
        # FLAG (mislabelled): mid_HZ_AU is not the HZ midpoint.  Flux
        # there is S ~= 1.0 (0.986-1.011), i.e. it is the inner edge
        # sqrt(L); the geometric-mean HZ centre is 0.39-0.97 AU,
        # 33% farther out for every star (ratio (1/0.32)**0.25).
        # The eccentricity stress test therefore starts planets at
        # the hottest edge of the HZ, not mid-HZ.
        for star in STARS:
            mid = float([r for r in self.ecc
                         if r["system"] == star][0]["mid_HZ_AU"])
            self.assertAlmostEqual(mid, math.sqrt(LUMINOSITY[star]),
                                   delta=0.005)
            s_mid = LUMINOSITY[star] / mid ** 2
            self.assertTrue(0.98 < s_mid < 1.02, (star, s_mid))
            centre = math.sqrt(math.sqrt(LUMINOSITY[star])
                               * math.sqrt(LUMINOSITY[star] / 0.32))
            self.assertAlmostEqual(centre / mid, (1.0 / 0.32) ** 0.25,
                                   delta=0.02)

    def test_time_habitable_circular_rows(self):
        for r in self.ecc:
            if float(r["e_max"]) == 0.0:
                self.assertEqual(float(r["time_habitable_pct"]), 100.0)
        self.assertEqual(time_habitable_pct(0.0), 100.0)

    def test_time_habitable_does_not_reproduce(self):
        # FLAG (non-reproducing): printed 68.4% (45 deg) and 72.0%
        # (60 deg), identical for all four stars.  Kepler
        # time-weighted fractions at s_mid=1.0 with the grid's own
        # 0.32-1.0 thresholds are 63.0% and 74.3%; with the README's
        # cited 0.2-1.1 criteria, 66.5% and 76.2%.  Neither matches.
        self.assertAlmostEqual(time_habitable_pct(0.408), 62.99, places=2)
        self.assertAlmostEqual(time_habitable_pct(0.764), 74.32, places=2)
        self.assertAlmostEqual(time_habitable_pct(0.408, lo=0.2, hi=1.1),
                               66.54, places=2)
        self.assertAlmostEqual(time_habitable_pct(0.764, lo=0.2, hi=1.1),
                               76.21, places=2)
        printed = {(int(r["mutual_incl_deg"]),
                    float(r["time_habitable_pct"])) for r in self.ecc}
        self.assertEqual(printed, {(0, 100.0), (30, 100.0),
                                   (45, 68.4), (60, 72.0)})
        # Identical across stars cannot hold exactly either: s_mid
        # ranges 0.986-1.011, and at e=0.764 apoapsis flux sits near
        # the 0.32 floor, so the true fraction swings 66.2-74.2%.
        vals = []
        for star in STARS:
            mid = float([r for r in self.ecc
                         if r["system"] == star][0]["mid_HZ_AU"])
            vals.append(time_habitable_pct(
                0.764, s_mid=LUMINOSITY[star] / mid ** 2))
        self.assertAlmostEqual(min(vals), 66.25, places=2)
        self.assertAlmostEqual(max(vals), 74.20, places=2)

    def test_time_habitable_ordering_paradox_explained(self):
        # Printed time-in-HZ rises from 45 to 60 deg despite e_max
        # nearly doubling.  That ordering is real (Kepler dwell near
        # apoapsis, where flux ~1/(1+e)^2 = 0.32 at e=0.764, just
        # inside the cold edge) -- 63.0% -> 74.3% recomputed -- but
        # it is fragile: a slightly colder floor (0.35) collapses
        # the 60 deg value to 49.8%.  No such caveat is stated.
        self.assertLess(time_habitable_pct(0.408), time_habitable_pct(0.764))
        self.assertAlmostEqual(1.0 / (1.0 + 0.764) ** 2, 0.321, places=3)
        self.assertAlmostEqual(time_habitable_pct(0.764, lo=0.35),
                               49.80, places=2)

    def test_kozai_cycle_unverifiable_but_structured(self):
        # Cycle times are constant per star across inclination and
        # differ hugely between binaries (8/18 kyr vs 1217/1824 kyr,
        # ~100x), but with no binary separation/period/companion
        # mass in the package they cannot be recomputed -- recorded
        # here as unverified, structure only.
        cycles = {}
        for star in STARS:
            vals = {int(r["kozai_cycle_kyr"]) for r in self.ecc
                    if r["system"] == star}
            self.assertEqual(len(vals), 1, star)
            cycles[star] = vals.pop()
        self.assertEqual(cycles, {"70 Oph A": 8, "70 Oph B": 18,
                                  "61 Cyg A": 1217, "61 Cyg B": 1824})
        self.assertAlmostEqual(cycles["61 Cyg A"] / cycles["70 Oph A"],
                               152.125, places=3)

    def test_ecc_mid_matches_grid_hz_boundary(self):
        # Cross-file consistency: each mid_HZ_AU sits at the grid's
        # hot/habitable boundary (between last hot and first
        # habitable row), confirming the inner-edge reading above.
        for star in STARS:
            mid = float([r for r in self.ecc
                         if r["system"] == star][0]["mid_HZ_AU"])
            rows = self.by_star[star]
            last_hot = max(float(r["a_AU"]) for r in rows if "hot" in r["zone"])
            first_hab = min(float(r["a_AU"]) for r in rows
                            if r["zone"] == "habitable zone")
            self.assertTrue(last_hot - 0.05 <= mid <= first_hab,
                            (star, last_hot, mid, first_hab))


if __name__ == "__main__":
    unittest.main()
