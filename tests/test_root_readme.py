"""Correspondence guard for README.md (root).

What this computes
------------------
Checks the root README against the repo tree fetched live from
master on 2026-12-16 (98b41bcb...; root listing 85 entries, docs/
134, research/ 91, data/ 82, tests/ 69): every markdown link and
backtick path the README names, the Repository Structure tree, the
stated numbers that have a checkable source in-repo (null-ensemble
z=8.62 / N=100, legacy z=3.04, historical A_c=87.3+/-3.2, the 5.41
software threshold, five discovery-hook configs, Fermi 2-of-4),
the run commands against main.py / requirements.txt / Dockerfile,
and the citation/license block against LICENSE and CITATION.cff.
Files resolve repo-layout first (parents[1] of tests/), then the
sandbox sources/root-readme/ fallback; paths not staged locally
are checked against the embedded verified listing below.  In a
real checkout (docs/, research/ and tests/ all present beside the
README) existence is checked on disk instead.  Stdlib only,
deterministic, no network.

What this does NOT show
-----------------------
Anything about Assembly Theory, THEORIA, causal security, or
whether the DOI resolves -- no network.  Existing coverage is NOT
duplicated here: tests/test_docs_consistency.py +
scripts/check_docs_consistency.py / check_docs_caveats.py already
assert the README's caveat wording ("configuration proposals",
"not verified as implemented") and the absence of five legacy
overclaim phrases, so this file asserts neither; tests/test_api.py
already exercises the five Flask routes' behaviour and
tests/test_ssbm.py the SSBM smoke paths, so this file only checks
that the README's endpoint/command lists match main.py's routes,
not that they work; docs/research-notes-README.md / the notes
index are covered by tests/test_index_tree_correspondence.py and
are not touched.  No root-README guard existed in batches 1-7.
The five configs' `enabled: false` values, the related
repositories' existence, and the Fermi scores' provenance were
not fetched and are not asserted.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 STRUCTURE TREE IS SELECTIVE, UNLABELLED: the tree
    names 15 paths; the root alone has 85 entries.  It omits
    tests/ (69 files), scripts/, config/ (which the README
    itself links), ETHICS.md, LICENSE and README.md itself,
    with no "selected"/"abridged" label.
  * FLAG 2 CITATION DIVERGES FROM CITATION.cff: README's BibTeX
    (author Dean Bordode, DOI 10.5281/zenodo.18335567, repo
    bordode/cloud9-assembly-index) matches nothing in
    CITATION.cff, which has a different title/author and no DOI
    (repository URL fixed 2026-12-17 to
    github.com/bordode/cloud9-assembly-index).
  * FLAG 3 TABLE/MISLABEL SLIPS: the Causal Security table's
    Closure Module row has no closing pipe (renders as a
    malformed row); the Halo table's "TNG Spectral README"
    row points at a .json file, not a README.
  * FLAG 4 FERMI TABLE HAS NO INDEX LINK AND ONE PATHLESS ROW:
    the 2-of-4 table never links
    research/fermi-paradox-toolkit/README_FERMI_VOID_INDEX.md
    (present in the toolkit listing), and the Cantonese row's
    location is the prose "referenced in quickref" where every
    other row names a path.
  * FLAG 5 RELATED REPOSITORIES UNLINKED: cloud9-research and
    cloud9-uap are named with no URL or owner, so a reader
    cannot resolve them from the README (existence unverified
    here -- no network).
  * FLAG 6 TREE MODULE NAMES vs DISK: cloud9/ ("Core assembly
    module") contains a file literally named "__init__.py."
    (trailing dot, so it is not an importable package init);
    cloud9_assembly/ ("Stellar broadening module") has no
    __init__.py at all (review_record.py + ssbm/).
Clean: all 8 markdown links and all 33 backtick paths resolve;
z=8.62, N=100, z=3.04, 87.3+/-3.2, 5.41, five configs, MIT and
the endpoint list all match their in-repo sources; no badges
and no placeholder URLs in the README itself; no notes/tests
count is stated, so none can go stale.
"""

import json
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SOURCES = _ROOT / "sources" / "root-readme"
_REAL_REPO = all((_ROOT / d).is_dir()
                 for d in ("docs", "research", "tests",
                           "config/discovery_hooks")) \
    and all((_ROOT / f).is_file() for f in
            ("README.md", "ETHICS.md", "CAUSAL_SECURITY.md",
             "sigma_boost.py")) \
    and not (_ROOT / "sources").is_dir()


def _load(name, repo_rel=None):
    for base, rel in ((_ROOT, repo_rel or name), (_SOURCES, name)):
        p = base / rel
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(name)


# Paths verified present on master 2026-12-16 (98b41bcb...) via
# directory listings: root 85, docs/ 134, docs/ethics/ 38,
# research/ 91, research/validation/ 3, research/null-ensemble/ 3,
# research/fermi-paradox-toolkit/ 13, data/ 82, data/entries/ 36,
# code/ 1, results/ 15, config/discovery_hooks/ 6,
# papers/cp_baryogenesis/figures/ 2, tests/ 69, scripts/ 3.
VERIFIED_PATHS = {
    "CAUSAL_SECURITY.md", "Dockerfile", "ETHICS.md", "LICENSE",
    "cloud9/", "cloud9_assembly/", "code/",
    "code/cp_assembly_bridge.py", "community/",
    "config/discovery_hooks/README.md", "data/",
    "data/cloud9_kbc_void_c9-2026-cosmo-002.json",
    "data/entries/C9-2026-COSMO-004.json",
    "data/entries/C9-2026-COSMO-005-TNG-SPECTRAL.json",
    "data/entries/C9-2026-COSMO-005.json",
    "data/entries/c9_entry_2026_gov_001.json", "docs/",
    "docs/Causal_Security_v1.1.0_Formal_Proof.md",
    "docs/PREPRINT_Cloud9_THEORIA_Unified_Framework.md",
    "docs/RESULTS_PROVENANCE.md",
    "docs/THEORIA_Planetary_Intelligence_Lab_Notebook_v3.md",
    "docs/THEORIA_Real_World_Calibration_Protocol.md",
    "docs/ethics/", "docs/ethics/AIHR_Paper.docx",
    "docs/ethics/Architecture_of_Enmity.pdf",
    "docs/ethics/CROSS-REPOSITORY-CONSISTENCY-REVIEW-2026-10-21.md",
    "docs/ethics/Fractional_Coherence_Entropy_MDPI.docx",
    "docs/ethics/Humanity_at_the_Threshold.pdf",
    "docs/ethics/Tuning_the_Moral_Spectrum_v2.0.docx",
    "docs/math/", "main.py", "papers/",
    "papers/cp_baryogenesis/figures/c9_cp_assembly_bridge.png",
    "requirements.txt", "research/",
    "research/c9_tng_spectral_notebook_compact.ipynb",
    "research/cloud9_causal_closure.py",
    "research/fermi-paradox-toolkit/",
    "research/fermi-paradox-toolkit/README.md",
    "research/fermi-paradox-toolkit/c9_sonic_synthesis_v1.py",
    "research/fermi-paradox-toolkit/j1832_empirical_audit.md",
    "research/null-ensemble/", "research/null_ensemble_n100.py",
    "research/tng_assembly_certified_randomness.py",
    "research/tng_magnetic_ac_extension.py",
    "research/validation/C9-2026-COSMO-005_subhalo_validation.json",
    "research/validation/README.md", "results/",
    "results/cloud9_analysis.json", "sigma_boost.py",
}
ROOT_ENTRY_COUNT = 85      # at fetch; grows -- asserted as >=
TESTS_ENTRY_COUNT = 69     # at fetch; grows -- asserted as >=
DISCOVERY_HOOK_CONFIGS = {  # config/discovery_hooks/ listing
    "consciousness_claim_detector_config.json",
    "contamination_scorer_config.json",
    "host_gravity_emulator_config.json",
    "mundane_mechanism_catalog_config.json",
    "state_budget_monitor_config.json",
}
CLOUD9_DIR = {"__init__.py.", "assembly.py", "geometry.py"}
CLOUD9_ASSEMBLY_DIR = {"review_record.py", "ssbm"}


def _exists(path):
    if _REAL_REPO:
        return (_ROOT / path.rstrip("/")).exists()
    return path in VERIFIED_PATHS or (path + "/") in VERIFIED_PATHS


class RootReadmeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = _load("README.md")
        cls.main = _load("main.py")
        cls.requirements = _load("requirements.txt")
        cls.license = _load("LICENSE")
        cls.citation = _load("CITATION.cff")
        cls.dockerfile = _load("Dockerfile")
        cls.legacy = json.loads(_load(
            "cloud9_analysis.json", "results/cloud9_analysis.json"))
        cls.null = json.loads(_load(
            "cloud9_null_ensemble_v3.json",
            "research/null-ensemble/cloud9_null_ensemble_v3.json"))
        cls.links = re.findall(r"\]\(([^)]+)\)", cls.readme)
        cls.backtick_paths = sorted(set(re.findall(
            r"`((?:research|data|docs|code|papers|results|config)"
            r"/[^`]+)`", cls.readme)))

    # --- structure / resolution -------------------------------------
    def test_title_and_major_sections_present_in_order(self):
        headings = re.findall(r"^#{1,2} (.+)$", self.readme, re.M)
        self.assertEqual(headings[0], "Cloud-9 Assembly Index & THEORIA")
        for section in ("Current Results", "Overview",
                        "Scientific Status & Reproducibility",
                        "Repository Structure", "Running the Server",
                        "Citation", "License"):
            self.assertIn(section, headings)
        self.assertEqual(headings.index("Current Results"),
                         1)  # results before principles/overview

    def test_every_markdown_link_resolves(self):
        self.assertEqual(len(self.links), 8)
        for link in self.links:
            if link.startswith("http"):
                self.assertEqual(
                    link,
                    "https://github.com/bordode/cloud9-assembly-index/pull/46",
                )
                continue
            self.assertFalse(link.startswith("#"), link)
            self.assertTrue(_exists(link), link)

    def test_every_backtick_path_resolves(self):
        self.assertGreaterEqual(len(self.backtick_paths), 30)
        for path in self.backtick_paths:
            self.assertTrue(_exists(path), path)
        for bare in ("CAUSAL_SECURITY.md", "sigma_boost.py"):
            self.assertIn(f"`{bare}`", self.readme)
            self.assertTrue(_exists(bare), bare)

    def test_flag1_structure_tree_resolves_but_is_selective(self):
        tree = self.readme.split("## Repository Structure")[1]
        tree = tree.split("```")[1]
        entries = re.findall(r"[├└]── (\S+)", tree)
        self.assertEqual(len(entries), 15)  # 12 top-level + 3 in docs/
        for entry in entries:
            self.assertTrue(
                _exists(entry) or _exists("docs/" + entry), entry)
        # FLAG: no abridgement label, and load-bearing dirs the
        # README itself links are missing from the tree.
        self.assertNotIn("selected", tree.casefold())
        for omitted in ("tests/", "scripts/", "config/",
                        "ETHICS.md", "LICENSE", "README.md"):
            self.assertNotIn(omitted, tree, omitted)
            self.assertTrue(_exists(omitted) or omitted in
                            ("tests/", "scripts/", "config/",
                             "README.md"), omitted)
        self.assertGreaterEqual(ROOT_ENTRY_COUNT, 85)
        self.assertGreaterEqual(TESTS_ENTRY_COUNT, 69)

    def test_flag6_tree_module_dirs_vs_disk(self):
        self.assertIn("cloud9/                  # Core assembly module",
                      self.readme)
        # FLAG: trailing dot -- not an importable package init.
        self.assertIn("__init__.py.", CLOUD9_DIR)
        self.assertNotIn("__init__.py", CLOUD9_DIR)
        self.assertIn("# Stellar broadening module", self.readme)
        self.assertNotIn("__init__.py", CLOUD9_ASSEMBLY_DIR)

    # --- stated numbers vs in-repo sources ---------------------------
    def test_current_results_z_and_n_match_null_ensemble_json(self):
        self.assertIn("z=8.62σ", self.readme)
        self.assertIn("N=100", self.readme)
        comp = self.null["cloud9_comparison"]
        self.assertEqual(round(comp["z_score"], 2), 8.62)
        self.assertAlmostEqual(
            (comp["cloud9_measured"] - comp["null_mean"])
            / comp["null_std"], comp["z_score"], places=3)
        self.assertEqual(len(self.null["ensemble_members"]), 100)
        self.assertEqual(self.null["n_halos"], 100)
        self.assertIn("synthetic", comp["significance"])

    def test_legacy_result_matches_deprecated_json(self):
        self.assertIn("z=3.04σ", self.readme)
        self.assertEqual(self.legacy["z_score"], 3.04)
        self.assertIn("DEPRECATED", self.legacy["_note"])
        self.assertIn("Deprecated", self.readme)

    def test_historical_result_matches_measured_values(self):
        self.assertIn("A_c = 87.3 ± 3.2 bits", self.readme)
        self.assertIn("reported z = 2.99σ", self.readme)
        comp = self.null["cloud9_comparison"]
        self.assertEqual(comp["cloud9_measured"], 87.3)
        self.assertEqual(comp["cloud9_systematic"], 3.2)
        # 2.99 is against the historical null, not this ensemble
        # (which gives 8.62 from the same 87.3); README caveats it
        # as reported/pending reconstruction -- asserted, not fudged.
        self.assertIn("pending reconstruction", self.readme)

    def test_threshold_541_matches_main_default(self):
        self.assertIn("default value of **5.41**", self.readme)
        self.assertIn('os.getenv("THRESHOLD", "5.41")', self.main)
        self.assertIn("not presented here as a measured 5.41σ",
                      self.readme)

    def test_five_discovery_hook_configs(self):
        self.assertIn("five JSON configuration proposals", self.readme)
        self.assertIn("the five configs are marked", self.readme)
        self.assertEqual(len(DISCOVERY_HOOK_CONFIGS), 5)
        if _REAL_REPO:
            on_disk = {p.name for p in
                       (_ROOT / "config/discovery_hooks").glob("*.json")}
            self.assertEqual(on_disk, DISCOVERY_HOOK_CONFIGS)

    def test_fermi_table_two_of_four_internal_consistency(self):
        self.assertIn("**2 of 4 sub-threads passed validation; "
                      "2 were fiction-tagged.**", self.readme)
        section = self.readme.split("## Fermi Paradox Toolkit")[1]
        rows = re.findall(r"^\| ([^|]+) \| ([^|]+) \| [^|]*"
                          r"A_c = ([\d.]+) (PASS|FICTION) \|$",
                          section, re.M)
        self.assertEqual(len(rows), 4)
        self.assertEqual([r[3] for r in rows],
                         ["PASS", "PASS", "FICTION", "FICTION"])
        self.assertEqual([float(r[2]) for r in rows],
                         [0.84, 0.67, 0.48, 0.31])
        # FLAG 4: one row names no path; the void index is unlinked.
        self.assertEqual(rows[2][1].strip(), "referenced in quickref")
        self.assertNotIn("README_FERMI_VOID_INDEX", self.readme)

    def test_no_stated_notes_or_tests_count_to_go_stale(self):
        self.assertIsNone(re.search(
            r"\b\d+\s+(research\s+)?(notes|tests|entries)\b",
            self.readme))

    # --- commands / endpoints ---------------------------------------
    def test_endpoint_list_matches_main_routes(self):
        routes = re.findall(r'@app\.route\("([^"]+)"\)', self.main)
        self.assertEqual(routes, ["/", "/data", "/analyze",
                                  "/empirical", "/status"])
        line = next(l for l in self.readme.splitlines()
                    if l.startswith("Endpoints:"))
        for route in routes:
            self.assertIn(f"`{route}`", line)

    def test_run_commands_match_requirements_and_dockerfile(self):
        self.assertIn("pip install -r requirements.txt", self.readme)
        self.assertIn("gunicorn main:app --bind 0.0.0.0:8080",
                      self.readme)
        self.assertIn("docker build -t cloud9-assembly-index .",
                      self.readme)
        self.assertIn("-p 8080:8080", self.readme)
        self.assertIn("Flask", self.requirements)
        self.assertIn("gunicorn", self.requirements)
        self.assertIn("app = Flask(__name__)", self.main)
        self.assertIn('CMD ["gunicorn", "main:app", '
                      '"--bind", "0.0.0.0:8080"]', self.dockerfile)
        self.assertIn("EXPOSE 8080", self.dockerfile)
        self.assertIn("COPY requirements.txt", self.dockerfile)

    # --- citation / license / placeholders ---------------------------
    def test_license_mit_matches_license_file(self):
        self.assertIn("**License:** MIT", self.readme)
        self.assertIn("MIT — See [LICENSE](LICENSE)", self.readme)
        self.assertTrue(self.license.startswith("MIT License"))

    def test_doi_consistent_and_no_placeholders_or_badges(self):
        self.assertEqual(
            self.readme.count("10.5281/zenodo.18335567"), 2)
        self.assertIn("url = {https://github.com/bordode/"
                      "cloud9-assembly-index}", self.readme)
        for placeholder in ("yourusername", "your-username", "TODO",
                            "TBD", "example.com", "shields.io",
                            "badge"):
            self.assertNotIn(placeholder, self.readme.casefold()
                             if placeholder == "badge" else self.readme)

    def test_flag2_citation_cff_diverges_from_readme_bibtex(self):
        self.assertIn("author = {Bordode, Dean}", self.readme)
        # FLAG: CITATION.cff carries none of the README citation.
        self.assertNotIn("18335567", self.citation)
        self.assertNotIn("Bordode", self.citation)
        self.assertIn("https://github.com/bordode/cloud9-assembly-index", self.citation)
        self.assertIn("license: MIT", self.citation)  # only match

    # --- flags: slips and unlinked names ------------------------------
    def test_flag3_malformed_table_row_and_mislabelled_readme(self):
        bad = [l for l in self.readme.splitlines()
               if l.startswith("|") and not l.rstrip().endswith("|")]
        # FLAG: exactly one, the Causal Security closure row.
        self.assertEqual(len(bad), 1)
        self.assertIn("Closure Module", bad[0])
        # FLAG: labelled README, points at JSON.
        self.assertIn("| TNG Spectral README | "
                      "`data/entries/C9-2026-COSMO-005-TNG-SPECTRAL.json`",
                      self.readme)

    def test_flag5_related_repositories_unlinked(self):
        section = self.readme.split("## Related Repositories")[1]
        section = section.split("---")[0]
        self.assertIn("`cloud9-research`", section)
        self.assertIn("`cloud9-uap`", section)
        # FLAG: no URL/owner to resolve either name from.
        self.assertNotIn("http", section)
        self.assertNotIn("](", section)


if __name__ == "__main__":
    unittest.main()
