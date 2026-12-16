"""Worked experiment for docs/README_C9_Gravity_Integration.md.

What this computes
------------------
Recomputes, from the inputs stated in the README and its two scripts
(research/c9_gravity_reference.py, research/c9_qbox_decoherence_bound.py,
read as text -- repo code is never imported or run; every formula is
reimplemented here), each quantitative claim in the README:

* the Big G table (CODATA 2018, BIPM 2007, NIST 2026, HUST 2018) and
  the two script-only references (JILA 2010, UWash 2000): relative
  uncertainties in ppm, the NIST-vs-CODATA -64.4 ppm and NIST-vs-BIPM
  -56.9 ppm discrepancies, their size in combined-sigma units, and the
  halo-mass renormalization factor 1.000064;
* Planck units derived from the stated CODATA G (the README makes no
  Planck claim; this is the worked experiment showing how little a
  64 ppm G shift moves them);
* the 2000-halo uncertainty budget: G statistical + systematic combined
  in quadrature (0.0069%), Poisson bootstrap 1/sqrt(2000) = 2.24%, the
  "~325x smaller" ratio, and the halo count at which bootstrap would
  actually fall to the G level;
* the three QBox decoherence bounds (nuclear spin, baryon number,
  gravitational binding): material densities/asymmetries from the
  script's stated Cu/Al2O3 properties, gamma_max = z(95%) *
  null_precision / asymmetry with null_precision = 2.4e-5, checked
  against the printed 3.4e-05 / 6.2e-05 / 4.0e-05 and asymmetries
  1.38 / 0.76 / 1.18, plus the MODERATE (< 10^-3) and "< ~10^-4"
  classifications.

Sources resolve repo-layout first (../docs/..., ../research/... relative
to this file, i.e. tests/ at the repo root), then the fetched copies
under ../sources/gravity-integration/ with the same repo-relative paths.

What this does NOT show
-----------------------
That any G value is correct, that the NIST 2026 blinded result exists
as described, or that QBox hyperdecoherence is real.  The G values,
uncertainties, material properties, and the 2.4e-5 null precision are
taken as stated inputs; their provenance (Schlamminger et al. 2026,
Hefford & Wilson 2025) is external literature not in the repo.  The
QBox bounds are arithmetic inside an assumed model --
deltaG/G = gamma * material_asymmetry -- with no derivation in either
script linking a decoherence rate to a fractional G shift, so the
gamma bounds constrain that assumed coupling, nothing physical.
Bootstrap = 1/sqrt(n_halos) likewise assumes Poisson counting only.
"""

import math
import re
import unittest
from pathlib import Path
from statistics import NormalDist

_HERE = Path(__file__).resolve().parent
_CANDIDATE_ROOTS = [_HERE.parent,
                    _HERE.parent / "sources" / "gravity-integration"]
README_REL = Path("docs") / "README_C9_Gravity_Integration.md"
GRAV_REL = Path("research") / "c9_gravity_reference.py"
QBOX_REL = Path("research") / "c9_qbox_decoherence_bound.py"

# Stated G inputs, units of 1e-11 m^3 kg^-1 s^-2: (value, uncertainty).
# Parsed from the script in setUpClass and checked against these.
G_STATED = {
    "CODATA_2018": (6.67430, 0.00015),
    "BIPM_2007": (6.67425, 0.00012),
    "NIST_2026": (6.67387, 0.00016),
    "JILA_2010": (6.67260, 0.00050),
    "UWASH_2000": (6.67422, 0.00098),
    "HUST_2018": (6.67435, 0.00013),
}
NULL_PRECISION = 2.4e-5          # README integration point / script default
Z95 = NormalDist().inv_cdf(0.975)  # two-sided 95% CL, as scipy norm.ppf


def load_source(rel):
    for root in _CANDIDATE_ROOTS:
        path = root / rel
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "%s not found under: %s"
        % (rel, ", ".join(str(r) for r in _CANDIDATE_ROOTS)))


def ppm_diff(a, b):
    """(G_a - G_b)/G_b in ppm, the script's compare-matrix convention."""
    return (G_STATED[a][0] - G_STATED[b][0]) / G_STATED[b][0] * 1e6


def asymmetry(x, y):
    return abs(x - y) / ((x + y) / 2)


def gamma_max(asym):
    return Z95 * NULL_PRECISION / asym


class TestGravityIntegrationReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_REL)
        cls.grav = load_source(GRAV_REL)
        cls.qbox = load_source(QBOX_REL)

    # -- identity / transcription --------------------------------------

    def test_entry_ids_layers_and_dates(self):
        self.assertIn("C9-2026-GRAVITY-001, C9-2026-QBOX-001", self.readme)
        self.assertIn("**Layer:** 1 (Established Physics)", self.readme)
        self.assertIn("**Layer:** 2 (Speculative Physics)", self.readme)
        self.assertIn("Generated: 2026-05-18", self.readme)
        for src in (self.grav, self.qbox):
            self.assertIn("Version: 1.0.0", src)
            self.assertIn("Date: 2026-05-18", src)
        self.assertIn("Entry ID: C9-2026-GRAVITY-001", self.grav)
        self.assertIn("Entry ID: C9-2026-QBOX-001", self.qbox)

    def test_six_references_in_script_four_in_readme_table(self):
        enum = re.findall(r"^    (\w+) = \"", self.grav, re.M)
        self.assertEqual(enum, ["CODATA_2018", "BIPM_2007", "NIST_2026",
                                "JILA_2010", "UWash_2000", "HUST_2018"])
        self.assertIn("CODATA_2018, BIPM_2007, NIST_2026, JILA_2010, "
                      "UWash_2000, HUST_2018", self.readme)
        # FLAG (table omission): the Big G table prints only 4 of the 6
        # references.  The omitted JILA 2010 value sits -254.7 ppm from
        # CODATA -- ~4x the headline NIST discrepancy -- so the table
        # understates the spread in the script's own database, whose
        # full range is 262.2 ppm.
        table = self.readme.split("### Big G Discrepancy")[1] \
                           .split("### Uncertainty Budget")[0]
        for name in ("CODATA 2018", "BIPM 2007", "NIST 2026", "HUST 2018"):
            self.assertIn(name, table)
        self.assertNotIn("JILA", table)
        self.assertNotIn("UWash", table)
        self.assertAlmostEqual(ppm_diff("JILA_2010", "CODATA_2018"),
                               -254.708, places=3)
        values = [v for v, _ in G_STATED.values()]
        self.assertAlmostEqual((max(values) - min(values)) / 6.67430 * 1e6,
                               262.200, places=3)

    def test_g_values_transcribed_script_vs_readme(self):
        # Every value/uncertainty parsed out of G_DATABASE must equal
        # the stated inputs used for all recomputation below.
        parsed = {}
        for name, val, unc in re.findall(
                r"GReference\.(\w+): GMeasurement\(\s*value=([\d.]+)e-11,"
                r"\s*uncertainty=([\d.]+)e-11", self.grav):
            parsed[name.upper()] = (float(val), float(unc))
        self.assertEqual(parsed, G_STATED)
        # The four README table rows carry the same numbers.
        for row in ("| CODATA 2018 | 6.67430 +/- 0.00015 | 2018 | No |",
                    "| BIPM 2007 | 6.67425 +/- 0.00012 | 2007 | No |",
                    "| NIST 2026 | 6.67387 +/- 0.00016 | 2026 | **YES** |",
                    "| HUST 2018 | 6.67435 +/- 0.00013 | 2018 | No |"):
            self.assertIn(row, self.readme)
        # Only NIST is blinded, in both files.
        self.assertEqual(self.grav.count("blinded=True"), 1)
        self.assertEqual(self.grav.count("blinded=False"), 5)
        self.assertEqual(self.readme.count("**YES**"), 1)

    # -- Big G arithmetic ------------------------------------------------

    def test_relative_uncertainties_ppm(self):
        expected = {"CODATA_2018": 22.474, "BIPM_2007": 17.980,
                    "NIST_2026": 23.974, "JILA_2010": 74.933,
                    "UWASH_2000": 146.834, "HUST_2018": 19.478}
        for name, (val, unc) in G_STATED.items():
            self.assertAlmostEqual(unc / val * 1e6, expected[name],
                                   places=3, msg=name)
        # CODATA's 22.5 ppm is the familiar ~2.2e-5 relative uncertainty;
        # NIST 2026 at 24.0 ppm is not the most precise entry -- BIPM
        # 2007 (18.0 ppm) and HUST 2018 (19.5 ppm) both claim smaller.
        self.assertLess(expected["BIPM_2007"], expected["NIST_2026"])
        self.assertLess(expected["HUST_2018"], expected["NIST_2026"])

    def test_nist_discrepancies_ppm_and_percent(self):
        # Printed -64.4 ppm (0.0064%) and -56.9 ppm (0.0057%) reproduce.
        self.assertAlmostEqual(ppm_diff("NIST_2026", "CODATA_2018"),
                               -64.426, places=3)
        self.assertAlmostEqual(ppm_diff("NIST_2026", "BIPM_2007"),
                               -56.935, places=3)
        self.assertIn("**NIST vs. CODATA:** -64.4 ppm (0.0064%)", self.readme)
        self.assertIn("**NIST vs. BIPM:** -56.9 ppm (0.0057%)", self.readme)
        self.assertEqual(round(abs(ppm_diff("NIST_2026", "CODATA_2018"))
                               / 1e4, 4), 0.0064)   # ppm -> percent
        self.assertEqual(round(abs(ppm_diff("NIST_2026", "BIPM_2007"))
                               / 1e4, 4), 0.0057)
        # HUST sits on the other side of CODATA: +7.5 ppm.
        self.assertAlmostEqual(ppm_diff("HUST_2018", "CODATA_2018"),
                               7.491, places=3)

    def test_discrepancy_significance_in_sigma(self):
        # Not printed in the README; the worked check on how anomalous
        # the headline discrepancy is against the stated uncertainties.
        # NIST-CODATA: 0.00043 / sqrt(0.00016^2+0.00015^2) = 1.96 sigma;
        # NIST-BIPM: exactly 1.90 sigma.  Borderline, not decisive --
        # and CODATA is a weighted average including BIPM-era inputs,
        # so even this treats correlated inputs as independent.
        self.assertAlmostEqual(0.00043 / math.hypot(0.00016, 0.00015),
                               1.961, places=3)
        self.assertAlmostEqual(0.00038 / math.hypot(0.00016, 0.00012),
                               1.900, places=3)
        self.assertNotIn("sigma", self.readme.lower())

    def test_mass_renormalization_factor(self):
        # M_true = M_sim * G_sim/G_active = CODATA/NIST = 1.0000644,
        # printed 1.000064 / "64 ppm mass increase" -- reproduces.
        factor = G_STATED["CODATA_2018"][0] / G_STATED["NIST_2026"][0]
        self.assertAlmostEqual(factor, 1.000064430, places=9)
        self.assertAlmostEqual((factor - 1) * 1e6, 64.430, places=3)
        self.assertIn("# correction = 1.000064 (64 ppm mass increase "
                      "if NIST is correct)", self.readme)
        self.assertIn("return self.G_sim / self.G_active", self.grav)
        # FLAG (direction contradiction in script docstring): the
        # mass_correction_factor docstring says that if active G < sim
        # G "masses are OVERESTIMATED in the simulation and must be
        # REDUCED" -- but its own formula and the README increase them
        # by 64 ppm.  The increase is the consistent direction (lower
        # G needs more mass for the same dynamics); the docstring
        # sentence is backwards.  Asserted as printed, not fixed.
        self.assertIn("masses are OVERESTIMATED", self.grav)
        self.assertIn("must be REDUCED", self.grav)
        self.assertGreater(factor, 1.0)
        # Same-reference renormalization is the identity.
        self.assertEqual(G_STATED["CODATA_2018"][0]
                         / G_STATED["CODATA_2018"][0], 1.0)

    def test_planck_units_from_stated_g(self):
        # No Planck claim is printed; derived here from stated CODATA G
        # with exact SI h and c, as the scale check on a 64 ppm G shift.
        h, c = 6.62607015e-34, 299792458.0
        hbar = h / (2 * math.pi)
        g = G_STATED["CODATA_2018"][0] * 1e-11
        self.assertAlmostEqual(math.sqrt(hbar * g / c ** 3),
                               1.616255e-35, delta=1e-41)   # Planck length, m
        self.assertAlmostEqual(math.sqrt(hbar * c / g),
                               2.176434e-8, delta=1e-14)    # Planck mass, kg
        self.assertAlmostEqual(math.sqrt(hbar * g / c ** 5),
                               5.391247e-44, delta=1e-50)   # Planck time, s
        # NIST G instead: length/time shrink by sqrt(G ratio) = -32.2 ppm,
        # mass grows by +32.2 ppm -- half the 64.4 ppm G shift, as the
        # square-root dependence requires.
        ratio = math.sqrt(G_STATED["NIST_2026"][0]
                          / G_STATED["CODATA_2018"][0])
        self.assertAlmostEqual((ratio - 1) * 1e6, -32.214, places=3)
        self.assertAlmostEqual((1 / ratio - 1) * 1e6, 32.215, places=3)
        self.assertNotIn("Planck", self.readme)
        self.assertNotIn("Planck", self.grav)
        self.assertNotIn("Planck", self.qbox)

    # -- uncertainty budget ----------------------------------------------

    def test_uncertainty_budget_2000_halos(self):
        stat = G_STATED["NIST_2026"][1] / G_STATED["NIST_2026"][0]
        sys_ = abs(G_STATED["NIST_2026"][0] - G_STATED["CODATA_2018"][0]) \
            / G_STATED["CODATA_2018"][0]
        combined = math.hypot(stat, sys_)
        bootstrap = 1.0 / math.sqrt(2000)
        self.assertAlmostEqual(stat * 100, 0.002397, places=6)
        self.assertAlmostEqual(sys_ * 100, 0.006443, places=6)
        self.assertAlmostEqual(combined * 100, 0.006874, places=6)
        self.assertAlmostEqual(bootstrap * 100, 2.236068, places=6)
        # Printed 0.0069%, 2.24%, 325x all reproduce from these.
        self.assertEqual(round(combined * 100, 4), 0.0069)
        self.assertEqual(round(bootstrap * 100, 2), 2.24)
        self.assertAlmostEqual(bootstrap / combined, 325.283, places=3)
        self.assertIn("| Big G (NIST-CODATA) | 0.0069% | 325x smaller |",
                      self.readme)
        self.assertIn("| Bootstrap (statistical) | 2.24% | Baseline |",
                      self.readme)
        self.assertIn("G-uncertainty is ~325x SMALLER than bootstrap "
                      "for 2000 halos", self.readme)
        # FLAG (budget row label): "Big G (NIST-CODATA) 0.0069%" is the
        # quadrature combination of NIST statistical (0.0024%) and the
        # NIST-CODATA systematic (0.0064%), not the NIST-CODATA
        # difference alone.  Against the difference alone the ratio
        # would be 347x, not 325x.
        self.assertAlmostEqual(bootstrap / sys_, 347.074, places=3)
        self.assertNotAlmostEqual(sys_ * 100, 0.0069, places=4)

    def test_halo_count_thresholds(self):
        combined = math.hypot(
            G_STATED["NIST_2026"][1] / G_STATED["NIST_2026"][0],
            abs(G_STATED["NIST_2026"][0] - G_STATED["CODATA_2018"][0])
            / G_STATED["CODATA_2018"][0])
        # FLAG ("safe until ~10^6 halos" is not where the terms meet):
        # at 10^6 halos bootstrap is 0.100%, still 14.5x the combined
        # G term; at the 10^5 "track" threshold it is 46.0x.  Bootstrap
        # falls to 10x the G term only at ~2.12e6 halos and equals it
        # only at ~2.12e8.  The printed thresholds are conservative
        # round numbers, not derived crossovers.
        self.assertAlmostEqual(100 / math.sqrt(1e6), 0.100, places=6)
        self.assertAlmostEqual((1 / math.sqrt(1e6)) / combined,
                               14.547, places=3)
        self.assertAlmostEqual((1 / math.sqrt(1e5)) / combined,
                               46.002, places=3)
        self.assertAlmostEqual(1 / (10 * combined) ** 2, 2.116e6,
                               delta=1e3)
        self.assertAlmostEqual(1 / combined ** 2, 2.116e8, delta=1e5)
        self.assertIn("Safe to ignore until sample exceeds ~10^6 halos",
                      self.readme)
        self.assertIn("Track G-systematic** for future 10^5+ halo samples",
                      self.readme)

    def test_other_budget_rows_have_no_derivation(self):
        self.assertIn("| A_c proxy calibration | 1.00% | Dominant "
                      "systematic |", self.readme)
        self.assertIn("| Memristor D2D variation | 10-30% | Hardware "
                      "layer |", self.readme)
        # FLAG (asserted, not computed): neither 1.00% nor 10-30%
        # appears in either script, so neither can be recomputed or
        # cross-checked.  For scale only: 1.00% is 2.24x smaller than
        # the 2000-halo bootstrap (so "dominant systematic" holds only
        # among systematics, not overall), and 10-30% is 4.5-13.4x
        # larger than bootstrap.
        self.assertNotIn("1.00", self.grav)
        self.assertNotIn("memristor", self.grav.lower())
        self.assertNotIn("memristor", self.qbox.lower())
        bootstrap_pct = 100 / math.sqrt(2000)
        self.assertAlmostEqual(bootstrap_pct / 1.00, 2.236, places=3)
        self.assertAlmostEqual(10 / bootstrap_pct, 4.472, places=3)
        self.assertAlmostEqual(30 / bootstrap_pct, 13.416, places=3)

    # -- QBox bounds -------------------------------------------------------

    def test_null_precision_provenance_and_cl_labelling(self):
        self.assertIn("QBoxConstraintEngine(null_precision=2.4e-5)",
                      self.readme)
        self.assertEqual(self.qbox.count("null_precision: float = 2.4e-5"), 4)
        # 2.4e-5 is NIST's total relative G uncertainty rounded
        # (0.00016/6.67387 = 2.397e-5), reused as the Cu-vs-sapphire
        # differential null precision.  No separate differential
        # measurement or uncertainty appears in either file.
        self.assertAlmostEqual(0.00016 / 6.67387, 2.397410e-5, delta=1e-11)
        self.assertAlmostEqual(NULL_PRECISION / (0.00016 / 6.67387),
                               1.00108, places=5)
        # FLAG (95% CL double-count): the script multiplies the 24 ppm
        # precision by z = 1.960, allowing a 47.0 ppm differential at
        # 95% CL, while its generated entry states the null result as
        # "G_Cu = G_sapphire to within 24 ppm (95% CL)" and "verified
        # at 24 ppm".  Both cannot hold: either 24 ppm is 1-sigma
        # (code) or it is already the 95% bound (entry text), in which
        # case every gamma_max below is overstated by 1.960x.
        self.assertAlmostEqual(Z95, 1.959964, places=6)
        self.assertAlmostEqual(Z95 * NULL_PRECISION * 1e6, 47.039, places=3)
        self.assertIn("G_Cu = G_sapphire to within 24 ppm (95% CL)",
                      self.qbox)
        self.assertIn("verified at 24 ppm", self.qbox)
        self.assertIn("max_delta_g = z_score * null_precision", self.qbox)

    def test_nuclear_spin_bound_as_coded(self):
        # Script inputs: Cu density 8960, molar mass 63.546e-3, spin 1.5;
        # sapphire 3980, 101.96e-3, spin per formula (2*2.5+3*0)/5 = 1.0.
        na = 6.022e23
        cu = 8960 / 63.546e-3 * na * 1.5
        sap = 3980 / 101.96e-3 * na * ((2 * 2.5 + 3 * 0) / 5)
        self.assertAlmostEqual(cu, 1.273655e29, delta=1e24)
        self.assertAlmostEqual(sap, 2.350683e28, delta=1e23)
        asym = asymmetry(cu, sap)
        self.assertAlmostEqual(asym, 1.376776, places=6)
        self.assertEqual(round(asym, 2), 1.38)
        self.assertAlmostEqual(gamma_max(asym), 3.416616e-5, delta=1e-11)
        self.assertEqual(float("%.1e" % gamma_max(asym)), 3.4e-5)
        self.assertIn("gamma_spin_max = 3.4e-05 (95% CL)", self.readme)
        self.assertIn("| Nuclear Spin | 3.4e-05 | 1.38 | Moderate |",
                      self.readme)
        # 1-sigma version the script also returns: 1.74e-5.
        self.assertAlmostEqual(NULL_PRECISION / asym, 1.743203e-5,
                               delta=1e-11)

    def test_nuclear_spin_sapphire_normalization_flag(self):
        # FLAG (spin bound does not survive its own inputs): sapphire
        # spin per formula unit is 2*2.5 + 3*0 = 5, but the script
        # divides by 5 atoms -- an average per atom -- while
        # multiplying by formula units per m^3.  Copper (1 atom per
        # formula) and the baryon model (per formula, no division)
        # use the un-divided convention.  Correcting only this
        # normalization: sapphire spin density 1.175e29, asymmetry
        # 0.0803 (not 1.38), gamma_spin_max 5.86e-4 (not 3.4e-5) --
        # 17.1x weaker, still MODERATE (< 10^-3) but no longer
        # below ~10^-4 as the README's interpretation requires.
        self.assertIn("spin_per_formula = (2 * 2.5 + 3 * 0) / 5", self.qbox)
        na = 6.022e23
        cu = 8960 / 63.546e-3 * na * 1.5
        sap_fixed = 3980 / 101.96e-3 * na * (2 * 2.5 + 3 * 0)
        self.assertAlmostEqual(sap_fixed, 1.175341e29, delta=1e24)
        asym = asymmetry(cu, sap_fixed)
        self.assertAlmostEqual(asym, 0.080289, places=6)
        self.assertAlmostEqual(gamma_max(asym), 5.858730e-4, delta=1e-10)
        self.assertAlmostEqual(gamma_max(asym) / 3.416616e-5, 17.148,
                               places=3)
        self.assertLess(gamma_max(asym), 1e-3)
        self.assertGreater(gamma_max(asym), 1e-4)

    def test_baryon_number_bound(self):
        # Cu: 29+34 = 63 baryons/atom; Al2O3: 2*(13+14)+3*(8+8) = 102.
        self.assertIn("baryons_per_formula = (2 * (13 + 14) + 3 * (8 + 8))",
                      self.qbox)
        na = 6.022e23
        cu = 8960 / 63.546e-3 * na * 63
        sap = 3980 / 101.96e-3 * na * 102
        self.assertAlmostEqual(cu, 5.349351e30, delta=1e25)
        self.assertAlmostEqual(sap, 2.397696e30, delta=1e25)
        asym = asymmetry(cu, sap)
        self.assertAlmostEqual(asym, 0.762008, places=6)
        self.assertEqual(round(asym, 2), 0.76)
        self.assertAlmostEqual(gamma_max(asym), 6.173053e-5, delta=1e-11)
        self.assertEqual(float("%.1e" % gamma_max(asym)), 6.2e-5)
        self.assertIn("gamma_baryon_max = 6.2e-05 (95% CL)", self.readme)
        self.assertIn("| Baryon Number | 6.2e-05 | 0.76 | Moderate |",
                      self.readme)
        # Sanity: baryon density ratio tracks mass density ratio
        # (8960/3980 = 2.251) closely, as it must -- baryons ~ mass.
        self.assertAlmostEqual(cu / sap, 2.231, places=3)
        self.assertAlmostEqual(8960 / 3980, 2.251, places=3)

    def test_gravitational_binding_bound(self):
        # Script model: binding parameter rho^(5/3), densities only.
        self.assertIn("return rho ** (5.0/3.0)", self.qbox)
        cu, sap = 8960 ** (5.0 / 3.0), 3980 ** (5.0 / 3.0)
        self.assertAlmostEqual(cu, 3.865272e6, delta=1.0)
        self.assertAlmostEqual(sap, 9.995514e5, delta=1.0)
        asym = asymmetry(cu, sap)
        self.assertAlmostEqual(asym, 1.178140, places=6)
        self.assertEqual(round(asym, 2), 1.18)
        self.assertAlmostEqual(gamma_max(asym), 3.992662e-5, delta=1e-11)
        self.assertEqual(float("%.1e" % gamma_max(asym)), 4.0e-5)
        self.assertIn("gamma_bind_max = 4.0e-05 (95% CL)", self.readme)
        self.assertIn("| Gravitational Binding | 4.0e-05 | 1.18 | "
                      "Moderate |", self.readme)
        # FLAG (model input, internal): rho^(5/3) carries units and no
        # mass, radius, or G; the asymmetry is dimensionless only
        # because both sides share the convention.  Nothing in the
        # script derives the 5/3 exponent, so 4.0e-5 is conditional
        # on that unstated choice -- e.g. rho^1 would give asymmetry
        # 0.769 and gamma_max 6.12e-5 instead.
        self.assertAlmostEqual(asymmetry(8960, 3980), 0.770, places=3)
        self.assertAlmostEqual(gamma_max(asymmetry(8960, 3980)),
                               6.111e-5, delta=1e-8)

    def test_qbox_classification_and_interpretation(self):
        gammas = [3.416616e-5, 6.173053e-5, 3.992662e-5]
        # As coded, all three are MODERATE (gamma < 10^-3, script's
        # third tier) and below ~10^-4 -- README interpretation holds
        # for the printed numbers.  (Per the spin-normalization flag
        # above, the corrected spin bound 5.86e-4 breaks the 10^-4
        # statement while staying MODERATE.)
        for g in gammas:
            self.assertLess(g, 1e-3)
            self.assertLess(g, 1e-4)
            self.assertGreater(g, 1e-6)  # not TIGHT tier either
        self.assertIn("All three QBox models receive MODERATE constraints "
                      "(gamma < 10^-3)", self.readme)
        self.assertIn("requires coupling constants below ~10^-4",
                      self.readme)
        self.assertEqual(self.readme.count("| Moderate |"), 3)
        # Round-trip: gamma at its bound predicts exactly the allowed
        # 95% differential, z * 2.4e-5 = 4.704e-5, for every model.
        for asym in (1.376776, 0.762008, 1.178140):
            self.assertAlmostEqual(gamma_max(asym) * asym,
                                   Z95 * NULL_PRECISION, delta=1e-12)
        # Guardrails are printed in both README and script report.
        self.assertIn("They do NOT claim physical reality of quantum "
                      "gravity decoherence", self.readme)
        self.assertIn("They do NOT constitute evidence for or against "
                      "quantum gravity effects.", self.qbox)

    def test_material_inputs_transcribed(self):
        # Densities / molar masses / spins the bounds rest on, as
        # stated in MATERIAL_PROPERTIES (external values, not derived).
        for token in ('"density": 8960', '"molar_mass": 63.546e-3',
                      '"nuclear_spin": 1.5', '"density": 3980',
                      '"molar_mass": 101.96e-3',
                      '"nuclear_spins": {"Al": 2.5, "O": 0}',
                      '"neutrons_per_atom": 34'):
            self.assertIn(token, self.qbox)
        # Cu molar mass 63.546 with 29 protons implies 34.546 neutrons
        # on average; the script's integer 34 (63 baryons) understates
        # mean baryon number by 0.546/63.546 = 0.86% -- immaterial to
        # the 2-significant-figure bound, noted for exactness.
        self.assertAlmostEqual((63.546 - 63) / 63.546 * 100, 0.859,
                               places=3)
        # NIST_EXPERIMENT block is decorative: none of its values
        # (mass, ribbon, duration, temperature...) enters any bound;
        # only the hard-coded 2.4e-5 default does.
        self.assertIn("NIST_EXPERIMENT = {", self.qbox)
        self.assertEqual(self.qbox.count("NIST_EXPERIMENT"), 1)
        self.assertEqual(self.qbox.count("MATERIAL_PROPERTIES"), 4)

    # -- integration / package ---------------------------------------------

    def test_integration_snippets_match_script_api(self):
        for name in ("GReferenceManager", "GReference",
                     "renormalize_tng_halos"):
            self.assertIn(name, self.readme)
            self.assertIn(name, self.grav)
        for name in ("QBoxConstraintEngine", "NuclearSpinDecoherence",
                     "BaryonNumberDecoherence",
                     "GravitationalBindingDecoherence", "QBoxModel"):
            self.assertIn(name, self.readme)
            self.assertIn("class %s" % name, self.qbox)
        self.assertIn("engine.register_model(NuclearSpinDecoherence())",
                      self.readme)
        self.assertIn("entry_md = engine.generate_cloud9_entry()",
                      self.readme)
        # FLAG (import paths): both snippets import bare module names
        # (from c9_gravity_reference import ...) although the scripts
        # live in research/ and the README in docs/ -- as printed, the
        # snippets work only with research/ on sys.path.  No path is
        # given anywhere in the README.
        self.assertIn("from c9_gravity_reference import", self.readme)
        self.assertIn("from c9_qbox_decoherence_bound import", self.readme)
        self.assertNotIn("research/", self.readme)
        self.assertNotIn("docs/", self.readme.replace(
            "docs/entries/C9-2026-QBOX-001.md", ""))

    def test_referenced_files_and_recommendations(self):
        # Five numbered recommendations; the figures and cross-refs
        # below are named with no paths, so their existence cannot be
        # checked from the README alone (see report: existence checks
        # beyond research/tng_validation_suite.py were rate-limited).
        recs = self.readme.split("## Recommendations")[1] \
                          .split("## Figures")[0]
        self.assertEqual(len(re.findall(r"^\d\. ", recs, re.M)), 5)
        self.assertIn("`tng_validation_suite.py`", self.readme)
        self.assertIn("`docs/entries/C9-2026-QBOX-001.md`", self.readme)
        self.assertIn("C9-2026-LEGACY-001 (Fujitsu Kozuchi blinding "
                      "protocols)", self.readme)
        figures = self.readme.split("## Figures")[1]
        self.assertEqual(re.findall(r"`([^`]+)`", figures),
                         ["G_uncertainty_propagation.png",
                          "memristor_G_coupling.png"])
        # The QBox entry path is a recommendation ("Archive ... in"),
        # and the snippet comment says "Save to" -- the README does
        # not claim the entry or figures already exist in the repo.
        self.assertIn("Archive QBox bounds** in "
                      "`docs/entries/C9-2026-QBOX-001.md`", self.readme)
        self.assertIn("# Save to docs/entries/C9-2026-QBOX-001.md",
                      self.readme)
        # Dependencies the scripts declare (not used by this test):
        self.assertIn("import numpy as np", self.grav)
        self.assertIn("import numpy as np", self.qbox)
        self.assertIn("from scipy.stats import norm", self.qbox)


if __name__ == "__main__":
    unittest.main()
