"""Worked experiment for docs/frb20240304B-magnetar-signal.md.

What this computes
------------------
From the numbers stated in the note (parsed from the text where
practicable): the date encoded in the burst name and the
2007 -> 2024 -> 2026 timeline; the internal consistency of
">10 billion years" travel with a host seen when the universe was
"about 3 billion years old" (implied present age >13 Gyr, host
epoch <23.1% of that age); the causality size and travel/duration
ratio implied by a millisecond ("thousandths of a second") burst;
"roughly 1,000 times less mass" as a 10^-3 / 3-dex factor; the
3.5-billion-light-year intervening cluster as a naive fraction of
the stated path; and a dispersion toy -- delay proportional to
dispersion measure (DM) and to nu^-2, with DM contributions from
host / intergalactic medium / cluster / Virgo / Milky Way adding
linearly.  A merger-delay toy checks what "billions of years"
does and does not exclude in a 3-Gyr-old universe.  Framing
guards keep the established/interpretive lanes, the
verify-before-citing warning, and the sources on the face of the
note.  Note resolves repo-layout first (docs/<note> beside
tests/), then the sandbox sources/ fallback.  Stdlib only,
deterministic, no network.

What this does NOT show
-----------------------
That FRB 20240304B is in fact the most distant FRB, that a
magnetar (rather than a merger) caused it, any redshift, DM,
energy, or host mass (none is stated), or that the intervening
cluster is real.  The dispersion toy uses the standard cold-plasma
delay law as an illustrative model, not measurements from this
burst.  No assembly index is measured, in the note or here.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 SUPERLATIVES NOT REPRODUCIBLE FROM THE NOTE: "most
    distant ... ever detected" and "more than double the prior
    distance record" come with no prior-record value, no redshift,
    and no distance definition, so neither can be recomputed or
    checked from the stated inputs.  They rest entirely on the
    cited press summary, which the note itself says to verify
    against the Science paper before citing.
  * FLAG 2 YEARS vs LIGHT-YEARS MIXED: the source is given as a
    travel time (">10 billion years") and the cluster as a
    distance ("3.5 billion light-years").  In an expanding
    universe lookback time and present-day distance are not
    interchangeable, so the naive "cluster at <35% of the path"
    fraction below is arithmetic on unlike quantities, not a
    position along the line of sight.  The note states no
    cosmology or redshift to convert between them.
  * FLAG 3 "SEPARATE WHAT THE SOURCE SAID FROM WHAT THE ROAD
    ADDED" IS OVERSTATED AS WRITTEN: dispersion is one integral
    along the path.  The toy below shows two different allocations
    of the same total DM among host/IGM/cluster/Virgo/Milky Way
    giving identical delays at every frequency, so the endpoint
    cannot separate the contributions from dispersion alone;
    separation needs external modelling/localisation the note
    does not describe.
  * FLAG 4 "INTENSITY DOES NOT SCALE WITH SIZE" IS NOT A SCALING
    RESULT: the note states no burst energy/intensity and no
    absolute host mass, and a single (unquantified) point defines
    no log-log slope.  It is an interpretive aphorism, and is
    asserted as such below.
  * FLAG 5 NO ASSEMBLY-INDEX LIMIT ON THE FACE: unlike later
    house notes, this note never states that no assembly index
    was measured; the interpretive lane is marked, but that
    specific limit is absent.
Clean: the name date matches "March 4, 2024"; >10 Gyr travel plus
a ~3 Gyr-old universe at emission is internally consistent
(implies present age >13 Gyr); 1,000x is exactly 3 orders of
magnitude under the only sensible (multiplicative) reading.
"""

import datetime
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "frb20240304B-magnetar-signal.md"
_C_KM_S = 299792.458


def _load():
    for p in (_ROOT / "docs" / _NAME, _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _dm_delay_ms(dm, nu_lo_ghz, nu_hi_ghz):
    """Cold-plasma dispersion delay (toy model, standard constant).

    dt[ms] ~= 4.15 * DM[pc cm^-3] * (nu_lo^-2 - nu_hi^-2), nu in GHz.
    """
    return 4.15 * dm * (nu_lo_ghz ** -2 - nu_hi_ghz ** -2)


class Frb20240304bNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        cls.travel_gyr = float(re.search(
            r"more than ([\d.]+) billion years to reach Earth",
            cls.text).group(1))
        cls.age_at_emission_gyr = float(re.search(
            r"universe was only about ([\d.]+) billion years old",
            cls.text).group(1))
        cls.mass_factor = float(re.search(
            r"roughly ([\d,]+) times less mass",
            cls.text).group(1).replace(",", ""))
        cls.cluster_gly = float(re.search(
            r"cluster about ([\d.]+) billion light-years away",
            cls.text).group(1))

    # --- framing guards --------------------------------------------
    def test_note_has_required_sections_and_lanes(self):
        for section in ("## The finding (established)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources"):
            self.assertIn(section, self.text, section)
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", self.text)
        # Established lane precedes the interpretive lane.
        self.assertLess(self.text.index("## The finding"),
                        self.text.index("## The Cloud-9 reading"))
        self.assertLess(self.text.index("## The Cloud-9 reading"),
                        self.text.index("## Sources"))

    def test_sources_and_verify_warning_present(self):
        self.assertIn("Mashable, Elisha Sauers", self.text)
        self.assertIn("Published in *Science*", self.text)
        self.assertIn("Caleb, Nanayakkara et al.", self.text)
        self.assertIn("J. Xavier Prochaska of UC Santa Cruz",
                      self.text)
        self.assertIn("cosmic flashlight", self.text)
        # The press-summary caveat appears twice (headnote+Sources).
        self.assertEqual(
            self.text.count("verify against the paper"), 2)

    def test_flag5_no_assembly_index_limit_on_face(self):
        # FLAG: the specific house limit is absent from this note.
        self.assertNotIn("assembly index", self.text.lower())

    # --- worked experiment: timeline -------------------------------
    def test_name_date_and_timeline(self):
        m = re.search(r"FRB (\d{4})(\d{2})(\d{2})B", self.text)
        self.assertIsNotNone(m)
        burst = datetime.date(*(int(x) for x in m.groups()))
        self.assertEqual(burst, datetime.date(2024, 3, 4))
        self.assertIn("caught this one on March 4, 2024", self.text)
        self.assertIn("MeerKAT", self.text)
        first = int(re.search(r"first was spotted in (\d{4})",
                              self.text).group(1))
        self.assertEqual(burst.year - first, 17)
        note_date = datetime.date.fromisoformat(re.search(
            r"Research note — (\d{4}-\d{2}-\d{2})",
            self.text).group(1))
        self.assertEqual((note_date - burst).days, 950)

    def test_lookback_and_age_at_emission_consistent(self):
        self.assertEqual(self.travel_gyr, 10.0)       # ">10"
        self.assertEqual(self.age_at_emission_gyr, 3.0)
        # Present age = age at emission + lookback > 3 + 10 = 13 Gyr.
        implied_present_min = (self.age_at_emission_gyr
                               + self.travel_gyr)
        self.assertEqual(implied_present_min, 13.0)
        # Host epoch is therefore < 3/13 = 23.1% of the present age.
        self.assertAlmostEqual(3.0 / 13.0, 0.2308, places=4)
        # Conditional check only (13.8 Gyr is NOT stated in the
        # note): it would give a 10.8 Gyr lookback, satisfying
        # ">10 billion years" with 0.8 Gyr to spare.
        self.assertAlmostEqual(13.8 - 3.0, 10.8, places=10)
        self.assertGreater(13.8 - 3.0, self.travel_gyr)

    def test_flag1_superlatives_not_reproducible_from_note(self):
        self.assertIn("most distant fast radio burst ever detected "
                      "and confirmed", self.text)
        self.assertIn("more than double the prior distance record",
                      self.text)
        # FLAG: no prior-record value, redshift, or DM anywhere in
        # the note, so "more than double" cannot be recomputed.
        # The record clause itself (after the colon; the "3" in
        # that sentence is the universe's age, not a distance).
        clause = re.search(r": ([^.]*prior distance record[^.]*)\.",
                           self.text).group(1)
        self.assertIsNone(re.search(r"\d", clause), clause)
        self.assertNotIn("redshift", self.text.lower())
        self.assertIsNone(re.search(r"\bz\s*=\s*[\d.]+", self.text))
        # What "more than double" would imply, if the >10 Gyr
        # travel time were the record metric: prior < half of this
        # burst's (unstated exact) value -- a bound, not a check.
        self.assertAlmostEqual(self.travel_gyr / 2.0, 5.0)

    # --- worked experiment: duration -------------------------------
    def test_millisecond_duration_causality_and_ratio(self):
        self.assertIn("last only thousandths of a second", self.text)
        self.assertIn("split-second flash", self.text)
        dt = 1e-3  # one thousandth of a second, the stated scale
        # Causality size (no relativistic beaming assumed):
        # c * 1 ms ~= 299.8 km.
        self.assertAlmostEqual(_C_KM_S * dt, 299.79, places=2)
        # Travel time vs duration: >10 Gyr / 1 ms > 3.15e20, i.e.
        # the flash is at least ~20.5 orders of magnitude shorter
        # than its journey.
        travel_s = self.travel_gyr * 1e9 * 365.25 * 86400.0
        ratio = travel_s / dt
        self.assertAlmostEqual(ratio, 3.15576e20, delta=1e15)
        self.assertAlmostEqual(math.log10(ratio), 20.499, places=3)
        # "Enormous energy" carries no number to recompute.
        self.assertIn("release enormous energy", self.text)
        self.assertIsNone(re.search(r"10\^?\d+\s*(erg|J\b|joule)",
                                    self.text))

    # --- worked experiment: host mass factor -----------------------
    def test_thousand_times_less_mass_is_three_dex(self):
        self.assertEqual(self.mass_factor, 1000.0)
        # Only sensible reading is multiplicative: host = expected
        # / 1000 = 0.1% of expected, exactly 3 orders of magnitude.
        self.assertAlmostEqual(1.0 / self.mass_factor, 0.001)
        self.assertAlmostEqual(math.log10(self.mass_factor), 3.0)
        # Literal subtractive reading would go negative for any
        # positive expected mass -- hence not what is meant.
        expected = 1.0
        self.assertLess(expected - self.mass_factor * expected, 0)
        self.assertIn("small dwarf galaxy", self.text)
        self.assertIn("actively forming stars", self.text)
        self.assertIn("few heavy elements", self.text)
        self.assertIn("cosmic noon", self.text)

    def test_flag4_intensity_scaling_has_no_data_point(self):
        self.assertIn("Intensity does not scale with size",
                      self.text)
        # FLAG: no absolute host mass and no burst energy stated,
        # so not even one (size, intensity) point exists in the
        # note, let alone a slope.  One point would still leave a
        # log-log slope undefined (division by zero in dx).
        self.assertIsNone(re.search(r"solar mass|M☉|10\^\d+\s*M",
                                    self.text))
        with self.assertRaises(ZeroDivisionError):
            _ = (1.0 - 1.0) / (math.log10(1.0) - math.log10(1.0))

    # --- worked experiment: hypotheses vs cosmic age ---------------
    def test_merger_delay_toy_against_three_gyr_universe(self):
        self.assertIn("Two leading hypotheses", self.text)
        self.assertIn("spiraling together and colliding", self.text)
        self.assertIn("magnetars", self.text)
        self.assertIn("starquake", self.text)
        self.assertIn("at least some FRBs, including this one",
                      self.text)
        age = self.age_at_emission_gyr
        # A merger channel needing delay D after star formation can
        # only fire by emission if D < ~3 Gyr (ignoring formation
        # time, which only tightens this).  "Billions of years"
        # therefore disfavours but does not exclude mergers here:
        for delay, possible in ((1.0, True), (2.0, True),
                                (3.0, False), (5.0, False)):
            self.assertEqual(delay < age, possible, delay)
        # The note's own wording is the weaker, correct one:
        self.assertIn("would favor mature galaxies", self.text)
        self.assertIn("fits the magnetar picture", self.text)

    # --- worked experiment: transit imprint / dispersion toy -------
    def test_cluster_naive_path_fraction_and_flag2_units(self):
        self.assertEqual(self.cluster_gly, 3.5)
        self.assertIn("previously unknown galaxy cluster",
                      self.text)
        self.assertIn("much closer Virgo cluster", self.text)
        # Naive arithmetic: 3.5 / (>10) < 0.35, remainder > 6.5.
        self.assertAlmostEqual(self.cluster_gly / self.travel_gyr,
                               0.35)
        self.assertAlmostEqual(
            self.travel_gyr - self.cluster_gly, 6.5)
        # FLAG: numerator is light-years (distance), denominator
        # is years (lookback time); the note gives no redshift or
        # cosmology to place the cluster along the path, and no
        # Virgo distance to quantify "much closer".
        self.assertIn("billion light-years away", self.text)
        self.assertIn("billion years to reach Earth", self.text)
        self.assertIsNone(re.search(r"Virgo[^.]*\d", self.text))

    def test_dispersion_delay_scaling_toy(self):
        self.assertIn("dispersion encodes", self.text)
        # Delay is linear in DM: doubling DM doubles the delay.
        base = _dm_delay_ms(10.0, 0.4, 0.8)
        self.assertAlmostEqual(base, 194.53, places=2)
        self.assertAlmostEqual(_dm_delay_ms(20.0, 0.4, 0.8),
                               2.0 * base, places=9)
        # And scales as nu^-2: shifting both frequencies up by a
        # factor 2 quarters the delay (0.8/1.6 GHz vs 0.4/0.8 GHz).
        self.assertAlmostEqual(_dm_delay_ms(10.0, 0.8, 1.6),
                               base / 4.0, places=9)
        # Zero DM (vacuum) gives zero delay at any frequencies.
        self.assertEqual(_dm_delay_ms(0.0, 0.4, 0.8), 0.0)

    def test_flag3_dispersion_alone_cannot_separate_components(self):
        self.assertIn("separate what the source said from what "
                      "the road added", self.text)
        self.assertIn("two information channels", self.text)
        # FLAG: DM contributions add into a single total.  Two
        # very different allocations (host/IGM/cluster/Virgo/MW,
        # toy units) with the same total are indistinguishable in
        # dispersion delay at EVERY frequency pair.
        alloc_a = (50.0, 700.0, 150.0, 20.0, 80.0)
        alloc_b = (200.0, 400.0, 300.0, 20.0, 80.0)
        self.assertEqual(sum(alloc_a), sum(alloc_b))
        self.assertNotEqual(alloc_a, alloc_b)
        for lo, hi in ((0.4, 0.8), (0.8, 1.6), (0.3, 1.4)):
            self.assertAlmostEqual(
                _dm_delay_ms(sum(alloc_a), lo, hi),
                _dm_delay_ms(sum(alloc_b), lo, hi), places=9)
        # So the cluster/Virgo attribution needs information beyond
        # the dispersion integral itself (modelling, localisation)
        # -- not described in the note.

    def test_two_channel_two_beacon_framing_counts(self):
        self.assertIn("The same pattern as OP 313", self.text)
        self.assertIn("Two independent beacons", self.text)
        self.assertIn("layered archives", self.text)
        # Exactly the two named beacons / two named channels.
        self.assertEqual(self.text.count("OP 313"), 1)
        for phrase in ("source event", "transit imprint",
                       "blazar's jet", "magnetar's cracked crust"):
            self.assertIn(phrase, self.text, phrase)


if __name__ == "__main__":
    unittest.main()
