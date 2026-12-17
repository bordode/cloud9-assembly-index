"""Worked experiment for docs/pbh-five-dimensional-signal.md.

What this computes
------------------
Everything in the note that carries a number, recomputed from the
inputs the note itself states: the arXiv identifier and note dates;
the three named PBH production mechanisms as a constraint-
enumeration toy (2**3 unconstrained dimension assignments collapse
to 1 forced assignment, i.e. 3 bits of constraint); the generic
DOI syntax of the warned-against DOI; the canonical
"3.000 sigma | 87.3 bits | 15.4 kpc" figures converted to a
two-sided p-value, nats / odds, and light-years; and the
collection scores (A_c = 0.839, sandbox 9/10).  For the one
physical comparison the note makes without numbers -- "5D black
holes evaporate more slowly than their 4D counterparts" -- it
derives the Hawking scaling exponents from scratch (radius,
temperature, area, radiated power in d spacetime dimensions),
integrates the resulting mass-loss law numerically, and sweeps
the one parameter the claim silently depends on, the ratio
rho = M_{P,5} / M_{P,4} of 5D to 4D Planck scales, to find when
"more slowly" actually holds in the toy.  Framing guards check
the lane markers on the note's face ("may be", "within the Dark
Dimension Scenario", "possible", "interpretive", "candidate").
Note resolves repo-layout first (docs/<note> beside tests/), then
the sandbox sources/ fallback.  Stdlib only, deterministic, no
network.

What this does NOT show
-----------------------
That Anchordoqui, Bedroya, and Luest's argument is correct, that
any PBH exists or is five-dimensional, that the KM3NeT event
matches any Planck scale, or that Kaluza-Klein gravitons are
dark matter.  The evaporation toy drops all order-one coefficients
(greybody factors, species counts, the exact 5D Schwarzschild
prefactors) and the extra dimension's size, so it tests the
scaling logic and its missing inputs, not the paper's regime.
No assembly index is measured here; A_c is only parsed.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 KM3NeT "MATCH" HAS NO NUMBERS TO RECOMPUTE: the note
    says "the observed energy matches the 5D Planck scale" but
    states neither energy (no eV/GeV/TeV/PeV figure anywhere),
    so no ratio, difference, or significance can be reproduced
    from the note.  The match is asserted, not shown.
  * FLAG 2 "EVAPORATE MORE SLOWLY" IS CONDITIONAL, INPUTS ABSENT:
    dimension alone does not give slower evaporation.  In the
    scaling toy, lifetime ratio tau5/tau4 = 1.5 / (m * rho**3)
    (m = mass in 4D Planck units): with equal Planck scales
    (rho = 1) a heavy hole (m = 1e6) evaporates 1e6 times
    FASTER in 5D; slower evaporation needs a lowered 5D Planck
    scale and m * rho**3 < 1.5.  The note states no PBH mass,
    no 5D Planck scale, and no extra-dimension size, so the
    claim as printed is unconditional where the physics is not.
  * FLAG 3 DOI "INVALID FORMAT" DOES NOT REPRODUCE AS STATED:
    10.1103/g12h-93th matches generic DOI syntax
    (10.<registrant>/<suffix>).  It may well be unregistered or
    wrong -- the note's "should not be cited" is the safe part
    and is guarded below -- but format alone does not show it.
  * FLAG 4 SCORES WITHOUT A METHOD: A_c = 0.839, Layer 2, and
    sandbox 9/10 are stated with no formula or inputs, so none
    can be recomputed; likewise the canonical 3.000 sigma /
    87.3 bits / 15.4 kpc triple converts cleanly (see test) but
    no derivation linking the three is given, and 87.3 bits is
    NOT the information content of 3 sigma (that is 8.53 bits).
  * FLAG 5 NO SOURCES / LIMITS SECTION: the header cites the
    paper abstract and unnamed "press summaries"; there is no
    Sources list, no KM3NeT citation, and no explicit limits
    statement.  The caveats that do exist are inline and are
    guarded below.
Clean: arXiv 2506.14874 parses as a June-2025 identifier,
predating the 2026-10-11 note (recovered 2026-10-13, 2 days
later); the three mechanisms are named; 9/10 = 0.9 exactly and
differs from A_c by 0.061, so the two scores are not the same
number restated.
"""

import itertools
import math
import re
import unittest
from datetime import date
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "pbh-five-dimensional-signal.md"


def _load():
    for p in (_ROOT / "docs" / _NAME, _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / _NAME):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


class PbhFiveDimensionalNoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()

    # --- framing guards: lane and limits on the face -------------
    def test_lane_markers_present(self):
        # Title hedges, scenario scope is named, the Cloud-9 part
        # is labelled interpretive, dark matter is only "possible",
        # and the collection status is CANDIDATE, not confirmed.
        self.assertIn("may be five-dimensional", self.text)
        self.assertIn("within the Dark Dimension Scenario",
                      self.text)
        self.assertIn("## The Cloud-9 reading (interpretive)",
                      self.text)
        self.assertIn("interpretive and marked as such", self.text)
        self.assertIn("as a possible dark matter component",
                      self.text)
        self.assertIn("is a candidate for maximal assembly depth",
                      self.text)
        self.assertIn("CANDIDATE", self.text)
        for author in ("Anchordoqui", "Bedroya", "Lüst"):
            self.assertIn(author, self.text)

    def test_flag5_no_sources_or_limits_section(self):
        # FLAG: asserted at true state -- no Sources section, no
        # limits section, press summaries unnamed, no KM3NeT cite.
        self.assertNotIn("## Sources", self.text)
        self.assertNotIn("## Limits", self.text)
        self.assertIn("press summaries", self.text)
        self.assertIn("KM3NeT", self.text)
        self.assertNotIn("km3net.org", self.text.lower())
        # The one concrete source anchor that IS given:
        self.assertIn("arXiv 2506.14874", self.text)
        self.assertIn("INSPIRE record exists", self.text)

    # --- identifiers and dates -----------------------------------
    def test_arxiv_id_and_dates(self):
        m = re.search(r"arXiv (\d{2})(\d{2})\.(\d{5})", self.text)
        self.assertIsNotNone(m)
        yy, mm, seq = (int(x) for x in m.groups())
        self.assertEqual((yy, mm, seq), (25, 6, 14874))
        self.assertTrue(1 <= mm <= 12)
        note = date.fromisoformat(
            re.search(r"Research note — (\d{4}-\d{2}-\d{2})",
                      self.text).group(1))
        recovered = date.fromisoformat(
            re.search(r"recovered and completed (\d{4}-\d{2}-\d{2})",
                      self.text).group(1))
        self.assertEqual(note, date(2026, 10, 11))
        self.assertEqual((recovered - note).days, 2)
        # June 2025 arXiv stamp precedes the October 2026 note.
        self.assertLess(date(2000 + yy, mm, 1), note)

    def test_flag3_doi_warning_kept_but_format_is_generic(self):
        self.assertIn("10.1103/g12h-93th", self.text)
        self.assertIn("should not be cited", self.text)
        # FLAG: generic DOI syntax 10.<4-9 digit registrant>/<suffix>
        # is satisfied, so "invalid format" is not demonstrable
        # from the string alone (unregistered/wrong is another
        # matter, and unverifiable offline).  Guard the warning,
        # flag the stated reason.
        self.assertIsNotNone(re.fullmatch(
            r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+",
            "10.1103/g12h-93th"))
        self.assertIn("invalid format", self.text)

    # --- constraint-uniqueness toy -------------------------------
    def test_three_mechanisms_forced_assignment_toy(self):
        mechanisms = ("inflation", "phase transitions",
                      "cosmic strings")
        for name in mechanisms:
            self.assertIn(name, self.text)
        self.assertIn("all viable mechanisms inevitably produce "
                      "five-dimensional black holes", self.text)
        self.assertIn("regardless of formation temperature",
                      self.text)
        # Toy of the note's logical shape only: each mechanism's
        # outcome in {4D, 5D} gives 2**3 = 8 assignments; the
        # claimed constraint leaves exactly 1 (all-5D), a
        # reduction of log2(8) = 3 bits.  This counts the claim's
        # shape; it is not evidence the constraint holds.
        assignments = list(itertools.product((4, 5), repeat=3))
        self.assertEqual(len(assignments), 8)
        forced = [a for a in assignments if all(d == 5 for d in a)]
        self.assertEqual(forced, [(5, 5, 5)])
        self.assertEqual(math.log2(len(assignments)
                                   / len(forced)), 3.0)
        # "Regardless of temperature" as printed is a constant
        # predicate: no temperature value or range is stated
        # anywhere in the note to test it against.
        self.assertIsNone(re.search(r"\d\s*(K\b|GeV|TeV)",
                                    self.text))

    # --- FLAG 1: KM3NeT match, no numbers ------------------------
    def test_flag1_km3net_match_has_no_stated_energies(self):
        self.assertIn("the observed energy matches the 5D Planck "
                      "scale", self.text)
        # FLAG: neither side of the match is quantified -- no
        # energy unit appears anywhere in the note, so the match
        # cannot be recomputed, only quoted.
        for unit in ("eV", "GeV", "TeV", "PeV", "joule", "Joule"):
            self.assertNotIn(unit, self.text, unit)

    # --- worked experiment: evaporation scaling ------------------
    def test_evaporation_scaling_exponents(self):
        self.assertIn("5D black holes evaporate more slowly than "
                      "their 4D counterparts", self.text)
        # Scaling derivation (natural units, O(1) dropped):
        #   M ~ M_{P,d}**(d-2) * r**(d-3)  =>  r ~ M**(1/(d-3))
        #   T_H ~ 1/r ;  area A ~ r**(d-2) ;  power P ~ A*T**d
        #   => P ~ r**(-2) in ANY d, so dM/dt ~ -M**(-2/(d-3))
        #   and lifetime tau ~ M**((d-1)/(d-3)).
        for d, exponent in ((4, 3.0), (5, 2.0), (6, 5 / 3),
                            (10, 9 / 7)):
            self.assertAlmostEqual((d - 1) / (d - 3), exponent)
            # Numeric check: tau = integral_0^m0 m**(2/(d-3)) dm
            # by Simpson's rule vs the analytic power law.
            m0, n = 8.0, 20000
            f = lambda m: m ** (2.0 / (d - 3))
            h = m0 / n
            numeric = h / 3 * (f(0.0) + f(m0) + sum(
                (4 if i % 2 else 2) * f(i * h)
                for i in range(1, n)))
            analytic = m0 ** exponent / exponent
            # Simpson error ~6e-7 worst case (d=10 integrand has
            # a singular derivative at m=0); 2e-6 is the honest
            # tolerance, still far below any exponent confusion.
            self.assertAlmostEqual(numeric / analytic, 1.0,
                                   delta=2e-6)
        # Temperature at fixed mass falls more slowly with mass
        # in 5D: T ~ M**(-1) in 4D vs M**(-1/2) in 5D, so at
        # m = 1e6 (same Planck scale) the 5D hole is 1000x
        # HOTTER, not cooler -- dimension alone reverses the
        # note's claim; the lowered 5D Planck scale must do it.
        m = 1e6
        self.assertAlmostEqual((m ** -0.5) / (m ** -1.0), 1000.0)

    def test_flag2_slower_evaporation_is_conditional(self):
        # Dimensionless toy, m = M / M_{P,4}, rho = M_{P,5}/M_{P,4}:
        #   r5/r4 = 1/(sqrt(m)*rho**1.5),  P5/P4 = m*rho**3,
        #   tau5/tau4 = 1.5/(m*rho**3)   (integrating dm/dt).
        def tau_ratio(m, rho):
            return 1.5 / (m * rho ** 3)

        # Equal Planck scales: heavy 5D hole evaporates FASTER.
        self.assertAlmostEqual(tau_ratio(1e6, 1.0), 1.5e-6)
        self.assertLess(tau_ratio(1e6, 1.0), 1.0)
        # Lowered 5D Planck scale (rho = 1e-3, illustrative --
        # the note states no value): slower at m = 1e6, but the
        # same rho is faster again by m = 1e12.  Crossover at
        # m*rho**3 = 1.5 exactly.
        self.assertAlmostEqual(tau_ratio(1e6, 1e-3), 1500.0)
        self.assertAlmostEqual(tau_ratio(1e12, 1e-3), 0.0015)
        self.assertAlmostEqual(tau_ratio(1.5e9, 1e-3), 1.0)
        # FLAG: the note gives no m, no rho / 5D Planck scale,
        # and no extra-dimension size (needed even to know the
        # hole is in the 5D regime, r5 < L), yet states slower
        # evaporation unconditionally.
        for absent in ("Planck mass", "micron", "µm", "10^",
                       "10**"):
            self.assertNotIn(absent, self.text, absent)

    # --- canonical triple and collection scores ------------------
    def test_canonical_triple_conversions(self):
        m = re.search(r"([\d.]+)σ \| ([\d.]+) bits \| "
                      r"([\d.]+) kpc", self.text)
        self.assertIsNotNone(m)
        sigma, bits, kpc = (float(x) for x in m.groups())
        self.assertEqual((sigma, bits, kpc), (3.000, 87.3, 15.4))
        # Conversions reproduce as arithmetic:
        p_two = math.erfc(sigma / math.sqrt(2))
        self.assertAlmostEqual(p_two, 0.0026998, places=7)
        self.assertAlmostEqual(bits * math.log(2), 60.51, places=2)
        self.assertAlmostEqual(bits * math.log10(2), 26.28,
                               places=2)          # odds ~10**26.28
        self.assertAlmostEqual(kpc * 3261.563776, 50228.08,
                               places=2)          # light-years
        # FLAG 4 (part): 87.3 bits is not 3 sigma restated --
        # -log2(p_two) = 8.53 bits -- and the note gives no
        # derivation linking the three numbers.
        self.assertAlmostEqual(-math.log2(p_two), 8.53, places=2)
        self.assertGreater(bits, 10 * -math.log2(p_two))

    def test_flag4_collection_scores_parse_only(self):
        m = re.search(r"(C9-(\d{4})-COSMO-(\d{3})) "
                      r"\(A_c = ([\d.]+), Layer (\d), "
                      r"sandbox (\d+)/(\d+), CANDIDATE\)",
                      self.text)
        self.assertIsNotNone(m)
        entry, year, seq, a_c, layer, num, den = m.groups()
        self.assertEqual(entry, "C9-2026-COSMO-008")
        self.assertEqual((int(year), int(seq), int(layer)),
                         (2026, 8, 2))
        self.assertEqual(float(a_c), 0.839)
        self.assertTrue(0.0 < float(a_c) < 1.0)
        self.assertEqual(int(num) / int(den), 0.9)   # 9/10 exact
        # The two scores differ by 0.061 -- not one restated --
        # but FLAG: no formula or inputs for either are stated,
        # so neither can be recomputed from the note.
        self.assertAlmostEqual(0.9 - float(a_c), 0.061, places=3)
        self.assertIn("C9-COLLECTION-2026-OCT11-MISSING-PAIRS",
                      self.text)


if __name__ == "__main__":
    unittest.main()
