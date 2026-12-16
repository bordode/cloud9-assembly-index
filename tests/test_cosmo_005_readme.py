"""Worked experiment for research/cosmo-005/README_cosmo_005.md.

What this computes
------------------
The README (C9-2026-COSMO-005, dark-star remnants and the PTA
nanohertz gravitational-wave background) makes no simulation claim
of its own: its quantitative content is (a) astrophysical parameters
quoted from Ghodla & Ilie (seed density ~1e-3 Mpc^-3 vs DCBH
~1e-6 Mpc^-3, seed masses 1e4-1e6 M_sun at z ~ 10-30, binaries with
M_tot >~ 1e9 M_sun dominating, an upper limit n_BH^max ~ 0.05 Mpc^-3
at mu_H = 5e8 M_sun scaling as mu_H^-1.4, and a >13 Gyr temporal
bridge), (b) bookkeeping numbers (audit score 0.83, cluster
relevances 0.75/0.85/0.90/0.80, collection mean 0.802 -> 0.804,
sandbox "24/24 passed"), and (c) two worked examples of the
integration module's tng_compatibility() window check, plus its
pta_spectrum_query() fiducial Omega_GW scaling
(Omega_GW propto mu_H^2.8 * n_BH^2, normalised to 1e-9).

This test reimplements those cores in-test (the sandbox script's 29
metadata predicates, the TNG window check, the PTA scaling, the
weighted audit score) and checks them against the fetched entry
JSON / manifest / README text, resolved with a repo-layout fallback
(sources/cosmo-005/ here, research/cosmo-005/ in the repo).  It also
integrates the flat-LCDM lookback time (stdlib Simpson rule) to
check the ">13 Gyr" bridge at z = 10-30 under Planck-like
parameters, which the README itself does not state.  No repo code
is executed and nothing touches the network.

What this does NOT show
-----------------------
Anything about dark stars, WIMP annihilation, the PTA background,
or the paper itself.  The sandbox checks are metadata
self-consistency checks on the entry JSON (one of them, "repo is
public-accessible", is hardcoded True in the script), so passing
them verifies neither peer review, nor the arXiv/GitHub links, nor
any population synthesis; the "~1e5 binaries per frequency bin"
figure has no derivation in the package and is not checked here.
pta_spectrum_query() is a two-parameter scaling anchored by hand at
Omega_GW = 1e-9, not the paper's calculation, and as coded it
ignores frequency entirely, so it is not a spectrum.  Several
README/package numbers do not reproduce and are asserted at their
true values with FLAG comments rather than silently fixed: the
sandbox has 29 checks (README text lists 29 [PASS] lines but says
24/24; the entry JSON says 21/21; only the manifest's 29/29
matches), the weighted audit score computes to 0.84, not the
declared 0.83 (the sandbox's 0.05 tolerance masks this), and the
package file lists name files that are not in the directory
(c9_sandbox_cosmo_005_result.json, README.md, MANIFEST.json) while
omitting/misnaming the manifest that is.
"""

import json
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_DIR_CANDIDATES = [
    _HERE.parent / "sources" / "cosmo-005",
    _HERE.parent / "research" / "cosmo-005",
    _HERE.parent.parent / "research" / "cosmo-005",
    _HERE,
]


def _package_dir():
    for path in _DIR_CANDIDATES:
        if (path / "c9_entry_cosmo_005.json").is_file():
            return path
    return None


_PKG = _package_dir()


def _load_json(name):
    if _PKG is None or not (_PKG / name).is_file():
        return None
    return json.loads((_PKG / name).read_text(encoding="utf-8"))


def _read_text(name):
    if _PKG is None or not (_PKG / name).is_file():
        return None
    return (_PKG / name).read_text(encoding="utf-8")


# --- Reimplemented cores (read from the scripts, not executed) ------

def tng_compatibility(entry, halo_mass_solar_masses=None, redshift=None):
    """Reimplementation of Cosmo005Module.tng_compatibility, minus
    the bus emit() side effect every call makes in the original."""
    params = entry.get("astrophysical_parameters", {})
    seed_range = params.get("initial_seed_mass_solar_masses", {})
    z_range = params.get("seeding_redshift_range", [10, 30])
    result = {
        "halo_mass": halo_mass_solar_masses,
        "redshift": redshift,
        "smds_formation_window": {
            "mass_range": seed_range.get("range", [1e4, 1e6]),
            "redshift_range": z_range,
        },
        "compatible": False,
        "reason": "",
    }
    if halo_mass_solar_masses is None or redshift is None:
        result["reason"] = "Insufficient data — provide halo_mass and redshift"
        return result
    mass_min, mass_max = seed_range.get("range", [1e4, 1e6])
    z_min, z_max = z_range
    mass_ok = mass_min <= halo_mass_solar_masses <= mass_max
    z_ok = z_min <= redshift <= z_max
    result["compatible"] = mass_ok and z_ok
    if result["compatible"]:
        result["reason"] = "Halo falls within SMDS seed formation window"
    else:
        reasons = []
        if not mass_ok:
            reasons.append(
                f"mass {halo_mass_solar_masses} outside [{mass_min}, {mass_max}]")
        if not z_ok:
            reasons.append(f"redshift {redshift} outside [{z_min}, {z_max}]")
        result["reason"] = "; ".join(reasons)
    return result


def pta_omega_gw(frequency_hz=1e-8, n_bh=5e-3, mu_h=5e8):
    """Reimplementation of pta_spectrum_query's arithmetic.

    The original hardcodes n_bh/mu_h and never uses frequency_hz
    except to echo it; the parameters are exposed here only so the
    stated scaling relation itself can be checked.
    """
    return 1e-9 * ((mu_h / 5e8) ** 2.8) * ((n_bh / 5e-3) ** 2)


def weighted_audit_score(entry):
    weights = {"verifiability": 0.30, "cross_cluster_fertility": 0.30,
               "speculative_load": 0.20, "continuity_relevance": 0.20}
    sj = entry.get("score_justification", {})
    return sum(sj.get(k, {}).get("score", 0) * w for k, w in weights.items())


def sandbox_predicates(entry):
    """The 29 checks of c9_sandbox_cosmo_005.py, as coded, in order.

    Includes its hardcoded-True repo check, so this reproduces the
    script's verdict, not an independent verification.
    """
    paper = entry.get("subject", {}).get("paper", {})
    repo = entry.get("subject", {}).get("code_repository", {})
    clusters = entry.get("cluster_analysis", {})
    found = {int(k.split("_")[1]) for k in clusters if k.startswith("cluster_")}
    score = entry.get("audit_score", 0)
    meta = entry.get("meta_pattern", {})
    params = entry.get("astrophysical_parameters", {})
    findings = entry.get("key_findings", {})
    return [
        entry.get("entry_id") == "C9-2026-COSMO-005",
        entry.get("status") == "ACTIVE",
        bool(re.match(r"\d{4}-\d{2}-\d{2}T", entry.get("timestamp_utc", ""))),
        "Physical Review D" in paper.get("journal", ""),
        bool(re.match(r"10\.1103/", paper.get("doi", ""))),
        bool(re.match(r"\d{4}\.\d{5}", paper.get("arXiv", ""))),
        paper.get("year") == 2026,
        len(paper.get("authors", [])) >= 2,
        "github.com" in repo.get("url", ""),
        True,  # "repo is public-accessible": hardcoded in the script
        {2, 3, 4, 7}.issubset(found),
        all(v.get("relevance", 0) >= 0.5 for v in clusters.values()),
        0.75 <= score <= 0.90,
        abs(weighted_audit_score(entry) - score) < 0.05,
        entry.get("layer") == 1,
        entry.get("confidence") == "HIGH",
        bool(meta.get("name")),
        len(meta.get("recurrence", [])) >= 3,
        any("C9-2026-COSMO-005" in r for r in meta.get("recurrence", [])),
        bool(re.match(r"C9-\d{4}-[A-Z]+-\d{3}", "C9-2026-COSMO-005")),
        isinstance(entry.get("related_entries"), list),
        isinstance(entry.get("tags"), list) and len(entry.get("tags", [])) >= 3,
        bool(params.get("seed_formation_mechanism")),
        bool(params.get("alternative_mechanism")),
        isinstance(params.get("target_seed_density_mpc3"), (int, float)),
        len(params.get("seeding_redshift_range", [])) == 2,
        bool(findings.get("dominant_contributor")),
        bool(findings.get("dcbh_status")),
        bool(findings.get("temporal_bridge")),
    ]


def lookback_gyr(z, h0=67.4, omega_m=0.315):
    """Flat-LCDM lookback time by Simpson integration (stdlib)."""
    omega_l = 1.0 - omega_m
    hubble_time_gyr = 3.0856775814913673e19 / h0 / 3.15576e16

    def integrand(zz):
        return 1.0 / ((1.0 + zz)
                      * math.sqrt(omega_m * (1.0 + zz) ** 3 + omega_l))

    n = 20000
    h = z / n
    total = integrand(0.0) + integrand(z)
    for i in range(1, n):
        total += (4.0 if i % 2 else 2.0) * integrand(i * h)
    return hubble_time_gyr * total * h / 3.0


@unittest.skipUnless(_PKG is not None, "fetched cosmo-005 package not present")
class TestEntryClaims(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entry = _load_json("c9_entry_cosmo_005.json")
        cls.readme = _read_text("README_cosmo_005.md")

    def test_identity_and_paper_fields_match_readme_table(self):
        e = self.entry
        self.assertEqual(e["entry_id"], "C9-2026-COSMO-005")
        self.assertEqual((e["status"], e["layer"], e["confidence"]),
                         ("ACTIVE", 1, "HIGH"))
        self.assertEqual(e["audit_score"], 0.83)
        paper = e["subject"]["paper"]
        self.assertEqual(paper["authors"], ["Sohan Ghodla", "Cosmin Ilie"])
        self.assertEqual((paper["journal"], paper["volume"],
                          paper["pages"], paper["year"]),
                         ("Physical Review D", "114", "L041303", 2026))
        self.assertEqual(paper["doi"], "10.1103/PhysRevD.114.L041303")
        self.assertEqual(paper["arXiv"], "2507.06163v2")
        for token in ("0.83", "10.1103/PhysRevD.114.L041303",
                      "2507.06163v2", "L041303"):
            self.assertIn(token, self.readme)

    def test_astrophysical_parameters(self):
        p = self.entry["astrophysical_parameters"]
        self.assertEqual(p["target_seed_density_mpc3"], 0.001)
        self.assertEqual(p["seeding_redshift_range"], [10, 30])
        seed = p["initial_seed_mass_solar_masses"]
        self.assertEqual(seed["range"], [10000, 1000000])
        # Declared mean is the geometric mean of the 1e4-1e6 range.
        self.assertAlmostEqual(math.sqrt(1e4 * 1e6), seed["mean"])
        findings = self.entry["key_findings"]
        self.assertIn("10^-3", findings["dominant_contributor"])
        self.assertIn("10^-6", findings["dcbh_status"])
        self.assertIn("10^9", findings["pta_dominance_mass"])
        # Quoted density contrasts, as plain ratios.
        self.assertAlmostEqual(1e-3 / 1e-6, 1000.0)   # SMDS vs DCBH
        self.assertAlmostEqual(0.05 / 1e-3, 50.0)      # upper limit vs target

    def test_upper_limit_scaling_consistent_with_pta_scaling(self):
        # README: n_BH^max ~ 0.05 Mpc^-3 at mu_H = 5e8, scaling
        # mu_H^-1.4.  That exponent follows from the integration
        # module's Omega_GW propto mu_H^2.8 * n_BH^2 at fixed
        # Omega_GW: n_max propto mu_H^(-2.8/2) = mu_H^-1.4.
        self.assertAlmostEqual(-2.8 / 2.0, -1.4)
        self.assertIn("mu_H^-1.4", self.entry["key_findings"]["upper_limit"])
        n_max = lambda mu: 0.05 * (mu / 5e8) ** -1.4
        self.assertAlmostEqual(n_max(5e8), 0.05)
        self.assertAlmostEqual(n_max(1e9), 0.01895, delta=1e-4)
        self.assertAlmostEqual(n_max(5e7), 1.256, delta=1e-3)
        # Cross-check via the scaling function: halving the allowed
        # density exactly compensates the mu_H increase.
        self.assertAlmostEqual(
            pta_omega_gw(n_bh=n_max(1e9), mu_h=1e9),
            pta_omega_gw(n_bh=0.05, mu_h=5e8), delta=1e-20)

    def test_cluster_relevances(self):
        clusters = self.entry["cluster_analysis"]
        relevance = {int(k.split("_")[1]): v["relevance"]
                     for k, v in clusters.items()}
        self.assertEqual(relevance, {2: 0.75, 3: 0.85, 4: 0.90, 7: 0.80})
        self.assertTrue(all(v >= 0.5 for v in relevance.values()))
        self.assertAlmostEqual(sum(relevance.values()) / 4, 0.825)

    def test_audit_score_does_not_reproduce_exactly(self):
        # FLAG (does not reproduce): weights 0.30/0.30/0.20/0.20 on
        # scores 0.95/0.85/0.70/0.80 give 0.84, not the declared
        # README/entry audit score 0.83.  The sandbox only requires
        # agreement within 0.05, so its "computed score matches
        # declared" PASS masks the 0.01 gap.
        computed = weighted_audit_score(self.entry)
        self.assertAlmostEqual(computed, 0.84, places=12)
        self.assertAlmostEqual(self.entry["audit_score"], 0.83, places=12)
        self.assertLess(abs(computed - self.entry["audit_score"]), 0.05)
        self.assertGreater(abs(computed - self.entry["audit_score"]), 0.005)

    def test_collection_impact_arithmetic(self):
        impact = self.entry["collection_impact"]
        pre, post = impact["pre_addition"], impact["post_addition"]
        self.assertEqual((pre["l1_count"], post["l1_count"]), (11, 12))
        self.assertEqual((pre["l2_count"], post["l2_count"]), (1, 1))
        self.assertEqual((pre["l3_count"], post["l3_count"]), (1, 1))
        self.assertEqual((pre["mean"], post["mean"]), (0.802, 0.804))
        # 0.804 reproduces under either reading of "mean": over the
        # 11 -> 12 L1 entries, or over all 13 -> 14 entries.  The
        # package does not say which population the mean is over.
        self.assertAlmostEqual(round((11 * 0.802 + 0.83) / 12, 3), 0.804)
        self.assertAlmostEqual(round((13 * 0.802 + 0.83) / 14, 3), 0.804)

    def test_research_program_table(self):
        related = self.entry["research_program"]["related_work"]
        # Entry lists 4 related papers; README table adds the main
        # 2026 paper for 5 rows spanning 2023-2026.
        self.assertEqual(len(related), 4)
        years = sorted(int(re.search(r"\((\d{4})\)", r["citation"]).group(1))
                       for r in related)
        self.assertEqual(years, [2023, 2025, 2025, 2026])
        self.assertEqual(self.entry["subject"]["paper"]["year"], 2026)


class TestTemporalBridge(unittest.TestCase):
    """README: present-day PTA signal constrains objects >13 Gyr old,
    formed at z ~ 10-30.  Cosmology parameters are assumed here
    (Planck-like, plus a second set for robustness); the README
    states none."""

    def test_lookback_at_seeding_redshifts_exceeds_13_gyr(self):
        self.assertAlmostEqual(lookback_gyr(10), 13.32, delta=0.05)
        self.assertAlmostEqual(lookback_gyr(15), 13.53, delta=0.05)
        self.assertAlmostEqual(lookback_gyr(30), 13.70, delta=0.05)
        for z in (10, 15, 30):
            self.assertGreater(lookback_gyr(z), 13.0)
            # Still below the ~13.8 Gyr age of the universe.
            self.assertLess(lookback_gyr(z), 13.8)

    def test_bridge_robust_to_cosmology_choice_and_monotonic(self):
        values = [lookback_gyr(z) for z in (10, 15, 30)]
        self.assertEqual(values, sorted(values))
        self.assertGreater(lookback_gyr(10, h0=70.0, omega_m=0.30), 13.0)


@unittest.skipUnless(_PKG is not None, "fetched cosmo-005 package not present")
class TestSandboxScript(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entry = _load_json("c9_entry_cosmo_005.json")
        cls.manifest = _load_json("MANIFEST_COSMO_005.json")
        cls.readme = _read_text("README_cosmo_005.md")
        cls.source = _read_text("c9_sandbox_cosmo_005.py")

    def test_all_29_predicates_pass_as_coded(self):
        predicates = sandbox_predicates(self.entry)
        self.assertEqual(len(predicates), 29)
        self.assertTrue(all(predicates))
        # Same count in the script text itself (top-level test(...)
        # calls) and in the README's pasted sandbox output.
        self.assertEqual(len(re.findall(r"(?m)^test\(", self.source)), 29)
        self.assertEqual(self.readme.count("[PASS]"), 29)

    def test_sandbox_counts_disagree_across_package(self):
        # FLAG (does not reproduce): README pastes 29 [PASS] lines
        # yet concludes "24/24 passed"; the entry JSON claims
        # 21/21; only the manifest's "29/29 passed" matches the
        # script.  True values asserted.
        self.assertIn("RESULTS: 24/24 passed, 0/24 failed", self.readme)
        self.assertEqual(self.entry["sandbox_result"]["tests_run"], 21)
        self.assertEqual(self.entry["sandbox_result"]["tests_passed"], 21)
        self.assertEqual(self.manifest["sandbox_tests"], "29/29 passed")

    def test_repo_accessibility_check_is_hardcoded(self):
        # FLAG (script problem): "repo is public-accessible" passes
        # unconditionally ("We trust the URL; live check optional");
        # urllib is imported but never used, so no check happens.
        self.assertIn('test("repo is public-accessible", True', self.source)
        self.assertIn("import urllib.request", self.source)
        self.assertNotIn("urlopen", self.source)

    def test_weak_predicates_pass_bad_values(self):
        # FLAG (script problem): several checks as coded accept
        # values they purport to validate -- a reversed redshift
        # range (only length is checked), an impossible timestamp
        # (only the YYYY-MM-DDT prefix is matched), and any DOI
        # with the APS prefix.
        self.assertEqual(len([30, 10]), 2)
        self.assertTrue(re.match(r"\d{4}-\d{2}-\d{2}T", "2026-99-99Tgarbage"))
        self.assertTrue(re.match(r"10\.1103/", "10.1103/not-a-real-paper"))

    def test_paths_are_cwd_relative(self):
        # FLAG (script problem): entry is opened, and the result
        # artifact written, relative to the current directory, not
        # the script's directory -- it fails / writes elsewhere
        # when run from anywhere else.
        self.assertIn('open("c9_entry_cosmo_005.json"', self.source)
        self.assertIn('open("c9_sandbox_cosmo_005_result.json", "w")',
                      self.source)


@unittest.skipUnless(_PKG is not None, "fetched cosmo-005 package not present")
class TestIntegrationModule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entry = _load_json("c9_entry_cosmo_005.json")
        cls.readme = _read_text("README_cosmo_005.md")
        cls.source = _read_text("c9_integration_cosmo_005.py")

    def test_readme_tng_examples(self):
        ok = tng_compatibility(self.entry, 50000, 15)
        self.assertTrue(ok["compatible"])
        self.assertEqual(ok["reason"],
                         "Halo falls within SMDS seed formation window")
        bad = tng_compatibility(self.entry, 1e10, 5)
        self.assertFalse(bad["compatible"])
        # FLAG (minor): README quotes the reason with "redshift 5.0",
        # but its own example passes the int 5, so the script
        # actually produces "redshift 5 outside [10, 30]".
        self.assertEqual(
            bad["reason"],
            "mass 10000000000.0 outside [10000, 1000000]; "
            "redshift 5 outside [10, 30]")
        self.assertIn("redshift 5.0 outside [10, 30]", self.readme)

    def test_tng_window_boundaries_inclusive(self):
        for mass, z in [(1e4, 10), (1e6, 30), (1e4, 30), (1e6, 10)]:
            self.assertTrue(
                tng_compatibility(self.entry, mass, z)["compatible"],
                (mass, z))
        for mass, z in [(9999, 15), (1000001, 15), (5e4, 9), (5e4, 31)]:
            self.assertFalse(
                tng_compatibility(self.entry, mass, z)["compatible"],
                (mass, z))
        missing = tng_compatibility(self.entry)
        self.assertFalse(missing["compatible"])
        self.assertIn("Insufficient data", missing["reason"])

    def test_tng_window_conflates_halo_and_seed_mass(self):
        # FLAG (conceptual): the window applies the *seed BH* mass
        # range (1e4-1e6 M_sun) to the *halo* mass argument, while
        # the entry's own integration note puts the halo threshold
        # at M >~ 1e6 M_sun.  So a 1e7 M_sun halo at z=15 -- above
        # that threshold -- is rejected, and a 5e4 M_sun halo,
        # below it, is accepted.
        self.assertIn("halo mass threshold (M >~ 10^6 M_sun",
                      self.entry["integration_notes"]["tng_validation"])
        self.assertFalse(
            tng_compatibility(self.entry, 1e7, 15)["compatible"])
        self.assertTrue(
            tng_compatibility(self.entry, 5e4, 15)["compatible"])

    def test_pta_query_fiducial_and_scaling(self):
        # As coded (hardcoded n_bh = 5e-3, mu_h = 5e8): exactly the
        # 1e-9 normalisation, at the README's example frequency.
        self.assertEqual(pta_omega_gw(1e-8), 1e-9)
        # Stated scaling relation, checked on its own terms.
        self.assertAlmostEqual(pta_omega_gw(n_bh=1e-2) / 1e-9, 4.0)
        self.assertAlmostEqual(pta_omega_gw(mu_h=1e9) / 1e-9, 2 ** 2.8)
        # At the README/entry target density 1e-3 (5x below the
        # hardcoded fiducial) the same scaling gives 4e-11; at the
        # quoted upper limit 0.05 it gives 1e-7.
        self.assertAlmostEqual(pta_omega_gw(n_bh=1e-3), 4e-11)
        self.assertAlmostEqual(pta_omega_gw(n_bh=0.05), 1e-7)

    def test_pta_query_ignores_frequency_and_target_density(self):
        # FLAG (script problem): frequency_hz is echoed but never
        # used, so the "spectrum query" returns 1e-9 at every
        # frequency -- no spectral shape at all.  Its hardcoded
        # n_bh = 5e-3 also differs 5x from the entry's target seed
        # density 1e-3 Mpc^-3.
        values = {pta_omega_gw(f) for f in (1e-9, 1e-8, 1e-7)}
        self.assertEqual(values, {1e-9})
        self.assertIn("n_bh = 5e-3", self.source)
        self.assertEqual(
            self.entry["astrophysical_parameters"]
            ["target_seed_density_mpc3"], 0.001)

    def test_no_auto_registration_or_module_level_object(self):
        # FLAG (does not reproduce): README says dropping the file
        # in "auto-registers on the bus" and exposes cosmo_005.*,
        # but there is no module-level cosmo_005 object and
        # register() is only called under __main__; importing the
        # module registers nothing.  Every query method also
        # appends to the bus file as a side effect.
        self.assertNotIn("\ncosmo_005 =", self.source)
        main_block = self.source.split('if __name__ == "__main__":', 1)[1]
        self.assertIn("mod.register()", main_block)
        self.assertNotIn(".register()",
                         self.source.split('if __name__ == "__main__":')[0]
                         .split("def register")[0])
        self.assertIn("It auto-registers on the bus", self.readme)
        self.assertGreaterEqual(self.source.count("self.emit("), 8)

    def test_missing_entry_file_silently_fabricates_metadata(self):
        # FLAG (script problem): if c9_entry_cosmo_005.json is not
        # in the CWD, _load_entry returns a fabricated minimal
        # entry still claiming ACTIVE / layer 1 / score 0.83,
        # instead of failing.
        self.assertIn("except FileNotFoundError:", self.source)
        fallback = self.source.split("except FileNotFoundError:", 1)[1]
        self.assertIn('"audit_score": 0.83', fallback)
        self.assertIn('"status": "ACTIVE"', fallback)


@unittest.skipUnless(_PKG is not None, "fetched cosmo-005 package not present")
class TestPackageFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = _load_json("MANIFEST_COSMO_005.json")
        cls.readme = _read_text("README_cosmo_005.md")

    def test_manifest_byte_sizes_match_fetched_files(self):
        listed = {f["filename"]: f["bytes"] for f in self.manifest["files"]}
        for name in ("c9_entry_cosmo_005.json", "c9_sandbox_cosmo_005.py",
                     "c9_integration_cosmo_005.py", "README_cosmo_005.md"):
            self.assertEqual((_PKG / name).stat().st_size, listed[name], name)
        # The manifest's own size is also right -- under the wrong
        # name (see next test).
        self.assertEqual((_PKG / "MANIFEST_COSMO_005.json").stat().st_size,
                         listed["MANIFEST.json"])

    def test_package_file_lists_name_absent_files(self):
        # FLAG (does not reproduce): README's "Files in This
        # Package" and the manifest both list
        # c9_sandbox_cosmo_005_result.json, which is not in the
        # directory; README lists itself as README.md (actual:
        # README_cosmo_005.md) and omits the manifest; the manifest
        # lists itself as MANIFEST.json (actual:
        # MANIFEST_COSMO_005.json).
        present = {p.name for p in _PKG.iterdir() if p.is_file()}
        self.assertEqual(present, {
            "MANIFEST_COSMO_005.json", "README_cosmo_005.md",
            "c9_entry_cosmo_005.json", "c9_integration_cosmo_005.py",
            "c9_sandbox_cosmo_005.py"})
        self.assertIn("c9_sandbox_cosmo_005_result.json", self.readme)
        self.assertNotIn("c9_sandbox_cosmo_005_result.json", present)
        self.assertNotIn("README.md", present)
        listed = {f["filename"] for f in self.manifest["files"]}
        self.assertIn("MANIFEST.json", listed)
        self.assertNotIn("MANIFEST.json", present)
        self.assertNotIn("MANIFEST_COSMO_005.json", listed)


if __name__ == "__main__":
    unittest.main()
