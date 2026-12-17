"""Worked experiment for docs/euclid-dr1-foundation-signal.md (note 13).

What this computes
------------------
From the numbers stated in the note, parsed from the text where
practicable: the survey-geometry arithmetic (1,900 square degrees
as a share of the full sky, 41,253 square degrees by geometry;
"about 14%" implying a planned Euclid survey area of about
13,571 square degrees, about 32.9% of the full sky, with about
11,671 square degrees still to come; and the 9,500-full-Moons
area, which implies exactly 0.200 square degrees per full Moon
and a lunar disc diameter of 30.3 arcminutes -- bracketed by the
reference diameters 30 and 31 arcminutes, which give 1,865 and
1,992 square degrees); surface densities per square degree, per
square arcminute, and per full-Moon area for the stated galaxy,
quasar-candidate, spectra, and strong-lensing-candidate counts;
ratios among those stated threshold figures (e.g. one lensing
candidate per 60,000 galaxies at the stated figures); Poisson
counting-noise scales for each count, plus a labelled toy
uniform-density scaling of every count to the full planned
survey (a factor 1/0.14) and a labelled toy Poisson null for
counts in 100-square-degree cells -- the arithmetic shape of the
note's "null models kept explicit" caution.  Plus framing
guards: lane/limit caveats on the face of the note, chronology
(12 Nov 2026 release, note 14 days later, full DR1 due
mid-2027), agreement between the body figures and the repeated
figures in Sources, and attribution.  Note resolves repo-layout
first (docs/<note> beside tests/), then the sandbox sources/
fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about Euclid itself, the cosmic web, or assembly.  The
note gives no redshift range, depth, volume, completeness,
purity, or uncertainties, so no volume density, no 3D-map size,
and no candidate confirmation rate can be computed from it; the
uniform-density scaling and Poisson cell null are toys with
invented assumptions (uniform sky density, independent counts),
labelled as such, not Euclid forecasts.  No assembly index is
measured -- the note says so itself.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 THE BILLION-OBJECT TOTAL CANNOT BE REBUILT FROM THE
    PARTS: "more than a billion objects" is stated, but the only
    plausibly disjoint named populations, over 900 million
    galaxies + over 60 million quasar candidates, sum at their
    stated figures to 960 million -- 40 million short of a
    billion -- and the note never says whether quasar candidates
    are counted inside or beside the galaxies, nor what other
    object classes (e.g. stars) fill the gap.  The spectra
    (160 million sources) and lensing candidates (15,000) are
    presumably subsets, but the note does not say that either.
    Because every figure is an "over", the true total may well
    exceed a billion; it just cannot be verified from the note.
  * FLAG 2 THRESHOLD FIGURES, NO TOLERANCES OR UNCERTAINTIES:
    every count is one-sided ("over", "more than") or vague
    ("around 15,000", "about 14%"), so every ratio and density
    computed here is arithmetic on the stated thresholds, not a
    measured ratio -- e.g. quasars/galaxies = 6.67% at the
    thresholds, but with both counts only lower-bounded the true
    ratio is unconstrained by the note.  No uncertainty,
    completeness, or candidate-purity figure appears anywhere,
    so "candidates" cannot be turned into confirmed counts.
  * FLAG 3 NO DEPTH, VOLUME, OR COMPARATOR: no redshift range,
    magnitude limit, or survey volume is stated, so the "3D map"
    has no computable volume and "largest-ever" (body) /
    "best-ever" (the cited ESA headline) has no comparator area
    or volume in the note to check the superlative against.
    Likewise "first major batch" is stated with no earlier-batch
    figures, and "mid-2027" is not a date that can be checked
    beyond being after the note.
  * FLAG 4 PROXIES NAMED, NONE QUANTIFIED: halo concentration,
    the subhalo mass function, and galaxy/cluster placement are
    named as assembly proxies with no values, samples, or null
    model stated, so the Cloud-9 reading is, as the note itself
    frames it, a measurement-surface claim only.
Clean: 1,900 / 9,500 = 0.200 square degrees per full Moon
exactly, implying a 30.3-arcminute lunar disc, consistent with
the 30-31 arcminute reference range; 1,900 square degrees at
14% implies a planned area of ~13,571 square degrees (~32.9% of
the full sky, itself 4.61% covered so far); body and Sources
figures agree exactly; 12 Nov -> 26 Nov 2026 is 14 days, with
mid-2027 still in the future at the note date.
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "euclid-dr1-foundation-signal.md"


def _load():
    for p in (_ROOT / "docs" / _NAME,
              _ROOT / "sources" / "docs" / _NAME,
              _ROOT / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _num(s):
    return float(s.replace(",", ""))


class EuclidDR1FoundationNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        # Stated figures, parsed from the body of the note.
        pats = {
            "moons": r"as big as ([\d,]+) full Moons",
            "galaxies_m": r"over ([\d,]+) million galaxies",
            "lenses": r"around ([\d,]+) strong gravitational "
                      r"lensing candidates",
            "quasars_m": r"over ([\d,]+) million quasar candidates",
            "spectra_m": r"spectra from more than ([\d,]+) million "
                         r"sources",
            "area": r"from ([\d,]+) square degrees of sky",
            "pct": r"covers about (\d+)% of the total sky area",
        }
        cls.v = {}
        for key, pat in pats.items():
            m = re.search(pat, cls.text)
            assert m, f"stated figure not found: {key}"
            cls.v[key] = _num(m.group(1))
        cls.galaxies = cls.v["galaxies_m"] * 1e6
        cls.quasars = cls.v["quasars_m"] * 1e6
        cls.spectra = cls.v["spectra_m"] * 1e6
        cls.lenses = cls.v["lenses"]
        cls.area = cls.v["area"]

    # --- framing guards -------------------------------------------
    def test_note_has_required_sections_and_lane(self):
        for section in ("## The finding (established)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources", "## Attribution"):
            self.assertIn(section, self.text, section)
        # Lane/limits on the face: ESA summary, verify first,
        # interpretive reading marked as such, no index measured,
        # no detection claimed.
        for phrase in (
                "summarized from ESA's DR1-Foundation release",
                "verify against the release and underlying "
                "catalogues before citing",
                "The Cloud-9 reading is interpretive and marked "
                "as such",
                "DR1-Foundation does not measure a Cloud-9 "
                "assembly index",
                "not, by itself, a detection of non-stochastic "
                "assembly",
                "not as proof of assembly",
                "null models and provenance labels kept explicit",
                "Compiled from ESA's release — verify against the "
                "release and catalogues before citing"):
            self.assertIn(phrase, self.text, phrase)

    def test_attribution_and_sources(self):
        self.assertIn("Cloud-9 Research Collective", self.text)
        self.assertIn("Research note prepared by Ari for Dean "
                      "Bordode", self.text)
        self.assertIn("attributed to ESA's Euclid DR1-Foundation "
                      "release", self.text)
        self.assertIn('ESA, "Euclid lays the foundation for its '
                      'best-ever 3D map of the Universe" '
                      '(12 November 2026)', self.text)

    def test_chronology_coherent(self):
        self.assertIn("released DR1-Foundation on 12 November 2026",
                      self.text)
        self.assertIn("Research note — 2026-11-26", self.text)
        self.assertIn("full Data Release 1, due in mid-2027",
                      self.text)
        # Release -> note is exactly 14 days; even taking
        # "mid-2027" as 1 July 2027 (a reference reading, not a
        # stated date) it is 231 days after the release and 217
        # after the note -- future, as the note frames it.
        self.assertEqual(
            (date(2026, 11, 26) - date(2026, 11, 12)).days, 14)
        self.assertEqual(
            (date(2027, 7, 1) - date(2026, 11, 12)).days, 231)
        self.assertEqual(
            (date(2027, 7, 1) - date(2026, 11, 26)).days, 217)
        # FLAG 3 (part): "mid-2027" and "first major batch" carry
        # no checkable date or earlier-batch figures.
        self.assertIn("its first major batch of mission data",
                      self.text)
        self.assertNotIn("2027-", self.text)

    def test_body_and_sources_figures_agree(self):
        # Every figure is repeated in Sources; both copies must
        # carry the same stated values.
        self.assertEqual(
            (self.v["galaxies_m"], self.v["lenses"],
             self.v["quasars_m"], self.v["spectra_m"],
             self.v["area"], self.v["pct"], self.v["moons"]),
            (900.0, 15000.0, 60.0, 160.0, 1900.0, 14.0, 9500.0))
        for phrase in ("over 900 million galaxies",
                       "around 15,000 strong gravitational lensing "
                       "candidates",
                       "over 60 million quasar candidates",
                       "spectra from more than 160 million sources",
                       "1,900 square degrees",
                       "about 14% of Euclid's planned survey area"):
            # Body wording differs slightly for area/percent, so
            # these exact strings are the Sources copies; the
            # counts appear in both body and Sources.
            self.assertIn(phrase, self.text, phrase)
        for phrase in ("over 900 million galaxies",
                       "over 60 million quasar candidates"):
            self.assertEqual(self.text.count(phrase), 2, phrase)

    # --- worked experiment: survey geometry -----------------------
    def test_area_share_and_planned_survey(self):
        # Full sky by geometry: 4*pi steradians in square degrees.
        full_sky = 4 * math.pi * (180 / math.pi) ** 2
        self.assertAlmostEqual(full_sky, 41252.96, places=2)
        # 1,900 sq deg is 4.61% of the full sky so far.
        self.assertAlmostEqual(self.area / full_sky * 100, 4.606,
                               places=3)
        # At "about 14%", the planned Euclid area is
        # 1900/0.14 = 13,571 sq deg = 32.90% of the full sky,
        # leaving 11,671 sq deg (86%) still to survey; the full
        # survey is 7.14x the area in hand.
        planned = self.area / (self.v["pct"] / 100)
        self.assertAlmostEqual(planned, 13571.43, places=2)
        self.assertAlmostEqual(planned / full_sky * 100, 32.898,
                               places=3)
        self.assertAlmostEqual(planned - self.area, 11671.43,
                               places=2)
        self.assertAlmostEqual(planned / self.area, 7.1429,
                               places=4)
        self.assertEqual(100 - self.v["pct"], 86)
        # If "about 14%" is rounded to the nearest percent, the
        # planned area lies between 13,103 and 14,074 sq deg --
        # the note gives no tolerance, so this is a reading, not
        # a stated range (FLAG 2).
        self.assertAlmostEqual(self.area / 0.145, 13103.45, places=2)
        self.assertAlmostEqual(self.area / 0.135, 14074.07, places=2)
        # Equivalent shapes for scale: a square 43.6 deg on a
        # side, or a circle 49.2 deg across.
        self.assertAlmostEqual(math.sqrt(self.area), 43.589,
                               places=3)
        self.assertAlmostEqual(2 * math.sqrt(self.area / math.pi),
                               49.185, places=3)

    def test_full_moons_area_consistent(self):
        # 1,900 sq deg / 9,500 full Moons = 0.200 sq deg per Moon
        # exactly, implying a lunar disc diameter of
        # 2*sqrt(0.2/pi) = 0.5046 deg = 30.28 arcminutes.
        per_moon = self.area / self.v["moons"]
        self.assertAlmostEqual(per_moon, 0.200, places=12)
        diameter_arcmin = 2 * math.sqrt(per_moon / math.pi) * 60
        self.assertAlmostEqual(diameter_arcmin, 30.278, places=3)
        # Reference check (stated reference values, not note
        # data): a 30-arcminute disc gives 1,865 sq deg for 9,500
        # Moons, a 31-arcminute disc 1,992 -- the stated 1,900
        # sits between, within 2% of the 30-arcminute figure.
        for arcmin, expected in ((30.0, 1865.32), (31.0, 1991.75)):
            disc = math.pi * (arcmin / 60 / 2) ** 2
            self.assertAlmostEqual(self.v["moons"] * disc, expected,
                                   places=2)
        self.assertLess(abs(1865.32 / self.area - 1), 0.02)

    # --- worked experiment: densities and ratios ------------------
    def test_surface_densities_at_stated_figures(self):
        # Per square degree / per square arcminute / per
        # full-Moon area, at the stated threshold figures.
        expected = {
            # count: (per sq deg, per sq arcmin, per Moon area)
            self.galaxies: (473684.21, 131.579, 94736.84),
            self.quasars: (31578.95, 8.772, 6315.79),
            self.spectra: (84210.53, 23.392, 16842.11),
            self.lenses: (7.8947, 0.002193, 1.5789),
        }
        for count, (per_deg, per_arcmin, per_moon) in \
                expected.items():
            self.assertAlmostEqual(count / self.area, per_deg,
                                   delta=0.01)
            self.assertAlmostEqual(count / self.area / 3600,
                                   per_arcmin, delta=0.001)
            self.assertAlmostEqual(count / self.v["moons"],
                                   per_moon, delta=0.01)
        # One lensing candidate per 0.127 sq deg at the stated
        # figures -- about 1.58 per full-Moon patch of sky.
        self.assertAlmostEqual(self.area / self.lenses, 0.12667,
                               places=5)

    def test_ratios_at_stated_figures_and_flag2(self):
        # Ratios of the stated thresholds: quasars are 6.67% of
        # the galaxy figure, spectra 17.78%, lenses 1 per 60,000
        # galaxies and 1 per 4,000 quasar candidates.
        self.assertAlmostEqual(self.quasars / self.galaxies,
                               0.066667, places=6)
        self.assertAlmostEqual(self.spectra / self.galaxies,
                               0.177778, places=6)
        self.assertAlmostEqual(self.galaxies / self.lenses,
                               60000.0, places=6)
        self.assertAlmostEqual(self.quasars / self.lenses,
                               4000.0, places=6)
        self.assertAlmostEqual(self.lenses / self.galaxies,
                               1.6667e-5, delta=1e-9)
        # FLAG 2: both sides of every ratio are one-sided or
        # vague ("over" / "more than" / "around" / "about"), and
        # no uncertainty, completeness, or purity figure appears
        # -- so none of these ratios is a measured ratio.
        for word in ("over 900 million", "over 60 million",
                     "more than 160 million", "around 15,000",
                     "about 14%"):
            self.assertIn(word, self.text, word)
        for absent in ("uncertainty", "completeness", "purity",
                       "confirmed", "±", "error bar"):
            self.assertNotIn(absent, self.text, absent)

    def test_flag1_billion_objects_not_rebuilt_from_parts(self):
        self.assertIn("more than a billion objects", self.text)
        # FLAG 1: galaxies + quasar candidates at their stated
        # figures sum to 960 million, 40 million (4%) short of a
        # billion; spectra and lenses would only close the gap
        # if they were disjoint populations, which the note does
        # not state (and physically they are subsets).  Overlap
        # between quasar candidates and galaxies is likewise
        # unstated, and no other object class is named.
        self.assertEqual(self.galaxies + self.quasars, 960e6)
        self.assertEqual(1e9 - (self.galaxies + self.quasars), 40e6)
        self.assertAlmostEqual(
            (self.galaxies + self.quasars) / 1e9, 0.96, places=12)
        # At the stated thresholds, galaxies alone are 90% of a
        # billion and spectra 16% -- consistent with, but not
        # proof of, the billion-object claim.
        self.assertAlmostEqual(self.galaxies / 1e9, 0.90, places=12)
        self.assertAlmostEqual(self.spectra / 1e9, 0.16, places=12)
        for absent in ("stars", "subset", "overlap", "in addition"):
            self.assertNotIn(absent, self.text, absent)

    # --- toys: scaling and Poisson null (labelled toys) -----------
    def test_toy_uniform_scaling_to_full_survey(self):
        # TOY, not a forecast: if counts scaled strictly with
        # area (uniform density and completeness -- neither
        # stated in the note), the full planned survey at
        # 1/0.14 = 7.14x the area would hold ~6.43 billion
        # galaxies, ~429 million quasar candidates, ~1.14 billion
        # spectra, and ~107,143 lensing candidates at the stated
        # threshold figures.
        factor = 100 / self.v["pct"]
        self.assertAlmostEqual(factor, 7.142857, places=6)
        self.assertAlmostEqual(self.galaxies * factor, 6.4286e9,
                               delta=1e5)
        self.assertAlmostEqual(self.quasars * factor, 4.2857e8,
                               delta=1e4)
        self.assertAlmostEqual(self.spectra * factor, 1.1429e9,
                               delta=1e5)
        self.assertAlmostEqual(self.lenses * factor, 107142.86,
                               places=2)

    def test_poisson_counting_noise_and_toy_cell_null(self):
        # Poisson counting noise sqrt(N) at the stated figures:
        # negligible for the big counts (0.0033% for galaxies),
        # largest for the lensing candidates (122, i.e. 0.82%) --
        # so counting noise is not what limits any of these
        # numbers; the unstated purity/completeness would be
        # (FLAG 2).
        for count, sd, pct in ((self.galaxies, 30000.0, 0.00333),
                               (self.quasars, 7745.97, 0.01291),
                               (self.spectra, 12649.11, 0.00791),
                               (self.lenses, 122.47, 0.81650)):
            self.assertAlmostEqual(math.sqrt(count), sd, delta=0.01)
            self.assertAlmostEqual(math.sqrt(count) / count * 100,
                                   pct, delta=0.0001)
        # TOY null (invented cell size, labelled): lensing
        # candidates in 100-sq-deg cells would average 789.5 per
        # cell under uniform Poisson placement, sd 28.1 (3.56%);
        # a 3-sigma cell excess would need ~874 candidates.
        # The note states no cell counts, so this only sizes the
        # null the note asks to keep explicit -- it tests no
        # Euclid data and detects no assembly.
        mean = self.lenses / self.area * 100
        self.assertAlmostEqual(mean, 789.474, places=3)
        self.assertAlmostEqual(math.sqrt(mean), 28.098, places=3)
        self.assertAlmostEqual(math.sqrt(mean) / mean * 100, 3.559,
                               places=3)
        self.assertAlmostEqual(mean + 3 * math.sqrt(mean), 873.77,
                               places=2)
        self.assertIn("with null models and provenance labels "
                      "kept explicit", self.text)

    # --- flags 3-4: depth/volume and proxies ----------------------
    def test_flag3_no_depth_volume_or_comparator(self):
        self.assertIn("largest-ever 3D map of the cosmos", self.text)
        self.assertIn("best-ever 3D map", self.text)
        self.assertIn("weak lensing", self.text)
        self.assertIn("how galaxies and galaxy clusters fit into "
                      "the cosmic web", self.text)
        # FLAG 3: nothing from which a volume, depth, or
        # superlative comparison could be computed is stated.
        for absent in ("redshift", "magnitude", "cubic", "volume",
                       "parsec", "light-year", "compared with",
                       "previous survey"):
            self.assertNotIn(absent, self.text, absent)

    def test_flag4_proxies_named_not_quantified(self):
        for proxy in ("halo concentration as a sign of early "
                      "formation",
                      "subhalo mass function as a record of merger "
                      "richness",
                      "galaxy/cluster placement in the cosmic web"):
            self.assertIn(proxy, self.text, proxy)
        # FLAG 4: no proxy value, sample, or fitted quantity is
        # stated; the note's own framing is a measurement
        # surface, not a measurement.
        self.assertIn("supplies large-scale-structure observables "
                      "against which assembly claims can be "
                      "checked", self.text)
        self.assertIn("treat Euclid as a measurement surface for "
                      "assembly proxies", self.text)
        for absent in ("concentration of", "mass function slope",
                       "assembly index of", "measured index"):
            self.assertNotIn(absent, self.text, absent)


if __name__ == "__main__":
    unittest.main()
