"""Worked experiment for docs/torsion-dark-energy-signal.md (note 8).

What this computes
------------------
The note's only hard numbers are a zero-crossing "roughly 9.5
billion years ago" and "six adjustable quantities -- the same
number as the standard model", so the worked experiment is a
clearly-labelled toy built around those stated inputs, not a
reproduction of the Akarsu et al. model (the note gives no
equation, parameter values, or uncertainties to reproduce it
from -- see FLAG 1):

  * Timeline arithmetic: with standard flat-LCDM toy inputs
    (H0 = 67.4 km/s/Mpc, Omega_m = 0.315 -- external assumptions,
    NOT stated in the note) the age integral gives 13.80 Gyr
    today; a 9.5 Gyr lookback then lands at cosmic age 4.30 Gyr
    and redshift z ~ 1.49, i.e. the negative era is the first
    ~31% of cosmic history -- consistent with the note's "first
    few billion years".  (The model's own expansion history
    differs from LCDM, so this z is illustrative only.)
  * A sign-changing effective-density toy,
    rho_eff(a)/rho_eff(1) = (a - a_cross)/(1 - a_cross),
    normalised to 1 today: exactly one zero, negative before
    a_cross, positive after, monotonic -- the qualitative shape
    the note describes, with the sign change emerging from the
    form rather than inserted as a second event.
  * "Same present-day amount of matter, a different expansion
    history": holding Omega_m and today's effective density
    fixed, E(a) = H(a)/H0 in the toy is below LCDM at every
    a < 1 and equal today, the lookback to a_cross stretches
    from 9.50 to ~10.40 Gyr, and H^2 stays positive throughout
    despite the negative effective density (matter dominates
    early).  Magnitudes are properties of this linear toy, NOT
    predictions of the paper.
  * Parameter-count arithmetic: the canonical six LCDM
    parameters are enumerated and counted; 6 == 6 reproduces
    the note's equality as a count (see FLAG 2).
  * A screening toy, suppression = 1/(1 + (rho/rho_screen)^2):
    deviation -> 0 in dense environments, -> 1 in voids,
    monotonic -- the structure of the note's screening claim,
    not evidence for it.
Plus framing guards: established/interpretive split on the face
of the note, "effective" caveat, not-yet-tested-against-DESI
limit, sources present.  Note resolves repo-layout first
(docs/<note> beside tests/), then the sandbox sources/
fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
That the torsion model is correct, that its crossing really is
at 9.5 Gyr lookback, that it fits DESI (the note says it is not
yet tested against DESI's full dataset), anything about the
Hubble tension, galaxy growth or lensing, or that screening
works as described in the real theory.  The toy's linear form,
H0 and Omega_m are this test's assumptions, not the paper's.
No assembly index is measured.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 CROSSING TIME NOT REPRODUCIBLE FROM THE NOTE: no
    equation for rho_eff, no parameter values, no H0/Omega_m,
    no uncertainty on "roughly 9.5 billion years ago", and no
    redshift for the crossing.  The 9.5 Gyr figure is reported,
    not derivable from anything on the page; the z ~ 1.49 /
    age 4.30 Gyr conversions above rest on this test's assumed
    LCDM inputs and would shift in the model's own history.
  * FLAG 2 SIX-PARAMETER CLAIM UNENUMERATED: the note never
    lists either model's six quantities, so "the same number
    as the standard model" / "six quantities, the same as
    LCDM" can be checked only as 6 == 6 against the canonical
    LCDM count supplied by this test -- which six the torsion
    model uses, and whether priors/ranges make the comparison
    like-for-like, is not on the page.
  * FLAG 3 SECONDARY SOURCING, NO PAPER IDENTIFIER: findings
    are "summarized from press reporting (Knowridge, Phys.org,
    Oct 2026)" of a 2025 Physical Review D paper, with no DOI,
    arXiv id, or title given, and the Sources list repeats the
    press route.  The note's own "verify against the paper
    itself before citing" warning is present and does real
    work; until then every number here is press-reported.
  * FLAG 4 NO ASSEMBLY-INDEX LANE STATEMENT: unlike sibling
    notes, this one never states that no assembly index was
    measured; the Cloud-9 reading is marked interpretive, but
    the measurement lane is left implicit.
Clean: the timeline is internally consistent (9.5 Gyr lookback
< 13.80 Gyr toy age; negative era 4.30 Gyr = "first few billion
years"); chronology 2025 paper -> Oct 2026 reporting -> note
dated 2026-10-13 is in order; five named authors (Akarsu plus
four); hedges ("hints", "may also bear", "not yet tested")
are present where the note makes forward claims.
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "torsion-dark-energy-signal.md"

# Toy inputs -- external standard values, NOT stated in the note.
_H0 = 67.4            # km/s/Mpc
_OMEGA_M = 0.315
_OMEGA_DE = 1.0 - _OMEGA_M
_HUBBLE_TIME_GYR = 977.8 / _H0   # 1/H0 in Gyr


def _load():
    for p in (_ROOT / "docs" / _NAME, _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _integrate(f, lo, hi, n=4000):
    """Simpson's rule, deterministic."""
    if n % 2:
        n += 1
    h = (hi - lo) / n
    s = f(lo) + f(hi)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(lo + i * h)
    return s * h / 3.0


def _lcdm_age_gyr(a):
    """Cosmic age at scale factor a, flat LCDM toy inputs."""
    # dt/da = 1/(a H(a)); integrand finite at a=0 after rewrite
    # as 1/sqrt(Omega_m/a + Omega_DE a^2) / H0.
    return _HUBBLE_TIME_GYR * _integrate(
        lambda x: 1.0 / math.sqrt(_OMEGA_M / x + _OMEGA_DE * x * x)
        if x > 0 else 0.0, 0.0, a)


class TorsionDarkEnergyNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"crossed zero roughly ([\d.]+) billion "
                      r"years ago", cls.text)
        assert m, "stated crossing time not found"
        cls.lookback_cross = float(m.group(1))
        # Scale factor at crossing under the LCDM toy conversion:
        # bisect age(a) = age(1) - lookback.
        cls.age_today = _lcdm_age_gyr(1.0)
        target = cls.age_today - cls.lookback_cross
        lo, hi = 1e-4, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if _lcdm_age_gyr(mid) < target:
                lo = mid
            else:
                hi = mid
        cls.a_cross = 0.5 * (lo + hi)

    # --- framing guards -------------------------------------------
    def test_note_has_required_sections(self):
        for section in ("## The finding (established)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources"):
            self.assertIn(section, self.text, section)

    def test_note_states_limits_and_hedges(self):
        # "Effective" caveat: not a substance detection.
        self.assertIn("not a detection of a negative-density "
                      "substance", self.text)
        self.assertIn("*effective* dark energy density", self.text)
        # DESI status and forward claims stay hedged.
        self.assertIn("Not yet tested against DESI's full dataset",
                      self.text)
        self.assertIn("strengthened hints", self.text)
        self.assertIn("may also bear on the Hubble tension",
                      self.text)
        self.assertIn("future checks include galaxy growth and "
                      "gravitational lensing", self.text)
        # Interpretive lane marked on the face of the note.
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", self.text)

    def test_sources_present(self):
        for src in ("Akarsu et al.", "*Physical Review D* (2025)",
                    "Knowridge", "Phys.org", "DESI"):
            self.assertIn(src, self.text, src)
        self.assertIn("verify against the paper", self.text)

    # --- worked experiment: timeline ------------------------------
    def test_crossing_timeline_arithmetic(self):
        self.assertEqual(self.lookback_cross, 9.5)
        self.assertIn("negative in the universe's first few "
                      "billion years", self.text)
        self.assertIn("stayed positive afterward", self.text)
        # Toy LCDM age today and age at crossing.
        self.assertAlmostEqual(self.age_today, 13.80, delta=0.02)
        age_cross = self.age_today - self.lookback_cross
        self.assertAlmostEqual(age_cross, 4.30, delta=0.02)
        # "First few billion years": 4.30 Gyr, ~31% of history;
        # positive era 9.5 Gyr, ~69%.  Crossing is in the past
        # and after the beginning -- internally consistent.
        self.assertTrue(0 < age_cross < self.age_today)
        self.assertAlmostEqual(age_cross / self.age_today, 0.31,
                               delta=0.01)
        self.assertAlmostEqual(
            self.lookback_cross / self.age_today, 0.69, delta=0.01)
        # Illustrative LCDM conversion (not in the note):
        # a_cross ~ 0.402, z_cross ~ 1.49.
        self.assertAlmostEqual(self.a_cross, 0.402, delta=0.002)
        self.assertAlmostEqual(1.0 / self.a_cross - 1.0, 1.49,
                               delta=0.01)
        self.assertAlmostEqual(_lcdm_age_gyr(self.a_cross),
                               age_cross, delta=0.01)

    # --- worked experiment: sign-change toy -----------------------
    def _rho_ratio(self, a):
        return (a - self.a_cross) / (1.0 - self.a_cross)

    def test_sign_change_toy_shape(self):
        # Normalised to today's density; exactly one zero.
        self.assertAlmostEqual(self._rho_ratio(1.0), 1.0, places=12)
        self.assertAlmostEqual(self._rho_ratio(self.a_cross), 0.0,
                               places=12)
        grid = [i / 2000.0 for i in range(1, 2001)]
        vals = [self._rho_ratio(a) for a in grid]
        self.assertTrue(all(v < 0 for a, v in zip(grid, vals)
                            if a < self.a_cross - 1e-3))
        self.assertTrue(all(v > 0 for a, v in zip(grid, vals)
                            if a > self.a_cross + 1e-3))
        # Monotonic: one sign change, not an inserted oscillation.
        self.assertTrue(all(b > a for a, b in zip(vals, vals[1:])))
        # Early-universe depth of the toy: rho_eff(0)/rho_eff(1)
        # = -a_cross/(1-a_cross) ~ -0.67 (toy property only).
        self.assertAlmostEqual(self._rho_ratio(0.0), -0.67,
                               delta=0.01)

    def test_same_matter_different_expansion_history(self):
        self.assertIn("for the same present-day amount of matter, "
                      "a different expansion history", self.text)

        def e2(a, toy):
            de = _OMEGA_DE * (self._rho_ratio(a) if toy else 1.0)
            return _OMEGA_M / a ** 3 + de

        # Same today (same matter, same effective density) ...
        self.assertAlmostEqual(e2(1.0, True), 1.0, places=12)
        self.assertAlmostEqual(e2(1.0, True), e2(1.0, False),
                               places=12)
        # ... slower expansion at every earlier a in the toy,
        # and H^2 never goes negative despite rho_eff < 0 early
        # (matter term dominates) -- a negative effective density
        # is not by itself an inconsistency.
        for i in range(1, 2001):
            a = i / 2000.0
            self.assertGreater(e2(a, True), 0.0)
            if a < 1.0:
                self.assertLess(e2(a, True), e2(a, False))
        # Lookback to a_cross stretches: 9.50 Gyr (LCDM, by
        # construction of a_cross) vs ~10.40 Gyr (toy).  The
        # stretch is a toy magnitude, not a paper prediction;
        # the direction (slower past expansion -> longer
        # lookback to the same a) is the robust part.
        def lookback(toy):
            return _HUBBLE_TIME_GYR * _integrate(
                lambda a: 1.0 / (a * math.sqrt(e2(a, toy))),
                self.a_cross, 1.0)
        self.assertAlmostEqual(lookback(False), 9.5, delta=0.02)
        self.assertAlmostEqual(lookback(True), 10.40, delta=0.05)
        self.assertGreater(lookback(True), lookback(False))

    # --- worked experiment: parameter count -----------------------
    def test_six_parameter_count(self):
        self.assertIn("six adjustable quantities — the same "
                      "number as the standard model", self.text)
        self.assertIn("six quantities, the same as ΛCDM", self.text)
        # Canonical LCDM six (supplied by this test; FLAG 2: the
        # note enumerates neither model's list).
        lcdm_six = ("H0", "Omega_b h^2", "Omega_c h^2", "tau",
                    "n_s", "A_s")
        self.assertEqual(len(lcdm_six), 6)
        self.assertEqual(6, len(lcdm_six))  # note's equality, as
        # a count, reproduces; like-for-like-ness is unverifiable
        # from the page.
        # FLAG 2 asserted at true state: no parameter names from
        # either list appear in the note.
        for name in ("H0", "Omega_b", "n_s", "A_s", "tau"):
            self.assertNotIn(name, self.text)

    # --- worked experiment: screening toy -------------------------
    def test_screening_toy_structure(self):
        self.assertIn("Deviations from Einstein's theory are "
                      "suppressed in dense environments", self.text)
        self.assertIn("compatible with precise solar-system "
                      "gravity tests", self.text)
        self.assertIn("hides where matter is dense and reveals "
                      "itself in the cosmic voids", self.text)

        def suppression(rho_over_screen):
            return 1.0 / (1.0 + rho_over_screen ** 2)

        # Dense (solar-system-like) -> ~0; void -> ~1; monotonic
        # in between.  Structure of the claim only.
        self.assertLess(suppression(100.0), 1e-3)
        self.assertGreater(suppression(0.01), 0.999)
        self.assertAlmostEqual(suppression(1.0), 0.5, places=12)
        grid = [10 ** (x / 10.0) for x in range(-30, 31)]
        vals = [suppression(r) for r in grid]
        self.assertTrue(all(b < a for a, b in zip(vals, vals[1:])))

    # --- flags asserted at true state -----------------------------
    def test_flag1_no_reproducible_inputs_on_page(self):
        # FLAG: no equation, parameter values, H0/Omega_m,
        # uncertainty, or crossing redshift in the note -- the
        # 9.5 Gyr crossing cannot be recomputed from the page.
        for absent in ("H0", "Omega_m", "±", "redshift",
                       "z =", "z=", "rho_eff"):
            self.assertNotIn(absent, self.text, absent)
        # "equations" (prose) is present; no displayed equation.
        self.assertIn("in the equations", self.text)
        self.assertNotIn("$$", self.text)
        self.assertNotIn("9.5 ±", self.text)

    def test_flag3_secondary_sourcing_no_identifier(self):
        # FLAG: press-reported, no DOI/arXiv/title; the note's
        # own verify-before-citing warning is the mitigation.
        self.assertIn("summarized from press reporting "
                      "(Knowridge, Phys.org, Oct 2026)", self.text)
        self.assertIn("verify against the paper itself before "
                      "citing", self.text)
        for absent in (r"\bdoi\b", r"\bDOI\b", r"\barXiv\b"):
            self.assertIsNone(re.search(absent, self.text), absent)

    def test_flag4_no_assembly_index_lane_statement(self):
        # FLAG: interpretive lane is marked, but unlike sibling
        # notes there is no "no assembly index was measured".
        self.assertNotIn("assembly index", self.text.lower())
        self.assertIn("interpretive", self.text)

    def test_chronology_and_authors(self):
        # 2025 paper -> Oct 2026 reporting -> note 2026-10-13.
        self.assertIn("Research note — 2026-10-13", self.text)
        self.assertIn("A 2025 *Physical Review D* paper", self.text)
        self.assertLess(2025, 2026)
        # Five named authors: Akarsu plus four collaborators.
        for name in ("Özgür Akarsu", "N. Merve Uzun",
                     "Bilal Bulduk", "Nihan Katırcı",
                     "Antonio De Felice"):
            self.assertIn(name, self.text, name)
        self.assertIn("Istanbul Technical University", self.text)
        self.assertIn("Kyoto University's Yukawa Institute",
                      self.text)


if __name__ == "__main__":
    unittest.main()
