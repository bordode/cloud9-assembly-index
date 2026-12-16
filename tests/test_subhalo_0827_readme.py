"""Correspondence guard for research/collections/2026-0827-subhalo/README_SUBHALO_0827.md.

What this computes
------------------
Checks the Subhalo collection README against the repo tree fetched
live from master on 2026-12-16 (ref 98b41bcb...): the collection
directory listing (4 files + entries/ + debates/), entries/ (11
files) and debates/ (2 files), plus the contents of the collection
manifest, the sandbox report, all 11 entry JSONs and both debate
JSONs.  The 11-row collection table is parsed and cross-checked
entry-by-entry against the entry files (score, layer, clusters,
meta-pattern); stated counts, the mean, layer distribution,
meta-pattern count and the hypothesis table are recomputed and
compared with the manifest/sandbox.  Files resolve repo-layout
first (parents[1] of tests/), then the sandbox sources/ fallback;
existence claims use the embedded verified listings.  Stdlib only,
deterministic, no network.

What this does NOT show
-----------------------
Anything about TNG subhalos, quantum sensing, Betelgeuse, UAP
materials or Assembly Theory.  Scores are taken as stated; only
internal consistency is checked.  The TNG validation capabilities
(2000+ halos, bootstrap, gas cells), the quantum-bridge/bus
behaviour, "Vitality: 0.81", "Files Indexed: 7,276", the related
entries list and the debate reasoning are not recomputed -- no
tng_validation_suite.py exists in the collection directory and
subhalo_package.json (47,749 bytes, listed) was not fetched.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 MEAN IS PRE-DEBATE: stated mean 0.827 (badge 0.83) is
    the mean with QG-006 at its pre-debate 0.70, which is still
    the score/layer in entries/C9-2026-QG-006.json.  The README's
    own table (QG-006 = 0.45 after quarantine) means 0.805.
    Manifest and sandbox carry the same stale 0.827; sandbox
    score_std 0.121 and its QG-006 similarities (0.70, layer 2)
    are likewise pre-debate.  Manifest score_range [0.58, 0.95]
    also excludes the post-debate 0.45.
  * FLAG 2 LAYER DISTRIBUTION: "L1=8, L2=3, L3=0" counts QG-006
    as L2 despite the same page quarantining it to L3 (debate
    file: final_layer 3).  By the README's own thresholds
    (L1 >= 0.85, L2 0.50-0.84, L3 < 0.50) the table gives
    L1=7, L2=3, L3=1 -- MED-001 is labelled L1 at 0.82.
  * FLAG 3 MISSING DEBATE FILE: badge, tree, manifest and text
    all say 3 debates including C9-DEBATE-PHIL001-20260827, but
    debates/ contains only the QG006 and UAP001 files.
  * FLAG 4 TREE DOES NOT MATCH THE DIRECTORY: the structure tree
    shows tng/, quantum/, .github/ and README.md, none of which
    exist in the collection directory (the README is
    README_SUBHALO_0827.md).  Citation URL is a placeholder
    (github.com/[user]/subhalo).
  * FLAG 5 HYPOTHESES DISAGREE WITH SANDBOX: README lists 7
    hypotheses; the sandbox report it sits beside generated 9
    (H8 Purity-Paradox and H9 Process-Pattern are dropped).
    Only H2's priority (0.482) matches the sandbox; the other
    six differ, and H6 -- quarantined/HIGH risk, sandbox
    priority 0.225 (lowest) -- is shown first at 0.600 (highest).
  * FLAG 6 L1 = "PEER-REVIEWED" VS SOURCES: COSMO-005 (0.94, L1)
    is a Medium personal essay per its entry file, ASTRO-001
    (0.90, L1) a press-release gallery and QUANT-003 (0.85, L1)
    an arXiv preprint, against the stated L1 definition.
Clean: 11 entries, all table IDs resolve to entry files with no
duplicates, clusters/meta-patterns match the entry files, 9
distinct meta-patterns (distribution sums to 11), manifest entry
list = table = entries/ listing.
"""

import json
import re
import statistics
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("research") / "collections" / "2026-0827-subhalo"
_CANDIDATES = [_HERE.parent / _REL,
               _HERE.parent / "sources" / "subhalo-0827"]


def _load(name):
    for base in _CANDIDATES:
        p = base / name
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(name)


# Directory listings fetched 2026-12-16 from master (98b41bcb...).
COLLECTION_DIR = {
    "C9-COLLECTION-2026-0827-SUBHALO_manifest.json": 1648,
    "C9-SANDBOX-2026-0827-SUBHALO_report.json": 11416,
    "README_SUBHALO_0827.md": 10108,
    "subhalo_package.json": 47749,
}
COLLECTION_SUBDIRS = {"debates", "entries"}
ENTRIES_DIR = {
    "C9-2026-ASTRO-001.json", "C9-2026-ASTRO-002.json",
    "C9-2026-BIO-001.json", "C9-2026-COSMO-005.json",
    "C9-2026-MED-001.json", "C9-2026-PHIL-001.json",
    "C9-2026-QG-006.json", "C9-2026-QUANT-001.json",
    "C9-2026-QUANT-002.json", "C9-2026-QUANT-003.json",
    "C9-2026-UAP-001.json",
}
DEBATES_DIR = {"C9-DEBATE-QG006-20260827.json",
               "C9-DEBATE-UAP001-20260827.json"}


class Subhalo0827ReadmeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = _load("README_SUBHALO_0827.md")
        cls.manifest = json.loads(
            _load("C9-COLLECTION-2026-0827-SUBHALO_manifest.json"))
        cls.sandbox = json.loads(
            _load("C9-SANDBOX-2026-0827-SUBHALO_report.json"))
        # Collection table: | `ID` | Title | **Lx** | score | clusters | `PATTERN` |
        cls.rows = re.findall(
            r"^\| `(C9-2026-[A-Z]+-\d+)` \| ([^|]+) \| \*\*(L\d(?:→L\d)?)\*\* "
            r"\| ([\d.]+) \| ([\d, ]+) \| `([^`]+)` \|$",
            cls.readme, re.M)
        cls.entries = {r[0]: json.loads(_load(f"entries/{r[0]}.json"))
                       for r in cls.rows}
        cls.debates = {
            name: json.loads(_load(f"debates/{name}"))
            for name in sorted(DEBATES_DIR)}

    # --- structure / resolution -------------------------------------
    def test_table_eleven_unique_entries_all_resolve(self):
        self.assertEqual(len(self.rows), 11)
        ids = [r[0] for r in self.rows]
        self.assertEqual(len(ids), len(set(ids)), "duplicate entry IDs")
        self.assertEqual({f"{i}.json" for i in ids}, ENTRIES_DIR)
        self.assertIn("Entries-11", self.readme)
        self.assertEqual(self.manifest["entry_count"], len(self.rows))
        self.assertEqual(set(self.manifest["entries"]), set(ids))
        self.assertEqual(self.sandbox["entries_analyzed"], len(self.rows))

    def test_flag3_only_two_of_three_debate_files_exist(self):
        self.assertIn("Debates-3", self.readme)
        self.assertIn("**Hypothesis Debates:** 3 conducted", self.readme)
        self.assertEqual(len(self.manifest["debates_conducted"]), 3)
        # FLAG: PHIL001 debate file is absent from debates/.
        self.assertIn("C9-DEBATE-PHIL001-20260827",
                      self.manifest["debates_conducted"])
        self.assertNotIn("C9-DEBATE-PHIL001-20260827.json", DEBATES_DIR)
        self.assertEqual(len(DEBATES_DIR), 2)
        for name, debate in self.debates.items():
            self.assertEqual(debate["debate_id"] + ".json", name)

    def test_flag4_tree_names_files_that_do_not_exist(self):
        for phantom in ("tng/", "quantum/", ".github/", "README.md"):
            self.assertIn(phantom, self.readme)
        # FLAG: none of these is in the verified listing.
        self.assertNotIn("README.md", COLLECTION_DIR)
        self.assertEqual(COLLECTION_SUBDIRS, {"debates", "entries"})
        self.assertIn("https://github.com/[user]/subhalo", self.readme)
        # The three real top-level JSONs in the tree do resolve.
        for real in ("C9-COLLECTION-2026-0827-SUBHALO_manifest.json",
                     "subhalo_package.json",
                     "C9-SANDBOX-2026-0827-SUBHALO_report.json"):
            self.assertIn(real, COLLECTION_DIR)

    # --- README table vs entry files ---------------------------------
    def test_clusters_and_patterns_match_entry_files(self):
        for entry_id, _t, _layer, _score, clusters, pattern in self.rows:
            entry = self.entries[entry_id]
            self.assertEqual(entry["entry_id"], entry_id)
            self.assertEqual([int(c) for c in clusters.split(",")],
                             entry["clusters"], entry_id)
            if pattern.endswith("..."):
                self.assertTrue(entry["meta_pattern"].startswith(
                    pattern[:-3]), entry_id)
            else:
                self.assertEqual(pattern, entry["meta_pattern"], entry_id)

    def test_scores_match_entry_files_except_qg006(self):
        for entry_id, _t, layer, score, _c, _p in self.rows:
            entry = self.entries[entry_id]
            if entry_id == "C9-2026-QG-006":
                # FLAG 1: entry file still pre-debate 0.70 / layer 2;
                # README table shows post-debate 0.45 / L2->L3.
                self.assertEqual((float(score), layer), (0.45, "L2→L3"))
                self.assertEqual((entry["audit_score"], entry["layer"]),
                                 (0.70, 2))
            else:
                self.assertEqual(float(score), entry["audit_score"],
                                 entry_id)
                self.assertEqual(layer, f"L{entry['layer']}", entry_id)

    def test_meta_patterns_nine_distinct_distribution_sums(self):
        self.assertIn("**Meta-Patterns:** 9 distinct patterns", self.readme)
        patterns = [e["meta_pattern"] for e in self.entries.values()]
        self.assertEqual(len(set(patterns)), 9)
        self.assertEqual(set(patterns),
                         set(self.manifest["meta_patterns_identified"]))
        dist = self.sandbox["meta_pattern_distribution"]
        self.assertEqual(sum(dist.values()), len(self.rows))
        for pattern in set(patterns):
            self.assertEqual(dist[pattern], patterns.count(pattern))

    def test_cluster_coverage_matches_sandbox(self):
        used = {c for e in self.entries.values() for c in e["clusters"]}
        self.assertEqual(used, {1, 2, 3, 4, 6, 7, 8})  # no cluster 5
        self.assertEqual({int(k) for k in self.sandbox["cluster_coverage"]},
                         used)

    # --- arithmetic ---------------------------------------------------
    def test_flag1_mean_is_pre_debate(self):
        stated = float(re.search(r"\*\*Mean Audit Score:\*\* ([\d.]+)",
                                 self.readme).group(1))
        self.assertEqual(stated, 0.827)
        self.assertIn("Mean%20Audit%20Score-0.83", self.readme)
        table_scores = [float(r[3]) for r in self.rows]
        # FLAG: the README's own table does not mean 0.827.
        self.assertAlmostEqual(sum(table_scores) / 11, 0.805, places=3)
        self.assertNotAlmostEqual(sum(table_scores) / 11, stated, places=3)
        # 0.827 is exactly the mean over the entry files (QG at 0.70).
        file_scores = [e["audit_score"] for e in self.entries.values()]
        self.assertAlmostEqual(sum(file_scores) / 11, stated, places=3)
        self.assertEqual(self.manifest["mean_audit_score"], stated)
        self.assertEqual(self.sandbox["mean_audit_score"], stated)
        self.assertAlmostEqual(statistics.pstdev(file_scores),
                               self.sandbox["score_std"], places=3)
        # FLAG: manifest range excludes the post-debate 0.45.
        self.assertEqual(self.manifest["score_range"], [0.58, 0.95])
        self.assertEqual((min(table_scores), max(table_scores)),
                         (0.45, 0.95))
        self.assertEqual((min(file_scores), max(file_scores)),
                         (0.58, 0.95))

    def test_flag2_layer_distribution_vs_thresholds_and_debate(self):
        self.assertIn("L1=8, L2=3, L3=0", self.readme)
        self.assertEqual(self.manifest["layer_distribution"],
                         {"L1": 8, "L2": 3, "L3": 0})
        self.assertIn("L1 ≥0.85", self.readme)
        # FLAG: by those thresholds the table is L1=7, L2=3, L3=1.
        def bucket(score):
            return 1 if score >= 0.85 else 2 if score >= 0.50 else 3
        counts = {n: 0 for n in (1, 2, 3)}
        for row in self.rows:
            counts[bucket(float(row[3]))] += 1
        self.assertEqual(counts, {1: 7, 2: 3, 3: 1})
        med = next(r for r in self.rows if r[0] == "C9-2026-MED-001")
        self.assertEqual((med[2], float(med[3])), ("L1", 0.82))
        qg_debate = self.debates["C9-DEBATE-QG006-20260827.json"]
        self.assertEqual(qg_debate["synthesizer_verdict"]["final_layer"], 3)
        self.assertEqual(
            self.sandbox["debate_results"]["C9-2026-QG-006"]["verdict"],
            "L3")

    def test_debate_verdicts_match_readme_scores(self):
        for entry_id, score, layer in (("C9-2026-QG-006", 0.45, 3),
                                       ("C9-2026-UAP-001", 0.65, 2)):
            result = self.sandbox["debate_results"][entry_id]
            self.assertEqual((result["score"], result["verdict"]),
                             (score, f"L{layer}"))
        phil = self.sandbox["debate_results"]["C9-2026-PHIL-001"]
        self.assertEqual((phil["score"], phil["verdict"]), (0.58, "L2"))

    def test_flag5_hypotheses_vs_sandbox(self):
        self.assertIn("## Cross-Domain Hypotheses Generated (7)",
                      self.readme)
        rows = re.findall(r"^\| (H\d) \| ([^|]+) \| ([\d.]+) \|",
                          self.readme, re.M)
        self.assertEqual(len(rows), 7)
        sandbox = {h["hypothesis_id"].rsplit("-", 1)[1].lstrip("0"):
                   h for h in self.sandbox["hypotheses_generated"]}
        # FLAG: sandbox generated 9; H8/H9 are dropped from the README.
        self.assertEqual(len(sandbox), 9)
        self.assertEqual({r[0][1] for r in rows},
                         {"1", "2", "3", "4", "5", "6", "7"})
        matches = [r[0] for r in rows
                   if float(r[2]) == sandbox[r[0][1]]["priority_score"]]
        self.assertEqual(matches, ["H2"])  # FLAG: other six differ
        # FLAG: quarantined H6 is top in README, lowest in sandbox.
        self.assertEqual(rows[0][0], "H6")
        self.assertEqual(float(rows[0][2]), 0.600)
        self.assertEqual(sandbox["6"]["priority_score"], 0.225)
        self.assertEqual(min(h["priority_score"] for h in sandbox.values()),
                         0.225)
        priorities = [float(r[2]) for r in rows]
        self.assertEqual(priorities, sorted(priorities, reverse=True))

    def test_flag6_l1_sources_not_all_peer_reviewed(self):
        self.assertIn("L1 ≥0.85 (peer-reviewed)", self.readme)
        # FLAG: three L1 entries' own source fields say otherwise.
        self.assertIn("Medium / Personal Essay",
                      self.entries["C9-2026-COSMO-005"]["source"])
        self.assertIn("Press Release",
                      self.entries["C9-2026-ASTRO-001"]["source"])
        self.assertIn("arXiv preprint",
                      self.entries["C9-2026-QUANT-003"]["source"])
        for entry_id in ("C9-2026-COSMO-005", "C9-2026-ASTRO-001",
                         "C9-2026-QUANT-003"):
            self.assertEqual(self.entries[entry_id]["layer"], 1)

    def test_collection_id_consistent(self):
        self.assertEqual(self.manifest["collection_id"],
                         "C9-COLLECTION-2026-0827-SUBHALO")
        self.assertEqual(self.sandbox["collection_id"],
                         self.manifest["collection_id"])
        self.assertIn("./C9-COLLECTION-2026-0827-SUBHALO_manifest.json",
                      self.readme)


if __name__ == "__main__":
    unittest.main()
