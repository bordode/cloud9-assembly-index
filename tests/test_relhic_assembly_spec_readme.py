"""Worked experiment for docs/research/relhic-assembly/README_spec.md.

What this computes
------------------
Checks the Assembly Index framework spec (README_spec.md, fetched
verbatim from bordode/cloud9-assembly-index master 2026-12-16; the
directory held exactly README.md + README_spec.md) against its
sibling README.md (parameter set + gap note) and the parameter file
the spec names, data/relhic_cloud9_params.json (fetched from the
repo root -- it does NOT sit beside the spec).  Files are read
repo-layout first (../docs/research/relhic-assembly/ and ../data/
relative to this test file, i.e. tests/ at the repo root), then the
sandbox mirror ../repo-layout/..., then the fetched copies under
../sources/relhic-assembly-spec/.

The spec's only quantitative content is one threshold, A_c < 15 ->
abiotic/primordial RELHIC.  Implemented in-test: that classifier
(including its undefined equality case), and -- plainly labelled
derived, since the spec states no formulas -- standard halo
arithmetic from the parameter file's stated inputs (virial-mass
scale sigma^2 R / G, HI-only circular velocity, crossing time,
angular size, mean density / column, distance modulus, thermal
temperature implied if sigma were purely thermal).  No repo code
is run (there is none to run -- see flags); no network.

What this does NOT show
-----------------------
Anything about Cloud-9, RELHICs, or Assembly Theory.  No A_c value
for Cloud-9 is computed or quoted in either document, and none is
computed here: the spec gives no definition, formula, units, or
coarse-graining convention for A_c, "topological coherence", or
"multi-scale entropy", so there is nothing to recompute beyond the
threshold comparison itself.  The derived halo numbers check the
parameter file's internal physical scale only; they neither
validate the parameters against FAST/VLA/HST data nor connect to
A_c by any stated relation.

Flags found (asserted at their true values below, not fudged):
  * MISSING ENGINE: the spec's Repository Structure and Quick
    Start name relhic_assembly_calculator.py and
    test_relhic_assembly.py; neither exists beside the spec nor
    at the repo root (both checked on master 2026-12-16).  The
    quick-start commands cannot run as written.  README.md agrees
    ("Calculation engine not yet located") -- so the spec's
    present-tense "computational framework" framing overstates
    what the repo holds: inputs + specification, no runnable
    result, exactly as README.md says.
  * DATA PATH AMBIGUITY: spec lists `data/relhic_cloud9_params
    .json`; there is no data/ under docs/research/relhic-
    assembly/.  The file exists only at the repo-root data/, so
    the spec's paths resolve (for the JSON only) from the repo
    root, not from the spec's own directory.
  * UNDEFINED BOUNDARY: A_c < 15 is abiotic; the other branch is
    defined by a process (self-collapse/star formation), not by
    A_c >= 15.  A_c exactly 15 -- the parameter file's own
    baseline value, 15.0 -- is assigned to neither branch.
  * NO FORMULAS: A_c, topological coherence and multi-scale
    entropy are named but never defined; the spec contains no
    equation besides the threshold inequality, no worked example,
    and none of the empirical constants (1e6 Msun, 12 km/s,
    1.4 kpc, 4.4 Mpc) -- it is not self-contained.
  * NAMING: README.md calls the spec "the accompanying README";
    in the repo it is README_spec.md, while README.md is the
    parameter/gap note.  A reader following the spec's own
    structure section finds neither promised module.
  * ENCODING: spec is UTF-8 BOM + CRLF throughout; README.md is
    plain LF, no BOM.  Cosmetic, but the pair disagree.
  * THERMAL FLAG WITHOUT TEMPERATURE: parameter file asserts
    thermal_equilibrium=true but states no temperature; if the
    12 km/s dispersion were purely thermal it implies
    T ~ 1.0-2.2e4 K depending on mean molecular weight -- an
    assumption the documents never state, and sigma may instead
    be turbulent/rotational.
"""

import json
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("docs") / "research" / "relhic-assembly"
_SPEC_CANDIDATES = [
    _HERE.parent / _REL,                            # repo layout
    _HERE.parent / "repo-layout" / _REL,            # sandbox mirror
    _HERE.parent / "sources" / "relhic-assembly-spec",
]
_DATA_CANDIDATES = [
    _HERE.parent / "data",                          # repo layout
    _HERE.parent / "repo-layout" / "data",          # sandbox mirror
    _HERE.parent / "sources" / "relhic-assembly-spec",
]

# Directory listing of docs/research/relhic-assembly/ on master,
# fetched 2026-12-16: exactly two files, no data/, no .py.
DIR_LISTING = {"README.md": 2651, "README_spec.md": 1292}
# Existence checks on master 2026-12-16 (get_file_contents):
# calculator/test absent at repo root and beside the spec;
# data/relhic_cloud9_params.json present at repo root only.
ROOT_DATA_PRESENT = True
ROOT_CALCULATOR_PRESENT = False
ROOT_TEST_PRESENT = False

# Physical constants (standard values, stated here for audit).
G_KPC = 4.30091727e-6        # kpc (km/s)^2 / Msun
KPC_CM = 3.085677581e21
MSUN_G = 1.98847e33
MP_G = 1.67262e-24
KB_SI = 1.380649e-23         # J/K
MP_KG = 1.67262192e-27
YEAR_S = 3.15576e7


def load(candidates, name):
    for root in candidates:
        path = root / name
        if path.is_file():
            return path.read_bytes()
    raise FileNotFoundError(name)


def classify(a_c, threshold=15.0):
    """The spec's classifier, exactly as written.

    A_c < 15 -> abiotic/primordial RELHIC.  The spec defines the
    other branch by process, not by A_c >= 15, so at/above the
    threshold this returns None (unassigned by the spec).
    """
    if a_c < threshold:
        return "ABIOTIC / PRIMORDIAL RELHIC"
    return None


class TestRelhicAssemblySpec(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec_bytes = load(_SPEC_CANDIDATES, "README_spec.md")
        cls.readme_bytes = load(_SPEC_CANDIDATES, "README.md")
        cls.spec = cls.spec_bytes.decode("utf-8-sig")
        cls.readme = cls.readme_bytes.decode("utf-8-sig")
        cls.params = json.loads(
            load(_DATA_CANDIDATES, "relhic_cloud9_params.json")
            .decode("utf-8-sig"))

    # -- identity / provenance ------------------------------------------

    def test_spec_identity_and_scope(self):
        self.assertIn("# Cloud-9 Assembly Index Framework "
                      "(`cloud9-assembly-index`)", self.spec)
        for phrase in ("Reionization-Limited Hydrogen Clouds "
                       "(RELHICs)",
                       "starless dark matter halos",
                       "Lee Cronin's Assembly Theory",
                       "Cloud-9 near M94",
                       "FAST, VLA, and HST"):
            self.assertIn(phrase, self.spec)
        # Sibling README agrees on target and instruments.
        self.assertIn("Cloud-9 near M94", self.readme)
        self.assertIn("FAST, VLA, and HST", self.readme)

    def test_encoding_disagreement(self):
        # FLAG (cosmetic): spec is BOM + CRLF on every line;
        # README.md is LF-only, no BOM.  Same directory, two
        # conventions -- the spec was plainly imported as-is.
        self.assertTrue(self.spec_bytes.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(self.spec_bytes.count(b"\r\n"),
                         self.spec_bytes.count(b"\n"))
        self.assertGreater(self.spec_bytes.count(b"\n"), 40)
        self.assertFalse(self.readme_bytes.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(self.readme_bytes.count(b"\r\n"), 0)

    def test_spec_has_no_date_or_provenance(self):
        # README.md dates its sources (Drive, 2026-11-02); the spec
        # carries no date, author, or source line at all.
        self.assertIn("2026-11-02", self.readme)
        self.assertIn("Google Drive", self.readme)
        self.assertIsNone(re.search(r"20\d\d-\d\d-\d\d", self.spec))

    # -- the one quantitative claim: A_c < 15 ----------------------------

    def test_threshold_classifier_below_15(self):
        self.assertIn("(A_c < 15)  --> ABIOTIC / PRIMORDIAL RELHIC",
                      self.spec)
        for a_c in (0.0, 1.0, 7.5, 14.0, 14.999):
            self.assertEqual(classify(a_c),
                             "ABIOTIC / PRIMORDIAL RELHIC")

    def test_threshold_boundary_undefined(self):
        # FLAG: A_c exactly 15 is assigned to neither branch.  The
        # second branch is defined by a process, not a number:
        self.assertIn("Baryonic Self-Collapse / Star Formation --> "
                      "COMPLEX ORDERED SYSTEM", self.spec)
        self.assertNotIn("A_c >= 15", self.spec)
        self.assertNotIn("A_c > 15", self.spec)
        self.assertIsNone(classify(15.0))
        self.assertIsNone(classify(15.001))
        self.assertIsNone(classify(100.0))
        # And 15.0 is precisely the parameter file's baseline --
        # the one value the framework is guaranteed to meet is
        # the one it does not classify.  README.md is honest that
        # it is a discriminator, "not a measured value".
        self.assertEqual(self.params["assembly_baseline_a_c"], 15.0)
        self.assertIn("not a measured value", self.readme)
        self.assertIn("discriminator", self.readme)

    def test_classifier_monotonic_single_flip(self):
        # Sweep: exactly one transition, at 15, abiotic below and
        # unassigned at/above; no re-entry at large A_c.
        vals = [i / 10 for i in range(0, 401)]
        labels = [classify(v) for v in vals]
        flips = [vals[i] for i in range(1, len(vals))
                 if labels[i] != labels[i - 1]]
        self.assertEqual(flips, [15.0])
        self.assertTrue(all(l is not None for l in labels[:150]))
        self.assertTrue(all(l is None for l in labels[150:]))

    def test_no_cloud9_ac_value_anywhere(self):
        # Neither document computes or quotes an A_c for Cloud-9;
        # README.md explicitly forbids quoting one as computed.
        self.assertIn("no `A_c` figure for Cloud-9 should be "
                      "quoted as computed", self.readme)
        for doc in (self.spec, self.readme):
            self.assertIsNone(
                re.search(r"A_c\s*=\s*\d", doc),
                "an A_c value is asserted somewhere")
        # The only A_c numbers present are the threshold itself.
        self.assertEqual(
            sorted(set(re.findall(r"A_c < (\d+)", self.spec))),
            ["15"])
        self.assertIn("`A_c` baseline of 15.0", self.readme)

    def test_no_formulas_or_definitions(self):
        # FLAG: the three headline quantities are named, never
        # defined.  No equation, no units, no coarse-graining
        # scale, no worked example in the spec.
        for term in ("topological coherence",
                     "multi-scale entropy",
                     "coarse-graining"):
            self.assertIn(term, self.spec)
        self.assertNotIn("=", self.spec.replace("==", ""))
        for absent in ("bit", "nats", "log(", "log2", "entropy =", "scale of",
                       "example", "Example"):
            self.assertNotIn(absent, self.spec)
        # README.md concedes the sensitivity lives in the
        # coarse-graining scale -- which the spec never fixes.
        self.assertIn("coarse-graining scale chosen", self.readme)
        self.assertIn("where the framework's real sensitivity "
                      "lives", self.readme)

    def test_spec_not_self_contained(self):
        # FLAG: none of the empirical constants appears in the
        # spec; a reader of README_spec.md alone has no inputs.
        for token in ("1.0e6", "1000000", "12.0", "1.4", "4.4",
                      "15.0"):
            self.assertNotIn(token, self.spec)
        # They live in README.md's table and the JSON (checked
        # against each other below).

    # -- structure / quick start vs reality ------------------------------

    def test_promised_modules_missing(self):
        # FLAG: spec's structure + quick start promise a calculator
        # and a pytest suite.  Directory holds two .md files only;
        # both modules are also absent at the repo root (checked
        # on master 2026-12-16).  Quick start cannot run.
        self.assertEqual(set(DIR_LISTING),
                         {"README.md", "README_spec.md"})
        for name in ("relhic_assembly_calculator.py",
                     "test_relhic_assembly.py"):
            self.assertIn(name, self.spec)
            self.assertNotIn(name, DIR_LISTING)
        self.assertFalse(ROOT_CALCULATOR_PRESENT)
        self.assertFalse(ROOT_TEST_PRESENT)
        self.assertIn("pytest test_relhic_assembly.py", self.spec)
        self.assertIn("python relhic_assembly_calculator.py",
                      self.spec)
        # No install step either (pytest assumed present).
        self.assertNotIn("pip install", self.spec)

    def test_readme_agrees_engine_missing(self):
        # Cross-check: sibling README states the same gap plainly,
        # so spec-vs-README disagreement is framing, not fact --
        # spec presents a runnable framework, README says inputs +
        # specification only, "not a runnable result".
        for phrase in ("Calculation engine not yet located",
                       "Only the third exists",
                       "not a runnable result",
                       "inputs and the specification"):
            self.assertIn(phrase, self.readme)
        self.assertIn("A computational framework for evaluating",
                      self.spec)
        # Naming flag: README calls the spec "the accompanying
        # README"; on disk it is README_spec.md.
        self.assertIn("The accompanying README specifies three "
                      "files", self.readme)
        self.assertIn("README_spec.md", DIR_LISTING)

    def test_data_path_resolves_only_from_root(self):
        # FLAG: spec lists `data/relhic_cloud9_params.json`; no
        # data/ exists under the spec's directory.  The file is at
        # the repo-root data/ (fetched from there), so the path
        # resolves from the repo root, not beside the spec.
        self.assertIn("`data/relhic_cloud9_params.json`", self.spec)
        self.assertIn("`data/relhic_cloud9_params.json`",
                      self.readme)
        self.assertTrue(ROOT_DATA_PRESENT)
        self.assertNotIn("data", DIR_LISTING)
        self.assertEqual(self.params["target"],
                         "Cloud-9 (M94 RELHIC)")

    # -- parameter file vs README table -----------------------------------

    def test_params_match_readme_table_exactly(self):
        expected = {
            "target": "Cloud-9 (M94 RELHIC)",
            "mass_hi_solar_masses": 1000000.0,
            "velocity_dispersion_km_s": 12.0,
            "radius_kpc": 1.4,
            "distance_mpc": 4.4,
            "stellar_content": "starless",
            "thermal_equilibrium": True,
            "assembly_baseline_a_c": 15.0,
        }
        self.assertEqual(self.params, expected)
        # Every field and printed value appears in README's table.
        for field in expected:
            self.assertIn("`%s`" % field, self.readme)
        for token in ("1.0e6", "12.0", "1.4", "4.4", "starless",
                      "true", "15.0"):
            self.assertIn(token, self.readme)
        # 1.0e6 in the table is 1000000.0 in the JSON.
        self.assertEqual(float("1.0e6"),
                         self.params["mass_hi_solar_masses"])

    def test_params_qualitative_branch_consistency(self):
        # starless + thermal equilibrium is qualitatively the
        # spec's abiotic branch -- but with no A_c computed, the
        # classification of Cloud-9 itself is asserted by neither
        # document (see test_no_cloud9_ac_value_anywhere).
        self.assertEqual(self.params["stellar_content"], "starless")
        self.assertIs(self.params["thermal_equilibrium"], True)
        self.assertIn("No detected stellar counterpart", self.readme)
        self.assertIn("Assumed thermal state", self.readme)

    # -- derived halo arithmetic from stated inputs (not in spec) ---------

    def test_virial_mass_scale_and_dark_dominance(self):
        # DERIVED: M ~ sigma^2 R / G = 4.69e7 Msun, ~47x the HI
        # mass -- the parameter set is internally that of a
        # dark-matter-dominated halo, qualitatively the RELHIC
        # picture.  Coefficient is convention-dependent (3 sigma^2
        # R / G gives 1.41e8); the documents state no convention,
        # so only the order of magnitude is checkable.
        p = self.params
        m_vir = p["velocity_dispersion_km_s"] ** 2 \
            * p["radius_kpc"] / G_KPC
        self.assertAlmostEqual(m_vir / 1e7, 4.687372, places=6)
        self.assertAlmostEqual(
            m_vir / p["mass_hi_solar_masses"], 46.873722, places=6)
        self.assertAlmostEqual(3 * m_vir / 1e8, 1.406212, places=6)
        self.assertGreater(m_vir, 10 * p["mass_hi_solar_masses"])

    def test_hi_only_gravity_cannot_bind_gas(self):
        # DERIVED: circular velocity from HI mass alone at R is
        # 1.75 km/s, far below sigma=12 km/s -- without the dark
        # halo the gas is unbound by a factor ~6.8 in velocity
        # (~47 in mass, same ratio as above).
        p = self.params
        v_circ = math.sqrt(G_KPC * p["mass_hi_solar_masses"]
                           / p["radius_kpc"])
        self.assertAlmostEqual(v_circ, 1.752736, places=6)
        self.assertAlmostEqual(
            p["velocity_dispersion_km_s"] / v_circ, 6.846439,
            places=6)
        self.assertAlmostEqual(
            (p["velocity_dispersion_km_s"] / v_circ) ** 2,
            46.873722, places=5)

    def test_crossing_time(self):
        # DERIVED: R/sigma = 114 Myr; diameter crossing 228 Myr.
        p = self.params
        t_myr = p["radius_kpc"] * KPC_CM / 1e5 \
            / p["velocity_dispersion_km_s"] / YEAR_S / 1e6
        self.assertAlmostEqual(t_myr, 114.075759, places=6)
        self.assertAlmostEqual(2 * t_myr, 228.151518, places=6)

    def test_angular_size_and_distance(self):
        # DERIVED: at 4.4 Mpc a 1.4 kpc radius subtends 1.09
        # arcmin (2.19 arcmin diameter); distance modulus 28.22;
        # light-travel time 14.35 Myr.
        p = self.params
        ang = math.degrees(math.atan(
            p["radius_kpc"] / (p["distance_mpc"] * 1000))) * 60
        self.assertAlmostEqual(ang, 1.093828, places=6)
        self.assertAlmostEqual(2 * ang, 2.187657, places=6)
        self.assertAlmostEqual(
            5 * math.log10(p["distance_mpc"] * 1e6) - 5,
            28.217263, places=6)
        self.assertAlmostEqual(p["distance_mpc"] * 3.26156,
                               14.350864, places=6)

    def test_mean_density_and_column(self):
        # DERIVED (uniform sphere/disk approximations, stated as
        # such): mean HI density 8.70e4 Msun/kpc^3 = 0.00352 H
        # atoms/cm^3; mean column through the disk
        # N_H = 2.03e19 cm^-2 -- a very diffuse cloud, consistent
        # with the starless/RELHIC framing qualitatively.
        p = self.params
        r_cm = p["radius_kpc"] * KPC_CM
        rho = p["mass_hi_solar_masses"] \
            / (4 / 3 * math.pi * p["radius_kpc"] ** 3)
        self.assertAlmostEqual(rho, 87001.608833, places=6)
        n_h = p["mass_hi_solar_masses"] * MSUN_G / MP_G \
            / (4 / 3 * math.pi * r_cm ** 3)
        self.assertAlmostEqual(n_h, 0.003520, places=6)
        column = p["mass_hi_solar_masses"] * MSUN_G / MP_G \
            / (math.pi * r_cm ** 2)
        self.assertAlmostEqual(column / 1e19, 2.027751, places=6)

    def test_thermal_equilibrium_implies_unstated_temperature(self):
        # FLAG/DERIVED: thermal_equilibrium=true with no stated T.
        # If sigma=12 km/s were purely thermal, T = mu m_p sigma^2
        # / k_B = 1.05e4 K (mu=0.6, ionized) to 2.22e4 K (mu=1.27,
        # neutral).  Neither document states mu, T, or that sigma
        # is thermal rather than turbulent/rotational -- the flag
        # is an assumption, as README's "Assumed" concedes.
        sigma = self.params["velocity_dispersion_km_s"] * 1000
        for mu, t_expected in ((0.6, 10467.145), (1.0, 17445.242),
                               (1.27, 22155.457)):
            t = mu * MP_KG * sigma ** 2 / KB_SI
            self.assertAlmostEqual(t, t_expected, places=3)
        self.assertNotIn("temperature", self.spec.lower())
        self.assertNotIn("kelvin", self.readme.lower())
        self.assertNotIn("turbulen", self.spec.lower()
                         + self.readme.lower())

    def test_derived_scaling_monotonicity(self):
        # DERIVED sanity: virial scale rises with sigma^2 and R,
        # falls with nothing else in the parameter set; doubling
        # sigma quadruples it.  Guards the arithmetic above.
        def m_vir(sigma, r):
            return sigma ** 2 * r / G_KPC
        self.assertAlmostEqual(m_vir(24.0, 1.4) / m_vir(12.0, 1.4),
                               4.0, places=12)
        self.assertAlmostEqual(m_vir(12.0, 2.8) / m_vir(12.0, 1.4),
                               2.0, places=12)
        sigmas = [4.0, 8.0, 12.0, 20.0]
        masses = [m_vir(s, 1.4) for s in sigmas]
        self.assertEqual(masses, sorted(masses))


if __name__ == "__main__":
    unittest.main()
