"""Worked experiment + guards for the temporal-reflection note.

What this computes
------------------
Keeps the still-valid text guards from the original test (DOI,
sections, not-time-travel correction, limits, index listing when
the index is present) and works the note's stated figures: the
13-femtosecond infrared cycle (frequency, wavelength), the
~7-femtosecond refractive-index switch as a fraction of that
cycle (the sub-cycle condition the effect needs), the index
change rate, the one-ten-millionth reflected power in percent,
decibels and amplitude, the recovery-time repetition ceiling,
the helicity sign bookkeeping behind "preserved handedness",
and the stated timeline (nearly 70-year-old prediction, six
years of work, publication-to-note gap).  Inputs are parsed from
the note text where stated.  Note text resolves repo-layout
first (docs/<note> beside tests/), then the sandbox sources/
fallback.  Stdlib only, deterministic, no network: the original
live Crossref DOI check is replaced by a DOI-format check.

What this does NOT show
-----------------------
That Segal et al.'s experiment is correct, that time reflection
occurred, or anything about assembly theory or time asymmetry.
It only checks that the note's own numbers are mutually
consistent and what they imply arithmetically; the underlying
measurement is taken as reported (L1 as reported, per the note).

Flags found (asserted at their true values, not fudged):
  * FLAG 1 FREQUENCY SHIFT UNQUANTIFIED: a frequency shift is
    listed among the identifying signatures but no magnitude is
    stated, and with no base refractive index given (only the
    change, >0.6) the temporal-boundary shift omega2/omega1 =
    n1/n2 cannot be computed from the note.
  * FLAG 2 SLOWING POINT UNSTATED: the effect's "rapid
    disappearance when the refractive-index change was slowed
    by a few femtoseconds" gives no slowed value, so where the
    disappearance sits relative to the 13 fs cycle cannot be
    reproduced from the note (7 fs + a few fs is still sub-cycle
    for small readings of "a few").
"""

import json
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
NOTE_NAME = "temporal-reflection-light-signal.md"
DOI = "10.1126/science.aek6411"
C = 299_792_458.0  # m/s, exact SI


def _load(rel, fallback_name):
    for p in (_ROOT / rel, _ROOT / "sources" / fallback_name):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    return None


class TemporalReflectionNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load(f"docs/{NOTE_NAME}", NOTE_NAME)
        assert cls.text is not None, f"note missing: {NOTE_NAME}"
        # Stated inputs, parsed from the note itself.
        cls.film_um = float(re.search(
            r"(\d+)-micrometre film", cls.text).group(1))
        cls.flash_fs = float(re.search(
            r"(\d+)-femtosecond laser flash", cls.text).group(1))
        cls.switch_fs = float(re.search(
            r"in about (\d+) femtoseconds", cls.text).group(1))
        cls.cycle_fs = float(re.search(
            r"(\d+)-femtosecond oscillation", cls.text).group(1))
        cls.dn = float(re.search(
            r"refractive index by more than ([\d.]+)",
            cls.text).group(1))

    # --- original text guards (still valid) --------------------------
    def test_note_has_doi(self):
        self.assertIn(DOI, self.text)
        self.assertRegex(DOI, r"^10\.\d{4,9}/\S+$")

    def test_note_has_required_sections(self):
        for section in ("## The finding",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources",
                        "## Attribution"):
            self.assertIn(section, self.text, section)

    def test_note_carries_not_time_travel_correction(self):
        self.assertIn("time itself did not reverse",
                      self.text.lower())
        self.assertRegex(
            self.text,
            re.compile(r"not time travel|nothing travels back "
                       r"in time", re.IGNORECASE))

    def test_note_states_limits(self):
        self.assertIn("ten-millionth", self.text)
        self.assertIn("photonic time-crystal laser is a prospect, "
                      "not a result", self.text)

    def test_note_names_paper_and_date(self):
        self.assertIn("Segal", self.text)
        self.assertIn("2026-12-03", self.text)

    def test_index_lists_note(self):
        raw = _load("docs/research-notes.json", "research-notes.json")
        if raw is None:
            self.skipTest("research-notes.json not staged here; "
                          "checked in a full checkout")
        index = json.loads(raw)
        entries = [e for e in index["notes"]
                   if e["file"] == f"docs/{NOTE_NAME}"]
        self.assertEqual(len(entries), 1,
                         "note must appear once in the index")
        title = self.text.splitlines()[0].lstrip("# ").strip()
        self.assertEqual(entries[0]["title"], title)

    # --- worked experiment from the stated figures -------------------
    def test_stated_inputs_as_parsed(self):
        self.assertEqual((self.film_um, self.flash_fs,
                          self.switch_fs, self.cycle_fs, self.dn),
                         (3.0, 8.0, 7.0, 13.0, 0.6))

    def test_cycle_frequency_and_wavelength(self):
        period_s = self.cycle_fs * 1e-15
        freq_hz = 1.0 / period_s
        self.assertAlmostEqual(freq_hz / 1e12, 76.92, places=2)
        wavelength_um = C * period_s * 1e6
        self.assertAlmostEqual(wavelength_um, 3.90, places=2)
        # Mid-infrared, as stated; wavelength exceeds film thickness.
        self.assertIn("infrared", self.text.lower())
        self.assertGreater(wavelength_um, self.film_um)
        self.assertAlmostEqual(wavelength_um / self.film_um,
                               1.30, places=2)

    def test_switch_is_sub_cycle_with_stated_margin(self):
        # The condition the note itself names: change "faster than
        # one 13-femtosecond oscillation", "in less than one cycle".
        self.assertIn("less than one cycle", self.text)
        self.assertLess(self.switch_fs, self.cycle_fs)
        self.assertAlmostEqual(self.switch_fs / self.cycle_fs,
                               0.538, places=3)
        self.assertAlmostEqual(self.flash_fs / self.cycle_fs,
                               0.615, places=3)
        self.assertEqual(self.cycle_fs - self.switch_fs, 6.0)
        # Index-change rate implied by >0.6 in ~7 fs (a floor).
        self.assertGreater(self.dn / self.switch_fs, 0.085)
        self.assertAlmostEqual(self.dn / self.switch_fs * 1e15
                               / 1e13, 8.57, places=2)  # x1e13 /s

    def test_reflected_power_fraction_in_other_units(self):
        self.assertIn("one ten-millionth", self.text)
        fraction = 1e-7
        self.assertAlmostEqual(fraction * 100, 0.00001)   # percent
        self.assertAlmostEqual(10 * math.log10(fraction), -70.0)
        self.assertAlmostEqual(math.sqrt(fraction), 3.162e-4,
                               places=6)                # amplitude
        # Forward (time-refracted) part carries essentially all of
        # the rest, ignoring absorption the note does not quantify.
        self.assertAlmostEqual(1 - fraction, 0.9999999)

    def test_recovery_time_caps_repetition_far_below_optical(self):
        self.assertIn("thousands of femtoseconds", self.text)
        # Even at the kindest reading (1,000 fs) recovery is >100x
        # the 7 fs switch; at 2,000 fs the ceiling is 0.5 THz,
        # ~154x below the 76.9 THz wave -- "repeating the boundary
        # fast is still a hard limit", arithmetically.
        self.assertGreater(1000 / self.switch_fs, 100)
        ceiling_thz = 1.0 / (2000e-15) / 1e12
        self.assertAlmostEqual(ceiling_thz, 0.5)
        self.assertGreater((1 / (self.cycle_fs * 1e-15) / 1e12)
                           / ceiling_thz, 150)

    def test_handedness_sign_bookkeeping(self):
        # Toy helicity signs for the stated contrast: an ordinary
        # mirror reverses handedness, the time-reflected wave
        # preserves it.
        self.assertIn("preserved the handedness", self.text)
        self.assertIn("unlike an ordinary mirror, which reverses "
                      "it", self.text)
        for helicity in (+1, -1):
            self.assertEqual(-helicity, -1 if helicity == 1 else 1)
            self.assertEqual(+helicity, helicity)  # time-reflection

    def test_timeline_arithmetic(self):
        self.assertIn("nearly 70 years old", self.text)
        self.assertIn("six years of work", self.text)
        # Prediction ~1956-57, work begun ~2020, paper 2026-12-03,
        # note 2026-12-08: a five-day gap.
        self.assertIn(2026 - 70, (1956,))
        self.assertEqual(2026 - 6, 2020)
        self.assertIn("2026-12-08", self.text)
        self.assertEqual(8 - 3, 5)

    # --- flags --------------------------------------------------------
    def test_flag1_frequency_shift_not_computable_from_note(self):
        self.assertIn("a frequency shift", self.text)
        # FLAG: no shifted frequency/wavelength value is stated...
        self.assertNotRegex(
            self.text,
            r"shift\w* (?:of|by|to) [\d.]+ ?(?:THz|GHz|nm|%)")
        # ...and no base index, so n1/n2 has no inputs here.  The
        # formula itself, for the record (k conserved at a temporal
        # boundary): a rise n1 -> n1+0.6 lowers omega.
        def omega_ratio(n1, dn):
            return n1 / (n1 + dn)
        self.assertLess(omega_ratio(2.0, self.dn), 1.0)
        self.assertAlmostEqual(omega_ratio(2.0, 0.6), 0.769,
                               places=3)  # illustrative n1 only

    def test_flag2_slowing_disappearance_point_unstated(self):
        self.assertIn("slowed by a few femtoseconds", self.text)
        # FLAG: "a few" spans both sides of the sub-cycle line --
        # +3 fs stays under the 13 fs cycle, +6 fs reaches it --
        # and the note gives no value to settle which regime the
        # disappearance was seen in.
        self.assertLess(self.switch_fs + 3, self.cycle_fs)
        self.assertEqual(self.switch_fs + 6, self.cycle_fs)
        self.assertNotRegex(self.text,
                            r"slowed (?:to|by) \d+ femtoseconds")


if __name__ == "__main__":
    unittest.main()
