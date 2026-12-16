"""Worked experiment for docs/README_causal_closure.md.

What this computes
------------------
Reimplements, in-test and from the stated inputs only, the scoring
arithmetic of the causal-closure module the README documents
(research/cloud9_causal_closure.py, byte-identical to
research/C9-2026-NEURO-003_causal_closure_module.py), and checks the
README's three worked examples against it:

* DNA  (snp_count=677366, heterozygosity=0.2898, entropy_bits=2.878):
  assembly proxy, entropy production, closure / maintenance /
  information-preservation scores, statuses, thresholds crossed;
* AI   (claude-sonnet-4, parameter_count=175e9, no state persistence,
  no weight modification): the same quantities, plus the maximum
  scores reachable with every AI flag switched on;
* Halo (halo_mass=1e12, merger_count=5, formation_time=2.0): the
  same quantities, plus how the scores scale with merger count;
* the README threshold table (LIFE >60, MAINTENANCE >50,
  PERSISTENCE >40, CONSCIOUSNESS = all above + info_pres > 40),
  its strict-inequality boundaries, and whether each analyzer's
  hard-coded verdicts can ever satisfy it;
* internal consistency: output-status vocabulary vs the script's
  enums, the stated 0-100 score range vs the unclamped formulas,
  the bare ``from cloud9_causal_closure import ...`` usage line vs
  the module's actual research/ location, and the README's
  experimental-use disclaimer vs the verdict wording the script
  actually prints.

Sources are read repo-layout first (../docs/..., ../research/...
relative to this file, i.e. tests/ at the repo root) with fallback
to the fetched copies under ../sources/causal-closure/ preserving
repo-relative names.  The repo code itself is never imported or run;
every formula below is transcribed from the fetched script text and
anchored by asserting the corresponding source lines are present.

What this does NOT show
-----------------------
Anything about whether causal closure, life, or consciousness is
present in DNA, in any AI model, or in a dark-matter halo.  Every
score here is a hand-weighted sum of boolean flags and one or two
continuous inputs (e.g. DNA closure = 30+30+20 for
metabolism/repair/replication plus 20 x entropy_bits/4.248); the
weights, the 4.248 entropy divisor, and the 60/50/40 thresholds have
no derivation, calibration data, or provenance in the README or the
script, and the example inputs themselves (677366 SNPs, 0.2898
heterozygosity, 2.878 entropy bits, 175e9 parameters for
"claude-sonnet-4", a 1e12-mass halo with 5 mergers) are stated
without sources.  The README itself says the labels are operational
definitions, "not established tests for life or consciousness" --
these tests verify only that the arithmetic and the documentation
agree with each other, and flag where they do not.
"""

import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first: this file in <repo>/tests/, README and evidence
# doc in <repo>/docs/, module in <repo>/research/.  Sandbox fallback:
# fetched copies under ../sources/causal-closure/, same relative paths.
_CANDIDATE_ROOTS = [_HERE.parent,
                    _HERE.parent / "sources" / "causal-closure"]
README_REL = Path("docs") / "README_causal_closure.md"
EVIDENCE_REL = Path("docs") / "EVIDENCE_STATUS.md"
SCRIPT_REL = Path("research") / "cloud9_causal_closure.py"
DUP_REL = Path("research") / "C9-2026-NEURO-003_causal_closure_module.py"


def load_source(rel):
    for root in _CANDIDATE_ROOTS:
        path = root / rel
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "%s not found under: %s"
        % (rel, ", ".join(str(r) for r in _CANDIDATE_ROOTS)))


# --- Reimplementation of the script's three analyzers ---------------
# Transcribed from research/cloud9_causal_closure.py; the test class
# asserts each formula line below appears verbatim in the script, so
# a silent change to the repo code fails these tests instead of
# drifting away from them.  Statuses/verdicts marked "hard-coded"
# are constants in the script, independent of the inputs.

def analyze_dna(snp_count, heterozygosity, entropy_bits,
                has_repair_mechanisms=True, has_replication=True,
                has_metabolism=True):
    assembly_proxy = math.log(snp_count) * heterozygosity * 100
    temporal_depth = 3.8
    entropy_production = entropy_bits / 4.248
    resilience_buffer = heterozygosity * 2
    closure = (30 if has_metabolism else 0) \
        + (30 if has_repair_mechanisms else 0) \
        + (20 if has_replication else 0) \
        + entropy_production * 20
    maintenance = (40 if has_repair_mechanisms else 0) \
        + (30 if has_replication else 0) \
        + heterozygosity * 100 * 0.3
    info_pres = entropy_production * 100
    is_alive = closure > 60 and maintenance > 50
    is_conscious = is_alive and info_pres > 40
    thresholds = []
    if closure > 60:
        thresholds.append("LIFE")
    if maintenance > 50:
        thresholds.append("MAINTENANCE")
    if info_pres > 40:
        thresholds.append("PERSISTENCE")
    if is_conscious:
        thresholds.append("CONSCIOUSNESS")
    return dict(
        assembly_proxy=assembly_proxy, temporal_depth=temporal_depth,
        entropy_production=entropy_production,
        resilience_buffer=resilience_buffer, closure=closure,
        maintenance=maintenance, info_pres=info_pres,
        causal_closure="PRESENT" if closure > 60 else "ABSENT",
        self_maintenance="POSSIBLE" if has_metabolism else "IMPOSSIBLE",
        self_repair="POSSIBLE" if has_repair_mechanisms else "IMPOSSIBLE",
        self_replication="POSSIBLE" if has_replication else "IMPOSSIBLE",
        is_alive=is_alive, is_conscious=is_conscious,
        thresholds=thresholds)


def analyze_ai(parameter_count, has_state_persistence=False,
               can_modify_weights=False, can_self_replicate=False,
               training_data_age=0.01):
    assembly_proxy = math.log(parameter_count) * 5
    entropy_production = 0.1
    closure = (10 if has_state_persistence else 0) \
        + (20 if can_modify_weights else 0) \
        + (10 if can_self_replicate else 0) \
        + entropy_production * 10
    maintenance = (10 if has_state_persistence else 0) \
        + (20 if can_modify_weights else 0) \
        + (10 if can_self_replicate else 0)
    info_pres = entropy_production * 100
    return dict(
        assembly_proxy=assembly_proxy, temporal_depth=training_data_age,
        entropy_production=entropy_production, resilience_buffer=0.0,
        closure=closure, maintenance=maintenance, info_pres=info_pres,
        # Hard-coded in the script, whatever the flags/scores:
        causal_closure="ABSENT", self_maintenance="IMPOSSIBLE",
        self_repair="IMPOSSIBLE",
        self_replication="POSSIBLE" if can_self_replicate
        else "IMPOSSIBLE",
        is_alive=False, is_conscious=False, thresholds=[])


def analyze_halo(halo_mass, merger_count, formation_time,
                 has_feedback=True, has_cooling=True):
    assembly_proxy = merger_count * math.log(halo_mass) / 10
    temporal_depth = 13.8 - formation_time
    entropy_production = merger_count / 10
    resilience_buffer = min(merger_count / 5, 1.0)
    closure = (20 if has_feedback else 0) \
        + (20 if has_cooling else 0) \
        + entropy_production * 10
    maintenance = (30 if has_feedback else 0) \
        + (30 if has_cooling else 0) \
        + resilience_buffer * 40
    info_pres = entropy_production * 10
    thresholds = ["STRUCTURAL_CLOSURE"] if closure > 40 else []
    return dict(
        assembly_proxy=assembly_proxy, temporal_depth=temporal_depth,
        entropy_production=entropy_production,
        resilience_buffer=resilience_buffer, closure=closure,
        maintenance=maintenance, info_pres=info_pres,
        # Hard-coded in the script, whatever the inputs:
        causal_closure="PARTIAL", self_maintenance="CONTESTED",
        self_repair="IMPOSSIBLE", self_replication="IMPOSSIBLE",
        is_alive=False, is_conscious=False, thresholds=thresholds)


def markdown_labels(r):
    """The interpretation labels in CausalClosureReport.to_markdown."""
    return dict(
        temporal=("Billion years" if r["temporal_depth"] > 1 else
                  "Million years" if r["temporal_depth"] > 0.001 else
                  "Thousand years"),
        entropy="Living range" if r["entropy_production"] > 0.5
        else "Non-living",
        assembly="High complexity" if r["assembly_proxy"] > 50
        else "Low complexity",
        resilience="Robust" if r["resilience_buffer"] > 0.5 else "Fragile")


class TestCausalClosureReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_REL)
        cls.evidence = load_source(EVIDENCE_REL)
        cls.script = load_source(SCRIPT_REL)
        cls.dup = load_source(DUP_REL)
        # The README's three worked examples, parsed from the README.
        cls.dna_in = dict(
            snp_count=int(re.search(r"snp_count=(\d+)", cls.readme).group(1)),
            heterozygosity=float(re.search(
                r"heterozygosity=([\d.]+)", cls.readme).group(1)),
            entropy_bits=float(re.search(
                r"entropy_bits=([\d.]+)", cls.readme).group(1)))
        cls.ai_in = dict(
            parameter_count=float(re.search(
                r"parameter_count=([\d.e+]+)", cls.readme).group(1)))
        cls.halo_in = dict(
            halo_mass=float(re.search(
                r"halo_mass=([\d.e+]+)", cls.readme).group(1)),
            merger_count=int(re.search(
                r"merger_count=(\d+)", cls.readme).group(1)),
            formation_time=float(re.search(
                r"formation_time=([\d.]+)", cls.readme).group(1)))

    # -- anchoring: transcription matches the fetched script ---------

    def test_formula_lines_present_in_script(self):
        for line in (
                "assembly_proxy = np.log(snp_count) * heterozygosity * 100",
                "entropy_production = entropy_bits / 4.248",
                "resilience_buffer = heterozygosity * 2",
                "assembly_proxy = np.log(parameter_count) * 5",
                "assembly_proxy = merger_count * np.log(halo_mass) / 10",
                "temporal_depth = 13.8 - formation_time",
                "resilience_buffer = min(merger_count / 5, 1.0)",
                "is_alive = closure_score > 60 and maintenance > 50",
                "is_conscious = is_alive and info_pres > 40"):
            self.assertIn(line, self.script)

    def test_duplicate_scripts_byte_identical(self):
        # research/cloud9_causal_closure.py and
        # research/C9-2026-NEURO-003_causal_closure_module.py are the
        # same file twice (11,978 bytes each in the research/ listing):
        # any fix must be made in both or they will drift.
        self.assertEqual(self.script, self.dup)
        self.assertEqual(len(self.script.encode("utf-8")), 11978)

    def test_readme_example_inputs(self):
        self.assertEqual(self.dna_in, dict(snp_count=677366,
                                           heterozygosity=0.2898,
                                           entropy_bits=2.878))
        self.assertEqual(self.ai_in["parameter_count"], 175e9)
        self.assertIn('model_name="claude-sonnet-4"', self.readme)
        self.assertIn("has_state_persistence=False", self.readme)
        self.assertIn("can_modify_weights=False", self.readme)
        self.assertEqual(self.halo_in, dict(halo_mass=1e12,
                                            merger_count=5,
                                            formation_time=2.0))
        # FLAG (no provenance): none of these inputs carries a source
        # in either file -- no citation for the SNP/heterozygosity/
        # entropy figures, none for 175e9 parameters, none for the
        # halo.  They are asserted here as stated, not as verified.
        self.assertNotIn("doi", self.readme.lower())
        self.assertNotIn("http", self.readme)
        # The script's own __main__ demo uses the same DNA inputs but
        # a different system name, and runs only the DNA example --
        # the AI and halo examples exist only in the README.
        main = self.script.split('if __name__ == "__main__":')[1]
        self.assertIn("snp_count=677366", main)
        self.assertIn("heterozygosity=0.2898", main)
        self.assertIn("entropy_bits=2.878", main)
        self.assertIn('"Human_DNA"', main)
        self.assertIn('"My_DNA"', self.readme)
        self.assertNotIn("analyze_ai", main)
        self.assertNotIn("analyze_halo", main)
        # __main__ writes causal_closure_report.json into the current
        # directory; no such file is at the repo root, and the README
        # never mentions the JSON output at all.
        self.assertIn("causal_closure_report.json", main)
        self.assertNotIn("causal_closure_report.json", self.readme)

    # -- worked example 1: DNA ----------------------------------------

    def test_dna_worked_example_scores(self):
        r = analyze_dna(**self.dna_in)  # repair/replication/metabolism
        # defaults True, as in the README call.
        self.assertAlmostEqual(math.log(677366), 13.425967, places=6)
        self.assertAlmostEqual(r["assembly_proxy"], 389.084524, places=6)
        self.assertAlmostEqual(r["entropy_production"], 0.677495, places=6)
        self.assertAlmostEqual(r["resilience_buffer"], 0.5796, places=9)
        self.assertEqual(r["temporal_depth"], 3.8)
        # closure = 30+30+20 + 0.677495*20; maintenance = 40+30+8.694;
        # info_pres = 0.677495*100.
        self.assertAlmostEqual(r["closure"], 93.549906, places=6)
        self.assertAlmostEqual(r["maintenance"], 78.694, places=9)
        self.assertAlmostEqual(r["info_pres"], 67.749529, places=6)
        self.assertEqual(r["causal_closure"], "PRESENT")
        self.assertEqual(r["self_maintenance"], "POSSIBLE")
        self.assertEqual(r["self_repair"], "POSSIBLE")
        self.assertEqual(r["self_replication"], "POSSIBLE")
        self.assertTrue(r["is_alive"])
        self.assertTrue(r["is_conscious"])
        self.assertEqual(r["thresholds"],
                         ["LIFE", "MAINTENANCE", "PERSISTENCE",
                          "CONSCIOUSNESS"])
        self.assertEqual(markdown_labels(r), dict(
            temporal="Billion years", entropy="Living range",
            assembly="High complexity", resilience="Robust"))

    def test_dna_flag_ablation(self):
        # With all three biological flags off, the same DNA numbers
        # give closure 13.55 and maintenance 8.69 -- the verdict is
        # carried by the assumed flags (80 of the 93.55 closure
        # points), not by the measured-looking inputs.  Information
        # preservation is flag-independent and still crosses >40, so
        # PERSISTENCE is reported for a system scored not-alive.
        r = analyze_dna(**self.dna_in, has_repair_mechanisms=False,
                        has_replication=False, has_metabolism=False)
        self.assertAlmostEqual(r["closure"], 13.549906, places=6)
        self.assertAlmostEqual(r["maintenance"], 8.694, places=9)
        self.assertAlmostEqual(r["info_pres"], 67.749529, places=6)
        self.assertEqual(r["causal_closure"], "ABSENT")
        self.assertFalse(r["is_alive"])
        self.assertFalse(r["is_conscious"])
        self.assertEqual(r["thresholds"], ["PERSISTENCE"])
        # FLAG (status/score disconnect): metabolism alone flips
        # Self-Maintenance to POSSIBLE while the maintenance score
        # stays 8.694/100, far under the >50 MAINTENANCE threshold;
        # the status reads the flag, not the score.
        m = analyze_dna(**self.dna_in, has_repair_mechanisms=False,
                        has_replication=False, has_metabolism=True)
        self.assertEqual(m["self_maintenance"], "POSSIBLE")
        self.assertAlmostEqual(m["maintenance"], 8.694, places=9)
        self.assertAlmostEqual(m["closure"], 43.549906, places=6)
        self.assertNotIn("MAINTENANCE", m["thresholds"])

    def test_dna_entropy_divisor_and_sensitivity(self):
        # 4.248 appears exactly once in the script, with no comment or
        # derivation; it sets the whole entropy scale.  info_pres > 40
        # needs entropy_bits > 1.6992; each extra entropy bit adds
        # 4.708 closure points and 23.540 info-preservation points.
        self.assertEqual(self.script.count("4.248"), 1)
        self.assertAlmostEqual(0.4 * 4.248, 1.6992, places=9)
        self.assertAlmostEqual(20 / 4.248, 4.708098, places=6)
        self.assertAlmostEqual(100 / 4.248, 23.540490, places=6)
        # At entropy_bits = 4.248 exactly, entropy_production = 1 and
        # the all-flags DNA closure is exactly 100 -- the only input
        # at which the stated 0-100 range is saturated rather than
        # exceeded (see the unbounded-scores test).
        r = analyze_dna(677366, 0.2898, 4.248)
        self.assertAlmostEqual(r["closure"], 100.0, places=9)
        self.assertAlmostEqual(r["info_pres"], 100.0, places=9)
        # Doubling SNP count moves only the assembly proxy, by
        # ln(2)*0.2898*100 = 20.087; closure/maintenance/info do not
        # read snp_count at all.
        d = analyze_dna(2 * 677366, 0.2898, 2.878)
        base = analyze_dna(**self.dna_in)
        self.assertAlmostEqual(d["assembly_proxy"] - base["assembly_proxy"],
                               20.087405, places=6)
        self.assertEqual(d["closure"], base["closure"])

    # -- worked example 2: AI ------------------------------------------

    def test_ai_worked_example_scores(self):
        r = analyze_ai(**self.ai_in)  # persistence/modify False per README
        self.assertAlmostEqual(math.log(175e9), 25.888052, places=6)
        self.assertAlmostEqual(r["assembly_proxy"], 129.440259, places=6)
        self.assertEqual(r["temporal_depth"], 0.01)
        self.assertEqual(r["entropy_production"], 0.1)
        self.assertEqual(r["resilience_buffer"], 0.0)
        # closure = 0.1*10 = 1.0; maintenance = 0; info_pres = 10.
        self.assertAlmostEqual(r["closure"], 1.0, places=9)
        self.assertEqual(r["maintenance"], 0.0)
        self.assertAlmostEqual(r["info_pres"], 10.0, places=9)
        self.assertEqual(r["causal_closure"], "ABSENT")
        self.assertEqual(r["self_maintenance"], "IMPOSSIBLE")
        self.assertEqual(r["self_repair"], "IMPOSSIBLE")
        self.assertEqual(r["self_replication"], "IMPOSSIBLE")
        self.assertFalse(r["is_alive"])
        self.assertFalse(r["is_conscious"])
        self.assertEqual(r["thresholds"], [])
        # Assembly proxy 129.44 is "High complexity" (>50) while every
        # closure score is near zero -- the README's Key Insight
        # (complexity != closure) as the model implements it.
        self.assertEqual(markdown_labels(r), dict(
            temporal="Million years", entropy="Non-living",
            assembly="High complexity", resilience="Fragile"))
        # FLAG (temporal label): training_data_age defaults to 0.01
        # with no unit stated anywhere; the report labels it
        # "Million years" purely because 0.01 > 0.001.

    def test_ai_ceiling_and_hardcoded_verdict(self):
        # Every AI flag on: closure maxes at 10+20+10+1 = 41 (<60),
        # maintenance at 40 (<50), info_pres is fixed at 10 (<40) --
        # no AI input can cross any README threshold, by construction.
        r = analyze_ai(175e9, has_state_persistence=True,
                       can_modify_weights=True, can_self_replicate=True)
        self.assertAlmostEqual(r["closure"], 41.0, places=9)
        self.assertEqual(r["maintenance"], 40.0)
        self.assertAlmostEqual(r["info_pres"], 10.0, places=9)
        # FLAG (hard-coded verdict): even those maxima are not what
        # decides the output -- analyze_ai sets causal_closure=ABSENT,
        # self_maintenance/self_repair=IMPOSSIBLE, is_alive=False,
        # is_conscious=False and thresholds=[] as constants.  Only
        # self_replication reads its flag.
        self.assertEqual(r["causal_closure"], "ABSENT")
        self.assertEqual(r["self_maintenance"], "IMPOSSIBLE")
        self.assertEqual(r["self_replication"], "POSSIBLE")
        self.assertEqual(r["thresholds"], [])
        ai_body = self.script.split("def analyze_ai")[1] \
                             .split("def analyze_halo")[0]
        for const in ("causal_closure = ClosureStatus.ABSENT",
                      "self_maintenance = MaintenanceStatus.IMPOSSIBLE",
                      "is_alive = False", "is_conscious = False",
                      "thresholds = []"):
            self.assertIn(const, ai_body)
        # Parameter count moves only the assembly proxy: doubling adds
        # ln(2)*5 = 3.466; closure/maintenance/info are unchanged, and
        # model_name is used only as a label ("AI:{model_name}").
        d = analyze_ai(350e9)
        self.assertAlmostEqual(d["assembly_proxy"]
                               - analyze_ai(175e9)["assembly_proxy"],
                               3.465736, places=6)
        self.assertEqual(d["closure"], analyze_ai(175e9)["closure"])
        self.assertIn('system_name=f"AI:{model_name}"', self.script)

    # -- worked example 3: halo ----------------------------------------

    def test_halo_worked_example_scores(self):
        r = analyze_halo(**self.halo_in)  # feedback/cooling default True
        self.assertAlmostEqual(math.log(1e12), 27.631021, places=6)
        self.assertAlmostEqual(r["assembly_proxy"], 13.815511, places=6)
        self.assertAlmostEqual(r["temporal_depth"], 11.8, places=9)
        self.assertEqual(r["entropy_production"], 0.5)
        self.assertEqual(r["resilience_buffer"], 1.0)
        # closure = 20+20+5; maintenance = 30+30+40; info_pres = 5.
        self.assertEqual(r["closure"], 45.0)
        self.assertEqual(r["maintenance"], 100.0)
        self.assertEqual(r["info_pres"], 5.0)
        self.assertEqual(r["causal_closure"], "PARTIAL")
        self.assertEqual(r["self_maintenance"], "CONTESTED")
        self.assertEqual(r["self_repair"], "IMPOSSIBLE")
        self.assertEqual(r["self_replication"], "IMPOSSIBLE")
        self.assertFalse(r["is_alive"])
        self.assertFalse(r["is_conscious"])
        self.assertEqual(r["thresholds"], ["STRUCTURAL_CLOSURE"])
        # Entropy production exactly 0.5 is labelled "Non-living"
        # (strict >0.5), assembly 13.82 "Low complexity", yet the
        # maintenance score is a perfect 100.
        self.assertEqual(markdown_labels(r), dict(
            temporal="Billion years", entropy="Non-living",
            assembly="Low complexity", resilience="Robust"))

    def test_halo_threshold_vocabulary_mismatch(self):
        # FLAG (threshold mismatch): the halo's maintenance score 100
        # exceeds the README's MAINTENANCE >50, but analyze_halo never
        # appends "MAINTENANCE" (or LIFE/PERSISTENCE/CONSCIOUSNESS);
        # its only threshold label, STRUCTURAL_CLOSURE (closure >40),
        # appears nowhere in the README threshold table.
        self.assertNotIn("STRUCTURAL_CLOSURE", self.readme)
        self.assertIn('"STRUCTURAL_CLOSURE"', self.script)
        r = analyze_halo(**self.halo_in)
        self.assertGreater(r["maintenance"], 50)
        self.assertNotIn("MAINTENANCE", r["thresholds"])
        # FLAG (hard-coded verdict, halo): at merger_count=100 the
        # scores are closure 140, maintenance 100, info_pres 100 --
        # every README threshold exceeded -- yet the report still
        # says PARTIAL / not alive / not conscious, because those
        # fields are constants in analyze_halo.
        big = analyze_halo(1e12, 100, 2.0)
        self.assertEqual(big["closure"], 140.0)
        self.assertEqual(big["maintenance"], 100.0)
        self.assertEqual(big["info_pres"], 100.0)
        self.assertEqual(big["causal_closure"], "PARTIAL")
        self.assertFalse(big["is_alive"])
        self.assertFalse(big["is_conscious"])
        self.assertEqual(big["thresholds"], ["STRUCTURAL_CLOSURE"])
        halo_body = self.script.split("def analyze_halo")[1] \
                               .split('if __name__')[0]
        for const in ("causal_closure = ClosureStatus.PARTIAL",
                      "self_maintenance = MaintenanceStatus.CONTESTED",
                      "is_alive = False", "is_conscious = False"):
            self.assertIn(const, halo_body)

    def test_halo_scaling_and_caps(self):
        # Closure and info_pres grow without bound in merger_count
        # (+1 each per merger); resilience caps at 1.0 from 5 mergers
        # and maintenance therefore caps at 100.  Boundary: exactly
        # 20 mergers gives closure exactly 60, which does NOT cross
        # the strict LIFE >60; 0 mergers gives closure exactly 40,
        # which does not cross the script's own >40 either.
        self.assertEqual(analyze_halo(1e12, 0, 2.0)["closure"], 40.0)
        self.assertEqual(analyze_halo(1e12, 0, 2.0)["thresholds"], [])
        self.assertEqual(analyze_halo(1e12, 0, 2.0)["maintenance"], 60.0)
        self.assertEqual(analyze_halo(1e12, 1, 2.0)["closure"], 41.0)
        self.assertEqual(analyze_halo(1e12, 1, 2.0)["maintenance"], 68.0)
        self.assertEqual(analyze_halo(1e12, 20, 2.0)["closure"], 60.0)
        self.assertEqual(analyze_halo(1e12, 21, 2.0)["closure"], 61.0)
        for m in (5, 10, 100):
            self.assertEqual(analyze_halo(1e12, m, 2.0)["maintenance"],
                             100.0)
            self.assertEqual(analyze_halo(1e12, m, 2.0)["resilience_buffer"],
                             1.0)
        # A tenfold halo mass adds 5*ln(10)/10 = 1.151 to the assembly
        # proxy at 5 mergers and changes no score.
        d = analyze_halo(1e13, 5, 2.0)
        self.assertAlmostEqual(d["assembly_proxy"]
                               - analyze_halo(1e12, 5, 2.0)["assembly_proxy"],
                               1.151293, places=6)
        self.assertEqual(d["closure"], 45.0)
        # FLAG (no domain check): formation_time past 13.8 gives a
        # negative temporal depth, labelled "Thousand years".
        neg = analyze_halo(1e12, 5, 20.0)
        self.assertAlmostEqual(neg["temporal_depth"], -6.2, places=9)
        self.assertEqual(markdown_labels(neg)["temporal"],
                         "Thousand years")

    # -- README claims vs script ---------------------------------------

    def test_threshold_table_and_strictness(self):
        rows = re.findall(r"\| (LIFE|MAINTENANCE|PERSISTENCE|CONSCIOUSNESS)"
                          r" \| ([^|]+) \|", self.readme)
        self.assertEqual([(k, v.strip()) for k, v in rows],
                         [("LIFE", ">60"), ("MAINTENANCE", ">50"),
                          ("PERSISTENCE", ">40"),
                          ("CONSCIOUSNESS",
                           "All above + info_pres > 40")])
        # The script's markdown thresholds agree (>60/>50/>40), and
        # for DNA the code's is_conscious (alive and info>40, where
        # alive = closure>60 and maintenance>50) is exactly "all
        # above + info_pres > 40".  For AI/halo it is unreachable
        # (hard-coded False; see those tests).
        for frag in (">60 = LIFE", ">50 = MAINTENANCE",
                     ">40 = PERSISTENCE"):
            self.assertIn(frag, self.script)
        # Strict inequalities throughout: a score exactly at a
        # threshold crosses nothing.  DNA with entropy_bits chosen so
        # info_pres is exactly 40 reports no PERSISTENCE.
        edge = analyze_dna(677366, 0.2898, 1.6992,
                           has_repair_mechanisms=False,
                           has_replication=False, has_metabolism=False)
        self.assertAlmostEqual(edge["info_pres"], 40.0, places=9)
        self.assertEqual(edge["thresholds"], [])

    def test_output_vocabulary_vs_enums(self):
        # README output format: 3 closure states, 3 maintenance
        # states, 2 repair, 2 replication, scores 0-100, a verdict.
        self.assertIn("`CausalClosure` status: PRESENT / ABSENT / PARTIAL",
                      self.readme)
        self.assertIn("`Self-Maintenance` status: POSSIBLE / IMPOSSIBLE"
                      " / CONTESTED", self.readme)
        self.assertIn("`Self-Repair` status: POSSIBLE / IMPOSSIBLE",
                      self.readme)
        self.assertIn("`Self-Replication` status: POSSIBLE / IMPOSSIBLE",
                      self.readme)
        self.assertIn("Quantitative scores (0-100)", self.readme)
        # FLAG (extra enum state): the script's ClosureStatus also
        # defines UNKNOWN, which the README never lists and no
        # analyzer ever returns.
        self.assertIn('UNKNOWN = "UNKNOWN"', self.script)
        self.assertNotIn("UNKNOWN", self.readme)
        self.assertEqual(self.script.count("ClosureStatus.UNKNOWN"), 0)
        # CONTESTED is returned only by analyze_halo, as a constant;
        # DNA/AI maintenance is always POSSIBLE or IMPOSSIBLE.
        self.assertEqual(
            self.script.count("MaintenanceStatus.CONTESTED"), 1)
        # FLAG (undocumented metrics): the report also prints
        # Temporal Depth, Entropy Production, Assembly Proxy and
        # Resilience Buffer; the README's Output Format never
        # mentions any of them.
        for metric in ("Temporal Depth", "Entropy Production",
                       "Assembly Proxy", "Resilience Buffer"):
            self.assertIn(metric, self.script)
            self.assertNotIn(metric, self.readme)

    def test_scores_not_clamped_to_0_100(self):
        # FLAG (range claim does not reproduce): the README promises
        # "Quantitative scores (0-100)" but no score is clamped -- the
        # only min() in the script caps the halo resilience buffer.
        self.assertEqual(self.script.count("min("), 1)
        self.assertNotIn("max(", self.script)
        # DNA at twice the divisor entropy: closure 120, info 200.
        r = analyze_dna(677366, 0.2898, 8.496)
        self.assertAlmostEqual(r["closure"], 120.0, places=9)
        self.assertAlmostEqual(r["info_pres"], 200.0, places=9)
        # Halo at 100 mergers: closure 140 (above).  And the assembly
        # proxies in the README's own examples already exceed 100:
        # DNA 389.08, AI 129.44 (halo 13.82 is the only one inside).
        self.assertGreater(analyze_dna(**self.dna_in)["assembly_proxy"],
                           100)
        self.assertGreater(analyze_ai(**self.ai_in)["assembly_proxy"], 100)
        self.assertLess(analyze_halo(**self.halo_in)["assembly_proxy"],
                        100)
        # No input validation either: heterozygosity 2.0 (outside any
        # [0,1] reading) yields resilience 4.0, maintenance 130 and
        # assembly proxy 2685.19, all reported without complaint; the
        # script contains no assert/raise/try.
        bad = analyze_dna(677366, 2.0, 2.878)
        self.assertEqual(bad["resilience_buffer"], 4.0)
        self.assertAlmostEqual(bad["maintenance"], 130.0, places=9)
        self.assertAlmostEqual(bad["assembly_proxy"], 2685.193405, places=6)
        for token in ("assert ", "raise ", "try:"):
            self.assertNotIn(token, self.script)
        # log-domain inputs are likewise unguarded in the script
        # (np.log(0) would warn/produce -inf rather than error).
        with self.assertRaises(ValueError):
            math.log(0)

    def test_import_path_and_installation(self):
        # FLAG (usage does not run as written from the repo root or
        # docs/): the README says
        #   from cloud9_causal_closure import CausalClosureAnalyzer
        # but the module lives at research/cloud9_causal_closure.py
        # (confirmed in the research/ listing; no copy at the repo
        # root), and the README never mentions research/ or any
        # path setup -- the import works only with research/ as the
        # working directory or on sys.path.
        self.assertIn("from cloud9_causal_closure import "
                      "CausalClosureAnalyzer", self.readme)
        self.assertEqual(SCRIPT_REL.as_posix(),
                         "research/cloud9_causal_closure.py")
        self.assertNotIn("research/", self.readme)
        self.assertNotIn("sys.path", self.readme)
        # The one cross-reference does resolve: README is in docs/
        # and links EVIDENCE_STATUS.md beside it (the link text
        # shows the repo-relative docs/ path, the href does not).
        self.assertIn("[`docs/EVIDENCE_STATUS.md`](EVIDENCE_STATUS.md)",
                      self.readme)
        self.assertEqual(EVIDENCE_REL.as_posix(), "docs/EVIDENCE_STATUS.md")
        # Installation installs numpy twice (pkg and pip); the script
        # uses numpy only for np.log, three times, and imports
        # hashlib / asdict / Tuple / Optional without using them.
        self.assertIn("pkg install python numpy", self.readme)
        self.assertIn("pip install numpy", self.readme)
        self.assertEqual(self.script.count("np.log"), 3)
        self.assertEqual(self.script.count("np."), 3)
        for unused in ("hashlib", "asdict", "Tuple", "Optional"):
            self.assertEqual(self.script.count(unused), 1, unused)

    def test_disclaimer_vs_printed_verdict(self):
        # The README is careful: experimental tool, operational
        # definitions, "not established tests for life or
        # consciousness", consciousness row "not a validated
        # consciousness detector", plus a Research boundary section.
        for frag in ("experimental research tool",
                     "not established tests for life or consciousness",
                     "not a validated consciousness detector",
                     "## Research boundary",
                     "requires evidence beyond a score"):
            self.assertIn(frag, self.readme)
        # The linked evidence doc backs this: rule 8 says assembly
        # complexity alone must not be presented as a validated
        # consciousness detector.
        self.assertIn("must not be presented as a validated "
                      "consciousness detector", self.evidence)
        # FLAG (verdict wording): the generated report carries none
        # of that caution -- it prints unqualified "**Is Alive:**
        # YES" / "**Is Conscious (Cloud-9):** YES" and LIFE /
        # CONSCIOUSNESS threshold labels, footered only "Cloud-9
        # Causal Closure Module v1.0".  Anyone handed the report
        # without the README sees the claim the README disavows.
        self.assertIn("**Is Alive:**", self.script)
        self.assertIn("**Is Conscious (Cloud-9):**", self.script)
        self.assertIn("*Cloud-9 Causal Closure Module v1.0*", self.script)
        for caution in ("experimental", "not established",
                        "operational definition"):
            self.assertNotIn(caution, self.script.lower())

    def test_key_insight_as_implemented(self):
        # "Complexity (assembly proxy) ... causal closure ... another"
        # -- as implemented the two are indeed decoupled, because
        # they read different inputs: AI assembly 129.44 (high) with
        # closure 1.0; halo assembly 13.82 (low) with maintenance
        # 100; DNA high on both (389.08 / 93.55).  This is a property
        # of the formulas, not evidence about the systems -- the
        # README says the distinction is a research hypothesis, and
        # nothing in either file tests it against data.
        self.assertIn("research hypothesis, not an established rule",
                      self.readme)
        ai = analyze_ai(**self.ai_in)
        halo = analyze_halo(**self.halo_in)
        dna = analyze_dna(**self.dna_in)
        self.assertGreater(ai["assembly_proxy"], 50)
        self.assertLess(ai["closure"], 60)
        self.assertLess(halo["assembly_proxy"], 50)
        self.assertGreater(halo["maintenance"], 50)
        self.assertGreater(dna["assembly_proxy"], 50)
        self.assertGreater(dna["closure"], 60)
        # Ordering by assembly proxy (DNA > AI > halo) is the reverse
        # of ordering by maintenance score (halo > DNA > AI) for the
        # three README examples.
        self.assertGreater(dna["assembly_proxy"], ai["assembly_proxy"])
        self.assertGreater(ai["assembly_proxy"], halo["assembly_proxy"])
        self.assertGreater(halo["maintenance"], dna["maintenance"])
        self.assertGreater(dna["maintenance"], ai["maintenance"])


if __name__ == "__main__":
    unittest.main()
