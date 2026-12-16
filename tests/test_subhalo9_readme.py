"""Worked experiment for research/collections/2026-09/entries/README_SUBHALO9.md.

What this computes
------------------
Checks the Subhalo 9 "AEGIS Harmonic Convergence" README against
its structured entry C9-2026-SUBHALO-009.json and the entries/
directory listing, all fetched from master 2026-12-16.  The
entries/ directory held exactly 7 files: this README (7100
bytes), its entry JSON (5170), the BIO-006 README+JSON, the
LING-006 and SNN-001 JSONs, and one PNG.  Files resolve
repo-layout first (parents[1] of tests/), then the sandbox
sources/subhalo9/ fallback.

Checked: header/JSON correspondence (entry ID, date, layer,
audit score, clusters); the live-metrics table against the
JSON; harmonic arithmetic (every stated multiple recomputed
from the 40 Hz base, primality of 19 vs compositeness of 22);
the top-5 table's ordering; recent-proposal cycles against the
total cycle count; the system-status table against the JSON;
and ID uniqueness across the four sibling entries in entries/.

What this does NOT show
-----------------------
Anything about AEGIS, gamma synchronisation, or prime harmonics.
The fitness function is defined nowhere in the README or JSON,
the explorer log and code are not in the repo (the JSON says
the program suite is "privately held and not yet published"),
and every number here is a transcription of a live Termux log
snapshot dated 2026-09-12.  These tests check that the
transcription is internally consistent, not that 40 Hz is
optimal for anything.  Note the search space's own floor is
40 Hz, so the "optimal fundamental" sits on the boundary of
what was ever tried -- the files cannot distinguish a true
optimum at 40 Hz from a preference for ever-lower frequencies
that the grid never sampled below 40.

Flags found (asserted at their true values below, not fudged):
  * SEARCH SPACE IS 25, NOT 26: multiples of 40 from 40 to
    1000 inclusive number 25, not the stated 26 (README and
    JSON agree on the wrong count).  26 would require 0 Hz or
    1040 Hz, both outside the stated range.
  * GENERATION vs MUTATIONS: "still mutating (Gen 12,018)"
    vs Total Mutations 12,015 -- off by 3, unexplained; the
    JSON carries no generation field to arbitrate.
  * CURRENT FITNESS vs LAST PROPOSAL: Current Fitness 64.06
    (JSON 64.0625) while the last proposal, at the final
    cycle 76089, scored 82.67.  What "current" averages or
    lags is never defined.
  * "RUNNER-UP" DISAGREES WITH TOP-5: the JSON names 760 Hz
    (96.81) runner-up, but the README's own rank 2 is 40 Hz
    at 97.37.  760 is the best NON-fundamental, which neither
    file says in those words.
  * PRIME CLAIM RESTS ON ONE COMPOSITE: the only composite
    score quoted anywhere is 22x = 880 Hz at 79.79 (not in
    the top-5, no cycle given).  The recent log itself shows
    prime multiples 11x (440 Hz, 83.0) and 2x (80 Hz, 81.36)
    scoring far below 19x, so "prime" alone does not predict
    the quoted scores; no per-multiple means/counts exist.
  * BOUNDARY OPTIMUM: 40 Hz is the lowest frequency in the
    grid; convergence to the edge is asserted as convergence
    to an optimum, with no sub-40 Hz probe (the 7.83 Hz
    perturbation is only a next step).
  * AMALGAM-3 OUTSCORES THE DISCOVERY: halted AMALGAM-3's
    final fitness 108.4 exceeds AEGIS's best 98.86 by 9.54;
    whether the scales are comparable is never stated.
  * INVARIANT 1.6646: no units, derivation, or per-system
    values; two of the three agreeing systems are described
    in the same README as not running (Cloud-9) / no novel
    output (BATHOS), and the Honest Assessment marks it
    "Real" while the caution above it says it may be a
    shared-code artifact.
  * README NEVER NAMES ITS OWN ENTRY JSON: C9-2026-SUBHALO-
    009.json sits beside it but is not referenced; all
    monitoring paths (~/aegis/...) are on the author's
    Termux, and the QPilotos restart hardcodes PID 12693.
  * CLUSTER NAME DRIFT: README "3 (Quantum Info), 4
    (Complexity)"; JSON primary "Cluster 3 - Quantum
    Information & Complexity" and integration notes call
    Cluster 3 "complexity", Cluster 4 "spin glasses".
    Repository target also differs ("Core Theoretical
    Framework" vs "Core Framework").
  * LAYER 1 / 0.94 vs PROVENANCE: "Established Computational
    Discovery" at audit 0.94 for a single unreplicated log
    snapshot whose code/data are unpublished; no fitness
    definition, replicate count, or uncertainty anywhere.
"""

import json
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("research") / "collections" / "2026-09" / "entries"
_CANDIDATES = [
    _HERE.parent / _REL,                    # repo layout
    _HERE.parent / "sources" / "subhalo9",  # sandbox fallback
]

# entries/ listing fetched 2026-12-16 from master.
DIR_LISTING = {
    "C9-2026-BIO-006_mitochondrial_polariton.json": 13155,
    "C9-2026-LING-006.json": 3612,
    "C9-2026-SUBHALO-009.json": 5170,
    "C9-EXP-2026-0915-SNN-001.json": 3881,
    "README_C9-2026-BIO-006.md": 11697,
    "README_SUBHALO9.md": 7100,
    "c9_sandbox_mitochondrial_polariton.png": 78698,
}
SIBLING_JSONS = ["C9-2026-SUBHALO-009.json",
                 "C9-2026-BIO-006_mitochondrial_polariton.json",
                 "C9-2026-LING-006.json",
                 "C9-EXP-2026-0915-SNN-001.json"]


def load(name):
    for root in _CANDIDATES:
        path = root / name
        if path.is_file():
            return path.read_bytes()
    raise FileNotFoundError(name)


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))


class TestSubhalo9Readme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme_bytes = load("README_SUBHALO9.md")
        cls.readme = cls.readme_bytes.decode("utf-8")
        cls.entry = json.loads(load("C9-2026-SUBHALO-009.json"))

    # -- identity / correspondence -------------------------------------

    def test_header_matches_json(self):
        e = self.entry
        self.assertEqual(e["entry_id"], "C9-2026-SUBHALO-009")
        self.assertIn("**Entry ID:** C9-2026-SUBHALO-009", self.readme)
        self.assertEqual(e["date_created"], "2026-09-12")
        self.assertIn("**Date:** 2026-09-12", self.readme)
        self.assertIn("*Generated: 2026-09-12*", self.readme)
        self.assertEqual(e["layer"], 1)
        self.assertIn("**Layer:** 1 (Established Computational "
                      "Discovery)", self.readme)
        self.assertEqual(e["audit_score"], 0.94)
        self.assertEqual(self.readme.count("0.94"), 2)  # header+footer
        self.assertEqual(e["cluster_assignments"], [3, 4, 6])
        self.assertIn("**Clusters:** 3 (Quantum Info), 4 "
                      "(Complexity), 6 (Neuromorphic)", self.readme)
        self.assertEqual(len(self.readme_bytes),
                         DIR_LISTING["README_SUBHALO9.md"])

    def test_readme_never_references_its_entry_json_flag(self):
        # FLAG: the structured entry beside it is never named;
        # every path the README gives is on the author's Termux.
        self.assertIn("C9-2026-SUBHALO-009.json", DIR_LISTING)
        self.assertNotIn("C9-2026-SUBHALO-009.json", self.readme)
        self.assertNotIn(".json`", self.readme.replace(
            "explorer_state.json", ""))
        for path in ("~/aegis/logs/aegis_explorer.log",
                     "~/aegis/explorer_state.json",
                     "~/quantum_sim/QPilotos-V4.1"):
            self.assertIn(path, self.readme)
        # FLAG: stale-by-construction operational detail.
        self.assertIn("kill 12693", self.readme)
        # The JSON is honest about why: code/data unpublished.
        self.assertIn("privately held and not yet published",
                      self.entry["program_availability"])

    def test_cluster_and_target_name_drift_flag(self):
        # FLAG: same cluster numbers, three different namings.
        self.assertEqual(self.entry["clusters"]["primary"],
                         "Cluster 3 - Quantum Information & "
                         "Complexity")
        self.assertIn("Cluster 3 (complexity), Cluster 4 (spin "
                      "glasses/edge of chaos)",
                      self.entry["integration_notes"])
        self.assertIn("**Target:** Cloud-9 Core Theoretical "
                      "Framework", self.readme)
        self.assertEqual(self.entry["repository_target"],
                         "Cloud-9 Core Framework")

    def test_sibling_ids_unique(self):
        ids = []
        for name in SIBLING_JSONS:
            d = json.loads(load(name))
            ids.append(d.get("entry_id") or d.get("experiment_id"))
        self.assertEqual(len(ids), len(set(ids)), ids)
        self.assertIn("C9-2026-SUBHALO-009", ids)
        # Filename/entry correspondence for this entry; note the
        # README filename drops the zero-padding (SUBHALO9).
        self.assertTrue("C9-2026-SUBHALO-009.json".startswith(
            self.entry["entry_id"]))
        self.assertNotIn("README_SUBHALO009.md", DIR_LISTING)

    # -- metrics / harmonic arithmetic ----------------------------------

    def test_live_metrics_match_json(self):
        d, live = self.entry["discovery"], self.entry["live_metrics"]
        self.assertEqual(d["total_cycles"], 76089)
        self.assertIn("| Total Cycles | 76,089 |", self.readme)
        self.assertEqual(d["total_mutations"], 12015)
        self.assertIn("| Total Mutations | 12,015 |", self.readme)
        self.assertEqual(d["best_fitness"], 98.86)
        self.assertIn("| Best Fitness | 98.86 |", self.readme)
        self.assertEqual(live["current_fitness"], 64.0625)
        self.assertIn("| Current Fitness | 64.06 |", self.readme)
        self.assertAlmostEqual(round(live["current_fitness"], 2),
                               64.06)
        # Mutation rate implied (never stated): ~15.8% of cycles.
        self.assertAlmostEqual(12015 / 76089, 0.157907, places=6)

    def test_search_space_count_flag(self):
        # FLAG: multiples of 40 in [40, 1000] number 25, not 26.
        grid = list(range(40, 1001, 40))
        self.assertEqual(len(grid), 25)
        self.assertEqual(grid[0], 40)
        self.assertEqual(grid[-1], 1000)
        self.assertIn("| Search Space | 26 frequencies | "
                      "40–1000 Hz (multiples of 40) |", self.readme)
        self.assertIn("26 carrier frequencies (40-1000 Hz",
                      self.entry["discovery"]["search_space"])
        # 26 needs an endpoint outside the stated range.
        self.assertEqual(len(range(0, 1001, 40)), 26)
        self.assertEqual(len(range(40, 1041, 40)), 26)

    def test_harmonic_multiples_recompute(self):
        # Every (frequency, multiple) pair quoted, recomputed
        # against the 40 Hz base.
        pairs = [(40, 1), (760, 19), (880, 22), (440, 11),
                 (80, 2), (560, 14)]
        for freq, mult in pairs:
            self.assertEqual(freq, 40 * mult)
            self.assertIn(f"{freq} Hz", self.readme)
        self.assertTrue(is_prime(19))
        self.assertFalse(is_prime(22))
        self.assertIn("19× prime multiple", self.readme)
        self.assertIn("22× = 880 Hz scored only 79.79", self.readme)
        self.assertEqual(self.entry["discovery"]["runner_up"]
                         ["multiple"], "19×")
        self.assertIn("19× = 760 Hz", self.entry["discovery"]
                      ["key_finding"])

    def test_top5_table_sorted_and_consistent(self):
        rows = re.findall(
            r"\| (\d) \| \**(\d+) Hz\** \| \**([\d.]+)\** \| "
            r"\**(\d+)×\** \|", self.readme)
        self.assertEqual(len(rows), 5)
        ranks = [int(r[0]) for r in rows]
        freqs = [int(r[1]) for r in rows]
        fits = [float(r[2]) for r in rows]
        mults = [int(r[3]) for r in rows]
        self.assertEqual(ranks, [1, 2, 3, 4, 5])
        self.assertEqual(fits, sorted(fits, reverse=True))
        for f, m in zip(freqs, mults):
            self.assertEqual(f, 40 * m)
        self.assertEqual(fits[0], self.entry["discovery"]
                         ["best_fitness"])
        # Only two distinct frequencies in the top 5.
        self.assertEqual(sorted(set(freqs)), [40, 760])

    def test_runner_up_disagrees_with_top5_flag(self):
        # FLAG: JSON runner-up 760 Hz / 96.81 is rank 3 in the
        # README; rank 2 (40 Hz, 97.37) exists only in the
        # README and beats it.  "Dominant harmonic" = best
        # non-fundamental, unstated in those words.
        ru = self.entry["discovery"]["runner_up"]
        self.assertEqual((ru["frequency"], ru["fitness"]),
                         ("760 Hz", 96.81))
        self.assertIn("| 2 | 40 Hz | 97.37 |", self.readme)
        self.assertGreater(97.37, ru["fitness"])
        self.assertNotIn("97.37", json.dumps(self.entry))
        self.assertNotIn("96.79", json.dumps(self.entry))
        self.assertNotIn("96.62", json.dumps(self.entry))

    def test_prime_claim_evidence_thin_flag(self):
        # FLAG: one composite data point carries the headline
        # generalisation; prime multiples in the recent log
        # score unremarkably.  No aggregate per-multiple stats.
        self.assertEqual(self.readme.count("79.79"), 1)
        # It appears only in the Key Insight sentence, never as
        # a table row with a cycle/rank of its own.
        self.assertIn("**Key Insight:** Prime-multiple harmonics "
                      "(19× = 760 Hz) significantly outperform "
                      "composite multiples (22× = 880 Hz scored "
                      "only 79.79)", self.readme)
        self.assertNotRegex(self.readme, r"\| 880 Hz \|")
        recent = {p["frequency"]: p["score"] for p in
                  self.entry["live_metrics"]["recent_proposals"]}
        self.assertTrue(is_prime(11) and is_prime(2))
        self.assertEqual(recent["440 Hz"], 83.0)   # 11x, prime
        self.assertEqual(recent["80 Hz"], 81.36)   # 2x, prime
        self.assertLess(recent["440 Hz"], 96.81 - 10)
        # Gap arithmetic as implied: 19x beats 22x by 17.02,
        # trails the fundamental by 2.05.
        self.assertAlmostEqual(96.81 - 79.79, 17.02, places=2)
        self.assertAlmostEqual(98.86 - 96.81, 2.05, places=2)
        self.assertNotRegex(self.readme, r"mean|average|median|"
                            r"±|standard deviation")

    def test_boundary_optimum_flag(self):
        # FLAG: the optimum is the grid's lower edge.  Nothing
        # below 40 Hz was in the search space; the Schumann
        # probe that could test the edge is only proposed.
        self.assertIn("40–1000 Hz", self.readme)
        self.assertIn("Change base frequency from 40 Hz to "
                      "**7.83 Hz**", self.readme)
        self.assertIn("search space appears saturated", self.readme)
        # 7.83 Hz is not on the 40 Hz grid at all.
        self.assertNotEqual(7.83 % 40, 0)

    def test_recent_proposals_match_json_and_cycles(self):
        props = self.entry["live_metrics"]["recent_proposals"]
        self.assertEqual([p["cycle"] for p in props],
                         [76086, 76087, 76088, 76089])
        self.assertEqual(props[-1]["cycle"],
                         self.entry["discovery"]["total_cycles"])
        for p in props:
            self.assertIn(f"| {p['cycle']} | {p['frequency']} | "
                          f"{p['score']} | {p['multiple']} |",
                          self.readme)
            freq = int(p["frequency"].split()[0])
            self.assertEqual(freq, 40 * int(p["multiple"][:-1]))
        # README note: 440 Hz highest of the last 4 -- true.
        self.assertEqual(max(props, key=lambda p: p["score"])
                         ["frequency"], "440 Hz")
        self.assertIn("440 Hz (musical A4) scored highest in "
                      "the last 4 cycles", self.readme)
        # Monitor threshold equals that recent max, far below best.
        self.assertIn("monitor for scores > 83.0", self.readme)
        self.assertLess(83.0, self.entry["discovery"]
                        ["best_fitness"])

    def test_current_fitness_vs_last_proposal_flag(self):
        # FLAG: "current" (64.06) is not the last proposal's
        # score (82.67 at the final cycle), nor the recent mean;
        # its definition appears in neither file.
        live = self.entry["live_metrics"]
        self.assertEqual(live["last_proposal"]["score"], 82.67)
        self.assertNotAlmostEqual(live["current_fitness"], 82.67)
        mean_recent = sum(p["score"] for p in
                          live["recent_proposals"]) / 4
        self.assertAlmostEqual(mean_recent, 78.735, places=3)
        self.assertNotAlmostEqual(live["current_fitness"],
                                  mean_recent)
        self.assertIn("Recent dip", self.readme)
        self.assertTrue(live["recent_dip"])

    def test_generation_vs_mutations_flag(self):
        # FLAG: Gen 12,018 vs 12,015 mutations (off by 3); the
        # JSON has no generation field.  Headline "76,000+"
        # cycles is consistent with 76,089.
        self.assertIn("still mutating (Gen 12,018)", self.readme)
        self.assertEqual(12018 - self.entry["discovery"]
                         ["total_mutations"], 3)
        self.assertNotIn("generation", json.dumps(self.entry)
                         .lower().replace("frozen_at_gen", ""))
        self.assertIn("76,000+ cycles", self.readme)
        self.assertGreater(76089, 76000)

    # -- system status / invariant / honesty ----------------------------

    def test_system_status_matches_json(self):
        status = self.entry["system_status"]
        self.assertEqual(set(status), {"AEGIS", "AMALGAM-3",
                                       "BATHOS", "Bridge",
                                       "QPilotos", "Cloud-9",
                                       "LLAMA"})
        for name in status:
            self.assertIn(name, self.readme)
        self.assertEqual(status["AEGIS"]["cycles"], 76089)
        self.assertEqual(status["AMALGAM-3"]["frozen_at_gen"], 41)
        self.assertIn("Frozen at Gen 41, fitness 108.4",
                      self.readme)
        self.assertIn("port 7001 conflict", self.readme)
        self.assertEqual(status["QPilotos"]["issue"],
                         "port 7001 conflict")
        self.assertFalse(status["QPilotos"]["quantum_data"])

    def test_amalgam_outscores_discovery_flag(self):
        # FLAG: the halted system's fitness exceeds the
        # discovery's best; comparability never addressed.
        amalgam = self.entry["system_status"]["AMALGAM-3"][
            "final_fitness"]
        self.assertEqual(amalgam, 108.4)
        self.assertAlmostEqual(amalgam - 98.86, 9.54, places=2)
        self.assertIn("**AEGIS is the sole discovery engine.**",
                      self.readme)
        self.assertNotRegex(self.readme, r"same (fitness )?scale|"
                            r"not comparable|different scale")

    def test_cross_system_invariant_flag(self):
        # FLAG: 1.6646 with no units/derivation/per-system
        # values; agreeing systems include two the README
        # itself describes as producing nothing; "Real" in the
        # assessment vs "may be an artifact" in the caution.
        inv = self.entry["cross_system_invariant"]
        self.assertEqual(inv["value"], 1.6646)
        self.assertEqual(inv["systems_agreeing"],
                         ["AMALGAM", "Cloud-9", "BATHOS"])
        self.assertIn("**Value:** 1.6646", self.readme)
        self.assertIn("may be an artifact of shared code",
                      self.readme)
        self.assertIn("| Cross-system convergence at 1.6646 | "
                      "✅ Real", self.readme)
        self.assertIn("| Cloud-9 | 🔴 Not running | Logs are "
                      "AMALGAM echoes |", self.readme)
        self.assertIn("no novel output", self.readme)
        # AMALGAM (invariant) vs AMALGAM-3 (status): same system
        # under two names, never equated in either file.
        self.assertIn("AMALGAM-3", self.readme)
        self.assertNotIn("AMALGAM-3", inv["systems_agreeing"])

    def test_honest_assessment_present_but_layer1_flag(self):
        # The README does mark quantum/LLAMA/novel-physics claims
        # as failed -- guarded against silent upgrade...
        for row in ("| Quantum layer | ❌ Non-functional",
                    "| Novel physics | ❌ No",
                    "| Thermal self-preservation | ⚠️"):
            self.assertIn(row, self.readme)
        # FLAG: ...yet Layer 1 "Established" + 0.94 rests on an
        # undefined fitness function and unpublished code/log.
        self.assertNotRegex(self.readme, r"fitness (is|function|"
                            r"=|defined)")
        self.assertIn("genuine computational discovery",
                      self.readme)
        self.assertEqual(self.entry["confidence"], "high")
        self.assertIn("no speculative physics required",
                      self.entry["layer_justification"])


if __name__ == "__main__":
    unittest.main()
