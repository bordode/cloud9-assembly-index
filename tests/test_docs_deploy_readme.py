"""Correspondence guard for docs/DEPLOY_README.md.

What this computes
------------------
Checks the C9 v4.0 Termux deploy instructions against the repo tree
fetched live from master on 2026-12-16: root (85 entries), docs/
(134), scripts/ (3), api/ (1), code/ (1) and cloud9/ (3) listings,
embedded below (files not staged locally are checked against the
listings, per batch-7 pattern).  The 8 "Files Generated", every
deploy step's target, the architecture diagram's ports/endpoints
and the Ports Reference table are cross-checked against each other
and against those listings.  The README resolves repo-layout first
(parents[1] of tests/ + docs/), then the sandbox sources/ fallback.
Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Whether the 8 deploy files exist somewhere else -- on Dean's phone,
in another repo, or in an unfetched subdirectory of this repo
(archive/, research/, experiments/ etc. were not listed).  Absence
is asserted only for the six directories actually fetched.  Port /
endpoint behaviour of the services is not tested; no service was run.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 NONE OF THE 8 DEPLOY FILES IS IN THE REPO (checked dirs):
    birth_proxy_fixed.py, c9_evolution_helper.py,
    birth_evolution.html, c9_kimi_router.py, c9_orchestrator.py,
    c9_autobaby_watcher.py, c9_complete_startup.sh and
    c9_diagnostic.py appear in none of root/, docs/, scripts/,
    api/, code/ or cloud9/.  "Copy all files to ~/" therefore
    cannot be followed from a clone of this repo; the deploy bundle
    lives outside it (or nowhere versioned).
  * FLAG 2 SERVICES WITHOUT FILES: Ports Reference lists 8 services;
    only 3 map to a generated file (BIRTH 8082, Kimi router 5011,
    Orchestrator 5012).  llama.cpp 8080 and Ollama 11434 are
    plausibly external, but OpenAI proxy 8083, C9 bridge 5010 and
    C9 oracle 5009 have no file, no start step and no explanation.
  * FLAG 3 ARCHITECTURE DIAGRAM INCOMPLETE: it shows ports 8082,
    8080, 5010, 5011 but never mentions 8083, 5009, 5012
    (orchestrator) or 11434 (Ollama port); c9_diagnostic.py is
    generated but used in no step, diagram or troubleshooting row.
  * FLAG 4 TROUBLESHOOTING REFERENCES UNLISTED THINGS:
    birth_throttled.html (not in Files Generated, not in checked
    dirs) and ~/Cloud-9-v1.3.0/ -- stale beside the v4.0 title.
  * FLAG 5 PLACEHOLDER KEYS / DEAD KEY: both exports are
    "your_key_here" placeholders (expected in a template, flagged
    so nobody mistakes them for configured values); OLLAMA_API_KEY
    is set in step 3 and never mentioned again, while
    MOONSHOT_API_KEY is the one troubleshooting checks.
  * FLAG 6 MOJIBAKE: 25 "a-circumflex" sequences (double-encoded
    UTF-8 arrows/dashes) as fetched.
Clean: 8 files / 8 services / 8 ports, no duplicates; file-table
ports match Ports Reference; startup script name is consistent
across chmod and bash steps; BIRTH/Kimi endpoints in the diagram
match the table; runtime outputs (~/birth_activity.log,
~/c9_evolution_backups/, ~/c9_autobaby_queue.jsonl, c9_bus.jsonl)
are consistently named as home-directory files, not repo files.
"""

import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CANDIDATES = [_HERE.parent / "docs",
               _HERE.parent / "sources" / "docs-deploy-readme"]


def _load(name):
    for base in _CANDIDATES:
        p = base / name
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(name)


# Listings fetched 2026-12-16 from master (bordode/cloud9-assembly-index).
CHECKED_DIRS = {
    "root": set(['.dockerignore', '.github', '.gitignore', '01_flight_characteristics_analysis', '01_flight_characteristics_analysis.ipynb', '550_discoveries.md', '550_good.jsonl', 'CAUSAL_SECURITY.md', 'CHANGELOG_v1.0.1.md', 'CITATION.cff', 'Cloud 9 supplement', 'Cloud-9: The Universal Consciousness Framework', 'Dockerfile', 'ETHICS.md', 'ETHICS_MANIFESTO.md', 'GETTING_STARTED.md', 'HUMAN_COLLABORATION.md](docs', 'INTEGRATIONS.md', 'LICENSE', 'MANIFESTO.md', 'NOISE_AS_BUFFER.md', 'PR_SYNC_MASTER_TO_MAIN.md', 'Procfile', 'README.md', 'SPECULATIVE_FRAMEWORK.md', 'TOPOLOGY.md', 'Version 1.2.0 Manifest', 'api', 'ara_askaryan_backtest.py', 'archive', 'assets', 'c9_atopo_bridge.py', 'cloud9', 'cloud9-assembly-index', 'cloud9_analysis.png', 'cloud9_assembly', 'cloud9_assembly_v2.2.py', 'cloud9_assembly_v2.2_report.txt', 'cloud9_full.py', 'cloud9_obs', 'cloud9_ssbm.py', 'cloud9_v1_empirical.py', 'cloud9_veteran_simulation.png', 'code', 'community', 'complexity_analysis.py', 'config', 'data', 'debates', 'debug_check.py', 'discoveries', 'docs', 'empirical_output.log', 'environment.yml', 'experiments', 'extension', 'index.html', 'logs', 'main.py', 'messenger.py', 'notebooks', 'output', 'output.log', 'papers', 'positronium_probe.ipynb', 'pulse_sync.txt', 'py', 'reports', 'requirements.txt', 'research', 'results', 'runtime.txt', 'scripts', 'setup.py', 'sigma_boost.py', 'start.sh', 'subhalo_assembly', 'temporal_geometric_assembly.py', 'tests', 'validation', 'vercel.json', 'verify_research.py', 'web.log', 'web_service.log', 'zeabur.json']),
    "docs": set(['.gitignore', '61-cygni-thermodynamic-horizon.md', 'AIHR Paper.docx', 'AI_SAFETY_ESSAYS.md', 'C9-2026-COSMO-005_README.md', 'C9-2026-PHYS-006-EXP-001_memristor_spec.md', 'C9-2026-PHYS-007_README.md', 'C9-2026-SANDBOX-IAI-001_IAA_Protocol_Failure_Stress_Test.md', 'C9-COLLECTION-2026-0805-WEEKLYSCIENCE-README.md', 'C9_2026_PHIL_001_Materialization_Theory.md', 'C9_2026_QC_002_Sandbox_Report.md', 'C9_2026_QC_003_Missing_Link_Report.md', 'C9_2026_QC_004_Orchestra_Search_Report.md', 'C9_2026_QC_005_Unknown_Physics_Report.md', 'C9_DEBATE_FULL_INTEGRATION.md', 'C9_DEBATE_INTEGRATION.md', 'C9_INTEGRATION_GUIDE.md', 'Causal_Security_v1.1.0_Formal_Proof.md', 'Cloud-9_Assembly_WhitePaper_v1.0.md', 'Cloud9_Expansion_v2.1.0.md', 'DEPLOY_README.md', 'Doxyfile', 'EVIDENCE_STATUS.md', 'INRC_Application_Update_2026.md', 'INTEGRATION_GUIDE.md', 'INTEGRATION_GUIDE_QGT_CSK.md', 'METHOD.md', 'Open_Letter_to_Rizzbot_Handlers.md', 'PREPRINT_Cloud9_THEORIA_Unified_Framework.md', 'QBox_vs_Pikovski_CrossReference.md', 'README.md', 'README_C9-2026-LING-010.md', 'README_C9-2026-PHYS-006-EXP-001.md', 'README_C9-2026-PHYS-006.md', 'README_C9-2026-SETI-005.md', 'README_C9-COLLECTION-2026-0715-BOUNDARY.md', 'README_C9_Gravity_Integration.md', 'README_TNG_VALIDATION.md', 'README_TRIAD_SECTION.md', 'README_causal_closure.md', 'RESEARCH-NOTES.md', 'RESULTS_PROVENANCE.md', 'Rizzbot_Instagram_3Part_Series.txt', 'SUBHALO_README_NEURO_003.md', 'THEORIA_Planetary_Intelligence_Lab_Notebook_v3.md', 'THEORIA_Real_World_Calibration_Protocol.md', 'THEORY_MAPPING_Koushiappas_Cloud9.md', 'THE_LISTENING.md', 'TIMELINE_2026.md', 'a-mood-with-no-one-home.md', 'ai-tipping-point-formula-gwu-study.md', 'amplituhedron-positive-geometry-signal.md', 'architecture', 'assembly_index_synthesis_v2.1.1.md', 'attention-filter-frequency-illusion-signal.md', 'batch2_synthesis_2026-06-02.md', 'blog_post_dirac_medal_2026.md', 'c9_collection_report_2026_0714.md', 'c9_lhc_mass_2026-07-20T22-39-48.929540+00-00.png', 'c9_sandbox_audit_2026_0811.md', 'c9_session_memory.md', 'c9_uap_analysis_table.csv', 'cellgemma-cell-sentence-signal.md', 'cern-rare-decay-signal.md', 'cloud9_v2_2_integration_manifest.md', 'coffee-blood-sugar-signal.md', 'companion (1).html', 'consciousness-theories-distinguishability-signal.md', 'early-childhood-meg-network-specialisation-signal.md', 'egohome-hand-action-gap-signal.md', 'ethics', 'euclid-dr1-foundation-signal.md', 'evo-bacteriophage-genome-design-signal.md', 'fake-universes-discoverphysics-signal.md', 'fly-connectome-assembly-signal.md', 'frb20240304B-magnetar-signal.md', 'github_update_notes_2026_0811.md', 'human-cortex-h01-signal.md', 'imap-heliosphere-filament-signal.md', 'j0008-0128-invisible-companion-signal.md', 'jwst-single-line-emitter-literature-audit.md', 'jwst-single-line-emitter-reproducibility-study.md', 'laplace-resonance-moons-signal.md', 'little-red-dot-outflow-signal.md', 'living-3d-neural-network-signal.md', 'machine-play-island-signal.md', 'master_brief_complete_2026-06-02.md', 'master_executive_summary_2026-06-02.md', 'math', 'matter1-crystal-generation-signal.md', 'memory-prosthesis-signal.md', 'mirix-provenance-memory-signal.md', 'moriarty-assembly-time-signal.md', 'neptune-pluto-fifth-signal.md', 'neuron-basis-interpretability-signal.md', 'neurons-steering-humanoids.md', 'null-cone-quantum-gravity-signal.md', 'omega3-aspirin-gum-disease-signal.md', 'op313-blazar-ebl-signal.md', 'othello-world-model-interpretability.md', 'outreach', 'pbh-five-dimensional-signal.md', 'platos-key-representation-signal.md', 'polycube-assembly-complexity-signal.md', 'pretraining-misalignment-signal.md', 'principal-odor-map-signal.md', 'qcd-instanton-vacuum-topology-signal.md', 'quantum-birthmarks-signal.md', 'quantum-torment-many-worlds-signal.md', 'radio-head-attention-synchronization-signal.md', 'rat-driving-enrichment-signal.md', 'reprogramming-protein-design-signal.md', 'research', 'research-notes-README.md', 'research-notes.json', 'riemann-zero-gue-signal.md', 'senescent-cells-raman-barcode.md', 'spatial-patterning-assembly-signal.md', 'swarm-coordination-s3-signal.md', 'temporal-reflection-light-signal.md', 'the-cost-of-being-wrong-ai-moral-status.md', 'theory', 'torsion-dark-energy-signal.md', 'ttis-reward-learning-signal.md', 'two-families-exoplanets-signal.md', 'under-oath-at-last.md', 'universal-brain-model-signal.md', 'vesuvius-scroll-signal.md', 'warp-bubble-analogue-signal.md', 'weekly', 'weight-space-programming-signal.md', 'worldparticle-unified-simulation-signal.md', 'wormhole-no-go-signal.md', 'wormhole-teleportation-magic-signal.md']),
    "scripts": set(['__init__.py', 'check_docs_caveats.py', 'check_docs_consistency.py']),
    "api": set(['index.py']),
    "code": set(['cp_assembly_bridge.py']),
    "cloud9": set(['__init__.py.', 'assembly.py', 'geometry.py']),
}
ALL_CHECKED = set().union(*CHECKED_DIRS.values())


class DocsDeployReadmeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = _load("DEPLOY_README.md")
        cls.files = re.findall(
            r"^\| (\S+\.(?:py|html|sh)) \| ([^|]+) \| ([^|]+) \|$",
            cls.readme, re.M)
        ports_section = cls.readme.split("## Ports Reference")[1]
        cls.services = re.findall(
            r"^\| ([^|]+?) \| (\d+) \| ([^|]+?) \|$",
            ports_section.split("##")[0], re.M)

    # --- structure ---------------------------------------------------
    def test_eight_files_no_duplicates(self):
        names = [f[0] for f in self.files]
        self.assertEqual(len(names), 8)
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(names[0], "birth_proxy_fixed.py")
        self.assertEqual(names[-1], "c9_diagnostic.py")

    def test_eight_services_unique_ports(self):
        self.assertEqual(len(self.services), 8)
        ports = [int(s[1]) for s in self.services]
        self.assertEqual(len(ports), len(set(ports)))
        self.assertEqual(sorted(ports),
                         [5009, 5010, 5011, 5012, 8080, 8082, 8083, 11434])
        for _name, _port, endpoints in self.services:
            for ep in endpoints.split(", "):
                self.assertTrue(ep.startswith("/"), ep)

    def test_no_links_headings_present(self):
        self.assertEqual(re.findall(r"\]\(([^)]+)\)", self.readme), [])
        for heading in ("## Files Generated", "## Quick Deploy (Termux)",
                        "## Architecture", "## Evolution Workflow",
                        "## Ports Reference", "## Troubleshooting"):
            self.assertIn(heading, self.readme)

    # --- correspondence with repo ------------------------------------
    def test_flag1_deploy_files_absent_from_checked_dirs(self):
        for name, _purpose, _port in self.files:
            # FLAG: not in root/docs/scripts/api/code/cloud9 on master.
            self.assertNotIn(name, ALL_CHECKED, name)
        # The README itself is the only deploy artefact in docs/.
        self.assertIn("DEPLOY_README.md", CHECKED_DIRS["docs"])

    def test_flag4_troubleshooting_unlisted_references(self):
        self.assertIn("birth_throttled.html", self.readme)
        # FLAG: not generated, not in any checked directory.
        self.assertNotIn("birth_throttled.html",
                         [f[0] for f in self.files])
        self.assertNotIn("birth_throttled.html", ALL_CHECKED)
        # FLAG: v1.3.0 path beside the v4.0 title.
        self.assertIn("# C9 COMPLETE ECOSYSTEM v4.0", self.readme)
        self.assertIn("~/Cloud-9-v1.3.0/", self.readme)
        self.assertIn("~/cloud9/", self.readme)

    # --- internal consistency -----------------------------------------
    def test_file_table_ports_match_ports_reference(self):
        by_port = {int(s[1]): s[0] for s in self.services}
        table_ports = {f[0]: int(f[2]) for f in self.files
                       if f[2].strip().isdigit()}
        self.assertEqual(table_ports, {"birth_proxy_fixed.py": 8082,
                                       "c9_kimi_router.py": 5011,
                                       "c9_orchestrator.py": 5012})
        self.assertIn("BIRTH", by_port[8082])
        self.assertIn("Kimi", by_port[5011])
        self.assertIn("Orchestrator", by_port[5012])

    def test_flag2_services_without_generated_files(self):
        # FLAG: 5 of 8 services map to no generated file.
        file_ports = {8082, 5011, 5012}
        orphan = {s[0]: int(s[1]) for s in self.services
                  if int(s[1]) not in file_ports}
        self.assertEqual(orphan, {"llama.cpp": 8080, "OpenAI proxy": 8083,
                                  "C9 bridge": 5010, "C9 oracle": 5009,
                                  "Ollama": 11434})

    def test_flag3_architecture_diagram_coverage(self):
        diagram = self.readme.split("## Architecture")[1].split("##")[0]
        for port in ("8082", "8080", "5010", "5011"):
            self.assertIn(f"({port})", diagram)
        # FLAG: diagram never mentions these tabled ports/services.
        for port in ("8083", "5009", "5012", "11434"):
            self.assertNotIn(port, diagram)
        self.assertNotIn("rchestrator", diagram)
        self.assertIn("c9_bus.jsonl", diagram)
        # FLAG: diagnostic generated but used nowhere else.
        self.assertEqual(self.readme.count("c9_diagnostic.py"), 1)

    def test_deploy_steps_consistent(self):
        self.assertIn("chmod +x ~/c9_complete_startup.sh", self.readme)
        self.assertIn("bash ~/c9_complete_startup.sh", self.readme)
        self.assertIn("c9_complete_startup.sh",
                      [f[0] for f in self.files])
        # FLAG: placeholder keys, asserted as placeholders.
        self.assertEqual(self.readme.count('"your_key_here"'), 2)
        self.assertIn('export MOONSHOT_API_KEY="your_key_here"', self.readme)
        self.assertIn('export OLLAMA_API_KEY="your_key_here"', self.readme)
        # FLAG: OLLAMA_API_KEY set once, never used again in the doc.
        self.assertEqual(self.readme.count("OLLAMA_API_KEY"), 1)
        self.assertEqual(self.readme.count("MOONSHOT_API_KEY"), 2)

    def test_endpoints_diagram_vs_table(self):
        by_name = {s[0]: s[2] for s in self.services}
        self.assertEqual(by_name["BIRTH proxy"],
                         "/, /evolution, /completion, /ingest")
        self.assertEqual(by_name["Kimi router"],
                         "/health, /route, /autobaby_task, /research")
        for ep in ("/evolution", "/ingest"):
            self.assertIn(ep, self.readme.split("## Architecture")[1])

    def test_runtime_outputs_named_as_home_files(self):
        for path in ("~/birth_activity.log", "~/c9_evolution_backups/",
                     "~/c9_autobaby_queue.jsonl", "~/.bashrc"):
            self.assertIn(path, self.readme)
        # Evolution helper named consistently in table + workflow.
        self.assertGreaterEqual(self.readme.count("c9_evolution_helper"), 3)
        self.assertIn("pkill -f \"birth_proxy\"", self.readme)

    def test_flag6_mojibake_present(self):
        # FLAG: double-encoded UTF-8 throughout (asserted, not fixed).
        self.assertEqual(self.readme.count("â"), 25)


if __name__ == "__main__":
    unittest.main()
