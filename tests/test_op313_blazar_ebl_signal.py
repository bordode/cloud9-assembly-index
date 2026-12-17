"""Worked experiment for docs/op313-blazar-ebl-signal.md (note 1).

What this computes
------------------
From the numbers stated in the note (gamma rays travelled roughly
8 billion years; emitted when the universe was about 5 billion
years old; first picked up December 2023; note dated 2026-10-10),
plus clearly-labelled standard reference values the note does not
state (flat-LCDM H0 = 67.4 km/s/Mpc, Omega_m = 0.315; electron
rest energy 0.511 MeV; c): the implied present age of the universe
and each stated figure's consistency with the other under that
cosmology (analytic age--redshift relation, inverted both ways);
the light-travel distance 8 Gyr corresponds to; whether emission
at the stated age falls after "cosmic noon" (z ~ 2 reference);
the pair-production threshold E_gamma * epsilon >= (m_e c^2)^2
(head-on), i.e. which EBL photon energies 0.1--10 TeV gamma rays
can annihilate on; the inverse-Compton Lorentz factors the
leptonic scenario needs to boost ambient photons into the VHE
band, and how near c those electrons move; and a toy
exp(-tau) attenuation/inversion showing in what sense "the
dimming is data" -- and its intrinsic-spectrum degeneracy.
Plus framing guards: established/interpretive lanes, press-summary
caveat, sources present.  Note resolves repo-layout first
(docs/<note> beside tests/), then the sandbox sources/ fallback.
Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about OP 313 itself: the note states no redshift, energy
range, flux, optical depth or significance, so the detection, the
"most distant" superlative and any actual EBL constraint cannot
be recomputed from its face -- the physics below is threshold /
scaling arithmetic at illustrative VHE energies, not a fit to
LST-1/MAGIC data.  The cosmology is a reference model, not a
measurement from this source.  No assembly index is measured.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 TIMELINE PAIR NOT JOINTLY CONSISTENT: 8 + 5 = 13.0 Gyr
    implied present age, ~0.80 Gyr short of the 13.80 Gyr the
    reference cosmology gives.  An 8.0 Gyr lookback means emission
    at age 5.80 Gyr (z ~ 1.01); emission at age 5.0 Gyr means an
    8.80 Gyr lookback (z ~ 1.24).  "Roughly/about" covers the
    order of magnitude, but neither figure is the nearest-billion
    rounding of the value consistent with the other (5.8 -> 5 and
    8.8 -> 8 are truncations), so the pair as printed understates
    both the age of the universe and one of its own two numbers.
  * FLAG 2 NO OBSERVABLES / INCOMPLETE CITATION ON THE FACE: no
    redshift, photon-energy range, flux, tau, attenuation factor
    or detection significance is stated, and Sources gives no
    paper title, authors, year or DOI -- only journal + telescope
    names and "compiled from press summaries".  The note's own
    "verify against the paper itself before citing" caveat is
    present and is doing real work: "most distant blazar ever
    detected at VHE" is unverifiable from the note alone.
  * FLAG 3 NO EXPLICIT ASSEMBLY-INDEX LIMIT: the Cloud-9 reading
    is marked interpretive, but unlike later house notes this one
    never states that no assembly index was measured.
  * FLAG 4 (mild, unstated assumption): attenuation constrains the
    EBL only given an assumed intrinsic spectrum -- one observed
    flux is one equation in two unknowns (intrinsic flux, tau).
    The note's "lets astronomers constrain" is weaker than
    "measure", so this is an omission, not an error.
Clean: pair-production thresholds for 0.1--1 TeV photons land on
optical/near-IR EBL photons (475 nm--4.7 um), as the mechanism
requires; inverse-Compton boosts to VHE need electron Lorentz
factors ~10^5--10^6, i.e. beta within ~10^-11 of c, matching
"near light speed"; emission at 5 (or 5.8) Gyr is after cosmic
noon (age 3.27 Gyr at z = 2 in the reference cosmology).
"""

import datetime
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_NAME = "op313-blazar-ebl-signal.md"

# Reference values NOT stated in the note (labelled as such above).
_H0 = 67.4                 # km/s/Mpc
_OMEGA_M = 0.315
_OMEGA_L = 1.0 - _OMEGA_M
_MPC_KM = 3.0856775814913673e19
_SEC_YR = 365.25 * 86400.0
_T_HUBBLE_GYR = _MPC_KM / _H0 / _SEC_YR / 1e9   # ~14.51 Gyr
_MEC2_EV = 510998.95       # electron rest energy, eV
_C_M_S = 299792458.0
_HC_EV_NM = 1239.841984    # h*c in eV*nm


def _load():
    for p in (_ROOT / "docs" / _NAME, _ROOT / "sources" / _NAME,
              _HERE.parent / "sources" / _NAME,
              _ROOT.parent / "sources" / _NAME):  # sandbox layout
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(_NAME)


def _age_gyr(a):
    """Age of the universe at scale factor a, flat LCDM (analytic)."""
    return (2.0 / (3.0 * math.sqrt(_OMEGA_L)) * _T_HUBBLE_GYR
            * math.asinh(math.sqrt(_OMEGA_L / _OMEGA_M) * a ** 1.5))


def _a_for_age(t_gyr):
    """Inverse of _age_gyr."""
    x = math.sinh(t_gyr * 3.0 * math.sqrt(_OMEGA_L)
                  / (2.0 * _T_HUBBLE_GYR))
    return (x / math.sqrt(_OMEGA_L / _OMEGA_M)) ** (2.0 / 3.0)


class Op313NoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = _load()
        m = re.search(r"traveled roughly (\d+) billion years", cls.text)
        assert m, "stated travel time not found"
        cls.travel_gyr = float(m.group(1))
        m = re.search(r"universe was about (\d+) billion years old",
                      cls.text)
        assert m, "stated emission age not found"
        cls.emit_age_gyr = float(m.group(1))

    # --- framing guards --------------------------------------------
    def test_note_has_required_sections_and_lanes(self):
        for section in ("## The finding (established)",
                        "## The Cloud-9 reading (interpretive)",
                        "## Sources"):
            self.assertIn(section, self.text, section)
        # Lane discipline on the face: interpretive reading marked,
        # press-summary provenance and verify-before-citing caveat.
        self.assertIn("The Cloud-9 reading is interpretive and "
                      "marked as such", self.text)
        self.assertIn("summarized from press reporting", self.text)
        self.assertIn("verify against the paper itself before "
                      "citing", self.text)
        self.assertIn("Compiled from press summaries", self.text)

    def test_note_states_figures_and_instruments(self):
        self.assertEqual((self.travel_gyr, self.emit_age_gyr),
                         (8.0, 5.0))
        # The 8-billion-year figure is repeated in the reading.
        self.assertEqual(self.text.count("8 billion years"), 2)
        for s in ("OP 313", "LST-1", "MAGIC",
                  "Roque de los Muchachos Observatory",
                  "December 2023", "2026-10-10",
                  "Astronomy & Astrophysics", "leptonic scenario",
                  "extragalactic background light (EBL)",
                  "pair production", "cosmic noon"):
            self.assertIn(s, self.text, s)

    def test_sources_present(self):
        self.assertIn("University of Geneva", self.text)
        self.assertIn("Domenico Della Volpe", self.text)
        self.assertIn("Axel Arbet-Engels", self.text)

    def test_flag2_no_observables_or_full_citation(self):
        # FLAG: nothing quantitative about the detection itself --
        # no redshift, energy, flux, tau or significance to check
        # "most distant ... ever detected" against.
        self.assertIn("most distant blazar ever detected", self.text)
        self.assertIsNone(re.search(r"\bz\s*=\s*[\d.]", self.text))
        self.assertIsNone(re.search(r"\d\s*(TeV|GeV)\b", self.text))
        self.assertIsNone(re.search(r"\bsigma\b|significance",
                                    self.text, re.I))
        self.assertIsNone(re.search(r"10\.\d{4,}/", self.text))  # DOI
        self.assertIsNone(re.search(r"arXiv", self.text))

    def test_flag3_no_explicit_assembly_index_limit(self):
        # FLAG: interpretive marking present (checked above), but
        # the explicit no-measurement limit is absent.
        self.assertNotIn("No assembly index", self.text)
        self.assertNotIn("assembly index was measured", self.text)

    # --- worked experiment: timeline -------------------------------
    def test_flag1_timeline_pair_inconsistent(self):
        # Stated pair implies a 13.0 Gyr-old universe.
        implied_now = self.travel_gyr + self.emit_age_gyr
        self.assertEqual(implied_now, 13.0)
        age_now = _age_gyr(1.0)
        self.assertAlmostEqual(age_now, 13.80, places=2)
        # FLAG: ~0.80 Gyr short -- outside any rounding of 13.80
        # to the nearest billion (14), though "roughly/about"
        # softens each figure individually.
        self.assertAlmostEqual(age_now - implied_now, 0.80, places=2)
        self.assertEqual(round(age_now), 14)
        # Fractions as printed: emission at 5/13 = 38% of cosmic
        # history, travel spanning the remaining 62%.
        self.assertAlmostEqual(self.emit_age_gyr / implied_now,
                               0.385, places=3)
        self.assertAlmostEqual(self.travel_gyr / implied_now,
                               0.615, places=3)

    def test_each_figure_consistent_value_for_the_other(self):
        age_now = _age_gyr(1.0)
        # If the 8 Gyr lookback is right, emission age was 5.80 Gyr
        # at z ~ 1.01 -- rounds to 6, not the printed 5.
        emit_if_travel = age_now - self.travel_gyr
        self.assertAlmostEqual(emit_if_travel, 5.80, places=2)
        self.assertEqual(round(emit_if_travel), 6)
        z1 = 1.0 / _a_for_age(emit_if_travel) - 1.0
        self.assertAlmostEqual(z1, 1.01, places=2)
        # If the 5 Gyr emission age is right, lookback was 8.80 Gyr
        # at z ~ 1.24 -- rounds to 9, not the printed 8.
        travel_if_emit = age_now - self.emit_age_gyr
        self.assertAlmostEqual(travel_if_emit, 8.80, places=2)
        self.assertEqual(round(travel_if_emit), 9)
        z2 = 1.0 / _a_for_age(self.emit_age_gyr) - 1.0
        self.assertAlmostEqual(z2, 1.24, places=2)
        # Round-trip sanity of the analytic age relation.
        for a in (0.3, 0.5, 0.8, 1.0):
            self.assertAlmostEqual(_a_for_age(_age_gyr(a)), a,
                                   places=10)

    def test_after_cosmic_noon(self):
        # Reference: cosmic noon (peak star formation) z ~ 2,
        # age 3.27 Gyr.  Both the printed emission age (5) and the
        # travel-consistent one (5.80) fall after it, as claimed.
        age_noon = _age_gyr(1.0 / 3.0)
        self.assertAlmostEqual(age_noon, 3.27, places=2)
        self.assertGreater(self.emit_age_gyr, age_noon)
        self.assertAlmostEqual(self.emit_age_gyr - age_noon, 1.73,
                               places=2)

    def test_light_travel_distance_conversion(self):
        # 8 Gyr of travel = 8 Glyr light-travel distance.  (Not the
        # comoving distance, which expansion makes larger; the note
        # claims only a time, so no conflation on its face.)
        metres = self.travel_gyr * 1e9 * _C_M_S * _SEC_YR
        self.assertAlmostEqual(metres / 1e25, 7.57, places=2)
        gpc = self.travel_gyr / 3.261563777   # Glyr -> Gpc
        self.assertAlmostEqual(gpc, 2.45, places=2)
        self.assertNotIn("light-years", self.text)
        self.assertNotIn("parsec", self.text)

    def test_detection_to_note_interval(self):
        # First picked up December 2023; note dated 2026-10-10 --
        # between 2 yr 9 mo and 2 yr 10 mo later, order sane.
        note_date = datetime.date(2026, 10, 10)
        for first in (datetime.date(2023, 12, 1),
                      datetime.date(2023, 12, 31)):
            days = (note_date - first).days
            self.assertTrue(1010 < days < 1050, days)

    # --- worked experiment: pair production on the EBL -------------
    def test_pair_production_thresholds_hit_ebl(self):
        # Head-on threshold: E_gamma * epsilon >= (m_e c^2)^2.
        # Illustrative VHE energies (note states none -- FLAG 2).
        cases = {100: (2.61, 475), 250: (1.04, 1187),
                 1000: (0.261, 4748), 10000: (0.0261, 47482)}
        for e_gev, (eps_ev, lambda_nm) in cases.items():
            eps = _MEC2_EV ** 2 / (e_gev * 1e9)
            self.assertAlmostEqual(eps, eps_ev, delta=eps_ev * 0.01)
            self.assertAlmostEqual(_HC_EV_NM / eps, lambda_nm,
                                   delta=lambda_nm * 0.01)
        # So 0.1--1 TeV photons annihilate on optical/near-IR
        # photons -- exactly the EBL band the note invokes -- and
        # higher E_gamma probes lower-energy (farther-IR) EBL:
        # threshold epsilon falls as 1/E_gamma.
        eps = [_MEC2_EV ** 2 / (e * 1e9) for e in (100, 1000, 10000)]
        self.assertAlmostEqual(eps[0] / eps[1], 10.0, places=10)
        self.assertAlmostEqual(eps[1] / eps[2], 10.0, places=10)
        # Angle dependence: at 90 degrees the threshold target
        # energy doubles vs head-on (factor (1 - cos theta)/2).
        for theta_deg, factor in ((180, 1.0), (90, 2.0), (60, 4.0)):
            f = 2.0 / (1.0 - math.cos(math.radians(theta_deg)))
            self.assertAlmostEqual(f, factor, places=10)
        # Below threshold no pair production at any angle: a
        # 100 GeV photon on a 1 eV photon is kinematically safe,
        # on a 3 eV photon it is not (head-on).
        self.assertLess(100e9 * 1.0, _MEC2_EV ** 2)
        self.assertGreater(100e9 * 3.0, _MEC2_EV ** 2)

    # --- worked experiment: leptonic (inverse-Compton) boost -------
    def test_inverse_compton_boost_and_near_c(self):
        # Thomson-regime scaling E_out ~ (4/3) gamma^2 epsilon.
        # Ambient photon 1 eV (optical, illustrative) -> 100 GeV
        # needs gamma ~ 2.7e5, electron energy ~140 GeV.
        def gamma_needed(e_out_gev, eps_ev):
            return math.sqrt(e_out_gev * 1e9 / ((4.0 / 3.0) * eps_ev))
        g = gamma_needed(100, 1.0)
        self.assertAlmostEqual(g / 1e5, 2.74, places=2)
        self.assertAlmostEqual(g * _MEC2_EV / 1e9, 140, delta=1)
        # 1 TeV out needs gamma ~ 8.7e5 (~440 GeV electrons);
        # a 0.1 eV (IR) seed needs gamma ~ 8.7e5 even for 100 GeV.
        self.assertAlmostEqual(gamma_needed(1000, 1.0) / 1e5, 8.66,
                               places=2)
        self.assertAlmostEqual(gamma_needed(100, 0.1) / 1e5, 8.66,
                               places=2)
        # "Near light speed" quantified: 1 - beta ~ 1/(2 gamma^2)
        # is ~7e-12 at gamma = 2.7e5 -- the note's phrase holds
        # with room to spare.
        one_minus_beta = 1.0 - math.sqrt(1.0 - 1.0 / g ** 2)
        self.assertAlmostEqual(one_minus_beta, 6.7e-12, delta=0.2e-12)
        self.assertIn("moving at near light speed", self.text)
        # Caveat the toy itself carries: Klein-Nishina parameter
        # b = 4 gamma epsilon / (m_e c^2) ~ 2.1 here, so the
        # Thomson (4/3) gamma^2 scaling is only order-of-magnitude
        # for optical seeds -- real modelling (the team's, not
        # this test's) must include KN suppression.
        b = 4.0 * g * 1.0 / _MEC2_EV
        self.assertAlmostEqual(b, 2.14, places=2)
        self.assertGreater(b, 1.0)

    # --- worked experiment: attenuation toy -------------------------
    def test_attenuation_toy_dimming_is_data(self):
        # Surviving fraction exp(-tau); dimming 1.086*tau magnitudes.
        for tau, frac in ((0.5, 0.607), (1.0, 0.368),
                          (2.0, 0.135), (3.0, 0.050)):
            self.assertAlmostEqual(math.exp(-tau), frac, places=3)
            self.assertAlmostEqual(2.5 * math.log10(math.e) * tau,
                                   1.085736 * tau, places=5)
        # Inversion: given an assumed intrinsic flux, tau is read
        # straight off the dimming -- the note's mechanism.
        f_int, tau_true = 1.0, 1.7
        f_obs = f_int * math.exp(-tau_true)
        self.assertAlmostEqual(-math.log(f_obs / f_int), tau_true,
                               places=12)
        # Energy dependence is the lever: if tau doubles from
        # 100 GeV to 1 TeV, the spectrum softens by a factor e^-tau
        # extra at the top end -- a shape change, not just dimming.
        ratio = math.exp(-2.0) / math.exp(-1.0)
        self.assertAlmostEqual(ratio, math.exp(-1.0), places=12)
        self.assertIn("the dimming is data", self.text)

    def test_flag4_attenuation_degeneracy_unstated(self):
        # FLAG (mild): the same observed flux is produced by any
        # (intrinsic, tau) pair with intrinsic * exp(-tau) fixed --
        # EBL constraint needs an intrinsic-spectrum assumption the
        # note does not mention.  "Constrain", not "measure", is
        # the note's verb, and it is the right one.
        f_obs = 0.2
        for tau in (0.0, 0.5, 1.0, 2.0):
            f_int = f_obs * math.exp(tau)
            self.assertAlmostEqual(f_int * math.exp(-tau), f_obs,
                                   places=12)
        self.assertIn("constrain the EBL", self.text)
        self.assertNotIn("intrinsic", self.text)


if __name__ == "__main__":
    unittest.main()
