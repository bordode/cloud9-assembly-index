"""Worked experiment for docs/C9-2026-PHYS-007_README.md.

What this computes
------------------
Checks every quantitative claim in the README (resonance-guided atomic
assembly, headline Assembly Index Score 0.72) for internal consistency
against its canonical entry data/entries/C9-2026-PHYS-007.json, read
repo-layout first (../docs/..., ../data/entries/... relative to this
test file, i.e. tests/ at the repo root) with fallback to the fetched
copies under ../sources/phys-007/ preserving repo-relative names:

* score arithmetic -- the eight L1 anchor scores and their stated
  average 0.90, the three L2 extension scores and their stated average
  0.42, the four sandbox-agent scores, and every natural aggregation
  (means, median, combined means, implied L1/L2 weighting) that might
  produce the headline 0.72;
* the stated energy scales -- sonoluminescence 20,000 K converted to
  kT in eV, the eV-vs-MeV nuclear-barrier ratio, and the generic
  resonance relation E = h*f evaluated at the README's own 1 eV /
  1 MeV scale endpoints (the README states no specific frequency,
  wavelength, field strength, or node spacing, so no device-specific
  resonance can be recomputed);
* the "12 orders of magnitude" scaling gap, checked against explicit
  nanoscale-to-macroscopic endpoints;
* counts and cross-file agreement: 5 clusters, 8 anchors, 3
  extensions, 4 sandbox agents, 5 risks, 5 recommended experiments,
  dates, model sizes, and the Files-in-This-Package table.

What this does NOT show
-----------------------
Anything about whether resonance-guided atomic assembly works.  The
anchor scores (0.82-0.98), extension scores, and sandbox scores are
curator/agent judgements with no derivation, weights, or raw data in
either file; only their arithmetic is testable here.  Whether acoustic
tweezers, optical lattices, NMR, DNA origami, sonoluminescence,
magnonics, or phonon-spin coupling do what the Key Proof column says,
and whether the cited years/Nobel attributions are correct, needs the
external literature -- none of it is in the repo.  The unified
three-field assembly, nuclear rearrangement, and bulk-coupling claims
would need laboratory data the README itself says does not exist yet
("No three-field demo yet", "Zero experimental support").
"""

import json
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first: this file in <repo>/tests/, README in <repo>/docs/,
# canonical entry in <repo>/data/entries/.  Sandbox fallback: fetched
# copies under ../sources/phys-007/ with the same repo-relative paths.
_CANDIDATE_ROOTS = [_HERE.parent, _HERE.parent / "sources" / "phys-007"]
README_REL = Path("docs") / "C9-2026-PHYS-007_README.md"
ENTRY_REL = Path("data") / "entries" / "C9-2026-PHYS-007.json"


def load_source(rel):
    for root in _CANDIDATE_ROOTS:
        path = root / rel
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "%s not found under: %s"
        % (rel, ", ".join(str(r) for r in _CANDIDATE_ROOTS)))


def table_scores(section_text):
    """Scores from a markdown table section, in row order."""
    return [float(m) for m in
            re.findall(r"\| (?:\*\*)?(0\.\d\d)(?:\*\*)? \|", section_text)]


class TestPhys007Readme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_REL)
        cls.entry = json.loads(load_source(ENTRY_REL))
        cls.l1_section = cls.readme.split("## Empirical Anchors")[1] \
                                   .split("## Speculative")[0]
        cls.l2_section = cls.readme.split("## Speculative Extensions")[1] \
                                   .split("## Sandbox Results")[0]
        cls.sandbox_section = cls.readme.split("## Sandbox Results")[1] \
                                        .split("## Live Sandbox")[0]

    # -- headline / identity -------------------------------------------

    def test_headline_fields_match_entry(self):
        self.assertIn("**Assembly Index Score:** 0.72", self.readme)
        self.assertEqual(self.entry["assembly_index_score"], 0.72)
        self.assertIn("**Layer:** L1/L2 (Composite)", self.readme)
        self.assertEqual(self.entry["layer_assignment"], "L1/L2")
        self.assertIn("**Sandbox Verdict:** PASS", self.readme)
        self.assertEqual(
            self.entry["sandbox_test_results"]["pass_fail"], "PASS")
        self.assertIn("C9-COLLECTION-2026-0813-PHYSICS", self.readme)
        self.assertEqual(self.entry["collection"],
                         "C9-COLLECTION-2026-0813-PHYSICS")
        # Collection suffix 0813 = entry date 2026-08-13.
        self.assertEqual(self.entry["date_created"], "2026-08-13")
        self.assertEqual(self.entry["date_audited"], "2026-08-13")
        self.assertIn("2026-08-13T17:30:00Z", self.readme)
        self.assertIn("Cloud-9 Assembly Framework v2026.08.13", self.readme)

    def test_clusters(self):
        self.assertEqual(self.entry["clusters"], [1, 3, 5, 6, 7])
        self.assertEqual(len(self.entry["clusters"]), 5)
        for n in (1, 3, 5, 6, 7):
            self.assertIn("%d (" % n, self.readme)
        # FLAG (name mismatch): README cluster 3 is "Quantum
        # Information"; the canonical entry calls it "Quantum
        # Information & Complexity".  The other four names agree.
        self.assertIn("3 (Quantum Information)", self.readme)
        self.assertEqual(self.entry["cluster_names"]["3"],
                         "Quantum Information & Complexity")
        for n in ("1", "5", "6", "7"):
            self.assertIn("(%s)" % self.entry["cluster_names"][n],
                          self.readme)

    # -- score arithmetic ----------------------------------------------

    def test_l1_anchor_scores_and_average(self):
        scores = table_scores(self.l1_section)
        self.assertEqual(scores,
                         [0.95, 0.98, 0.97, 0.94, 0.85, 0.82, 0.87, 0.82])
        self.assertEqual(len(scores), 8)
        json_scores = [a["score"] for a in
                       self.entry["empirical_anchors"].values()]
        self.assertEqual(scores, json_scores)
        # Stated average reproduces exactly: sum 7.20 / 8 = 0.90.
        self.assertAlmostEqual(sum(scores), 7.20, places=9)
        self.assertAlmostEqual(sum(scores) / len(scores), 0.90, places=9)
        self.assertIn("**Average L1 Score:** 0.90", self.readme)
        # FLAG (composition): the eighth "L1" anchor, Phonon-Spin
        # Coupling, is EMERGING (L1/L2), not PROVEN (L1) like the other
        # seven.  Excluding it, the mean is 6.38/7 = 0.9114 -> 0.91,
        # so the printed 0.90 depends on counting the emerging anchor.
        self.assertIn("EMERGING (L1/L2)", self.l1_section)
        self.assertEqual(self.l1_section.count("PROVEN (L1)"), 7)
        self.assertAlmostEqual((sum(scores) - 0.82) / 7, 0.911429, places=6)

    def test_l2_extension_scores_and_average(self):
        scores = table_scores(self.l2_section)
        self.assertEqual(scores, [0.64, 0.35, 0.28])
        json_scores = [e["score"] for e in
                       self.entry["speculative_extensions"].values()]
        self.assertEqual(scores, json_scores)
        # 1.27/3 = 0.42333..., printed 0.42 -- correct rounding.
        self.assertAlmostEqual(sum(scores), 1.27, places=9)
        self.assertAlmostEqual(sum(scores) / 3, 0.423333, places=6)
        self.assertEqual(round(sum(scores) / 3, 2), 0.42)
        self.assertIn("**Average L2 Score:** 0.42", self.readme)
        # FLAG (composition): two of the three extensions are
        # "Quarantined as L3 risk" yet both are counted in the L2
        # average.  The only non-quarantined extension scores 0.64,
        # so the 0.42 average is mostly quarantined material.
        self.assertEqual(self.l2_section.count("Quarantined as L3 risk"), 2)
        self.assertAlmostEqual(scores[0], 0.64, places=9)

    def test_headline_score_aggregation(self):
        l1 = table_scores(self.l1_section)
        l2 = table_scores(self.l2_section)
        sandbox = table_scores(self.sandbox_section)
        self.assertEqual(sandbox, [0.78, 0.62, 0.71, 0.72])
        # FLAG (headline provenance): no stated formula produces 0.72.
        # Sandbox mean is 2.83/4 = 0.7075 -> 0.71, not 0.72.  The
        # headline equals the SYNTHESIZER's individual score exactly
        # (and, coincidentally, the sandbox median 0.715 rounded
        # half-up).  Per the entry, 0.72 is the "Manual simulation"
        # authoritative result -- a judgement, not an aggregate.
        self.assertAlmostEqual(sum(sandbox), 2.83, places=9)
        self.assertAlmostEqual(sum(sandbox) / 4, 0.7075, places=9)
        self.assertEqual(round(sum(sandbox) / 4, 2), 0.71)
        ordered = sorted(sandbox)
        self.assertAlmostEqual((ordered[1] + ordered[2]) / 2, 0.715,
                               places=9)
        self.assertEqual(sandbox[3], 0.72)  # SYNTHESIZER row
        self.assertIn("Manual simulation",
                      self.entry["sandbox_test_results"]
                                ["authoritative_result"])
        self.assertIn("Score 0.72",
                      self.entry["sandbox_test_results"]
                                ["authoritative_result"])
        # Other natural aggregates also miss 0.72: all 11 anchor/
        # extension scores mean exactly 0.77; mean of the two layer
        # averages is 0.6617.  A weighted L1/L2 blend hits 0.72 only
        # at an unstated L1 weight of ~0.622.
        self.assertAlmostEqual((sum(l1) + sum(l2)) / 11, 0.77, places=9)
        self.assertAlmostEqual((0.90 + sum(l2) / 3) / 2, 0.661667, places=6)
        weight = (0.72 - sum(l2) / 3) / (0.90 - sum(l2) / 3)
        self.assertAlmostEqual(weight, 0.622378, places=6)
        self.assertNotIn("weight", self.readme.lower())

    def test_sandbox_verdicts_and_consensus_wording(self):
        self.assertEqual(
            self.entry["sandbox_test_results"]["debate_participants"],
            ["ADVOCATE", "SKEPTIC", "EVIDENCE", "SYNTHESIZER"])
        # FLAG (unverifiable scores): the four agent scores exist only
        # in the README; the canonical entry records participants and
        # PASS but no per-agent scores, so 0.78/0.62/0.71/0.72 cannot
        # be cross-checked against the entry.
        self.assertNotIn("0.78", json.dumps(self.entry))
        self.assertNotIn("0.62", json.dumps(self.entry))
        # Three PASS + one CONDITIONAL PASS; the consensus line names
        # only ADVOCATE + EVIDENCE as agreeing and omits SYNTHESIZER,
        # whose PASS is the headline verdict.  Asserted as printed.
        self.assertEqual(self.sandbox_section.count("PASS"), 4)
        self.assertEqual(self.sandbox_section.count("CONDITIONAL PASS"), 1)
        self.assertIn("ADVOCATE + EVIDENCE agree", self.readme)
        # SKEPTIC is lowest, ADVOCATE highest; spread 0.16.
        sandbox = table_scores(self.sandbox_section)
        self.assertAlmostEqual(max(sandbox) - min(sandbox), 0.16, places=9)
        self.assertEqual(sandbox.index(min(sandbox)), 1)  # SKEPTIC

    # -- stated physics scales ------------------------------------------

    def test_sonoluminescence_temperature_scale(self):
        self.assertIn("20,000 K", self.readme)
        self.assertIn("20,000 K",
                      self.entry["empirical_anchors"]
                                ["sonoluminescence_sbsl"]["description"])
        # kT at 20,000 K = 1.72 eV: chemical-rearrangement scale, and
        # ~5.8e5 times below a 1 MeV nuclear barrier -- consistent
        # with the README's own quarantine of nuclear claims.  (The
        # 20,000 K figure itself is literature-reported, Suslick 2005
        # per the table; it cannot be recomputed from the repo.)
        k_ev_per_k = 8.617333262e-5
        kt_ev = k_ev_per_k * 20000
        self.assertAlmostEqual(kt_ev, 1.723467, places=6)
        self.assertAlmostEqual(1e6 / kt_ev, 580226, delta=1)

    def test_ev_vs_mev_barrier_ratio(self):
        self.assertIn("Nuclear barriers ~MeV vs resonance ~eV", self.readme)
        self.assertIn("bridges eV-scale resonance to MeV-scale",
                      self.readme)
        # The stated gap is a factor 10^6 (six orders of magnitude).
        self.assertEqual(1e6 / 1.0, 10 ** 6)
        # Generic resonance relation E = h*f at the README's scale
        # endpoints (no specific frequency is stated anywhere):
        # 1 eV <-> 2.418e14 Hz, lambda 1.240 um; 1 MeV is 10^6 higher.
        h_ev_s = 4.135667696e-15
        c = 299792458.0
        f_1ev = 1.0 / h_ev_s
        self.assertAlmostEqual(f_1ev, 2.417989e14, delta=1e8)
        self.assertAlmostEqual(c / f_1ev * 1e6, 1.239842, places=6)
        self.assertAlmostEqual((1e6 / h_ev_s) / f_1ev, 1e6, places=3)
        # Standing-wave node spacing lambda/2 at 1 eV would be
        # 0.620 um -- illustrative only; README gives no wavelength.
        self.assertAlmostEqual(c / f_1ev * 1e6 / 2, 0.619921, places=6)

    def test_scaling_gap_orders_of_magnitude(self):
        self.assertIn("12 orders of magnitude between nanoscale assembly "
                      "and macroscopic objects", self.readme)
        # FLAG (undefined endpoints): 1 nm -> 1 mm is 6 orders,
        # 1 nm -> 1 m is 9, 1 nm -> 1 km is 12.  The printed 12
        # holds only if "macroscopic" means kilometre scale (or the
        # start is picometre/atomic scale, 1e-12 m -> 1 m).  With
        # the usual nano-to-metre reading the true gap is 9.
        self.assertEqual(math.log10(1e-3 / 1e-9), 6.0)
        self.assertEqual(math.log10(1.0 / 1e-9), 9.0)
        self.assertEqual(math.log10(1e3 / 1e-9), 12.0)
        self.assertEqual(math.log10(1.0 / 1e-12), 12.0)

    def test_no_specific_resonance_parameters_stated(self):
        # FLAG (nothing device-specific to recompute): no frequency,
        # wavelength, field strength, trap depth, or positioning
        # precision number appears in either file -- the only
        # physical quantities are 20,000 K, ~eV, ~MeV, and E=mc^2.
        for token in ("Hz", " nm", "µm", "tesla", "watt"):
            self.assertNotIn(token, self.readme)
        self.assertIn("E=mc", self.readme)
        # E = mc^2 unit check: 1 kg <-> 8.988e16 J.
        self.assertAlmostEqual(299792458.0 ** 2, 8.987552e16, delta=1e10)

    def test_anchor_citation_years_transcribed(self):
        # Years as printed; correctness vs the literature is external.
        for cite in ("Marzo 2015", "Ashkin 1986", "Purcell 1946",
                     "Rothemund 2006", "Suslick 2005", "Golter 2016"):
            self.assertIn(cite, self.readme)
        self.assertIn("Nobel 2018", self.readme)
        self.assertIn("Nobel 2003", self.readme)
        # FLAG (attribution ambiguity, internal): each Nobel year sits
        # decades after the parenthesised citation year on the same
        # row (2018-1986=32, 2003-1946=57), so the row does not say
        # the cited work won that Nobel; the entry's reference lists
        # (Bloch et al. 2008; Lauterbur & Mansfield 2003) are what
        # actually sit near the Nobel years.  Asserted as printed.
        self.assertEqual(2018 - 1986, 32)
        self.assertEqual(2003 - 1946, 57)
        anchors = self.entry["empirical_anchors"]
        self.assertIn("Nobel Prize 2018",
                      anchors["optical_tweezers_and_lattices"]
                             ["key_references"])
        self.assertIn("Lauterbur & Mansfield (2003)",
                      anchors["nuclear_magnetic_resonance_nmr"]
                             ["key_references"])

    # -- structure / package --------------------------------------------

    def test_counts_risks_and_experiments(self):
        risks = self.readme.split("### Key Risks Identified")[1] \
                           .split("### Recommended")[0]
        experiments = self.readme.split("### Recommended Next "
                                        "Experiments")[1] \
                                 .split("## Live Sandbox")[0]
        self.assertEqual(len(re.findall(r"^\d\. ", risks, re.M)), 5)
        self.assertEqual(len(re.findall(r"^\d\. ", experiments, re.M)), 5)
        # "No three-field demo yet": acoustic + EM + spin = 3 fields,
        # and experiment 1 lists acoustic + optical + RF = 3 again;
        # experiment 2 is explicitly dual-field (2).
        self.assertIn("acoustic + EM + spin", self.readme)
        self.assertIn("acoustic levitation + optical trapping + RF",
                      self.readme)
        self.assertIn("dual-field (acoustic + optical)", self.readme)

    def test_live_sandbox_notes(self):
        self.assertIn("nemotron-lite:latest (1.2B)", self.readme)
        self.assertIn("nemotron:latest (8B)", self.readme)
        self.assertAlmostEqual(8 / 1.2, 6.666667, places=6)
        self.assertIn("FAILED", self.readme)
        self.assertIn("Manual simulation by C9 Hypothesis Debate "
                      "Module v1.2", self.readme)
        # FLAG (model mismatch): README lists two models tested
        # (1.2B and 8B); the canonical entry records only
        # nemotron-lite:latest and blames the 1.2B model alone.
        results = self.entry["sandbox_test_results"]
        self.assertEqual(results["live_sandbox_model"],
                         "nemotron-lite:latest")
        self.assertNotIn("8B", json.dumps(results))
        self.assertIn("FAILED", results["live_sandbox_status"])

    def test_files_package_table(self):
        files = self.readme.split("## Files in This Package")[1]
        names = re.findall(r"`([^`]+)`", files)
        self.assertEqual(names, ["C9-2026-PHYS-007.json",
                                 "C9-2026-PHYS-007_SANDBOX_REPORT.json",
                                 "C9-2026-PHYS-007_BUS_MESSAGE.jsonl"])
        # FLAG (missing package files): a repo code search for the
        # SANDBOX_REPORT and BUS_MESSAGE filenames returns only this
        # README mentioning them -- neither file exists in the repo,
        # so the "Full 4-agent debate transcript" cannot be checked.
        # The canonical JSON does exist, but at data/entries/, not
        # beside the README in docs/; the table gives no paths.
        self.assertEqual(ENTRY_REL.as_posix(),
                         "data/entries/C9-2026-PHYS-007.json")
        self.assertNotIn("data/entries", self.readme)
        self.assertNotIn("docs/", self.readme)


if __name__ == "__main__":
    unittest.main()
