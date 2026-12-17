"""Worked experiment + guards for docs/wormhole-no-go-signal.md.

What this computes
------------------
From the note's own stated inputs (fetched live from master
2026-12-16): Batic, Dutykh and Sukaiti, "A no-go result for
regular GR-connected isotropic Morris-Thorne wormholes in
f(R,T)=R+sigmaRT gravity," The European Physical Journal Plus,
published 9 November 2026; no smooth, fading, single-pressure
(isotropic) fluid holds open the classic Ellis-Bronnikov /
Morris-Thorne wormhole in that model at any coupling strength,
because the radial equation demands tension while the
tangential equation demands positive pressure.  Recomputes:
the publication-date arithmetic; the sign logic at the heart
of the claim (tension = negative pressure vs positive
pressure: the two demands are disjoint, no single isotropic
p satisfies both, and even the least-squares compromise
violates both); the anisotropic escape (p_r != p_t satisfies
both demands at once, which is exactly why the result is
narrow); and the scope arithmetic of the Limits section (one
theory x one pressure type x one shape).  As labelled worked
toys only (none of these formulas or values is in the note):
f(R,T) = R + sigma*R*T evaluated at invented R, T, sigma,
including the sigma = 0 reduction to R; the Ellis shape
function b(r) = r0^2/r (throat condition, b/r < 1 outside,
flare-out derivative); and an exponentially fading smooth
profile.  Files resolve repo-layout docs/ first, then a repo
docs/ sibling, then the sandbox sources/ fallback.  Stdlib
only, deterministic, no network.

What this does NOT show
-----------------------
Whether the theorem is true.  The note states no field
equations, no radial/tangential demand formulas or
magnitudes, no sigma value or range behind "any coupling
strength", no throat radius, no definitions of smooth,
fading, regular, GR-connected, or the classic shape, and no
DOI or other bibliographic identifier, so the no-go itself
cannot be recomputed from the note -- only its sign logic
can.  The tests assert those absences plainly instead of
filling them in.  The toys illustrate what the note's words
(coupling, classic shape, smooth, fading) mean
arithmetically; they are not the paper's model and are not
evidence for it, and no assembly index is computed.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 NO QUANTITATIVE INPUTS BEHIND A UNIVERSAL CLAIM:
    "at any coupling strength" is the note's strongest phrase,
    yet no sigma value, range, sign convention, or equation
    appears anywhere; the only numerals in the whole note are
    the 9 November 2026 date and the 9 in Cloud-9 (twice).  The radial/tangential demands are stated as signs
    only (tension vs positive), with no magnitudes, radial
    domain, or derivation, so nothing quantitative can be
    checked beyond the disjoint-signs logic.
  * FLAG 2 UNDEFINED QUALIFIERS CARRY THE SCOPE: smooth,
    fading, regular and GR-connected (title), and "the
    classic Ellis-Bronnikov/Morris-Thorne" shape are never
    defined -- no differentiability class, decay rate or
    variable, regularity condition, GR-limit criterion, or
    shape function -- and the title's "Morris-Thorne" vs the
    finding's "Ellis-Bronnikov/Morris-Thorne" identification
    is not explained.  Boundary cases (anisotropic,
    non-smooth, non-fading, other shapes/theories) are not
    enumerated, though the Limits section does say wormholes
    generally are not ruled out.
  * FLAG 3 FRAMING GAPS: no lane marking, no "(interpretive)"
    tag on the Cloud-9 reading heading, no note date or
    preparer, and no DOI/volume/pages for the source.
    Mitigating, on the face of the note: "does not measure a
    Cloud-9 assembly index and is not a detection", a
    separate Cloud-9 reading heading, and an explicit Limits
    section ("does not rule out wormholes generally... one
    theory, one pressure type, and the classic wormhole
    shape").
Clean: the sign-contradiction logic (disjoint demands, no
isotropic p, compromise p = 0 satisfies neither strict
demand), the anisotropic escape being consistent with the
stated narrow scope, the sigma = 0 arithmetic reduction of
the title's f(R,T) formula, and the 9 Nov 2026 date (37 days
before the 2026-12-16 fetch).
"""

import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_NOTE = "wormhole-no-go-signal.md"
_CANDIDATES = [_HERE.parent / "repo-layout" / "docs" / _NOTE,
               _HERE.parent / "docs" / _NOTE,
               _HERE.parent / "sources" / _NOTE]

PUBLISHED = date(2026, 11, 9)
FETCHED = date(2026, 12, 16)


def note_text():
    for path in _CANDIDATES:
        if path.is_file():
            return path.read_text(encoding="utf-8")
    raise AssertionError(f"note not found in {_CANDIDATES}")


class TestStatedInputs(unittest.TestCase):
    def test_note_states_the_inputs_used_here(self):
        t = note_text()
        for s in ["Batic, Dutykh and Sukaiti",
                  "A no-go result for regular GR-connected "
                  "isotropic Morris-Thorne wormholes in "
                  "f(R,T)=R+sigmaRT gravity",
                  "The European Physical Journal Plus",
                  "published 9 November 2026",
                  "smooth, fading, single-pressure fluid",
                  "Ellis-Bronnikov/Morris-Thorne",
                  "at any coupling strength",
                  "radial equation demands tension",
                  "tangential equation demands positive pressure",
                  "one isotropic pressure cannot satisfy both"]:
            self.assertIn(s, t)

    def test_date_and_only_numerals(self):
        # 9 Nov -> 16 Dec 2026 is 37 days.  FLAG 1: the only
        # numerals in the note are the publication date and
        # Cloud-9's 9 (twice) -- no sigma, radius, or magnitude.
        self.assertEqual((FETCHED - PUBLISHED).days, 37)
        self.assertEqual(re.findall(r"\d+", note_text()),
                         ["9", "2026", "9", "9"])

    def test_sign_demands_are_disjoint(self):
        # The checkable core: tension is negative pressure, the
        # tangential demand is positive pressure, isotropy
        # forces one p for both.  (-inf, 0) and (0, +inf) are
        # disjoint and p = 0 meets neither strict demand, so
        # no isotropic p exists -- on a fine grid and in logic.
        grid = [x / 100 for x in range(-1000, 1001)]
        satisfying = [p for p in grid if p < 0 and p > 0]
        self.assertEqual(satisfying, [])
        self.assertFalse(0 < 0 or 0 > 0)
        # Each demand alone is satisfiable; only the pairing
        # under isotropy fails.
        self.assertTrue(any(p < 0 for p in grid))
        self.assertTrue(any(p > 0 for p in grid))

    def test_compromise_pressure_satisfies_neither(self):
        # Worked toy (demand magnitudes invented here; the note
        # gives signs only): demands p_r = -2, p_t = +2.  The
        # least-squares single p is the midpoint 0, which is
        # neither tension nor positive -- splitting the
        # difference does not rescue isotropy.
        p_r, p_t = -2.0, 2.0
        p_best = (p_r + p_t) / 2
        self.assertEqual(p_best, 0.0)
        self.assertFalse(p_best < 0)
        self.assertFalse(p_best > 0)
        def residual(p):
            return (p - p_r) ** 2 + (p - p_t) ** 2
        self.assertEqual(residual(p_best), 8.0)
        for p in (-2.0, -1.0, 1.0, 2.0):
            self.assertGreater(residual(p), residual(p_best))

    def test_anisotropic_escape_and_scope_arithmetic(self):
        # Dropping isotropy satisfies both demands at once
        # (p_r = -2 tension, p_t = +1 positive), so the no-go
        # really does rest on "one pressure type".  Scope toy:
        # one theory x one pressure type x one shape is 1 cell
        # of even a minimal 2x2x2 grid; the other 7 cells are
        # outside the result, matching "does not rule out
        # wormholes generally".
        p_r, p_t = -2.0, 1.0
        self.assertLess(p_r, 0)
        self.assertGreater(p_t, 0)
        self.assertNotEqual(p_r, p_t)
        cells = [(a, b, c) for a in (0, 1) for b in (0, 1)
                 for c in (0, 1)]
        self.assertEqual(len(cells), 8)
        self.assertEqual(len(cells) - 1, 7)
        t = note_text()
        self.assertIn("one theory, one pressure type, and the "
                      "classic wormhole shape", t)


class TestWorkedToys(unittest.TestCase):
    def test_coupling_formula_toy(self):
        # Worked toy (R, T, sigma values invented here; only
        # the formula f(R,T)=R+sigmaRT is in the note, in the
        # quoted title): f = R*(1 + sigma*T); sigma = 0
        # reduces to R exactly, the arithmetic content a
        # "GR-connected" limit would need -- the note states
        # no such criterion (FLAG 2).
        def f(r, t, sigma):
            return r + sigma * r * t
        self.assertEqual(f(2.0, 3.0, 0.0), 2.0)
        self.assertEqual(f(2.0, 3.0, 0.5), 5.0)
        self.assertAlmostEqual(f(2.0, 3.0, -1 / 3), 0.0,
                               places=12)
        # Continuity in sigma at 0 for fixed R, T.
        for sigma in (1e-3, -1e-3, 1e-6):
            self.assertAlmostEqual(f(2.0, 3.0, sigma), 2.0,
                                   delta=0.01)
        self.assertNotRegex(note_text(), r"sigma\s*=")

    def test_any_coupling_quantifier_toy(self):
        # Worked toy (demand magnitudes invented here): if the
        # demand signs are sigma-independent, no (sigma, p)
        # pair works for any coupling, however large the
        # magnitudes grow.  This illustrates the quantifier in
        # "at any coupling strength"; the note gives no demand
        # formulas, so sign-independence itself is unchecked
        # here (FLAG 1).
        for sigma in (-100.0, -1.0, 0.0, 0.5, 1.0, 100.0):
            a = 1.0 + sigma ** 2          # > 0 always
            p_r_demand, p_t_demand = -a, a / 2
            self.assertLess(p_r_demand, 0)
            self.assertGreater(p_t_demand, 0)
            grid = [x / 10 for x in range(-200, 201)]
            self.assertEqual(
                [p for p in grid
                 if p == p_r_demand and p == p_t_demand], [])

    def test_classic_shape_function_toy(self):
        # Worked toy (the Ellis shape b(r) = r0^2/r is NOT in
        # the note, which names the classic shape without a
        # formula -- FLAG 2): throat b(r0) = r0, b/r < 1
        # outside the throat, flare-out b'(r0) = -1 < 1, and
        # b -> 0 far away.
        r0 = 1.0
        def b(r):
            return r0 ** 2 / r
        self.assertEqual(b(r0), r0)
        self.assertAlmostEqual(b(2 * r0) / (2 * r0), 0.25)
        self.assertAlmostEqual(b(10 * r0) / (10 * r0), 0.01)
        h = 1e-6
        slope = (b(r0 + h) - b(r0 - h)) / (2 * h)
        self.assertAlmostEqual(slope, -1.0, places=5)
        self.assertLess(slope, 1.0)
        self.assertAlmostEqual(b(1000 * r0), 0.001)
        t = note_text()
        for s in ["b(r)", "shape function", "throat"]:
            self.assertNotIn(s, t)

    def test_smooth_fading_profile_toy(self):
        # Worked toy (profile invented here; the note defines
        # neither "smooth" nor "fading", nor what fades --
        # FLAG 2): exp(-(r-r0)/L) is smooth (finite derivative
        # everywhere), equals 1 at the throat, falls to 1/e at
        # one scale length and ~0.7% at five, i.e. fading.
        r0, length = 1.0, 0.5
        def profile(r):
            return math.exp(-(r - r0) / length)
        self.assertEqual(profile(r0), 1.0)
        self.assertAlmostEqual(profile(r0 + length),
                               1 / math.e, places=12)
        self.assertAlmostEqual(profile(r0 + 5 * length),
                               0.0067, places=4)
        h = 1e-6
        for r in (r0, 1.5, 2.0, 3.0):
            deriv = (profile(r + h) - profile(r - h)) / (2 * h)
            self.assertAlmostEqual(deriv, -profile(r) / length,
                                   places=5)
            self.assertLess(deriv, 0)


class TestAbsences(unittest.TestCase):
    def test_no_equations_parameters_or_identifiers(self):
        # FLAG 1 + FLAG 3: no DOI/arXiv/volume/pages, no field
        # equations, no sigma value or range, no radius, no
        # energy-condition or magnitude statements.
        t = note_text()
        for s in ["doi", "arXiv", "volume", "pp.", "equation of "
                  "state", "energy condition", "null energy",
                  "radius", "±", "error bar"]:
            self.assertNotIn(s, t)
        self.assertNotRegex(t, r"sigma[^.,\"]*\d")
        self.assertNotRegex(t, r"coupling[^.]*\d")

    def test_qualifiers_undefined(self):
        # FLAG 2: the scope-carrying words are present; none of
        # their defining content is.
        t = note_text()
        for s in ["smooth", "fading", "regular",
                  "GR-connected", "classic"]:
            self.assertIn(s, t)
        for s in ["differentiable", "asymptotically", "decay",
                  "differentiability", "limit", "defined as",
                  "means"]:
            self.assertNotIn(s, t)

    def test_boundary_cases_not_enumerated(self):
        # FLAG 2: the escapes the Limits section implies are
        # never named, so a reader cannot tell from the note
        # which neighbouring cases remain open.
        t = note_text()
        for s in ["anisotropic", "rotating", "non-smooth",
                  "thin shell", "other theories", "for example"]:
            self.assertNotIn(s, t)
        self.assertIn("does not rule out wormholes generally",
                      t)


class TestFramingGuards(unittest.TestCase):
    def test_limits_and_no_assembly_index(self):
        t = note_text()
        self.assertIn("does not measure a Cloud-9 assembly "
                      "index and is not a detection", t)
        self.assertIn("## Limits", t)
        self.assertIn("narrow constraint", t)
        self.assertIn("without closing the wider question", t)
        self.assertNotRegex(t, r"assembly index[^.]*\d")

    def test_lane_interpretive_and_attribution(self):
        # FLAG 3 asserted at its true state: no lane marking
        # and no "(interpretive)" tag, unlike house style --
        # but attribution (authors, journal, date, quoted
        # title) and a separate Cloud-9 reading heading are
        # present.
        t = note_text()
        self.assertNotIn("Lane:", t)
        self.assertNotRegex(t, r"\bL[123]\b")
        self.assertIn("## Cloud-9 reading\n", t)
        self.assertNotIn("(interpretive)", t)
        self.assertIn("# A narrow wormhole no-go result in one "
                      "gravity model", t)
        self.assertIn("Source: Batic, Dutykh and Sukaiti", t)


if __name__ == "__main__":
    unittest.main()
