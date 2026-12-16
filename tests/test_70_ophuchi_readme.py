"""Worked experiment for research/70-ophuchi/README.md.

What this computes
------------------
Checks the 70 Ophiuchi AB habitability-screening package fetched
2026-12-16 from bordode/cloud9-assembly-index (master): README.md,
70oph_assembly_index.json, 70oph_planet_grid.csv,
70oph_eccentricity_test.csv and 70oph_life_prospects_report.pdf.
Files resolve repo-layout first (../research/70-ophuchi/... relative
to tests/ at the repo root), then the sandbox copies under
../sources/70-ophuchi/ preserving repo-relative paths.

Recomputed from the stated stellar parameters (A: 0.88 Msun,
0.53 Lsun; B: 0.75 Msun, 0.15 Lsun): incident flux S = L/a^2,
equilibrium temperature Teq = 255 K * S^(1/4) (the normalisation
the grid itself uses), Kepler period 365.25*sqrt(a^3/M) days, the
flux-criteria habitable-zone radii sqrt(L/S), the Kozai-Lidov
critical angle acos(sqrt(3/5)) and peak eccentricity
sqrt(1 - (5/3)cos^2 i), binary periastron/apastron, and -- for the
PDF's stated test orbits (A @ 0.93 AU, B @ 0.45 AU), which appear
in neither CSV nor JSON -- the exact Keplerian time fraction inside
the stated 0.2-1.1 S_earth flux band if e stayed at e_max.
Schema/count guards cover both CSVs, the JSON index, the README
contents table and quick-start snippet, and the PDF (2 pages,
ASCII85/Flate text extracted with stdlib only).  No repo code is
run (the package contains no scripts); no network.

What this does NOT show
-----------------------
Anything about whether 70 Oph AB actually has habitable planets,
whether the cited papers (Li et al. ApJ doi:10.3847/1538-4357/ae9f52;
arXiv:2608.13243) say what the README attributes to them, or whether
the stellar parameters, rotation periods, giant-planet exclusions
and 16.6 ly distance are correct -- those are taken as stated
inputs and only checked for internal consistency.  The
time_habitable_pct column cannot be reproduced from anything in
the package: no generating script, orbit semi-major axis (in CSV/
JSON), flux-band application, or Kozai-cycle averaging method is
given, so only its consistency with the README/PDF prose and with
the constant-e_max Keplerian bound is checked.  Tidal-locking
verdicts likewise have no stated model (no planet mass/radius/age
or dissipation factor), so they are flagged, not verified.
"""

import base64
import csv
import io
import json
import math
import re
import unittest
import zlib
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CANDIDATE_ROOTS = [_HERE.parent, _HERE.parent / "sources" / "70-ophuchi"]
PKG = Path("research") / "70-ophuchi"
FILES = ("README.md", "70oph_assembly_index.json",
         "70oph_planet_grid.csv", "70oph_eccentricity_test.csv",
         "70oph_life_prospects_report.pdf")
# Directory listing fetched 2026-12-16 (name -> size in bytes).
LISTING = {"70oph_assembly_index.json": 3215,
           "70oph_eccentricity_test.csv": 224,
           "70oph_life_prospects_report.pdf": 4351,
           "70oph_planet_grid.csv": 1505,
           "README.md": 2269}
STARS = {"70 Oph A": {"key": "70_Oph_A", "mass": 0.88, "lum": 0.53},
         "70 Oph B": {"key": "70_Oph_B", "mass": 0.75, "lum": 0.15}}


def load_bytes(name):
    for root in _CANDIDATE_ROOTS:
        path = root / PKG / name
        if path.is_file():
            return path.read_bytes()
    raise FileNotFoundError("%s not found under %s" % (name, _CANDIDATE_ROOTS))


def pdf_text(data):
    out = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", data, re.S):
        try:
            raw = zlib.decompress(base64.a85decode(m.group(1).strip(),
                                                   adobe=True))
        except Exception:
            continue
        out += [t.decode("latin-1") for t in
                re.findall(rb"\((?:[^()\\]|\\.)*\)\s*Tj", raw)]
    return " ".join(out).replace("\\(", "(").replace("\\)", ")")


def flux(lum, a):
    return lum / a ** 2


def teq(s):
    return 255.0 * s ** 0.25


def period_days(mass, a):
    return 365.25 * math.sqrt(a ** 3 / mass)


def time_in_flux_band(lum, a, e, s_lo=0.2, s_hi=1.1):
    """Exact Keplerian time fraction with s_lo <= L/r^2 <= s_hi,
    eccentricity held constant.  r = a(1 - e cos E),
    M = E - e sin E; time fraction = dM / 2pi."""
    r_min, r_max = a * (1 - e), a * (1 + e)
    lo, hi = math.sqrt(lum / s_hi), math.sqrt(lum / s_lo)
    if r_max < lo or r_min > hi:
        return 0.0
    # E where r crosses each bound (r increases with E on [0, pi]).
    def frac_below(r_bound):
        if r_bound <= r_min:
            return 0.0
        if r_bound >= r_max:
            return 1.0
        cos_e = (1 - r_bound / a) / e
        ecc_anom = math.acos(max(-1.0, min(1.0, cos_e)))
        return (ecc_anom - e * math.sin(ecc_anom)) / math.pi
    return frac_below(hi) - frac_below(lo)


class Test70OphuchiReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = {n: load_bytes(n) for n in FILES}
        cls.readme = cls.raw["README.md"].decode("utf-8")
        cls.index = json.loads(cls.raw["70oph_assembly_index.json"])
        cls.ai = cls.index["assembly_index"]
        cls.grid = list(csv.DictReader(io.StringIO(
            cls.raw["70oph_planet_grid.csv"].decode("utf-8"))))
        cls.ecc = list(csv.DictReader(io.StringIO(
            cls.raw["70oph_eccentricity_test.csv"].decode("utf-8"))))
        cls.pdf = pdf_text(cls.raw["70oph_life_prospects_report.pdf"])

    # -- package inventory / schemas ------------------------------------

    def test_fetched_files_match_listing_sizes(self):
        for name, size in LISTING.items():
            self.assertEqual(len(self.raw[name]), size, name)

    def test_readme_contents_table_omits_pdf(self):
        for name in ("70oph_assembly_index.json", "70oph_planet_grid.csv",
                     "70oph_eccentricity_test.csv"):
            self.assertIn("`%s`" % name, self.readme)
        # FLAG (inventory): the directory holds a fifth file,
        # 70oph_life_prospects_report.pdf (4351 bytes, the largest
        # in the package), which the Contents table never mentions;
        # the quick start likewise says "Upload the three files".
        # A reader following the README never learns the PDF exists.
        self.assertNotIn("70oph_life_prospects_report.pdf", self.readme)
        self.assertNotIn(".pdf", self.readme)
        self.assertIn("Upload the three files", self.readme)
        self.assertEqual(len(LISTING), 5)

    def test_json_schema_and_stated_parameters(self):
        self.assertEqual(self.index["project"],
                         "70-ophiuchi-life-prospects")
        self.assertEqual(self.index["schema_version"], "1.0")
        self.assertEqual(self.index["generated"], "2026-10-10")
        self.assertIn("Generated October 10, 2026", self.readme)
        sys_ = self.ai["system"]
        self.assertEqual(sys_["name"], "70 Ophiuchi AB")
        self.assertEqual(sys_["distance_ly"], 16.6)
        self.assertIn("16.6 light-years", self.readme)
        self.assertAlmostEqual(16.6 / 3.26156, 5.090, places=3)  # pc
        self.assertEqual(sys_["separation_AU"], 23.3)
        self.assertEqual(sys_["binary_eccentricity"], 0.4995)
        for star, spec in STARS.items():
            entry = sys_["stars"][spec["key"]]
            self.assertEqual(entry["mass_solar"], spec["mass"])
            self.assertEqual(entry["luminosity_solar"], spec["lum"])
        self.assertEqual(sys_["stars"]["70_Oph_A"]["type"], "K0V")
        self.assertEqual(sys_["stars"]["70_Oph_B"]["type"], "K4V")
        self.assertEqual(sys_["stars"]["70_Oph_A"]["rotation_days"], 19.89)
        self.assertEqual(sys_["stars"]["70_Oph_B"]["rotation_days"], 29.72)
        self.assertEqual(self.ai["habitable_zones"]
                         ["flux_criteria_S_earth"], [0.2, 1.1])
        self.assertIn("flux criteria: 0.2-1.1 S_earth", self.readme)

    def test_grid_schema_counts_and_steps(self):
        self.assertEqual(list(self.grid[0]),
                         ["star", "a_AU", "S_eff", "T_eq_K",
                          "period_days", "zone"])
        self.assertEqual(len(self.grid), 29)
        for star, n, lo, hi in (("70 Oph A", 18, 0.50, 1.35),
                                ("70 Oph B", 11, 0.24, 0.74)):
            rows = [r for r in self.grid if r["star"] == star]
            self.assertEqual(len(rows), n)
            axes = [float(r["a_AU"]) for r in rows]
            self.assertEqual((axes[0], axes[-1]), (lo, hi))
            for x, y in zip(axes, axes[1:]):
                self.assertAlmostEqual(y - x, 0.05, places=9)
        zones = {r["zone"] for r in self.grid}
        self.assertEqual(zones, {"habitable zone",
                                 "too hot (> recent Venus)",
                                 "too cold (< early Mars)"})
        hab = [r for r in self.grid if r["zone"] == "habitable zone"]
        self.assertEqual(len(hab), 17)  # 11 around A, 6 around B

    def test_eccentricity_csv_matches_json_exactly(self):
        self.assertEqual(list(self.ecc[0]),
                         ["star", "mutual_incl_deg", "e_max",
                          "time_habitable_pct"])
        self.assertEqual(len(self.ecc), 8)
        for row, entry in zip(self.ecc,
                              self.ai["eccentricity_stress_test"]):
            self.assertEqual(row["star"], entry["star"])
            self.assertEqual(int(row["mutual_incl_deg"]),
                             entry["mutual_incl_deg"])
            self.assertEqual(float(row["e_max"]), entry["e_max"])
            self.assertEqual(float(row["time_habitable_pct"]),
                             entry["time_habitable_pct"])

    # -- grid recomputation ---------------------------------------------

    def test_grid_flux_teq_period_recompute(self):
        # Every one of the 29 rows reproduces from the stated
        # L and M: S = L/a^2, Teq = 255*S^(1/4) K,
        # P = 365.25*sqrt(a^3/M) d, all within printed rounding
        # (S to 0.001, Teq/period to 0.1).
        for r in self.grid:
            spec = STARS[r["star"]]
            a = float(r["a_AU"])
            s = flux(spec["lum"], a)
            self.assertAlmostEqual(s, float(r["S_eff"]), delta=0.0006)
            self.assertAlmostEqual(teq(s), float(r["T_eq_K"]), delta=0.06)
            self.assertAlmostEqual(period_days(spec["mass"], a),
                                   float(r["period_days"]), delta=0.06)

    def test_grid_monotonicity(self):
        for star in STARS:
            rows = [r for r in self.grid if r["star"] == star]
            for col, rising in (("S_eff", False), ("T_eq_K", False),
                                ("period_days", True)):
                vals = [float(r[col]) for r in rows]
                pairs = zip(vals, vals[1:])
                self.assertTrue(all(y > x if rising else y < x
                                    for x, y in pairs), (star, col))

    def test_key_results_match_grid_habitable_rows(self):
        # README headline ranges are exactly the rounded extrema of
        # the grid's "habitable zone" rows, and equal the JSON
        # modeled_range_AU / Teq_range_K / period_days.
        expect = {"70 Oph A": ((0.75, 1.25), (195, 251), (253, 544)),
                  "70 Oph B": ((0.39, 0.64), (198, 254), (103, 216))}
        for star, (axes, teqs, pers) in expect.items():
            rows = [r for r in self.grid
                    if r["star"] == star and r["zone"] == "habitable zone"]
            self.assertEqual((float(rows[0]["a_AU"]),
                              float(rows[-1]["a_AU"])), axes)
            self.assertEqual((round(float(rows[-1]["T_eq_K"])),
                              round(float(rows[0]["T_eq_K"]))), teqs)
            self.assertEqual((round(float(rows[0]["period_days"])),
                              round(float(rows[-1]["period_days"]))), pers)
            hz = self.ai["habitable_zones"][STARS[star]["key"]]
            self.assertEqual(tuple(hz["modeled_range_AU"]), axes)
            self.assertEqual(tuple(hz["Teq_range_K"]), teqs)
            self.assertEqual(tuple(hz["period_days"]), pers)
        self.assertIn("habitable orbits 0.75-1.25 AU, Teq 195-251 K, "
                      "253-544 day years", self.readme)
        self.assertIn("habitable orbits 0.39-0.64 AU, Teq 198-254 K, "
                      "103-216 day years", self.readme)

    def test_flux_criteria_do_not_match_any_hz_range(self):
        # FLAG (three inconsistent HZ definitions): the stated flux
        # criteria 0.2-1.1 S_earth imply HZ radii sqrt(L/1.1) to
        # sqrt(L/0.2): A 0.694-1.628 AU, B 0.369-0.866 AU.  Neither
        # the JSON conservative_AU (A 0.55-1.32, B 0.29-0.70) nor
        # the modeled/grid range (A 0.75-1.25, B 0.39-0.64) matches
        # those radii, and the README never explains the difference.
        self.assertAlmostEqual(math.sqrt(0.53 / 1.1), 0.694, places=3)
        self.assertAlmostEqual(math.sqrt(0.53 / 0.2), 1.628, places=3)
        self.assertAlmostEqual(math.sqrt(0.15 / 1.1), 0.369, places=3)
        self.assertAlmostEqual(math.sqrt(0.15 / 0.2), 0.866, places=3)
        for star in STARS:
            hz = self.ai["habitable_zones"][STARS[star]["key"]]
            self.assertNotAlmostEqual(hz["conservative_AU"][0],
                                      math.sqrt(STARS[star]["lum"] / 1.1),
                                      places=2)
            self.assertNotAlmostEqual(hz["modeled_range_AU"][1],
                                      math.sqrt(STARS[star]["lum"] / 0.2),
                                      places=2)

    def test_grid_zone_labels_vs_flux_and_conservative(self):
        # FLAG (labels contradict both stated criteria): grid rows
        # inside the 0.2-1.1 flux band are labelled uninhabitable
        # (A 0.70 AU S=1.082 "too hot", A 1.30 AU S=0.314 and
        # B 0.69 AU S=0.315 "too cold"), and rows at the JSON
        # conservative edges are labelled too hot/cold too
        # (A 0.55 AU is the conservative inner edge yet "too hot").
        # The labels in fact just restate modeled_range_AU.
        by = {(r["star"], float(r["a_AU"])): r for r in self.grid}
        for star, a in (("70 Oph A", 0.70), ("70 Oph A", 1.30),
                        ("70 Oph B", 0.69)):
            s = float(by[(star, a)]["S_eff"])
            self.assertTrue(0.2 <= s <= 1.1, (star, a, s))
            self.assertNotEqual(by[(star, a)]["zone"], "habitable zone")
        self.assertEqual(by[("70 Oph A", 0.55)]["zone"],
                         "too hot (> recent Venus)")
        self.assertEqual(self.ai["habitable_zones"]["70_Oph_A"]
                         ["conservative_AU"][0], 0.55)
        # Conservative edges imply Seff ~1.75-1.78 / ~0.30-0.31
        # (recent-Venus/early-Mars-like), not the cited 1.1/0.2.
        self.assertAlmostEqual(flux(0.53, 0.55), 1.752, places=3)
        self.assertAlmostEqual(flux(0.53, 1.32), 0.304, places=3)
        self.assertAlmostEqual(flux(0.15, 0.29), 1.784, places=3)
        self.assertAlmostEqual(flux(0.15, 0.70), 0.306, places=3)
        # Modeled edges imply Seff 0.94-0.99 inner, 0.34-0.37
        # outer -- a third, unstated criterion.
        self.assertAlmostEqual(flux(0.53, 0.75), 0.942, places=3)
        self.assertAlmostEqual(flux(0.15, 0.64), 0.366, places=3)

    # -- Kozai-Lidov stress test ----------------------------------------

    def test_kozai_critical_angle_and_emax(self):
        crit = math.degrees(math.acos(math.sqrt(3 / 5)))
        self.assertAlmostEqual(crit, 39.232, places=3)
        self.assertIn("< 39.2 deg", self.readme)  # rounds correctly
        for incl, e_printed in ((0, 0.0), (30, 0.0),
                                (45, 0.408), (60, 0.764)):
            if incl <= crit:
                e = 0.0
            else:
                e = math.sqrt(1 - 5 / 3 * math.cos(
                    math.radians(incl)) ** 2)
            self.assertAlmostEqual(e, e_printed, delta=0.0006)
        # Same e_max for both stars at each inclination, as the
        # quadrupole formula (inclination only) requires.
        for incl in ("0", "30", "45", "60"):
            es = {r["e_max"] for r in self.ecc
                  if r["mutual_incl_deg"] == incl}
            self.assertEqual(len(es), 1)

    def test_time_habitable_prose_vs_table(self):
        at45 = sorted(float(r["time_habitable_pct"]) for r in self.ecc
                      if r["mutual_incl_deg"] == "45")
        self.assertEqual(at45, [84.7, 90.8])
        # README "~85-91%" is the rounded span: reproduces.
        self.assertEqual([round(x) for x in at45], [85, 91])
        self.assertIn("~85-91%", self.readme)
        for r in self.ecc:
            if int(r["mutual_incl_deg"]) < 39.2:
                self.assertEqual(float(r["time_habitable_pct"]), 100.0)
        self.assertIn("remain in habitable flux 100% of modeled time",
                      self.readme)
        # Monotone decreasing in inclination for each star.
        for star in STARS:
            vals = [float(r["time_habitable_pct"]) for r in self.ecc
                    if r["star"] == star]
            self.assertTrue(all(y <= x for x, y in zip(vals, vals[1:])))

    def test_time_habitable_not_reproducible_from_package(self):
        # FLAG (underivable headline numbers): neither CSV nor JSON
        # states the test orbit's semi-major axis, and no script or
        # method (constant e_max vs Kozai-cycle average, flux band
        # applied) is given anywhere.  The PDF alone reveals the
        # orbits (A @ 0.93 AU, B @ 0.45 AU).  Even with those, the
        # exact Keplerian time fraction in the stated 0.2-1.1 band
        # at constant e = e_max(45 deg) = 0.408 is 81.6% (A) and
        # 76.2% (B), not the printed 90.8% / 84.7% -- so the column
        # must involve unstated cycle averaging and cannot be
        # checked, only bounded: it lies above the constant-e_max
        # value, as cycle averaging (e below max most of the cycle)
        # would produce.
        self.assertNotIn("0.93", self.readme)
        self.assertIn("70 Oph A @ 0.93 AU", self.pdf)
        self.assertIn("70 Oph B @ 0.45 AU", self.pdf)
        e45 = math.sqrt(1 - 5 / 3 * 0.5)
        self.assertAlmostEqual(
            100 * time_in_flux_band(0.53, 0.93, e45), 81.6, delta=0.1)
        self.assertAlmostEqual(
            100 * time_in_flux_band(0.15, 0.45, e45), 76.2, delta=0.1)
        self.assertLess(81.6, 90.8)
        self.assertLess(76.2, 84.7)
        # Circular test orbits sit inside the flux band, so the
        # 100% rows are at least self-consistent.
        self.assertTrue(0.2 <= flux(0.53, 0.93) <= 1.1)
        self.assertTrue(0.2 <= flux(0.15, 0.45) <= 1.1)

    def test_pdf_periastron_flux_claim(self):
        # FLAG (PDF number does not reproduce): "deep periastron
        # summers (up to ~2.7x Earth flux at e=0.41)".  At the
        # PDF's own test orbits, periastron flux S0/(1-e)^2 is
        # 0.613/0.350 = 1.75x (A @ 0.93 AU) and 0.741/0.350 =
        # 2.12x (B @ 0.45 AU).  2.7x would need S0 ~ 0.94, i.e.
        # the inner modeled edge of A (0.75 AU), not a test orbit.
        e = 0.408
        self.assertAlmostEqual(flux(0.53, 0.93) / (1 - e) ** 2,
                               1.75, delta=0.01)
        self.assertAlmostEqual(flux(0.15, 0.45) / (1 - e) ** 2,
                               2.12, delta=0.01)
        self.assertAlmostEqual(flux(0.53, 0.75) / (1 - e) ** 2,
                               2.69, delta=0.01)
        self.assertIn("2.7x Earth flux", self.pdf)

    # -- binary / tidal / giant-planet claims ---------------------------

    def test_binary_geometry_vs_hz(self):
        sep, e = 23.3, 0.4995
        self.assertAlmostEqual(sep * (1 - e), 11.66, places=2)
        self.assertAlmostEqual(sep * (1 + e), 34.94, places=2)
        self.assertIn("~23 AU binaries", self.readme)
        # Even at periastron the companion is >8x farther than the
        # outermost modeled HZ orbit (1.25 AU): S-type geometry is
        # at least not self-contradictory.
        self.assertGreater(sep * (1 - e) / 1.25, 9.0)

    def test_tidal_locking_verdicts_underivable(self):
        hz = self.ai["habitable_zones"]
        self.assertFalse(hz["70_Oph_A"]["tidal_locking"])
        self.assertTrue(hz["70_Oph_B"]["tidal_locking"])
        self.assertIn("no tidal locking", self.readme)
        self.assertIn("likely tidally locked", self.readme)
        # FLAG (no stated model): nothing in the package (planet
        # mass/radius, system age, dissipation) lets a reader
        # derive either verdict, and the one timescale given cuts
        # against a naive reading -- both stars rotate far faster
        # than any HZ orbit (A 19.89 d vs 253-544 d; B 29.72 d vs
        # 103-216 d), so B's "likely tidally locked" rests entirely
        # on an unstated locking-timescale estimate.
        self.assertLess(19.89, 253)
        self.assertLess(29.72, 103)
        for token in ("system age", "Gyr", "dissipation", "locking timescale"):
            self.assertNotIn(token, self.readme)
            self.assertNotIn(token, json.dumps(self.index))

    def test_no_giant_planets_claim_overstates_exclusions(self):
        self.assertIn("No giant planets exist in either habitable zone",
                      self.readme)
        excl = self.ai["system"]["giant_planet_exclusions"]
        self.assertIn("Jupiter-mass or greater ruled out interior "
                      "to 5 AU", excl["A"])
        self.assertIn("~0.3 Mjup sensitivity at 1 AU", excl["A"])
        self.assertIn("> ~0.25-0.3 Mjup ruled out inside 0.5 AU",
                      excl["B"])
        # FLAG (overstatement): the JSON exclusions do not support
        # the README's flat claim.  For B they cover only inside
        # 0.5 AU, leaving 0.50-0.64 AU of its own modeled HZ
        # (0.39-0.64) uncovered, and only above ~0.25-0.3 Mjup;
        # for A only Jupiter-mass-and-up is "ruled out" (0.3 Mjup
        # is a sensitivity, not an exclusion).  Sub-Jupiter giants
        # in either HZ are not excluded by the stated data.
        self.assertLess(0.5, 0.64)
        self.assertAlmostEqual(0.64 - 0.5, 0.14, places=9)

    # -- README quick start / sources / caveats -------------------------

    def test_quick_start_snippet_against_data(self):
        self.assertIn('idx = json.load(open("70oph_assembly_index.json"))'
                      '["assembly_index"]', self.readme)
        self.assertIn('print(idx["habitable_zones"]["70_Oph_A"])',
                      self.readme)
        self.assertIn('grid[grid.zone == "habitable zone"]', self.readme)
        # The snippet's keys/column exist and select 17 rows.
        self.assertIn("70_Oph_A", self.ai["habitable_zones"])
        self.assertEqual(sum(r["zone"] == "habitable zone"
                             for r in self.grid), 17)
        # FLAG (undeclared dependency): the snippet imports pandas,
        # but the package states no requirements/install step; the
        # Cloud9 instructions upload files only.  (Not run here:
        # stdlib-only test, pandas availability unverified.)
        self.assertIn("import json, pandas as pd", self.readme)
        self.assertNotIn("pip install", self.readme)
        self.assertNotIn("requirements", self.readme.lower())

    def test_sources_consistent_readme_vs_json(self):
        self.assertIn("doi:10.3847/1538-4357/ae9f52", self.readme)
        self.assertIn("arXiv:2608.13243", self.readme)
        src = self.ai["sources"]
        self.assertEqual(src[0]["doi"], "10.3847/1538-4357/ae9f52")
        self.assertEqual(src[1]["arxiv"], "2608.13243")
        self.assertIn("A Century of Radial Velocity", self.readme)
        self.assertIn("gamma Leo", self.readme)
        # Identifiers only: whether the papers support the claims
        # is unverified (no network in this test).

    def test_caveats_present(self):
        self.assertIn("simplified analytic screening, not a full "
                      "N-body integration", self.readme)
        self.assertIn("no planets have actually been detected",
                      self.readme)
        self.assertIn("stellar activity is\nsignificant", self.readme)
        self.assertIn("theoretically less efficient", self.readme)

    # -- PDF guards ------------------------------------------------------

    def test_pdf_structure_and_dates(self):
        data = self.raw["70oph_life_prospects_report.pdf"]
        self.assertTrue(data.startswith(b"%PDF-1.4"))
        self.assertIn(b"/Count 2", data)
        self.assertIn(b"ReportLab", data)
        # FLAG (date drift): README/JSON say generated 2026-10-10;
        # the PDF metadata CreationDate is 2026-10-11 02:38 UTC.
        self.assertIn(b"D:20261011023855", data)
        # FLAG (blank page): page 2's content stream decodes to
        # only a transform -- the 2-page report's second page is
        # empty.  All extracted text comes from page 1.
        streams = re.findall(rb"stream\r?\n(.*?)endstream", data, re.S)
        self.assertEqual(len(streams), 2)
        page2 = zlib.decompress(base64.a85decode(streams[1].strip(),
                                                 adobe=True))
        self.assertNotIn(b"Tj", page2)

    def test_pdf_tables_match_readme_and_csv(self):
        for token in ("0.75-1.25", "195-251", "253-544",
                      "0.39-0.64", "198-254", "103-216",
                      "90.8%", "84.7%", "84.6%", "81.9%",
                      "39.2 deg", "85-91%"):
            self.assertIn(token, self.pdf)
        # FLAG (mislabelled table): the PDF heads this table
        # "conservative recent-Venus / early-Mars limits" but lists
        # the modeled ranges (0.75-1.25 / 0.39-0.64), not the JSON
        # conservative_AU (0.55-1.32 / 0.29-0.70), which appears
        # nowhere in the PDF.
        self.assertIn("conservative recent-Venus / early-Mars", self.pdf)
        self.assertNotIn("0.55-1.32", self.pdf)
        self.assertNotIn("0.29-0.70", self.pdf)
        # PDF-only claim with no source in package: published
        # simulations "only 1.5-1.8% becoming uninhabitable" is
        # asserted without citation detail; unverified here.
        self.assertIn("1.5-1.8% becoming uninhabitable", self.pdf)
        self.assertNotIn("1.5-1.8", self.readme)


if __name__ == "__main__":
    unittest.main()
