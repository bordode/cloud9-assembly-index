"""Correspondence guard for data/README.json.

What this computes
------------------
Checks data/README.json (the 2026-08-16 "August Science Collection"
descriptor) against the repo tree fetched live from master on
2026-12-16 (ref 98b41bcb...): the data/ listing (82 items, dirs
entries/sandbox/simulations/weekly), the data/entries/ listing
(36 files), the repo-root listing, and the contents of
data/c9_2026_astro_006.json, the one entry file whose ID also
appears in the descriptor.  Every path the descriptor names --
structure tree, setup/usage commands, Drive files, references --
is resolved against those listings; the 4 listed entries are
checked for duplicate IDs, score/layer consistency and
integration cross-references.  Files resolve repo-layout first
(parents[1] of tests/ + data/), then the sandbox sources/
fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about the Collatz-Bridge, EP250827b, cosmic-web TDA,
spin glasses, TNG or Assembly Theory.  Scores are taken as
stated.  Whether the named integration prototypes, bus logs or
subhalo catalogs exist somewhere else in the repo (outside data/,
data/entries/ and the root listing), on Google Drive, or ever
ran, is not checked -- only that they do not resolve where this
file says they live.  Drive file sizes (~150/~800 MB) are
unverified.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 DESCRIBES A DIFFERENT REPO: repo_name is
    "cloud9-assembly-2026-0816", not cloud9-assembly-index, and
    none of its structure resolves here: collections/, bus/,
    integrations/ and subhalo_data/ exist neither under data/
    (actual dirs: entries, sandbox, simulations, weekly) nor at
    repo root, and none of the 8 files named under them is in
    the data/ listing.  As staged, this is a transplanted
    standalone-repo README, not a map of data/.
  * FLAG 2 ENTRY FILES ABSENT / ID COLLISION: no file for
    MATH-006, TOPO-001 or COMPLEX-003 exists in data/ or
    data/entries/.  ASTRO-006 does have data/c9_2026_astro_006
    .json, but it is a different entry under the same ID:
    descriptor "EP250827b/SN 2025wkm", score 0.92, clusters
    [2, 7]; file "S301: Fastest Known Star...", assembly_score
    0.90, clusters [2, 3, 7], collection 2026-0813.
  * FLAG 3 PLACEHOLDERS SHIPPED: google_drive.folder_url is
    "<INSERT YOUR GOOGLE DRIVE FOLDER URL HERE>" (setup step 4
    sends the reader to that link), references.C9_Framework is
    github.com/[your-username]/cloud9-assembly, and BIRTH_Proxy
    is localhost:8086.  The subhalo data the setup depends on
    cannot be fetched from anything named here.
  * FLAG 4 COMMANDS POINT AT UNLISTED FILES: usage's unified
    launcher c9_unified_launcher.py is in neither the structure
    tree nor the data/ listing; setup step 5 says add the TNG
    key to c9_tng_bridge_integration.py (repo root) while usage
    runs integrations/c9_tng_bridge_integration.py; bus_monitor
    tails ~/cloud9/c9_bus.jsonl while the structure tree puts
    the bus log at bus/C9-BUS-2026-0816-AUGSCIENCE.jsonl.
  * FLAG 5 INTERNAL CROSS-REFERENCES DISAGREE: integrations/ is
    described as "Three integration prototypes from MATH-006
    pattern extraction" but c9_snn_spin_glass_lava.py refs
    COMPLEX-003; the BIRTH bridge claims clusters [6, 8] while
    its entry MATH-006 has clusters [3, 4, 5, 6] (no 8);
    references.Collection_Manifest is
    "./C9-COLLECTION-2026-0816-AUGSCIENCE.json" while the
    structure tree puts that file under collections/;
    google_drive.files_expected lists tng_validation_suite.py,
    absent from subhalo_data/'s file list, which instead lists
    README_SUBHALO.md, absent from files_expected.
Clean: valid JSON, 4 unique entry IDs, scores in [0, 1] with
layers consistent with the usual L1 >= 0.85 / L3 < 0.50 bands,
7 unique bus events, 5 unique target modules, version/date/
collection_id mutually consistent (2026.08.16 / 2026-08-16 /
...-0816-AUGSCIENCE).
"""

import json
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CANDIDATES = [_HERE.parent / "data",
               _HERE.parent / "sources" / "data-readme-json"]


def _load(name):
    for base in _CANDIDATES:
        p = base / name
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(name)


# Listings fetched 2026-12-16 from master (98b41bcb...).
DATA_DIR = {
    "C9-2026-05-22-PHILO-ASTRO-001.json",
    "C9-2026-EXOMAG-001.json",
    "C9-2026-INST-001_data.json",
    "C9-DEBATE-2026-0805-001-RESULTS.json",
    "C9-FOLLOWUP-2026-0816-L2.json",
    "C9-MASTER-MANIFEST.json",
    "C9-REDESIGN-2026-0807-DUAL.json",
    "C9-SANDBOX-2026-0816-0341.json",
    "C9_COMPLETE_REPORT_20260721_000341.json",
    "C9_COMPLETE_REPORT_20260721_000707.json",
    "C9_COMPLETE_REPORT_20260721_000802.json",
    "C9_COMPLETE_REPORT_20260721_000853.json",
    "C9_COMPLETE_REPORT_20260721_001004.json",
    "C9_COMPLETE_REPORT_20260721_001113.json",
    "C9_COMPLETE_REPORT_20260721_001213.json",
    "COMPLETED_2026-07-20T21-23-17.116919+00-00.json",
    "COMPLETED_2026-07-20T22-39-48.929540+00-00.json",
    "Cloud9_Expansion_v2.1.0.json",
    "Cloud9_v2.2.0_Master_Integration.json",
    "README.json",
    "RealDNA_Session_Report.json",
    "TNG_SEARCH_2026-001_results.json",
    "TNG_SEARCH_2026-001b_relaxed.json",
    "anchor.json",
    "anvil.json",
    "blackbox.json",
    "c9-ai-config.json",
    "c9_2026_astro_002_3i_atlas_methane.json",
    "c9_2026_astro_006.json",
    "c9_2026_astro_007.json",
    "c9_2026_cosmo_005.json",
    "c9_2026_phys_007.json",
    "c9_2026_qc_001_aura9.json",
    "c9_2026_qc_002_universal_harmonics.json",
    "c9_2026_qc_003_missing_link.json",
    "c9_2026_qc_004_orchestra_search.json",
    "c9_2026_qc_005_unknown_physics.json",
    "c9_2026_spec_001_dimensions.json",
    "c9_2026_uap_006_quarantine.json",
    "c9_2026_uap_007_orbs.json",
    "c9_collection_2026_0729_sciencenews.json",
    "c9_collection_2026_0811_weeklyscience.json",
    "c9_debate_module_2026_0811_001.json",
    "c9_ecosystem_snapshot_2026-06-22.json",
    "c9_entry_neuro_003.json",
    "c9_integration_2026-05-18.json",
    "c9_launcher_well_probe.json",
    "c9_lhc_Zmumu_Run2012B_AOD_2026-07-20T21-23-17.116919+00-00.json",
    "c9_lhc_higgs_4mu_2012A_2026-07-20T22-39-48.929540+00-00.json",
    "c9_lhc_stable_test_sample_2026-07-20T21-23-17.116919+00-00.json",
    "c9_module_inventory.json",
    "cloud9.config.json",
    "cloud9_assembly_index_config.json",
    "cloud9_kbc_void_c9-2026-cosmo-002.json",
    "cloud9_lpt_module_manifest.json",
    "cloud9_physics_analysis_report.json",
    "cloud9_physics_analysis_report_2026-05-16.json",
    "cloud9_session_2026-05-10.json",
    "cloud9_session_archive_2026-05-10.json",
    "cloud9_v211.json",
    "cloud9_v2_2_unified.json",
    "cloud9_vacuum_ontology_c9-2026-qft-003.json",
    "consolidated_parameters_2026-06-02.json",
    "domain_4_stats.json",
    "domain_4_v2_stats.json",
    "entries",
    "github_manifest.json",
    "hardware_voltage_trace_1000.csv",
    "lovely.json",
    "mira.json",
    "relhic_cloud9_params.json",
    "sandbox",
    "sh5_discovery.json",
    "simulations",
    "sovereign_state.json",
    "spark.json",
    "subhalo_config.json",
    "subhalo_instruction_package.json",
    "technical_parameters_batch2_2026-06-02.json",
    "technical_parameters_c9_2026-06-02.json",
    "tng_ac_session_summary.json",
    "weekly",
}
DATA_ENTRIES_DIR = {
    "C9-2026-AI-ETHICS-006.json",
    "C9-2026-ASTROBIO-005.json",
    "C9-2026-ASTROBIO-006-KDWARF.json",
    "C9-2026-BIO-005_Avian_Quantum_Compass.json",
    "C9-2026-BIO-006.json",
    "C9-2026-COMP-002.json",
    "C9-2026-COSMO-004.json",
    "C9-2026-COSMO-004_Gravastar_Formation.json",
    "C9-2026-COSMO-005-TNG-SPECTRAL.json",
    "C9-2026-COSMO-005.json",
    "C9-2026-COSMO-018.json",
    "C9-2026-CP-BARYOGENESIS-001.json",
    "C9-2026-ENERGY-005.json",
    "C9-2026-ETHICS-001.json",
    "C9-2026-LING-010.json",
    "C9-2026-NEURO-002.json",
    "C9-2026-NEURO-003_hippocampus.json",
    "C9-2026-PHOTON-002.json",
    "C9-2026-PHYS-001.json",
    "C9-2026-PHYS-006-EXP-001_results.json",
    "C9-2026-PHYS-006.json",
    "C9-2026-PHYS-006_debate.json",
    "C9-2026-PHYS-006_sonoluminescence_resonance_interdimensional.json",
    "C9-2026-PHYS-007.json",
    "C9-2026-PHYS-007_programmable_resonance_assembly.json",
    "C9-2026-QG-005.json",
    "C9-2026-QG-006.json",
    "C9-2026-QINFO-006_temporal.json",
    "C9-2026-QUANT-006.json",
    "C9-2026-SETI-005_entry.json",
    "C9-2026-SOCIO-005_CERN.json",
    "C9-2026-SYNBIO-001_genetic_compiler.json",
    "C9-2026-UAP-006-ZHILYAEV-LUNAR-TRANSIENTS.json",
    "C9-chatlog-analysis-2026-0714.json",
    "C9-kimi-tags-collection-2026-0714.json",
    "c9_entry_2026_gov_001.json",
}
DATA_DIRS = {"entries", "sandbox", "simulations", "weekly"}
# Repo-root dirs (85-item root listing, same fetch): no collections/,
# bus/, integrations/ or subhalo_data/ at root either.
ROOT_DIRS = {
    ".github", "01_flight_characteristics_analysis", "HUMAN_COLLABORATION.md](docs",
    "api", "archive", "assets", "cloud9",
    "cloud9-assembly-index", "cloud9_assembly", "code",
    "community", "config", "data", "debates", "discoveries", "docs",
    "experiments", "extension", "logs", "notebooks", "output", "papers",
    "reports", "research", "results", "scripts", "subhalo_assembly",
    "tests", "validation",
}


class DataReadmeJsonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(_load("README.json"))
        cls.astro006 = json.loads(_load("c9_2026_astro_006.json"))
        cls.entries = cls.doc["entries"]
        cls.by_id = {e["entry_id"]: e for e in cls.entries}

    # --- identity / internal consistency ------------------------------
    def test_flag1_repo_name_and_structure_do_not_resolve(self):
        # FLAG: descriptor names a different repo than this one.
        self.assertEqual(self.doc["repo_name"], "cloud9-assembly-2026-0816")
        self.assertEqual(set(self.doc["structure"]),
                         {"collections/", "bus/", "integrations/",
                          "subhalo_data/"})
        for dirname in self.doc["structure"]:
            # FLAG: none of the four dirs exists under data/ or root.
            self.assertNotIn(dirname.rstrip("/"), DATA_DIRS)
            self.assertNotIn(dirname.rstrip("/"), ROOT_DIRS)
        named = []
        for section in self.doc["structure"].values():
            files = section["files"]
            named += list(files) if isinstance(files, dict) else files
        self.assertEqual(len(named), 8)
        # FLAG: not one named file is in the data/ listing.
        self.assertEqual([n for n in named if n in DATA_DIR], [])
        self.assertEqual(len(DATA_DIR), 82)
        self.assertIn("README.json", DATA_DIR)

    def test_version_date_collection_consistent(self):
        self.assertEqual(self.doc["version"], "2026.08.16")
        self.assertEqual(self.doc["date_created"], "2026-08-16")
        self.assertEqual(self.doc["collection_id"],
                         "C9-COLLECTION-2026-0816-AUGSCIENCE")
        self.assertTrue(self.doc["contact"]["last_update"]
                        .startswith("2026-08-16"))

    def test_entries_unique_scores_layers_consistent(self):
        self.assertEqual(len(self.entries), 4)
        self.assertEqual(len(self.by_id), 4, "duplicate entry IDs")
        for entry in self.entries:
            self.assertTrue(0.0 <= entry["score"] <= 1.0)
            expected = (1 if entry["score"] >= 0.85
                        else 2 if entry["score"] >= 0.50 else 3)
            self.assertEqual(entry["layer"], expected, entry["entry_id"])
            self.assertEqual(len(entry["clusters"]),
                             len(set(entry["clusters"])))
        mean = sum(e["score"] for e in self.entries) / len(self.entries)
        self.assertAlmostEqual(mean, 0.7575, places=9)  # not stated

    # --- entries vs repo ----------------------------------------------
    def test_flag2_entry_files_absent_and_astro006_collision(self):
        all_names = DATA_DIR | DATA_ENTRIES_DIR
        for entry_id in ("C9-2026-MATH-006", "C9-2026-TOPO-001",
                         "C9-2026-COMPLEX-003"):
            # FLAG: no entry file under either listing.
            self.assertFalse(
                [n for n in all_names if entry_id.split("-")[-2] in n
                 and entry_id.split("-")[-1] in n], entry_id)
        self.assertEqual(len(DATA_ENTRIES_DIR), 36)
        # FLAG: same ID, different entry.
        listed = self.by_id["C9-2026-ASTRO-006"]
        self.assertEqual(self.astro006["entry_id"], "C9-2026-ASTRO-006")
        self.assertIn("EP250827b", listed["title"])
        self.assertIn("S301", self.astro006["title"])
        self.assertEqual((listed["score"], self.astro006["assembly_score"]),
                         (0.92, 0.90))
        self.assertEqual((listed["clusters"], self.astro006["clusters"]),
                         ([2, 7], [2, 3, 7]))
        self.assertEqual(self.astro006["collection"],
                         "C9-COLLECTION-2026-0813-WEEKLYSCIENCE")

    # --- placeholders / commands ---------------------------------------
    def test_flag3_placeholders(self):
        # FLAG: setup step 4 depends on this link.
        self.assertEqual(self.doc["google_drive"]["folder_url"],
                         "<INSERT YOUR GOOGLE DRIVE FOLDER URL HERE>")
        self.assertIn("Google Drive (see link below)",
                      self.doc["setup"]["step_4"])
        self.assertIn("[your-username]",
                      self.doc["references"]["C9_Framework"])
        self.assertIn("localhost", self.doc["references"]["BIRTH_Proxy"])

    def test_flag4_commands_point_at_unlisted_files(self):
        usage = self.doc["usage"]
        self.assertEqual(usage["unified_launcher"],
                         "python3 c9_unified_launcher.py")
        # FLAG: launcher is in neither the structure tree nor data/.
        self.assertNotIn("c9_unified_launcher.py", DATA_DIR)
        self.assertIn("c9_tng_bridge_integration.py",
                      self.doc["setup"]["step_5"])
        self.assertNotIn("integrations/",
                         self.doc["setup"]["step_5"].split("to ")[-1])
        self.assertIn("integrations/c9_tng_bridge_integration.py",
                      usage["individual"]["tng_bridge"])
        # FLAG: two different bus log paths.
        self.assertIn("~/cloud9/c9_bus.jsonl", usage["bus_monitor"])
        self.assertEqual(self.doc["structure"]["bus/"]["files"],
                         ["C9-BUS-2026-0816-AUGSCIENCE.jsonl"])
        self.assertEqual(self.doc["c9_bus_integration"]["bus_path"],
                         "~/cloud9/c9_bus.jsonl")

    def test_flag5_internal_cross_references(self):
        integrations = self.doc["structure"]["integrations/"]
        self.assertIn("from MATH-006", integrations["description"])
        refs = {fn: v["entry_ref"]
                for fn, v in integrations["files"].items()}
        # FLAG: one of the three prototypes refs a different entry.
        self.assertEqual(refs["c9_snn_spin_glass_lava.py"],
                         "C9-2026-COMPLEX-003")
        for filename, spec in integrations["files"].items():
            self.assertIn(spec["entry_ref"], self.by_id, filename)
        birth = integrations["files"]["c9_birth_cognitive_bridge.py"]
        # FLAG: cluster 8 is not among MATH-006's clusters.
        self.assertEqual(birth["clusters"], [6, 8])
        self.assertNotIn(8, self.by_id["C9-2026-MATH-006"]["clusters"])
        snn = integrations["files"]["c9_snn_spin_glass_lava.py"]
        self.assertEqual(snn["clusters"],
                         self.by_id["C9-2026-COMPLEX-003"]["clusters"])
        # FLAG: manifest at ./ per references, collections/ per tree.
        self.assertEqual(self.doc["references"]["Collection_Manifest"],
                         "./C9-COLLECTION-2026-0816-AUGSCIENCE.json")
        self.assertEqual(self.doc["structure"]["collections/"]["files"],
                         ["C9-COLLECTION-2026-0816-AUGSCIENCE.json"])
        self.assertNotIn("C9-COLLECTION-2026-0816-AUGSCIENCE.json",
                         DATA_DIR)
        # FLAG: Drive expected list vs subhalo_data/ list disagree.
        expected = {f["filename"] for f in
                    self.doc["google_drive"]["files_expected"]}
        staged = set(self.doc["structure"]["subhalo_data/"]["files"])
        self.assertEqual(expected - staged, {"tng_validation_suite.py"})
        self.assertEqual(staged - expected, {"README_SUBHALO.md"})

    def test_bus_events_and_modules_unique(self):
        bus = self.doc["c9_bus_integration"]
        self.assertEqual(len(bus["events_emitted"]), 7)
        self.assertEqual(len(set(bus["events_emitted"])), 7)
        self.assertEqual(len(bus["modules_targeted"]), 5)
        self.assertEqual(len(set(bus["modules_targeted"])), 5)


if __name__ == "__main__":
    unittest.main()
