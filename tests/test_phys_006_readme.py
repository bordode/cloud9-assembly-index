"""Worked experiment for docs/README_C9-2026-PHYS-006.md.

What this computes
------------------
Checks the quantitative claims in the 2026 Dirac Medal README (headline
Assembly Index Score 0.89, Layer 1, confidence 0.91, sandbox 4/4 PASS)
against its canonical entry data/entries/C9-2026-PHYS-006.json and the
debate transcript data/entries/C9-2026-PHYS-006_debate.json, read
repo-layout first (../docs/..., ../data/entries/... relative to this
test file, i.e. tests/ at the repo root) with fallback to the fetched
copies under ../sources/phys-006/ preserving repo-relative names:

* score arithmetic -- ADVOCATE 0.94 / SKEPTIC 0.72 reconciled by the
  SYNTHESIZER to 0.89 (mean, confidence-weighted mean, and the implied
  ADVOCATE weight), the confidence figures 0.97 / 0.81 / 0.91, and the
  eight cluster weights (sum, mean, top three) versus the headline;
* cross-file agreement of every number the three files share (cluster
  weights vs cross-cluster relevances vs debate recommendations,
  citation-count estimates, prior-award counts, dates, counts of
  laureates / clusters / tests / agents / open questions / tags);
* worked reimplementations of the named models, since the README
  states no equations or parameters of its own: Dhar's Abelian
  sandpile (stabilisation, Abelian order-independence, boundary
  dissipation accounting, sandpile-group order via the Matrix-Tree
  determinant, and a seeded driven-avalanche run), Derrida's Random
  Energy Model (exact enumeration at N=14, ground-state energy and
  free energy versus the analytic freezing scale), and a Hopfield
  network of the kind Sompolinsky analysed (energy-monotone retrieval
  from a 20%-corrupted pattern).  These use textbook definitions, not
  inputs from the README, and are labelled as such.

What this does NOT show
-----------------------
Whether the 2026 Dirac Medal was in fact awarded to these four people,
or whether "statistical mechanics as universal grammar" is a sound
meta-pattern: the ICTP press release, the laureates' publication and
citation records, and the medal's history are external data, none of
it in the repo.  The scores (0.89, cluster weights, agent proposals)
are curator/agent judgements with no derivation in any of the three
files; only their arithmetic and mutual consistency are testable here.
The memristor-crossbar "next experiment" has no array size, threshold,
voltage, or target statistic stated anywhere, so nothing about it can
be recomputed -- the sandpile simulation below is a software analogue
of Dhar's update rule only, not evidence about memristors, neuronal
avalanches, or self-organized criticality in cortex.
"""

import json
import math
import random
import re
import statistics
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
# Repo layout first: this file in <repo>/tests/, README in <repo>/docs/,
# canonical entry + debate in <repo>/data/entries/.  Sandbox fallback:
# fetched copies under ../sources/phys-006/ with the same repo-relative
# paths.
_CANDIDATE_ROOTS = [_HERE.parent, _HERE.parent / "sources" / "phys-006"]
README_REL = Path("docs") / "README_C9-2026-PHYS-006.md"
ENTRY_REL = Path("data") / "entries" / "C9-2026-PHYS-006.json"
DEBATE_REL = Path("data") / "entries" / "C9-2026-PHYS-006_debate.json"


def load_source(rel):
    for root in _CANDIDATE_ROOTS:
        path = root / rel
        if path.is_file():
            return path.read_text(encoding="utf-8-sig")
    raise FileNotFoundError(
        "%s not found under: %s"
        % (rel, ", ".join(str(r) for r in _CANDIDATE_ROOTS)))


# ----------------------------------------------------------------------
# Textbook model reimplementations (README states no equations/inputs)
# ----------------------------------------------------------------------

def stabilise(grid):
    """Abelian sandpile: a site with >=4 grains topples one to each of
    its 4 neighbours; grains leaving the grid are counted as lost.
    Returns (stable grid, grains lost, total topplings)."""
    n = len(grid)
    g = [row[:] for row in grid]
    lost = topplings = 0
    while True:
        unstable = [(r, c) for r in range(n) for c in range(n)
                    if g[r][c] >= 4]
        if not unstable:
            return g, lost, topplings
        for r, c in unstable:
            k, g[r][c] = divmod(g[r][c], 4)
            topplings += k
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < n:
                    g[rr][cc] += k
                else:
                    lost += k


def sandpile_group_order(n):
    """Order of the sandpile (critical) group of the n x n grid with a
    sink: det of the Laplacian (diag 4, -1 per in-grid neighbour), by
    exact integer Bareiss elimination (Matrix-Tree theorem)."""
    size = n * n
    lap = [[0] * size for _ in range(size)]
    for r in range(n):
        for c in range(n):
            i = r * n + c
            lap[i][i] = 4
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < n:
                    lap[i][rr * n + cc] = -1
    sign, prev = 1, 1
    for k in range(size - 1):
        if lap[k][k] == 0:
            for i in range(k + 1, size):
                if lap[i][k] != 0:
                    lap[k], lap[i] = lap[i], lap[k]
                    sign = -sign
                    break
        for i in range(k + 1, size):
            for j in range(k + 1, size):
                lap[i][j] = (lap[i][j] * lap[k][k]
                             - lap[i][k] * lap[k][j]) // prev
        prev = lap[k][k]
    return sign * lap[size - 1][size - 1]


class TestPhys006Readme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load_source(README_REL)
        cls.entry = json.loads(load_source(ENTRY_REL))
        cls.debate = json.loads(load_source(DEBATE_REL))
        cls.agents = cls.debate["agents"]

    # -- headline / identity -------------------------------------------

    def test_headline_fields_match_entry_and_debate(self):
        self.assertIn("**Entry ID:** C9-2026-PHYS-006", self.readme)
        self.assertEqual(self.entry["entry_id"], "C9-2026-PHYS-006")
        self.assertEqual(self.debate["target_entry"], "C9-2026-PHYS-006")
        self.assertIn("**Assembly Index Score:** 0.89", self.readme)
        self.assertEqual(self.entry["assembly_index_score"], 0.89)
        self.assertEqual(self.agents["SYNTHESIZER"]["final_score"], 0.89)
        self.assertIn("**Layer:** 1 (Established Physics)", self.readme)
        self.assertEqual(self.entry["layer"], 1)
        self.assertEqual(self.agents["SYNTHESIZER"]["final_layer"], 1)
        self.assertIn("**Confidence:** 0.91", self.readme)
        self.assertEqual(self.agents["SYNTHESIZER"]["confidence"], 0.91)
        # FLAG (confidence provenance): 0.91 appears only as the
        # SYNTHESIZER's own confidence; the canonical entry has no
        # confidence field at all, so the README headline confidence
        # cannot be cross-checked against the entry.
        self.assertNotIn("confidence", self.entry)
        self.assertIn("**Sandbox:** 4/4 PASS", self.readme)
        self.assertEqual(self.entry["sandbox_test"]["overall"], "4/4 PASS")
        self.assertEqual(self.entry["sandbox_test"]["status"], "PASSED")

    def test_dates_collection_and_source(self):
        self.assertIn("ICTP Official Press Release, 2026-08-08",
                      self.readme)
        self.assertEqual(self.entry["date_source"], "2026-08-08")
        self.assertEqual(self.entry["date_created"],
                         "2026-08-09T12:22:00-07:00")
        self.assertEqual(self.debate["timestamp"],
                         self.entry["date_created"])
        self.assertEqual(self.entry["audit_metadata"]["debate_date"],
                         self.entry["date_created"])
        # Entry created 1 day after the source release; collection
        # suffix 0809 and framework version track the creation date,
        # not the source date.
        self.assertEqual(9 - 8, 1)
        self.assertIn("C9-COLLECTION-2026-0809-WEEKLYSCIENCE", self.readme)
        self.assertEqual(self.entry["collection"],
                         "C9-COLLECTION-2026-0809-WEEKLYSCIENCE")
        self.assertIn("Generated by Cloud-9 Assembly Framework "
                      "v2026.08.09", self.readme)
        self.assertEqual(self.debate["session_id"],
                         "DEBATE-C9-2026-PHYS-006-20260809")
        url = "https://www.ictp.it/news/2026/8/" \
              "ictp-announces-2026-dirac-medal-recipients"
        self.assertIn(url, self.readme)
        self.assertEqual(self.entry["source_url"], url)

    def test_laureates(self):
        names = [laureate["name"] for laureate in self.entry["laureates"]]
        self.assertEqual(names, ["Bernard Derrida", "Deepak Dhar",
                                 "Marc Mézard", "Haim Sompolinsky"])
        self.assertEqual(len(names), 4)
        self.assertIn("recognizing four physicists", self.readme)
        for name in ("Bernard Derrida", "Deepak Dhar", "Haim Sompolinsky"):
            self.assertIn(name, self.readme)
        # FLAG (encoding corruption): the README as stored in the repo
        # is mojibake -- "Marc MÃ©zard" for Mézard, U+00E2 U+0080 U+0094 for em dashes,
        # U+00E2 U+0086 U+0092 for the arrow -- while both JSON files carry the
        # correct UTF-8.  Asserted as stored, not as intended.
        self.assertNotIn("Marc Mézard", self.readme)
        self.assertIn("Marc MÃ©zard", self.readme)
        self.assertIn("\u00e2\u0080\u0094", self.readme)  # mojibake em dash
        self.assertIn("Mézard", json.dumps(self.entry, ensure_ascii=False))
        # FLAG (ordering): README and entry list Derrida first, but the
        # entry title leads with Dhar.
        self.assertTrue(self.entry["title"].endswith(
            "Dhar, Derrida, Mézard, Sompolinsky"))
        self.assertLess(self.readme.index("Bernard Derrida"),
                        self.readme.index("Deepak Dhar"))
        # Only Dhar gets a country tag in the README laureate list.
        self.assertIn("self-organized criticality (India)", self.readme)
        self.assertEqual(self.readme.count("(India)"), 1)

    # -- score arithmetic ----------------------------------------------

    def test_debate_score_reconciliation(self):
        advocate = self.agents["ADVOCATE"]
        skeptic = self.agents["SKEPTIC"]
        synth = self.agents["SYNTHESIZER"]
        self.assertEqual(advocate["proposed_score"], 0.94)
        self.assertEqual(skeptic["proposed_score"], 0.72)
        self.assertIn("SYNTHESIZER reconciled ADVOCATE (0.94) and "
                      "SKEPTIC (0.72) to final score 0.89", self.readme)
        # FLAG (no stated formula reproduces 0.89): the plain mean of
        # 0.94 and 0.72 is 0.83; the confidence-weighted mean
        # (0.97 / 0.81) is 0.8399.  Reaching 0.89 needs an unstated
        # ADVOCATE weight of 0.7727 -- the "reconciliation" is a
        # judgement sitting 0.06 above the midpoint, 0.05 below the
        # ADVOCATE and 0.17 above the SKEPTIC.
        self.assertAlmostEqual((0.94 + 0.72) / 2, 0.83, places=9)
        weighted = (0.94 * 0.97 + 0.72 * 0.81) / (0.97 + 0.81)
        self.assertAlmostEqual(weighted, 0.839888, places=6)
        self.assertAlmostEqual((0.89 - 0.72) / (0.94 - 0.72),
                               0.772727, places=6)
        self.assertAlmostEqual(0.89 - 0.83, 0.06, places=9)
        self.assertAlmostEqual(0.94 - 0.89, 0.05, places=9)
        self.assertAlmostEqual(0.89 - 0.72, 0.17, places=9)
        # Coincidence worth not mistaking for a derivation: the mean
        # of the two confidences is exactly the final score, 0.89,
        # while the stated final confidence is 0.91 -- which is
        # neither that mean nor the confidence-weighted score above.
        self.assertAlmostEqual((0.97 + 0.81) / 2, 0.89, places=9)
        self.assertEqual(synth["confidence"], 0.91)
        # Only two of the four agents proposed a score at all;
        # EVIDENCE has findings, no score/layer/confidence.
        self.assertNotIn("proposed_score", self.agents["EVIDENCE"])
        self.assertNotIn("confidence", self.agents["EVIDENCE"])
        self.assertEqual(advocate["proposed_layer"], 1)
        # FLAG (dissent not in README): SKEPTIC proposed Layer 2; the
        # README reports Layer 1 with no mention of the dissent.
        self.assertEqual(skeptic["proposed_layer"], 2)
        self.assertNotIn("Layer 2", self.readme)

    def test_cluster_weights_arithmetic(self):
        weights = [c["weight"] for c in self.entry["clusters"]]
        self.assertEqual(weights,
                         [0.35, 0.2, 0.7, 0.95, 0.25, 0.82, 0.4, 0.6])
        self.assertEqual(len(weights), 8)
        # Weights are relevances, not a distribution: they sum to
        # 4.27 (mean 0.53375), so no normalisation yields 0.89 either
        # (top-three share 2.47/4.27 = 0.5785).
        self.assertAlmostEqual(sum(weights), 4.27, places=9)
        self.assertAlmostEqual(sum(weights) / 8, 0.53375, places=9)
        self.assertAlmostEqual(2.47 / 4.27, 0.578454, places=6)
        # README primary clusters are the top three weights, in
        # descending order; their mean 0.8233 is not the headline.
        self.assertIn("C4 (Complexity Science, 0.95), "
                      "C6 (Neuromorphic, 0.82), "
                      "C3 (Quantum Info, 0.70)", self.readme)
        self.assertEqual(sorted(weights, reverse=True)[:3],
                         [0.95, 0.82, 0.7])
        self.assertAlmostEqual((0.95 + 0.82 + 0.70) / 3,
                               0.823333, places=6)
        # All eight weights lie in [0, 1] and C4 is the unique maximum.
        self.assertTrue(all(0.0 <= w <= 1.0 for w in weights))
        self.assertEqual(weights.index(max(weights)), 3)

    def test_cluster_weight_vs_relevance_mismatches(self):
        weights = {c["cluster"]: c["weight"]
                   for c in self.entry["clusters"]}
        mappings = self.entry["cross_cluster_mappings"]
        recommended = self.agents["SYNTHESIZER"]["cluster_recommendations"]
        self.assertEqual(len(mappings), 8)
        self.assertEqual(len(recommended), 8)
        # Debate recommendations reproduce the cluster weights exactly
        # (under slightly different key names for C3).
        self.assertEqual(sorted(recommended.values()),
                         sorted(weights.values()))
        # FLAG (two relevances disagree with the weights): in
        # cross_cluster_mappings, C6 relevance is 0.85, not the 0.82
        # used by the README, the weights list and the debate; C8
        # relevance is 0.75, not 0.60.  The other six agree.  Mapping
        # relevances therefore sum to 4.45, not 4.27.
        self.assertEqual(
            mappings["Cluster_6_Neuromorphic_Computing"]["relevance"],
            0.85)
        self.assertEqual(weights["C6_Neuromorphic_Computing"], 0.82)
        self.assertEqual(
            mappings["Cluster_8_Consciousness_Studies"]["relevance"],
            0.75)
        self.assertEqual(weights["C8_Consciousness_Studies"], 0.6)
        relevances = [m["relevance"] for m in mappings.values()]
        self.assertAlmostEqual(sum(relevances), 4.45, places=9)
        self.assertAlmostEqual(sum(relevances) - sum(weights.values()),
                               0.18, places=9)
        # FLAG (consequence): ranked by mapping relevance, the top
        # three would be C4 0.95, C6 0.85, C8 0.75 -- C8 would displace
        # the README's third primary cluster C3 (0.70).
        self.assertEqual(sorted(relevances, reverse=True)[:3],
                         [0.95, 0.85, 0.75])
        # FLAG (naming): C3 is "C3_Quantum_Information" in the weights
        # list but "Cluster_3_Quantum_Information_Complexity" in the
        # mappings and debate; README shortens it further to
        # "Quantum Info" and C6 to "Neuromorphic".
        self.assertIn("C3_Quantum_Information", weights)
        self.assertIn("Cluster_3_Quantum_Information_Complexity",
                      mappings)
        self.assertIn("Cluster_3_Quantum_Information_Complexity",
                      recommended)

    def test_sandbox_tests_vs_agents(self):
        tests = self.entry["sandbox_test"]["tests"]
        self.assertEqual([t["test_id"] for t in tests],
                         ["T1_SOURCE_VERIFICATION",
                          "T2_CITATION_INTEGRITY",
                          "T3_CROSS_DOMAIN_BRIDGE",
                          "T4_REPRODUCIBILITY"])
        self.assertEqual([t["result"] for t in tests], ["PASS"] * 4)
        # The "4/4" counts these four checks.  It is a coincidence
        # that there are also four debate agents, and the README's
        # adjacent "All four agents participated" invites conflating
        # them: no agent has a PASS/FAIL verdict in the transcript,
        # and SKEPTIC in fact dissented on layer (see above).
        self.assertEqual(len(self.agents), 4)
        self.assertIn("All four agents participated", self.readme)
        for agent in self.agents.values():
            self.assertNotIn("result", agent)
            self.assertNotIn("pass_fail", agent)
        self.assertEqual(
            self.entry["audit_metadata"]["agents_participating"],
            ["ADVOCATE", "SKEPTIC", "EVIDENCE", "SYNTHESIZER"])
        self.assertEqual(list(self.agents),
                         ["ADVOCATE", "SKEPTIC", "EVIDENCE",
                          "SYNTHESIZER"])
        # Symmetric transcript: 6 arguments / findings / reasoning
        # points per agent, 4 SKEPTIC key risks, 6 EVIDENCE findings
        # of which exactly 2 are VERIFIED.
        self.assertEqual(len(self.agents["ADVOCATE"]["arguments"]), 6)
        self.assertEqual(len(self.agents["SKEPTIC"]["arguments"]), 6)
        self.assertEqual(len(self.agents["SKEPTIC"]["key_risks"]), 4)
        findings = self.agents["EVIDENCE"]["findings"]
        self.assertEqual(len(findings), 6)
        self.assertEqual([f["status"] for f in findings],
                         ["VERIFIED", "VERIFIED", "CONTROVERSIAL",
                          "EMERGING", "PARTIALLY TRUE", "TRUE"])
        self.assertEqual(
            len(self.agents["SYNTHESIZER"]["reasoning"]), 6)

    def test_citation_counts_and_prior_awards(self):
        estimates = self.agents["EVIDENCE"]["citation_count_estimates"]
        self.assertEqual(estimates, {"Dhar_sandpile": "~5000+",
                                     "Mézard_cavity_method": "~8000+",
                                     "Sompolinsky_neural_dynamics":
                                         "~12000+",
                                     "Derrida_REM": "~4000+"})
        lower_bounds = [int(re.search(r"(\d+)", v).group(1))
                        for v in estimates.values()]
        self.assertEqual(sum(lower_bounds), 29000)
        # FLAG (Sompolinsky count disagrees across files): entry test
        # T3 says "Sompolinsky's neural work cited in 8000+ papers",
        # the debate EVIDENCE estimate is ~12000+ -- a 4000-paper
        # (50%) discrepancy for the same body of work.  Dhar's 5000+
        # is consistent everywhere it appears.  (All counts are
        # external bibliometrics; none can be checked from the repo.)
        t3 = self.entry["sandbox_test"]["tests"][2]["details"]
        self.assertIn("Dhar's sandpile cited in 5000+ papers", t3)
        self.assertIn("Sompolinsky's neural work cited in 8000+ papers",
                      t3)
        self.assertEqual(12000 - 8000, 4000)
        self.assertIn("5000+ papers",
                      self.agents["ADVOCATE"]["arguments"][1])
        # FLAG (prior awards): ADVOCATE claims "All four laureates
        # have prior high-prestige awards", but the entry lists no
        # prior awards at all for Sompolinsky.  Counts: 2/3/2/0 = 7.
        counts = [len(laureate["prior_awards"])
                  for laureate in self.entry["laureates"]]
        self.assertEqual(counts, [2, 3, 2, 0])
        self.assertEqual(sum(counts), 7)
        self.assertIn("All four laureates have prior high-prestige "
                      "awards", self.agents["ADVOCATE"]["arguments"][4])
        # Boltzmann Medals: Derrida 2010, Dhar 2022 -- 12 years apart,
        # Dhar's 4 years before the 2026 Dirac Medal.
        awards = [a for laureate in self.entry["laureates"]
                  for a in laureate["prior_awards"]]
        self.assertIn("Boltzmann Medal 2010", awards)
        self.assertIn("Boltzmann Medal 2022", awards)
        self.assertEqual(2022 - 2010, 12)
        self.assertEqual(2026 - 2022, 4)

    def test_medal_history_arithmetic(self):
        t2 = self.entry["sandbox_test"]["tests"][1]["details"]
        self.assertIn("Dirac Medal established 1985", t2)
        self.assertIn("Stephen Hawking (1987)", t2)
        self.assertIn("Edward Witten (1985)", t2)
        self.assertIn("Juan Maldacena (2018)", t2)
        # FLAG (off by one): 2026 - 1985 = 41 years, but ADVOCATE
        # calls it a "40-year track record" and SYNTHESIZER a
        # "40-year-old filter" -- figures that fit 2025, not 2026.
        self.assertEqual(2026 - 1985, 41)
        self.assertIn("40-year track record",
                      self.agents["ADVOCATE"]["arguments"][0])
        self.assertIn("40-year-old filter",
                      self.agents["SYNTHESIZER"]["reasoning"][0])
        # Witten's medal year equals the establishment year; Hawking
        # 2 years later; Maldacena 33 years after establishment.
        self.assertEqual(1985 - 1985, 0)
        self.assertEqual(1987 - 1985, 2)
        self.assertEqual(2018 - 1985, 33)
        # EVIDENCE's "100+ laureates. 15+ went on to Nobel Prize or
        # Fields Medal" gives only lower bounds: even taking both at
        # face value the conversion rate is at most unbounded above
        # and, at the stated minima, 15/100 = 15% -- no exact rate is
        # derivable, and neither count is checkable from the repo.
        history = self.agents["EVIDENCE"]["findings"][0]["details"]
        self.assertIn("100+ laureates", history)
        self.assertIn("15+ went on to Nobel Prize or Fields Medal",
                      history)
        self.assertAlmostEqual(15 / 100, 0.15, places=9)
        # Sandpile timeline as stated: BTW 1987 -> Dhar exact solution
        # 1990 (3 years), 36 years before the 2026 medal.
        t4 = self.entry["sandbox_test"]["tests"][3]["details"]
        self.assertIn("Bak-Tang-Wiesenfeld 1987", t4)
        self.assertIn("Dhar 1990 exact solution", t4)
        self.assertEqual(1990 - 1987, 3)
        self.assertEqual(2026 - 1990, 36)

    # -- worked model reimplementations ---------------------------------
    # Textbook definitions; the README/entry/debate name the models
    # but state no equations, thresholds, or parameters.

    def test_sandpile_stabilisation_and_conservation(self):
        # 4 grains at the centre of a large grid: one toppling, one
        # grain to each neighbour, centre empty, nothing lost.
        grid = [[0] * 21 for _ in range(21)]
        grid[10][10] = 4
        stable, lost, topplings = stabilise(grid)
        self.assertEqual(topplings, 1)
        self.assertEqual(lost, 0)
        self.assertEqual(stable[10][10], 0)
        self.assertEqual([stable[9][10], stable[11][10],
                          stable[10][9], stable[10][11]], [1, 1, 1, 1])
        # 16 grains: 9 topplings, fourfold-symmetric stable pattern,
        # all 16 grains retained, max height 2.
        grid[10][10] = 16
        stable, lost, topplings = stabilise(grid)
        self.assertEqual((lost, topplings), (0, 9))
        self.assertEqual(sum(map(sum, stable)), 16)
        self.assertEqual([row[8:13] for row in stable[8:13]],
                         [[0, 0, 1, 0, 0],
                          [0, 2, 1, 2, 0],
                          [1, 1, 0, 1, 1],
                          [0, 2, 1, 2, 0],
                          [0, 0, 1, 0, 0]])
        # 100 grains: 225 topplings, still no boundary loss on 21x21,
        # every site stable (height <= 3).
        grid[10][10] = 100
        stable, lost, topplings = stabilise(grid)
        self.assertEqual((lost, topplings), (0, 225))
        self.assertEqual(sum(map(sum, stable)), 100)
        self.assertLessEqual(max(map(max, stable)), 3)
        # Boundary dissipation: 4 grains in a corner of a 3x3 grid
        # topple once, keep 2 grains in-grid, lose exactly 2 to sink.
        corner = [[0] * 3 for _ in range(3)]
        corner[0][0] = 4
        stable, lost, topplings = stabilise(corner)
        self.assertEqual((lost, topplings), (2, 1))
        self.assertEqual(stable, [[0, 1, 0], [1, 0, 0], [0, 0, 0]])
        self.assertEqual(sum(map(sum, stable)) + lost, 4)

    def test_sandpile_abelian_property(self):
        # The property Dhar's exact solution rests on: the stable
        # configuration is independent of the order in which grains
        # are added (and stabilised between additions).
        def add_in_order(additions):
            grid = [[0] * 9 for _ in range(9)]
            for r, c, n in additions:
                grid[r][c] += n
                grid, _, _ = stabilise(grid)
            return grid

        additions = [(4, 4, 50), (2, 6, 37), (6, 2, 23)]
        forward = add_in_order(additions)
        shuffled = add_in_order([additions[2], additions[0],
                                 additions[1]])
        self.assertEqual(forward, shuffled)
        # 110 grains added, 2 lost through the boundary, 108 remain.
        self.assertEqual(sum(map(sum, forward)), 108)
        self.assertLessEqual(max(map(max, forward)), 3)

    def test_sandpile_group_order(self):
        # Dhar: recurrent configurations form an Abelian group whose
        # order is the Laplacian determinant.  Exact values: 1x1 -> 4,
        # 2x2 -> 192, 3x3 -> 100352.
        self.assertEqual(sandpile_group_order(1), 4)
        self.assertEqual(sandpile_group_order(2), 192)
        self.assertEqual(sandpile_group_order(3), 100352)
        # The entry/debate invoke this "Abelian group structure"
        # (EVIDENCE finding 2, open question 1) without ever stating
        # a grid size or group order -- nothing numeric to reproduce.
        self.assertIn("Abelian group structure",
                      self.agents["EVIDENCE"]["findings"][1]["details"])
        self.assertNotIn("100352", json.dumps(self.entry))

    def test_sandpile_driven_avalanches(self):
        # Seeded slow drive on 31x31: add one grain at a uniform site,
        # stabilise, record avalanche size (topplings).  This is the
        # software analogue of the README's proposed memristor
        # experiment -- it shows the update rule's statistics, not
        # anything about memristor hardware.
        rng = random.Random(123)
        n, steps = 31, 4000
        grid = [[0] * n for _ in range(n)]
        sizes, lost = [], 0
        for _ in range(steps):
            r, c = rng.randrange(n), rng.randrange(n)
            grid[r][c] += 1
            topplings, stack = 0, [(r, c)]
            while stack:
                r, c = stack.pop()
                while grid[r][c] >= 4:
                    grid[r][c] -= 4
                    topplings += 1
                    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        rr, cc = r + dr, c + dc
                        if 0 <= rr < n and 0 <= cc < n:
                            grid[rr][cc] += 1
                            if grid[rr][cc] == 4:
                                stack.append((rr, cc))
                        else:
                            lost += 1
            sizes.append(topplings)
        # Exact accounting: every added grain is in the grid or lost.
        self.assertEqual(sum(map(sum, grid)) + lost, steps)
        self.assertEqual((sum(map(sum, grid)), lost), (1979, 2021))
        # Broad avalanche distribution: most additions do nothing,
        # yet the largest avalanche topples 1481 times; variance
        # (7388.8) dwarfs the mean (18.95).  No power-law exponent is
        # asserted -- 4000 additions on 31x31 cannot pin one down,
        # which is exactly the finite-size caveat the debate raises.
        self.assertAlmostEqual(statistics.mean(sizes), 18.9525,
                               places=4)
        self.assertEqual(max(sizes), 1481)
        self.assertAlmostEqual(sizes.count(0) / steps, 0.7215,
                               places=4)
        self.assertAlmostEqual(statistics.pvariance(sizes),
                               7388.83474375, places=4)
        self.assertGreater(statistics.pvariance(sizes),
                           100 * statistics.mean(sizes))
        self.assertEqual(sum(1 for s in sizes if s > 100), 194)
        # Mean height 2.059, approaching the known infinite-grid
        # stationary value ~2.125 from below (finite-size effect).
        self.assertAlmostEqual(sum(map(sum, grid)) / (n * n),
                               2.059313, places=6)
        self.assertLess(sum(map(sum, grid)) / (n * n), 2.125)

    def test_random_energy_model(self):
        # Derrida's REM, textbook convention: 2^N independent Gaussian
        # energies, variance N/2.  Exact enumeration at N=14, seeded.
        rng = random.Random(42)
        n = 14
        energies = [rng.gauss(0.0, math.sqrt(n / 2))
                    for _ in range(2 ** n)]
        self.assertEqual(len(energies), 16384)
        ground = min(energies)
        # Finite-N ground-state energy per spin -0.7441, above the
        # thermodynamic limit -sqrt(ln 2) = -0.8326 (finite-size
        # correction, not a contradiction).
        self.assertAlmostEqual(ground / n, -0.744075, places=6)
        self.assertAlmostEqual(-math.sqrt(math.log(2)), -0.832555,
                               places=6)
        self.assertGreater(ground / n, -math.sqrt(math.log(2)))
        # Freezing (entropy-crisis) inverse temperature for this
        # convention: beta_c = 2*sqrt(ln 2) = 1.6651.  Free energy
        # per spin rises monotonically toward the ground-state value
        # as beta grows past beta_c (the -T*S term shrinks).
        self.assertAlmostEqual(2 * math.sqrt(math.log(2)), 1.665109,
                               places=6)

        def free_energy_per_spin(beta):
            shifted = sum(math.exp(-beta * (e - ground))
                          for e in energies)
            return (ground - math.log(shifted) / beta) / n

        values = [free_energy_per_spin(b)
                  for b in (0.5, 1.0, 2.0, 5.0)]
        self.assertEqual(values, sorted(values))
        self.assertAlmostEqual(values[0], -1.510178, places=6)
        self.assertAlmostEqual(values[-1], -0.744238, places=6)
        self.assertAlmostEqual(values[-1], ground / n, delta=0.001)
        # The README/entry name the REM but state no N, variance, or
        # beta -- the numbers above test the model, not the README.
        self.assertIn("Random Energy Model", self.readme)
        self.assertNotIn("beta", self.readme.lower())

    def test_hopfield_retrieval(self):
        # Hopfield network (Sompolinsky's neural-circuit line):
        # 3 stored patterns on 60 units, Hebbian weights, asynchronous
        # updates.  Deterministic seed.
        rng = random.Random(7)
        n = 60
        patterns = [[rng.choice([-1, 1]) for _ in range(n)]
                    for _ in range(3)]
        weights = [[0.0 if i == j else
                    sum(p[i] * p[j] for p in patterns) / n
                    for j in range(n)] for i in range(n)]

        def energy(state):
            return -0.5 * sum(weights[i][j] * state[i] * state[j]
                              for i in range(n) for j in range(n))

        # Corrupt pattern 0 by flipping every 5th unit: 12 of 60 =
        # 20% flipped, overlap drops from 1.0 to exactly 0.6.
        state = patterns[0][:]
        for i in range(0, n, 5):
            state[i] = -state[i]
        overlap = sum(a * b for a, b in zip(state, patterns[0])) / n
        self.assertAlmostEqual(overlap, 0.6, places=9)
        energies = [energy(state)]
        self.assertAlmostEqual(energies[0], -9.633333, places=6)
        for _ in range(10):
            changed = False
            for i in range(n):
                field = sum(weights[i][j] * state[j] for j in range(n))
                new = 1 if field >= 0 else -1
                if new != state[i]:
                    state[i] = new
                    changed = True
                    energies.append(energy(state))
            if not changed:
                break
        # Perfect retrieval in 12 single-unit flips, energy strictly
        # non-increasing at every step, final energy -28.8333.
        self.assertEqual(state, patterns[0])
        self.assertAlmostEqual(
            sum(a * b for a, b in zip(state, patterns[0])) / n, 1.0,
            places=9)
        self.assertEqual(len(energies) - 1, 12)
        self.assertTrue(all(energies[i + 1] <= energies[i] + 1e-9
                            for i in range(len(energies) - 1)))
        self.assertAlmostEqual(energies[-1], -28.833333, places=6)
        # Capacity context the files never state: 3 patterns on 60
        # units is load 0.05, far below the ~0.138 retrieval limit,
        # so perfect retrieval here is the easy regime.
        self.assertAlmostEqual(3 / 60, 0.05, places=9)
        self.assertLess(3 / 60, 0.138)

    # -- structure / package --------------------------------------------

    def test_counts_and_integration(self):
        self.assertEqual(len(self.entry["open_questions"]), 4)
        self.assertEqual(len(self.entry["tags"]), 13)
        self.assertEqual(len(set(self.entry["tags"])), 13)
        related = ["C9-2026-QG-005", "C9-2026-NEURO-001",
                   "C9-2026-COSMO-002", "C9-2026-MATSCI-004"]
        self.assertEqual(self.entry["related_entries"], related)
        for entry_id in related:
            self.assertIn(entry_id, self.readme)
        # Meta-pattern machinery and domains, as listed: 4 tools,
        # 4 destination fields in the overview sentence.
        self.assertIn("(disordered systems, replica methods, cavity "
                      "equations, mean-field theory)", self.readme)
        self.assertIn("non-equilibrium systems, optimization, "
                      "neuroscience, and AI", self.readme)
        # Citation in the entry names equilibrium first, then the
        # same four extensions; abstract paraphrases it.
        self.assertIn("equilibrium statistical mechanics and for "
                      "extending its concepts and methods into "
                      "non-equilibrium statistical mechanics, "
                      "optimization problems, theoretical neuroscience, "
                      "and, finally, artificial intelligence",
                      self.entry["citation"])
        self.assertIn("Statistical Mechanics as Universal Grammar",
                      self.readme)
        self.assertIn("Statistical Mechanics as Universal Grammar",
                      self.entry["meta_pattern"])
        # Key risk and next experiment agree in substance across all
        # three files; the experiment targets Cluster 6 specifically.
        self.assertIn("memristor crossbar array", self.readme)
        self.assertIn("memristor crossbar array",
                      self.entry["next_experiment"])
        self.assertIn("memristor crossbar array",
                      self.agents["SYNTHESIZER"]["next_experiment"])
        self.assertIn("elevates Cluster 6 mapping from theoretical to "
                      "experimental", self.readme)
        # FLAG (no experiment parameters): no array size, threshold,
        # voltage, or target statistic for the memristor experiment
        # appears in any file -- the only digits near it are the
        # cluster number.  Nothing about it is recomputable as stated.
        for text in (self.readme, json.dumps(self.entry),
                     json.dumps(self.debate)):
            self.assertNotIn("voltage", text.lower())
            self.assertNotIn("crossbar array of", text.lower())

    def test_debate_module_metadata(self):
        self.assertEqual(self.debate["module"],
                         "C9 Hypothesis Debate Module v1.1")
        self.assertEqual(self.entry["audit_metadata"]
                         ["debate_module_version"], "v1.1")
        self.assertIn("Hypothesis Debate Module v1.1", self.readme)
        self.assertIn("phi3:mini@localhost:8080", self.readme)
        self.assertEqual(self.entry["audit_metadata"]["ollama_backend"],
                         "phi3:mini@localhost:8080")
        self.assertEqual(self.entry["audit_metadata"]["fallback"],
                         "Nemotron→Ollama")
        # FLAG (encoding again): the README's fallback arrow is the
        # mojibake (U+00E2 U+0086 U+0092), not the entry's "Nemotron\u2192Ollama".
        self.assertIn("Nemotron\u00e2\u0086\u0092Ollama fallback", self.readme)
        self.assertNotIn("Nemotron→Ollama", self.readme)

    def test_files_table_vs_repo_layout(self):
        files_section = self.readme.split("## Files")[1] \
                                   .split("## Quick Stats")[0]
        names = re.findall(r"`([^`]+)`", files_section)
        self.assertEqual(names, ["C9-2026-PHYS-006.json",
                                 "C9-2026-PHYS-006_debate.json",
                                 "README.md"])
        # FLAG (package layout does not match the repo): the table
        # implies all three files sit together, with this README as
        # "README.md".  In the repo (verified against the live docs/
        # and data/entries/ listings when this test was written) the
        # entry and debate JSON live in data/entries/, not beside the
        # README in docs/; this README is
        # docs/README_C9-2026-PHYS-006.md; and docs/README.md is a
        # different, much larger ecosystem document.  The table gives
        # no paths, so a reader following it literally finds neither
        # JSON beside the README.
        self.assertEqual(README_REL.as_posix(),
                         "docs/README_C9-2026-PHYS-006.md")
        self.assertEqual(ENTRY_REL.as_posix(),
                         "data/entries/C9-2026-PHYS-006.json")
        self.assertEqual(DEBATE_REL.as_posix(),
                         "data/entries/C9-2026-PHYS-006_debate.json")
        self.assertNotIn("data/entries", self.readme)
        self.assertNotIn("docs/", self.readme)
        self.assertIn("| `README.md` | This file |", self.readme)


if __name__ == "__main__":
    unittest.main()
