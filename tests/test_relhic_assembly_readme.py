"""Worked experiment for docs/research/relhic-assembly/README.md.

What this computes
------------------
Checks the M94 RELHIC ("Cloud-9") Assembly Index parameter-set
README against the files actually fetched from master 2026-12-16:
the package directory held exactly README.md (2651 bytes) and
README_spec.md (1292 bytes, BOM-prefixed; a sibling worker covers
the spec, it is read here only for cross-checks), and the parameter
file the README points at, data/relhic_cloud9_params.json at the
REPO ROOT (261 bytes, CRLF) -- there is no data/ beside the README.
Referenced-path existence was verified live the same day:
relhic_assembly_calculator.py and test_relhic_assembly.py are absent
at the repo root and from the package directory,
docs/research/relhic-assembly/data/relhic_cloud9_params.json is
absent, and research/coarse-graining/ exists (README.md inside).
Files resolve repo-layout first (parents[1] of tests/), then the
sandbox sources/ fallback.

Checked: the 8-field constants table parsed and matched cell-for-
cell against the JSON (schema, order, types, values); the A_c < 15
threshold logic as stated; and worked recomputations from the
stated inputs alone -- angular size, distance modulus, light-travel
time, crossing time, virial/dynamical mass and HI fraction, escape
velocity from the HI mass alone, uniform-sphere mean density and
column density, the HI flux integral implied by M_HI and distance,
and the temperature a purely thermal 12 km/s dispersion would need.
Toy/assumption-labelled derivations say so in place.  Stdlib only,
deterministic, no network, no repo code run (there is none to run).

What this does NOT show
-----------------------
Anything about Cloud-9, M94, RELHICs, or Assembly Theory.  By the
README's own honest account the calculation engine is missing, so
no A_c for Cloud-9 is computed anywhere in this package and none is
computed here; 15.0 is a discriminator, not a measurement.  The
observational inputs (FAST/VLA/HST) carry no citations or
uncertainties in the package, so their provenance cannot be checked
from these files -- only their downstream arithmetic can.  Derived
quantities below (virial mass, densities, flux) use textbook
formulae and stated assumptions; they test internal consistency of
the parameter set, not the sky.

Flags found (asserted at their true values below, not fudged):
  * EQUALITY GAP: the "binary" threshold defines A_c < 15 only.
    A_c = 15 exactly (the baseline itself) is assigned to neither
    branch, and the second branch carries no A_c inequality at all.
  * SPEC DISAGREES ON RUNNABILITY: README_spec.md's Quick Start
    tells the reader to run pytest test_relhic_assembly.py and
    python relhic_assembly_calculator.py, and lists all three
    files as "Repository Structure" with no missing-file caveat --
    while README.md says the calculator and tests do not exist.
    Both cannot be followed; the README is the one that matches
    the fetched tree.
  * PATH ONLY RESOLVES FROM REPO ROOT: `data/relhic_cloud9_
    params.json` exists at the repo root, not beside the README
    (docs/research/relhic-assembly/data/... is absent).  Read
    relative to the README's own directory, the path is broken,
    and "only the third exists" is true only root-relative.
  * "EMPIRICAL CONSTANTS" OVERSTATES: of the 8 fields, target is
    an identifier, thermal_equilibrium is an assumption (the
    table's own word), assembly_baseline_a_c is a discriminator
    "not a measured value", and stellar_content "starless" is a
    non-detection.  At most 4 fields are measured quantities.
  * NO UNCERTAINTIES, NO CITATIONS, NO TEMPERATURE: no field
    carries an error bar, FAST/VLA/HST are named with no reference
    for any value, and thermal_equilibrium=true ships with no
    temperature anywhere, so equilibrium/Jeans checks are
    impossible from the package.  A purely thermal 12 km/s
    dispersion would need T ~ 17,400 K, above HI survival, so the
    dispersion must be mostly non-thermal -- unstated.
  * DISTANCE IS TO M94, RADIUS IS "HALO", MASS IS HI-ONLY:
    distance_mpc is glossed "Distance to M94" (Cloud-9 is "near"
    M94), radius_kpc "Halo radius" (not HI radius), and the only
    mass is HI mass -- no total/dark halo mass field backs the
    word "massive".  Derived quantities inherit these ambiguities.
  * NAMING / PROVENANCE: the source is Google Drive files created
    2026-11-02; the "accompanying README" that specifies the three
    files is present only as README_spec.md (BOM-prefixed), while
    README.md is this parameter-set note -- a reader cannot tell
    from the names alone which README is the specification.
  * COARSE-GRAINING SENSITIVITY UNDERIVABLE: "the sequence depends
    on the coarse-graining scale" but no sequence, scale value, or
    entropy figure appears anywhere in the package.
"""

import json
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("docs") / "research" / "relhic-assembly"
_DOC_CANDIDATES = [
    _HERE.parent / _REL,                          # repo layout
    _HERE.parent / "sources" / "relhic-assembly",  # sandbox fallback
]
_PARAM_CANDIDATES = [
    _HERE.parent / "data" / "relhic_cloud9_params.json",
    _HERE.parent / "sources" / "data" / "relhic_cloud9_params.json",
]

# Directory listing of docs/research/relhic-assembly/ fetched
# 2026-12-16 from master (sha 332b3b4b...), and live existence
# checks of the paths the README/spec reference.
DIR_LISTING = {"README.md": 2651, "README_spec.md": 1292}
ROOT_CHECKS = {  # path -> exists on master, verified 2026-12-16
    "data/relhic_cloud9_params.json": True,
    "docs/research/relhic-assembly/data/relhic_cloud9_params.json": False,
    "relhic_assembly_calculator.py": False,
    "test_relhic_assembly.py": False,
    "research/coarse-graining": True,
}

# Physical constants (CODATA/IAU nominal, stated for reproducibility).
G = 6.67430e-11          # m^3 kg^-1 s^-2
M_SUN = 1.98847e30       # kg
PC_M = 3.0856775814913673e16
K_B = 1.380649e-23       # J/K
M_H = 1.67262192369e-27  # kg (proton; HI atom differs by 0.05%)


def load_doc(name):
    for root in _DOC_CANDIDATES:
        path = root / name
        if path.is_file():
            return path.read_bytes()
    raise FileNotFoundError(name)


def load_params_bytes():
    for path in _PARAM_CANDIDATES:
        if path.is_file():
            return path.read_bytes()
    raise FileNotFoundError("relhic_cloud9_params.json")


def parse_constants_table(readme):
    """Rows of the '| Field | Value | Meaning |' table, in order."""
    rows = []
    for line in readme.splitlines():
        m = re.match(r"\| `([^`]+)` \| ([^|]+?) \| ([^|]+?) \|", line)
        if m:
            rows.append((m.group(1), m.group(2).strip(),
                         m.group(3).strip()))
    return rows


class TestRelhicAssemblyReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme_bytes = load_doc("README.md")
        cls.spec_bytes = load_doc("README_spec.md")
        cls.readme = cls.readme_bytes.decode("utf-8")
        cls.spec = cls.spec_bytes.decode("utf-8-sig")
        cls.params_bytes = load_params_bytes()
        cls.params = json.loads(cls.params_bytes.decode("utf-8"))
        cls.rows = parse_constants_table(cls.readme)

    # -- identity, status honesty, provenance ---------------------------

    def test_identity_and_honest_status(self):
        self.assertIn("Cloud-9 (M94 RELHIC)", self.readme)
        self.assertIn("Assembly Index Parameter Set", self.readme)
        # The README's own framing, guarded against silent upgrade:
        # engine missing, inputs+spec only, no computed A_c quoted.
        for phrase in ("Calculation engine not yet located",
                       "not a runnable result",
                       "no `A_c` figure for Cloud-9 should be "
                       "quoted as computed",
                       "not a measured value"):
            self.assertIn(phrase, self.readme)
        # No computed A_c value is in fact quoted: the only A_c
        # numbers are the < 15 threshold and the 15.0 baseline.
        self.assertNotRegex(self.readme, r"A_c\s*=\s*[0-9]")
        self.assertIn("(A_c < 15)", self.readme)
        self.assertIn("baseline of 15.0", self.readme)

    def test_source_provenance_and_naming_flag(self):
        self.assertIn("Google Drive", self.readme)
        self.assertIn("both created 2026-11-02", self.readme)
        # FLAG: "the accompanying README specifies three files" --
        # but the only other file present is README_spec.md, and
        # README.md is this note itself.  The specification's
        # original name (README.md on Drive) collides with this
        # file's name; nothing in either file explains the rename.
        self.assertIn("The accompanying README specifies three files",
                      self.readme)
        self.assertEqual(set(DIR_LISTING),
                         {"README.md", "README_spec.md"})
        self.assertNotIn("README_spec", self.readme)
        self.assertNotIn("README_spec", self.spec)
        # Encoding guards: README is clean UTF-8; the spec carries
        # a UTF-8 BOM and the JSON uses CRLF with no trailing
        # newline -- verbatim artefacts of their Drive origin.
        self.assertFalse(self.readme_bytes.startswith(b"\xef\xbb\xbf"))
        self.assertTrue(self.spec_bytes.startswith(b"\xef\xbb\xbf"))
        self.assertIn(b"\r\n", self.spec_bytes)
        self.assertIn(b"\r\n", self.params_bytes)
        self.assertFalse(self.params_bytes.endswith(b"\n"))
        self.assertEqual(len(self.readme_bytes), DIR_LISTING["README.md"])
        self.assertEqual(len(self.spec_bytes),
                         DIR_LISTING["README_spec.md"])
        self.assertEqual(len(self.params_bytes), 261)

    # -- constants table vs JSON (schema guard) -------------------------

    def test_table_matches_json_exactly(self):
        expected_fields = ["target", "mass_hi_solar_masses",
                           "velocity_dispersion_km_s", "radius_kpc",
                           "distance_mpc", "stellar_content",
                           "thermal_equilibrium",
                           "assembly_baseline_a_c"]
        self.assertEqual([r[0] for r in self.rows], expected_fields)
        self.assertEqual(list(self.params), expected_fields)
        # Every printed value equals the JSON value at printed
        # precision (1.0e6 in the table = 1000000.0 in the JSON).
        printed = {r[0]: r[1] for r in self.rows}
        self.assertEqual(printed["target"], self.params["target"])
        self.assertEqual(float(printed["mass_hi_solar_masses"]),
                         self.params["mass_hi_solar_masses"])
        for field in ("velocity_dispersion_km_s", "radius_kpc",
                      "distance_mpc", "assembly_baseline_a_c"):
            self.assertEqual(float(printed[field]), self.params[field])
        self.assertEqual(printed["stellar_content"],
                         self.params["stellar_content"])
        self.assertEqual(printed["thermal_equilibrium"], "true")
        self.assertIs(self.params["thermal_equilibrium"], True)

    def test_json_schema_types_and_values(self):
        p = self.params
        self.assertEqual(p["target"], "Cloud-9 (M94 RELHIC)")
        self.assertEqual(p["mass_hi_solar_masses"], 1.0e6)
        self.assertEqual(p["velocity_dispersion_km_s"], 12.0)
        self.assertEqual(p["radius_kpc"], 1.4)
        self.assertEqual(p["distance_mpc"], 4.4)
        self.assertEqual(p["stellar_content"], "starless")
        self.assertEqual(p["assembly_baseline_a_c"], 15.0)
        # Types: numerics are floats (not ints/strings), the flag
        # is a real bool, labels are strings.  No extra fields --
        # in particular no temperature, uncertainty, total-mass or
        # coarse-graining-scale field exists (see flags below).
        for field in ("mass_hi_solar_masses",
                      "velocity_dispersion_km_s", "radius_kpc",
                      "distance_mpc", "assembly_baseline_a_c"):
            self.assertIsInstance(p[field], float)
        self.assertIsInstance(p["thermal_equilibrium"], bool)
        self.assertEqual(len(p), 8)
        for absent in ("temperature_k", "mass_total_solar_masses",
                       "mass_dark_solar_masses", "uncertainties",
                       "coarse_graining_scale"):
            self.assertNotIn(absent, p)

    def test_empirical_constants_heading_overstates(self):
        # FLAG: heading says "Empirical constants", but the table's
        # own Meaning column plus the Purpose section mark half the
        # fields as non-measurements.
        self.assertIn("## Empirical constants", self.readme)
        meanings = {r[0]: r[2] for r in self.rows}
        self.assertEqual(meanings["target"], "Identifier")
        self.assertIn("Assumed", meanings["thermal_equilibrium"])
        self.assertIn("threshold", meanings["assembly_baseline_a_c"])
        self.assertIn("No detected stellar counterpart",
                      meanings["stellar_content"])
        self.assertIn("not a measured value", self.readme)
        # At most the 4 numeric observation-side fields (HI mass,
        # dispersion, radius, distance) are empirical quantities.
        self.assertIn("observation-side inputs", self.readme)

    def test_no_uncertainties_or_citations(self):
        # FLAG: FAST/VLA/HST are named, but no value carries an
        # uncertainty and no reference (link, DOI, arXiv, author-
        # year) supports any constant.  Values are 2 sig figs.
        for telescope in ("FAST", "VLA", "HST"):
            self.assertIn(telescope, self.readme)
        self.assertNotIn("±", self.readme)
        self.assertNotIn("http", self.readme)
        self.assertNotRegex(self.readme, r"arXiv|doi|et al")
        for token in ("1.0e6", "12.0", "1.4", "4.4", "15.0"):
            self.assertIn(token, self.readme)

    # -- threshold logic -------------------------------------------------

    def test_threshold_branch_as_stated(self):
        self.assertIn("Pure dark matter halo + gas (A_c < 15)",
                      self.readme)
        self.assertIn("abiotic / primordial RELHIC", self.readme)
        self.assertIn("Baryonic self-collapse / star formation",
                      self.readme)
        self.assertIn("complex ordered system", self.readme)
        self.assertIn("binary at the threshold level", self.readme)
        self.assertEqual(self.params["assembly_baseline_a_c"], 15.0)

    def test_threshold_equality_gap_flag(self):
        # FLAG: "binary" logic defines only A_c < 15.  The second
        # branch line carries no A_c inequality, so A_c = 15 (the
        # baseline itself) and, strictly as written, A_c > 15 are
        # assigned by inference, not by the stated rule.  A toy
        # classifier implementing exactly what is written returns
        # None at and above the baseline.
        branch2 = [ln for ln in self.readme.splitlines()
                   if "Baryonic self-collapse" in ln]
        self.assertEqual(len(branch2), 1)
        self.assertNotIn("A_c", branch2[0])
        self.assertNotIn("A_c > 15", self.readme)
        self.assertNotIn("A_c >= 15", self.readme)
        self.assertNotIn("A_c ≤ 15", self.readme)

        def classify_as_written(a_c):
            if a_c < 15:
                return "abiotic / primordial RELHIC"
            return None  # unstated in the README

        self.assertEqual(classify_as_written(14.999),
                         "abiotic / primordial RELHIC")
        self.assertIsNone(classify_as_written(15.0))
        self.assertIsNone(classify_as_written(15.001))

    # -- gap / referenced files / spec cross-check -----------------------

    def test_gap_claim_matches_fetched_tree(self):
        for name in ("relhic_assembly_calculator.py",
                     "test_relhic_assembly.py",
                     "data/relhic_cloud9_params.json"):
            self.assertIn(name, self.readme)
        self.assertIn("Only the third exists", self.readme)
        # Verified live 2026-12-16: true root-relative, and the
        # calculator/tests are absent from the package dir too.
        self.assertTrue(ROOT_CHECKS["data/relhic_cloud9_params.json"])
        self.assertFalse(ROOT_CHECKS["relhic_assembly_calculator.py"])
        self.assertFalse(ROOT_CHECKS["test_relhic_assembly.py"])
        self.assertNotIn("relhic_assembly_calculator.py", DIR_LISTING)
        self.assertNotIn("test_relhic_assembly.py", DIR_LISTING)
        # The search claim itself (Drive + GitHub filename match)
        # is stated with its method but no date; unverifiable here.
        self.assertIn("filename match on `relhic`", self.readme)
        # Next-step pointer target does exist on master.
        self.assertIn("research/coarse-graining/", self.readme)
        self.assertTrue(ROOT_CHECKS["research/coarse-graining"])

    def test_params_path_only_resolves_from_repo_root_flag(self):
        # FLAG: the heading path data/relhic_cloud9_params.json
        # resolves from the repo root only.  Beside the README
        # (docs/research/relhic-assembly/data/...) it does not
        # exist, so a reader following the path from the README's
        # directory finds nothing; the README never says "repo
        # root" or gives the full path.
        self.assertIn("(`data/relhic_cloud9_params.json`)",
                      self.readme)
        self.assertFalse(ROOT_CHECKS[
            "docs/research/relhic-assembly/data/"
            "relhic_cloud9_params.json"])
        self.assertNotIn("repo root", self.readme)
        self.assertNotIn("docs/research/relhic-assembly/data",
                         self.readme)

    def test_spec_agrees_on_threshold_disagrees_on_runnability(self):
        # Agreement: same binary branches, same A_c < 15, same
        # three named files, same FAST/VLA/HST framing.
        self.assertIn("(A_c < 15)", self.spec)
        self.assertIn("ABIOTIC / PRIMORDIAL RELHIC", self.spec)
        self.assertIn("COMPLEX ORDERED SYSTEM", self.spec)
        for name in ("relhic_assembly_calculator.py",
                     "test_relhic_assembly.py",
                     "data/relhic_cloud9_params.json"):
            self.assertIn(name, self.spec)
        # FLAG (disagreement): the spec presents all three as
        # "Repository Structure" and gives runnable Quick Start
        # commands for the two files the README says are missing
        # (and the fetched tree confirms are missing).  Following
        # the spec fails; following the README does not.
        self.assertIn("Repository Structure", self.spec)
        self.assertIn("pytest test_relhic_assembly.py", self.spec)
        self.assertIn("python relhic_assembly_calculator.py",
                      self.spec)
        self.assertNotIn("missing", self.spec)
        self.assertNotIn("not yet located", self.spec)
        self.assertIn("Calculation engine not yet located",
                      self.readme)

    def test_spec_carries_no_parameter_values(self):
        # The spec cannot corroborate the constants: none of the
        # numeric values appears in it (only the bare threshold
        # 15, never 15.0).  The JSON/table are the sole record.
        for token in ("1.0e6", "1000000", "12.0", "1.4", "4.4",
                      "15.0", "thermal_equilibrium",
                      "stellar_content"):
            self.assertNotIn(token, self.spec)
        self.assertIn("A_c < 15", self.spec)

    def test_coarse_graining_claim_underivable(self):
        # FLAG: sensitivity is asserted ("where the framework's
        # real sensitivity lives") but no sequence, scale, or
        # entropy value is given in README, spec, or JSON, so the
        # claim cannot be recomputed or even bounded here.
        self.assertIn("coarse-graining scale", self.readme)
        self.assertIn("multi-scale entropy", self.readme)
        self.assertNotRegex(self.readme, r"scale[^\n]*[0-9]")
        self.assertNotIn("entropy", json.dumps(self.params))

    # -- worked recomputations from the stated inputs --------------------
    # Inputs: M_HI = 1.0e6 Msun, sigma = 12.0 km/s, R = 1.4 kpc,
    # D = 4.4 Mpc.  FLAG carried through all of them: D is glossed
    # "Distance to M94" while Cloud-9 is "near M94", R is "Halo
    # radius" not HI radius, and M is HI-only.  Derivations treat
    # the numbers at face value and say where that matters.

    def test_distance_gloss_flag(self):
        meanings = {r[0]: r[2] for r in self.rows}
        self.assertEqual(meanings["distance_mpc"], "Distance to M94")
        self.assertEqual(meanings["radius_kpc"], "Halo radius")
        self.assertEqual(meanings["mass_hi_solar_masses"],
                         "HI mass, solar masses")
        self.assertIn("Cloud-9 near M94", self.readme)
        self.assertIn("massive", self.readme)  # no halo mass field

    def test_angular_size(self):
        # theta = R/D = 1.4 kpc / 4400 kpc = 3.1818e-4 rad.
        theta_arcsec = (1.4 / 4400.0) * 206264.80624709636
        self.assertAlmostEqual(theta_arcsec, 65.629711, places=6)
        self.assertAlmostEqual(2 * theta_arcsec / 60.0, 2.187657,
                               places=6)  # diameter, arcmin
        # Sanity: a ~2.2 arcmin diameter object at 4.4 Mpc.
        self.assertGreater(2 * theta_arcsec / 60.0, 2.0)
        self.assertLess(2 * theta_arcsec / 60.0, 2.5)

    def test_distance_modulus_and_light_travel(self):
        mu = 5.0 * math.log10(4.4e6 / 10.0)
        self.assertAlmostEqual(mu, 28.217263, places=6)
        # 4.4 Mpc = 14.35 Mly (1 pc = 3.261563777 ly).
        self.assertAlmostEqual(4.4e6 * 3.261563777 / 1e6, 14.350881,
                               places=6)

    def test_crossing_time(self):
        # R/sigma = 1.4 kpc / 12 km/s = 114.1 Myr (diameter: 228).
        t_myr = (1.4e3 * PC_M) / 12.0e3 / (365.25 * 86400) / 1e6
        self.assertAlmostEqual(t_myr, 114.076, places=3)
        self.assertAlmostEqual(2 * t_myr, 228.152, places=3)

    def test_virial_mass_and_hi_fraction(self):
        # M_dyn ~ f sigma^2 R / G.  f=3 (isotropic, uniform) gives
        # 1.41e8 Msun; f=5 gives 2.34e8.  Either way the HI mass
        # is under 1% of the dynamical mass -- the quantitative
        # content behind "dark matter halo candidate", though the
        # README itself never computes it.
        base = (12.0e3 ** 2) * (1.4e3 * PC_M) / G / M_SUN
        self.assertAlmostEqual(base / 1e7, 4.68723, places=5)
        self.assertAlmostEqual(3 * base / 1e8, 1.40617, places=5)
        self.assertAlmostEqual(5 * base / 1e8, 2.34362, places=5)
        self.assertAlmostEqual(1.0e6 / (3 * base), 0.007112,
                               places=6)
        self.assertLess(1.0e6 / (3 * base), 0.01)
        self.assertLess(1.0e6 / (5 * base), 0.005)

    def test_hi_alone_cannot_bind_the_gas(self):
        # Escape/circular speed from the HI mass alone at R:
        # 2.48 / 1.75 km/s, far below sigma = 12 km/s.  Without a
        # dominant dark component (or external pressure, nowhere
        # mentioned) the stated gas would disperse in ~a crossing
        # time.  Consistent with the RELHIC story; not shown in
        # the README.
        m_kg = 1.0e6 * M_SUN
        r_m = 1.4e3 * PC_M
        v_esc = math.sqrt(2 * G * m_kg / r_m) / 1e3
        v_circ = math.sqrt(G * m_kg / r_m) / 1e3
        self.assertAlmostEqual(v_esc, 2.478781, places=6)
        self.assertAlmostEqual(v_circ, 1.752763, places=6)
        self.assertLess(v_esc, 12.0 / 4.0)
        self.assertAlmostEqual(v_esc / v_circ, math.sqrt(2.0),
                               places=12)

    def test_uniform_sphere_density_toy(self):
        # TOY (uniform sphere at the stated R): mean HI density
        # 8.70e4 Msun/kpc^3, n_H ~ 3.52e-3 cm^-3.  Real RELHIC
        # profiles are centrally concentrated, so central values
        # would be higher; the README states no profile, which is
        # itself the point -- density-dependent A_c inputs cannot
        # be reconstructed from the parameter file.
        rho_msun_kpc3 = 1.0e6 / (4.0 / 3.0 * math.pi * 1.4 ** 3)
        self.assertAlmostEqual(rho_msun_kpc3, 87001.609, places=3)
        rho_kg_m3 = (1.0e6 * M_SUN) / (4.0 / 3.0 * math.pi
                                        * (1.4e3 * PC_M) ** 3)
        n_h_cm3 = rho_kg_m3 / M_H / 1e6
        self.assertAlmostEqual(n_h_cm3, 0.003520, places=6)

    def test_column_density_toy(self):
        # TOY (face-on disc average): Sigma_HI = M/(pi R^2)
        # = 1.62e5 Msun/kpc^2 -> N_HI ~ 2.028e19 cm^-2, the right
        # order for a faint HI cloud near survey detection limits.
        # (1 Msun/kpc^2 = 1.2486e14 H atoms/cm^2 at m_H = m_p.)
        sigma = 1.0e6 / (math.pi * 1.4 ** 2)
        self.assertAlmostEqual(sigma, 162403.003, places=3)
        conv = M_SUN * 1e3 / (1e3 * PC_M * 100) ** 2 / (M_H * 1e3)
        self.assertAlmostEqual(conv / 1e14, 1.248591, places=6)
        self.assertAlmostEqual(sigma * conv / 1e19, 2.027749,
                               places=6)

    def test_implied_hi_flux_integral(self):
        # M_HI = 2.356e5 D^2 S_int (D in Mpc, S_int in Jy km/s,
        # optically thin) inverts to S_int = 0.219 Jy km/s at the
        # stated M and D.  With a Gaussian line of sigma 12 km/s
        # (FWHM 28.3 km/s) the peak is ~7.3 mJy.  Assumptions
        # labelled: the README states neither flux nor line shape,
        # so this checks plausibility, not a printed claim.
        s_int = 1.0e6 / (2.356e5 * 4.4 ** 2)
        self.assertAlmostEqual(s_int, 0.219240, places=6)
        fwhm = 2 * math.sqrt(2 * math.log(2)) * 12.0
        self.assertAlmostEqual(fwhm, 28.257841, places=6)
        s_peak_mjy = s_int / (math.sqrt(2 * math.pi) * 12.0) * 1e3
        self.assertAlmostEqual(s_peak_mjy, 7.288668, places=6)
        # Round trip: the inverted flux returns the stated mass.
        self.assertAlmostEqual(2.356e5 * 4.4 ** 2 * s_int, 1.0e6,
                               places=6)

    def test_thermal_dispersion_temperature_flag(self):
        # FLAG: thermal_equilibrium=true with no temperature field
        # anywhere.  If the 12 km/s dispersion were purely thermal
        # for hydrogen, T = m_H sigma^2 / k_B ~ 17,445 K -- above
        # where HI survives (~10^4 K gives sigma_th = 9.09 km/s).
        # The dispersion must therefore be mostly turbulent/
        # gravitational, which the package never states, and no
        # Jeans/equilibrium check is possible from these files.
        t_k = M_H * (12.0e3 ** 2) / K_B
        self.assertAlmostEqual(t_k, 17445.242, places=3)
        self.assertGreater(t_k, 1.0e4)
        sigma_th_1e4 = math.sqrt(K_B * 1.0e4 / M_H) / 1e3
        self.assertAlmostEqual(sigma_th_1e4, 9.085373, places=6)
        self.assertLess(sigma_th_1e4, 12.0)
        self.assertNotIn("temperature", self.readme.lower())
        self.assertNotIn("turbulen", self.readme.lower())

    def test_distance_scaling_sensitivity_toy(self):
        # TOY sensitivity (why missing uncertainties matter): the
        # constants are not independent of D.  M_HI scales as D^2
        # (flux), R as D (angle), M_dyn as D, so a hypothetical
        # 10% distance shift moves M_HI by 21% and the HI fraction
        # by 10% -- none of which can be propagated, because the
        # package states no uncertainty on D or anything else.
        self.assertAlmostEqual(1.1 ** 2, 1.21, places=12)
        self.assertAlmostEqual((1.1 ** 2) / 1.1, 1.1, places=12)
        s_int = 1.0e6 / (2.356e5 * 4.4 ** 2)
        m_at_110pct = 2.356e5 * (4.4 * 1.1) ** 2 * s_int
        self.assertAlmostEqual(m_at_110pct, 1.21e6, places=6)


if __name__ == "__main__":
    unittest.main()
