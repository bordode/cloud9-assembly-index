"""Correspondence guard for docs/README.md.

What this computes
------------------
Checks the Cloud-9/THEORIA ecosystem README against the repo tree
fetched live from master on 2026-12-16: root listing (85 entries),
docs/ listing (134 entries: 127 files, 7 dirs), cloud9/ (3 files),
.github/workflows/ (1 file), plus the contents of setup.py, LICENSE,
cloud9/__init__.py. and the THEORIA lab notebook.  Every path,
command target and link the README names is resolved against those
embedded verified listings (files not staged locally are checked
against the listings, per batch-7 pattern); TOC anchors are checked
against the headings; stated arithmetic (z-score, p-value, error
budget, PI weights) is recomputed.  Files resolve repo-layout first
(parents[1] of tests/), then the sandbox sources/ fallback.
Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about Assembly Theory, THEORIA, or whether A_c = 87.3 bits
is real.  External links (THEORIA repo, Zenodo DOI, citation DOIs)
and the GPG key's validity are not verified -- no network.  Whether
the named-but-missing files exist in some other repo (e.g. THEORIA)
is likewise unchecked; only this repo's master tree was fetched.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 QUICK START BROKEN IN 3 OF 5 STEPS: `open
    theoria_v3_widget.html` -- no such file at root or in docs/;
    `doxygen Doxyfile` -- Doxyfile is in docs/, not the repo root
    the Quick Start cd's into; `from cloud9 import Cloud9Analyzer`
    -- cloud9/ contains "__init__.py." (trailing dot, not a package
    init) and that file imports .resonance, which does not exist.
    Only `pip install -e .` (setup.py present) and `python
    complexity_analysis.py` (present at root) name real targets.
  * FLAG 2 ENGINES THAT DO NOT EXIST: cloud9/resonance.py,
    cloud9/topology.py and cloud9/causal_security.py are presented
    as Core Components / Open-Question owners; cloud9/ holds only
    assembly.py, geometry.py and the misnamed init.  Likewise
    docs/CAUSAL_SECURITY_v1.1.0.md does not exist (actual:
    docs/Causal_Security_v1.1.0_Formal_Proof.md, root
    CAUSAL_SECURITY.md).
  * FLAG 3 THEORIA PRESENTED AS PRESENT, LISTED AS MISSING: Core
    Components gives "Files: theoria/ (engine.py, ...)" and a widget
    file, but the Missing Files section admits all 7 theoria/*.py
    are "not yet uploaded" -- verified: no theoria/ directory at
    all.  theoria/aegis_bridge.py (Q5 owner) is missing too and is
    not even in the missing list.  The 4 missing docs/*.md and 3
    missing .github/workflows/*.yml are likewise truly absent
    (workflows/ holds only python-tests.yml) -- that section is
    honest; the component sections are not.
  * FLAG 4 ORCHESTRATOR ABSENT: ".subhalo/orchestrator.json" is
    called "the canonical machine-readable configuration" with a
    9+10+9-file registry; there is no .subhalo/ directory.
  * FLAG 5 DEAD RELATIVE LINK: [Declaration...](ETHICS.md) resolves
    to docs/ETHICS.md, which does not exist; ETHICS.md is at root
    (needs ../ETHICS.md).
  * FLAG 6 ARITHMETIC: PI equation weights sum to 0.90, not 1.0.
    Error budget "Total systematic +/-3.2 bits, added in quadrature"
    -- quadrature of 1.2/0.8/0.5/2.1 is 2.60 (linear sum 4.6);
    3.2 is neither, though it equals the stated A_c uncertainty.
    Ensemble size is N=10,000 in Pipeline/Null Model but N=1,000
    in the error budget.  "Bayesian sigma 1137.753" sits unexplained
    beside z=2.99 / "Marginal significance"; A_final 266.3 bits vs
    measured 87.3 likewise.  (z itself checks: (87.3-62.1)/8.4=3.00
    vs stated 2.99, p=0.0014, confidence 99.86% consistent.)
  * FLAG 7 COUNTS: "three emergent fields" but the field table has
    4 rows (Capacity added); "five embedded agents" but only 3
    agent architectures are tabled (lab notebook does say 5 initial
    agents, so the five is sourced, the types/count link is not).
  * FLAG 8 VERSION SKEW: README is v1.4.0-FINAL-VALIDATED;
    setup.py and the cloud9 init both say 1.2.0.
  * FLAG 9 MOJIBAKE: the file as fetched contains 59 "a-circumflex"
    sequences (double-encoded UTF-8: em-dashes, sigma, arrows,
    emoji all garbled).  Same in the lab notebook.
Clean: all 11 TOC anchors resolve; lab notebook exists in docs/
with exactly the 10 entries listed; MIT license matches LICENSE
and setup.py; GPG key string is consistent across its 3 mentions;
shared-parameters JSON parses and matches the prose values.
"""

import json
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent


def _load(rel, *fallbacks):
    for p in [_HERE.parent / rel] + [_HERE.parent / f for f in fallbacks]:
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(rel)


# Listings fetched 2026-12-16 from master (bordode/cloud9-assembly-index).
ROOT_DIR = set(['.dockerignore', '.github', '.gitignore', '01_flight_characteristics_analysis', '01_flight_characteristics_analysis.ipynb', '550_discoveries.md', '550_good.jsonl', 'CAUSAL_SECURITY.md', 'CHANGELOG_v1.0.1.md', 'CITATION.cff', 'Cloud 9 supplement', 'Cloud-9: The Universal Consciousness Framework', 'Dockerfile', 'ETHICS.md', 'ETHICS_MANIFESTO.md', 'GETTING_STARTED.md', 'HUMAN_COLLABORATION.md](docs', 'INTEGRATIONS.md', 'LICENSE', 'MANIFESTO.md', 'NOISE_AS_BUFFER.md', 'PR_SYNC_MASTER_TO_MAIN.md', 'Procfile', 'README.md', 'SPECULATIVE_FRAMEWORK.md', 'TOPOLOGY.md', 'Version 1.2.0 Manifest', 'api', 'ara_askaryan_backtest.py', 'archive', 'assets', 'c9_atopo_bridge.py', 'cloud9', 'cloud9-assembly-index', 'cloud9_analysis.png', 'cloud9_assembly', 'cloud9_assembly_v2.2.py', 'cloud9_assembly_v2.2_report.txt', 'cloud9_full.py', 'cloud9_obs', 'cloud9_ssbm.py', 'cloud9_v1_empirical.py', 'cloud9_veteran_simulation.png', 'code', 'community', 'complexity_analysis.py', 'config', 'data', 'debates', 'debug_check.py', 'discoveries', 'docs', 'empirical_output.log', 'environment.yml', 'experiments', 'extension', 'index.html', 'logs', 'main.py', 'messenger.py', 'notebooks', 'output', 'output.log', 'papers', 'positronium_probe.ipynb', 'pulse_sync.txt', 'py', 'reports', 'requirements.txt', 'research', 'results', 'runtime.txt', 'scripts', 'setup.py', 'sigma_boost.py', 'start.sh', 'subhalo_assembly', 'temporal_geometric_assembly.py', 'tests', 'validation', 'vercel.json', 'verify_research.py', 'web.log', 'web_service.log', 'zeabur.json'])
DOCS_DIR = set(['.gitignore', '61-cygni-thermodynamic-horizon.md', 'AIHR Paper.docx', 'AI_SAFETY_ESSAYS.md', 'C9-2026-COSMO-005_README.md', 'C9-2026-PHYS-006-EXP-001_memristor_spec.md', 'C9-2026-PHYS-007_README.md', 'C9-2026-SANDBOX-IAI-001_IAA_Protocol_Failure_Stress_Test.md', 'C9-COLLECTION-2026-0805-WEEKLYSCIENCE-README.md', 'C9_2026_PHIL_001_Materialization_Theory.md', 'C9_2026_QC_002_Sandbox_Report.md', 'C9_2026_QC_003_Missing_Link_Report.md', 'C9_2026_QC_004_Orchestra_Search_Report.md', 'C9_2026_QC_005_Unknown_Physics_Report.md', 'C9_DEBATE_FULL_INTEGRATION.md', 'C9_DEBATE_INTEGRATION.md', 'C9_INTEGRATION_GUIDE.md', 'Causal_Security_v1.1.0_Formal_Proof.md', 'Cloud-9_Assembly_WhitePaper_v1.0.md', 'Cloud9_Expansion_v2.1.0.md', 'DEPLOY_README.md', 'Doxyfile', 'EVIDENCE_STATUS.md', 'INRC_Application_Update_2026.md', 'INTEGRATION_GUIDE.md', 'INTEGRATION_GUIDE_QGT_CSK.md', 'METHOD.md', 'Open_Letter_to_Rizzbot_Handlers.md', 'PREPRINT_Cloud9_THEORIA_Unified_Framework.md', 'QBox_vs_Pikovski_CrossReference.md', 'README.md', 'README_C9-2026-LING-010.md', 'README_C9-2026-PHYS-006-EXP-001.md', 'README_C9-2026-PHYS-006.md', 'README_C9-2026-SETI-005.md', 'README_C9-COLLECTION-2026-0715-BOUNDARY.md', 'README_C9_Gravity_Integration.md', 'README_TNG_VALIDATION.md', 'README_TRIAD_SECTION.md', 'README_causal_closure.md', 'RESEARCH-NOTES.md', 'RESULTS_PROVENANCE.md', 'Rizzbot_Instagram_3Part_Series.txt', 'SUBHALO_README_NEURO_003.md', 'THEORIA_Planetary_Intelligence_Lab_Notebook_v3.md', 'THEORIA_Real_World_Calibration_Protocol.md', 'THEORY_MAPPING_Koushiappas_Cloud9.md', 'THE_LISTENING.md', 'TIMELINE_2026.md', 'a-mood-with-no-one-home.md', 'ai-tipping-point-formula-gwu-study.md', 'amplituhedron-positive-geometry-signal.md', 'architecture', 'assembly_index_synthesis_v2.1.1.md', 'attention-filter-frequency-illusion-signal.md', 'batch2_synthesis_2026-06-02.md', 'blog_post_dirac_medal_2026.md', 'c9_collection_report_2026_0714.md', 'c9_lhc_mass_2026-07-20T22-39-48.929540+00-00.png', 'c9_sandbox_audit_2026_0811.md', 'c9_session_memory.md', 'c9_uap_analysis_table.csv', 'cellgemma-cell-sentence-signal.md', 'cern-rare-decay-signal.md', 'cloud9_v2_2_integration_manifest.md', 'coffee-blood-sugar-signal.md', 'companion (1).html', 'consciousness-theories-distinguishability-signal.md', 'early-childhood-meg-network-specialisation-signal.md', 'egohome-hand-action-gap-signal.md', 'ethics', 'euclid-dr1-foundation-signal.md', 'evo-bacteriophage-genome-design-signal.md', 'fake-universes-discoverphysics-signal.md', 'fly-connectome-assembly-signal.md', 'frb20240304B-magnetar-signal.md', 'github_update_notes_2026_0811.md', 'human-cortex-h01-signal.md', 'imap-heliosphere-filament-signal.md', 'j0008-0128-invisible-companion-signal.md', 'jwst-single-line-emitter-literature-audit.md', 'jwst-single-line-emitter-reproducibility-study.md', 'laplace-resonance-moons-signal.md', 'little-red-dot-outflow-signal.md', 'living-3d-neural-network-signal.md', 'machine-play-island-signal.md', 'master_brief_complete_2026-06-02.md', 'master_executive_summary_2026-06-02.md', 'math', 'matter1-crystal-generation-signal.md', 'memory-prosthesis-signal.md', 'mirix-provenance-memory-signal.md', 'moriarty-assembly-time-signal.md', 'neptune-pluto-fifth-signal.md', 'neuron-basis-interpretability-signal.md', 'neurons-steering-humanoids.md', 'null-cone-quantum-gravity-signal.md', 'omega3-aspirin-gum-disease-signal.md', 'op313-blazar-ebl-signal.md', 'othello-world-model-interpretability.md', 'outreach', 'pbh-five-dimensional-signal.md', 'platos-key-representation-signal.md', 'polycube-assembly-complexity-signal.md', 'pretraining-misalignment-signal.md', 'principal-odor-map-signal.md', 'qcd-instanton-vacuum-topology-signal.md', 'quantum-birthmarks-signal.md', 'quantum-torment-many-worlds-signal.md', 'radio-head-attention-synchronization-signal.md', 'rat-driving-enrichment-signal.md', 'reprogramming-protein-design-signal.md', 'research', 'research-notes-README.md', 'research-notes.json', 'riemann-zero-gue-signal.md', 'senescent-cells-raman-barcode.md', 'spatial-patterning-assembly-signal.md', 'swarm-coordination-s3-signal.md', 'temporal-reflection-light-signal.md', 'the-cost-of-being-wrong-ai-moral-status.md', 'theory', 'torsion-dark-energy-signal.md', 'ttis-reward-learning-signal.md', 'two-families-exoplanets-signal.md', 'under-oath-at-last.md', 'universal-brain-model-signal.md', 'vesuvius-scroll-signal.md', 'warp-bubble-analogue-signal.md', 'weekly', 'weight-space-programming-signal.md', 'worldparticle-unified-simulation-signal.md', 'wormhole-no-go-signal.md', 'wormhole-teleportation-magic-signal.md'])
CLOUD9_DIR = set(['__init__.py.', 'assembly.py', 'geometry.py'])
WORKFLOWS_DIR = set(['python-tests.yml'])


def _slug(heading):
    s = heading.strip().lower()
    s = re.sub(r"[^a-z0-9 _-]", "", s)
    return s.replace(" ", "-")


class DocsReadmeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = _load("docs/README.md", "sources/docs-readme/README.md")
        cls.notebook = _load(
            "docs/THEORIA_Planetary_Intelligence_Lab_Notebook_v3.md",
            "sources/docs-readme/THEORIA_Planetary_Intelligence_Lab_Notebook_v3.md")
        cls.init = _load("cloud9/__init__.py.", "sources/cloud9-init.py.txt")
        cls.setup = _load("setup.py", "sources/setup.py.txt")
        cls.license = _load("LICENSE", "sources/LICENSE.txt")
        cls.links = re.findall(r"\]\(([^)]+)\)", cls.readme)

    # --- structure ---------------------------------------------------
    def test_listings_have_no_duplicates(self):
        for listing, n in ((ROOT_DIR, 85), (DOCS_DIR, 134),
                           (CLOUD9_DIR, 3), (WORKFLOWS_DIR, 1)):
            self.assertEqual(len(listing), n)
            self.assertEqual(len(listing), len(set(listing)))

    def test_toc_anchors_all_resolve(self):
        anchors = [l[1:] for l in self.links if l.startswith("#")]
        self.assertEqual(len(anchors), 11)
        self.assertEqual(len(anchors), len(set(anchors)))
        headings = {_slug(h) for h in
                    re.findall(r"^#{2,3} (.+)$", self.readme, re.M)}
        for a in anchors:
            self.assertIn(a, headings, a)

    def test_flag5_ethics_link_dead_from_docs(self):
        relative = [l for l in self.links
                    if not l.startswith(("#", "http"))]
        self.assertEqual(relative, ["ETHICS.md"])
        # FLAG: resolves to docs/ETHICS.md -- absent; root has it.
        self.assertNotIn("ETHICS.md", DOCS_DIR)
        self.assertIn("ETHICS.md", ROOT_DIR)

    def test_external_links_wellformed_unverified(self):
        ext = [l for l in self.links if l.startswith("https://")]
        self.assertEqual(len(ext), 3)  # repo, THEORIA repo, DOI
        self.assertIn("https://github.com/bordode/cloud9-assembly-index", ext)
        # DOI in header matches citation block.
        self.assertEqual(self.readme.count("10.5281/zenodo.18335567"), 4)  # header text+URL, bibtex doi+url

    # --- quick start / named paths -----------------------------------
    def test_flag1_quick_start_targets(self):
        for cmd in ("pip install -e .", "python complexity_analysis.py",
                    "open theoria_v3_widget.html", "doxygen Doxyfile",
                    "from cloud9 import Cloud9Analyzer"):
            self.assertIn(cmd, self.readme)
        self.assertIn("setup.py", ROOT_DIR)               # pip install -e .
        self.assertIn("complexity_analysis.py", ROOT_DIR)  # pipeline
        # FLAG: widget file nowhere in root/docs; Doxyfile not at root.
        self.assertNotIn("theoria_v3_widget.html", ROOT_DIR | DOCS_DIR)
        self.assertNotIn("Doxyfile", ROOT_DIR)
        self.assertIn("Doxyfile", DOCS_DIR)

    def test_flag1_cloud9_package_init_broken(self):
        # FLAG: init file is "__init__.py." (trailing dot).
        self.assertEqual(CLOUD9_DIR,
                         {"__init__.py.", "assembly.py", "geometry.py"})
        self.assertNotIn("__init__.py", CLOUD9_DIR)
        self.assertIn("from .assembly import Cloud9Analyzer", self.init)
        # FLAG: and it imports a module that does not exist.
        self.assertIn("from .resonance import TimeCrystalAnalyzer", self.init)
        self.assertNotIn("resonance.py", CLOUD9_DIR)

    def test_flag2_named_engine_files_missing(self):
        self.assertIn("cloud9/assembly.py", self.readme)
        self.assertIn("assembly.py", CLOUD9_DIR)  # the one real engine
        for name in ("resonance.py", "topology.py", "causal_security.py"):
            self.assertIn(f"cloud9/{name}", self.readme)
            # FLAG: presented as components; absent from cloud9/.
            self.assertNotIn(name, CLOUD9_DIR)
        self.assertIn("docs/CAUSAL_SECURITY_v1.1.0.md", self.readme)
        # FLAG: that exact path absent; near-names exist instead.
        self.assertNotIn("CAUSAL_SECURITY_v1.1.0.md", DOCS_DIR)
        self.assertIn("Causal_Security_v1.1.0_Formal_Proof.md", DOCS_DIR)
        self.assertIn("CAUSAL_SECURITY.md", ROOT_DIR)

    def test_flag3_theoria_missing_section_is_accurate(self):
        self.assertNotIn("theoria", ROOT_DIR)  # no directory at all
        missing = re.findall(r"^- `((?:theoria|docs|\.github)/[^`]+)`",
                             self.readme, re.M)
        self.assertEqual(len(missing), 7 + 4 + 3)
        for path in missing:
            name = Path(path).name
            pool = (DOCS_DIR if path.startswith("docs/")
                    else WORKFLOWS_DIR if path.startswith(".github/")
                    else set())
            self.assertNotIn(name, pool, path)
        self.assertEqual(WORKFLOWS_DIR, {"python-tests.yml"})
        # FLAG: yet Core Components presents the engine as present,
        # and Q5's owner file is missing but unlisted as missing.
        self.assertIn("**Files:** `theoria/` (engine.py", self.readme)
        self.assertIn("theoria/aegis_bridge.py", self.readme)
        self.assertNotIn("theoria/aegis_bridge.py", missing)

    def test_flag4_orchestrator_absent(self):
        self.assertEqual(self.readme.count(".subhalo/orchestrator.json"), 2)
        self.assertIn("canonical machine-readable configuration", self.readme)
        # FLAG: no .subhalo/ in root listing; registry counts unverifiable.
        self.assertNotIn(".subhalo", ROOT_DIR)
        for claim in ("(9 files, versions", "(10 files, version 3.0)",
                      "Documentation (9 files)"):
            self.assertIn(claim, self.readme)

    def test_open_question_owners_all_missing_files(self):
        section = self.readme.split("## Open Questions")[1].split("##")[0]
        self.assertEqual(len(re.findall(r"^\| Q\d \|", section, re.M)), 5)
        named = re.findall(r"`((?:theoria|cloud9)/[^`]+)`", section)
        self.assertEqual(len(named), 7)
        for path in named:
            # FLAG: every owner file is absent from the repo.
            self.assertNotIn(Path(path).name, CLOUD9_DIR, path)
            self.assertTrue(path.startswith("theoria/")
                            or Path(path).name not in CLOUD9_DIR)

    # --- correspondence with fetched files ---------------------------
    def test_lab_notebook_ten_entries(self):
        self.assertIn("`THEORIA_Planetary_Intelligence_Lab_Notebook_v3.md`",
                      self.readme)
        self.assertIn("THEORIA_Planetary_Intelligence_Lab_Notebook_v3.md",
                      DOCS_DIR)
        entries = re.findall(r"^### Lab Entry (\d+) ", self.notebook, re.M)
        self.assertEqual(entries, [f"{i:03d}" for i in range(1, 11)])
        self.assertIn("10 experimental entries", self.readme)
        self.assertIn("5 initial agents", self.notebook)

    def test_flag8_version_skew_license_clean(self):
        self.assertIn("**Version:** 1.4.0-FINAL-VALIDATED", self.readme)
        # FLAG: package metadata still 1.2.0.
        self.assertIn('version="1.2.0"', self.setup)
        self.assertIn('__version__ = "1.2.0"', self.init)
        self.assertIn("**License:** MIT", self.readme)
        self.assertTrue(self.license.startswith("MIT License"))
        self.assertIn("MIT License", self.setup)

    def test_gpg_key_and_shared_params_consistent(self):
        self.assertEqual(self.readme.count("0195D1712254F968"), 3)
        block = re.search(r"### Shared Parameters\s+```json\n(.+?)\n```",
                          self.readme, re.S).group(1)
        params = json.loads(block)
        self.assertEqual(params["schumann_frequency_hz"], 7.83)
        self.assertEqual(params["dipole_ratio"], 2.25)
        self.assertEqual(params["causal_security_version"], "1.1.0")
        self.assertEqual(params["gpg_key"], "0195D1712254F968")

    # --- arithmetic ----------------------------------------------------
    def test_zscore_pvalue_confidence_consistent(self):
        self.assertAlmostEqual((87.3 - 62.1) / 8.4, 3.00, places=9)
        self.assertIn("| Z-score | 2.99", self.readme)  # rounding, ok
        p = 0.5 * math.erfc(2.99 / math.sqrt(2))  # one-sided
        self.assertAlmostEqual(p, 0.0014, places=4)
        self.assertAlmostEqual(100 * (1 - 0.0014), 99.86, places=9)

    def test_flag6_pi_weights_and_error_budget(self):
        m = re.search(r"^PI = (.+)$", self.readme, re.M)
        weights = [float(w) for w in re.findall(r"([\d.]+)", m.group(1))]
        self.assertEqual(len(weights), 6)
        # FLAG: weights sum to 0.90, not 1.0.
        self.assertAlmostEqual(sum(weights), 0.90, places=9)
        quad = math.sqrt(1.2**2 + 0.8**2 + 0.5**2 + 2.1**2)
        self.assertAlmostEqual(quad, 2.60, places=2)
        # FLAG: stated quadrature total is 3.2, neither quad nor linear.
        self.assertIn("**Total systematic** | **", self.readme)
        self.assertIn("3.2 bits** | Added in quadrature", self.readme)
        self.assertNotAlmostEqual(quad, 3.2, places=1)
        self.assertNotAlmostEqual(1.2 + 0.8 + 0.5 + 2.1, 3.2, places=1)

    def test_flag6_ensemble_size_and_sigma_tension(self):
        self.assertIn("N=10,000", self.readme)
        # FLAG: error budget uses a 1,000-halo ensemble.
        self.assertIn("N=1,000 halo ensemble", self.readme)
        # FLAG: Bayesian sigma 1137.753 beside marginal z=2.99.
        self.assertIn("1137.753", self.readme)
        self.assertIn("Marginal significance (z = 2.99", self.readme)
        self.assertIn("266.3 bits", self.readme)  # vs measured 87.3

    def test_flag7_field_and_agent_counts(self):
        self.assertIn("three emergent fields and five embedded agents",
                      self.readme)
        fields = re.findall(r"^\| (Temperature|Biosphere|Information|"
                            r"Capacity) \|", self.readme, re.M)
        # FLAG: 4 field rows for "three emergent fields".
        self.assertEqual(len(fields), 4)
        agents = re.findall(r"^\| (Gradient|Predictive|Institutional) \|",
                            self.readme, re.M)
        self.assertEqual(len(agents), 3)  # 3 types for "five agents"

    def test_flag9_mojibake_present(self):
        # FLAG: double-encoded UTF-8 throughout (asserted, not fixed).
        self.assertEqual(self.readme.count("â"), 59)
        self.assertGreater(self.notebook.count("â"), 0)


if __name__ == "__main__":
    unittest.main()
