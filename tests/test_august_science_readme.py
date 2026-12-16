"""Correspondence guard for research/august-science-collection/README_AUGUST_SCIENCE.md.

What this computes
------------------
Checks the August 2026 science collection README against the repo
tree fetched live from master on 2026-12-16 (commit 323d4247...):
the collection directory held exactly the README, the collection
JSON (21,438 bytes) and sandbox/ (8 files).  The JSON's 34 entries,
3 quarantined, 1 duplicate and 2 meta-patterns are parsed and every
count, layer distribution, domain row and mean the README states is
recomputed from them; every path in the Repository Structure tree,
Quick Start and badges is resolved against the verified listings.
Files resolve repo-layout first (parents[1] of tests/), then the
sandbox sources/ fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about the underlying science (glueballs, Kondo effect,
entanglement, TIC 433545934, DNA initiators) or Assembly Theory.
A_c scores are taken as stated; only counts/means/correspondence
are checked.  Sandbox PASS/FAIL outcomes are not re-run (the
scripts were listed, not fetched or executed), and external
citations (arXiv/DOI) are not resolved.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 ENTRY COUNT: README says 30 entries (structure tree,
    changelog); the JSON it points at holds 34 entries (+3
    quarantined +1 duplicate +2 meta-patterns).  The domain table
    sums to 26 and the layer line to 28 (+3 quarantined = 31) --
    four different totals (26/28/30/34), none matching another.
  * FLAG 2 LAYER DISTRIBUTION: README L1=17, L2=11, L3=0; the JSON
    header says L1=21, L2=11, L3=0 (sums to 32, not 34); the
    entries themselves are L1=26, L2=8, L3=0.  Three-way mismatch.
    (The "3 quarantined" does match the JSON quarantine list.)
  * FLAG 3 MEAN A_c: badge says 0.81; entries mean 0.8259, JSON
    header 0.83 (correctly rounded), domain-table weighted mean
    0.830.  Only the badge is wrong.
  * FLAG 4 SANDBOX BADGE: "Sandbox-4/5 PASS", but its own results
    table shows 3 PASS, 1 FAIL, 1 READY -- 3/5, not 4/5.
  * FLAG 5 STRUCTURE TREE IS ASPIRATIONAL: it shows README.md
    ("This file" -- actually README_AUGUST_SCIENCE.md; no README.md
    exists here), docs/ (3 files) and data/, none of which exist in
    the collection directory; the ./docs/ badge link and LICENSE
    link are likewise dead.  Clone URL / badge link still carry the
    "yourusername/cloud9-assembly" placeholder, not
    bordode/cloud9-assembly-index.  Quick Start also assumes the
    collection dir is the repo root.
  * FLAG 6 UNLISTED SANDBOX FILE: sandbox/ holds 8 files; the tree
    lists 7.  C9-SANDBOX-003-ENTANGLEMENT.py (the pre-FIXED version)
    is present but unlisted.  All 7 listed files do exist.
  * FLAG 7 DOMAIN TABLE STALE: Astronomy 11 (JSON has 12 ASTRO),
    Quantum Info 6 (8 QINFO), Biology/Neuro 4 (2 BIO + 2 NEURO --
    matches), Math/Formal 1 (QG-029 OPH; but 2 more QG entries are
    unaccounted), Meta-Patterns mean 0.88 (JSON scores 0.88/0.87
    mean 0.875).  COND/QMAT/QOPT/MAG/PHOT entries (5) fit no row
    cleanly.  Key-entry scores do match (0.94/0.93/0.89...).
Clean: no duplicate entry IDs, all scores in [0,1], all cluster
assignments within the stated 8 clusters, collection ID matches,
quarantine count matches, JSON mean correctly rounded.
"""

import json
import re
import unittest
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("research") / "august-science-collection"
_CANDIDATES = [_HERE.parent / _REL,
               _HERE.parent / "sources" / "august-science"]


def _load(name):
    for base in _CANDIDATES:
        p = base / name
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(name)


# Listings fetched 2026-12-16 from master (323d4247...).
COLLECTION_DIR = {"C9-COLLECTION-2026-0825-AUGUSTSCIENCE.json": 21438,
                  "README_AUGUST_SCIENCE.md": 7074, "sandbox/": 0}
SANDBOX_DIR = {
    "C9-SANDBOX-001-GLUEBALL-v2.py": 4337,
    "C9-SANDBOX-002-KONDO-v2.py": 4457,
    "C9-SANDBOX-003-ENTANGLEMENT-FIXED.py": 5749,
    "C9-SANDBOX-003-ENTANGLEMENT.py": 9558,
    "C9-SANDBOX-004-QUADRUPLE-v2.py": 8273,
    "C9-SANDBOX-005-v2.py": 10645,
    "C9-SANDBOX-PROTOCOLS-2026-0825-TOP5.md": 9447,
    "C9-SANDBOX-RUNNER-ALL.py": 5436,
}


class AugustScienceReadmeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = _load("README_AUGUST_SCIENCE.md")
        cls.data = json.loads(
            _load("C9-COLLECTION-2026-0825-AUGUSTSCIENCE.json"))
        cls.entries = cls.data["entries"]
        cls.domains = re.findall(
            r"^\| \*{0,2}([^|*]+?)\*{0,2} \| \*{0,2}(\d+)\*{0,2} \| "
            r"\*{0,2}([\d.]+)\*{0,2} \| ([^|]+) \|$",
            cls.readme, re.M)

    # --- JSON internal integrity (clean) -----------------------------
    def test_collection_id_matches(self):
        self.assertIn("C9-COLLECTION-2026-0825-AUGUSTSCIENCE", self.readme)
        self.assertEqual(self.data["collection_id"],
                         "C9-COLLECTION-2026-0825-AUGUSTSCIENCE")

    def test_no_duplicate_entry_ids_scores_and_clusters_valid(self):
        ids = [e["entry_id"] for e in self.entries]
        self.assertEqual(len(ids), len(set(ids)))
        for e in self.entries:
            self.assertTrue(0.0 <= e["ac_score"] <= 1.0, e["entry_id"])
            self.assertTrue(e["clusters"], e["entry_id"])
            self.assertTrue(all(1 <= c <= 8 for c in e["clusters"]),
                            e["entry_id"])
        self.assertEqual(len(re.findall(r"^\d\. \*\*", self.readme, re.M)), 8)

    def test_quarantine_and_duplicate_counts(self):
        self.assertIn("(3 quarantined)", self.readme)
        self.assertEqual(len(self.data["quarantined"]), 3)
        self.assertTrue(all(q["layer"] == 3
                            for q in self.data["quarantined"]))
        self.assertEqual(len(self.data["duplicates"]), 1)
        dup = self.data["duplicates"][0]
        self.assertIn(dup["original_entry"],
                      {e["entry_id"] for e in self.entries})

    # --- counts / means ----------------------------------------------
    def test_flag1_four_different_entry_totals(self):
        self.assertIn("Full manifest (30 entries)", self.readme)
        self.assertIn("30 entries curated", self.readme)
        # FLAG: JSON holds 34; domain table sums to 26; layers to 28.
        self.assertEqual(len(self.entries), 34)
        self.assertEqual(sum(int(d[1]) for d in self.domains), 26)
        m = re.search(r"L1 = (\d+) \| L2 = (\d+) \| L3 = (\d+)",
                      self.readme)
        self.assertEqual(sum(map(int, m.groups())), 28)

    def test_flag2_three_way_layer_mismatch(self):
        actual = Counter(e["layer"] for e in self.entries)
        # FLAG: entries L1=26/L2=8 vs JSON header 21/11 vs README 17/11.
        self.assertEqual((actual[1], actual[2], actual[3]), (26, 8, 0))
        self.assertEqual(self.data["layer_distribution"],
                         {"L1": 21, "L2": 11, "L3": 0})
        self.assertEqual(sum(self.data["layer_distribution"].values()), 32)
        self.assertIn("L1 = 17 | L2 = 11 | L3 = 0", self.readme)

    def test_flag3_badge_mean_wrong_json_mean_right(self):
        mean = sum(e["ac_score"] for e in self.entries) / len(self.entries)
        self.assertAlmostEqual(mean, 0.8259, places=4)
        self.assertEqual(round(mean, 2), self.data["mean_assembly_score"])
        self.assertEqual(self.data["mean_assembly_score"], 0.83)
        # FLAG: badge claims 0.81.
        self.assertIn("A_c-0.81", self.readme)
        self.assertNotEqual(round(mean, 2), 0.81)
        weighted = (sum(int(d[1]) * float(d[2]) for d in self.domains)
                    / sum(int(d[1]) for d in self.domains))
        self.assertAlmostEqual(weighted, 0.830, places=3)

    def test_flag7_domain_rows_vs_json_prefixes(self):
        prefixes = Counter(e["entry_id"].split("-")[2]
                           for e in self.entries)
        rows = {d[0].strip(): (int(d[1]), float(d[2]))
                for d in self.domains}
        self.assertEqual(rows["Physics / QCD"][0], prefixes["QCD"])
        self.assertEqual(rows["Biology / Neuro"][0],
                         prefixes["BIO"] + prefixes["NEURO"])
        # FLAG: Astronomy 11 vs 12 ASTRO; Quantum Info 6 vs 8 QINFO.
        self.assertEqual((rows["Astronomy"][0], prefixes["ASTRO"]), (11, 12))
        self.assertEqual((rows["Quantum Info"][0], prefixes["QINFO"]), (6, 8))
        meta = self.data["meta_patterns"]
        self.assertEqual(rows["Meta-Patterns"][0], len(meta))
        meta_mean = sum(m["score"] for m in meta) / len(meta)
        self.assertAlmostEqual(meta_mean, 0.875, places=9)  # README: 0.88

    def test_key_entry_scores_match_json(self):
        by_id = {e["entry_id"]: e for e in self.entries}
        self.assertEqual(by_id["C9-2026-QCD-001"]["ac_score"], 0.94)
        self.assertEqual(by_id["C9-2026-MATSCI-002"]["ac_score"], 0.93)
        self.assertEqual(by_id["C9-2026-QINFO-009"]["ac_score"], 0.89)
        self.assertEqual(by_id["C9-2026-ASTRO-030"]["ac_score"], 0.81)

    # --- sandbox / structure correspondence --------------------------
    def test_flag4_sandbox_badge_vs_results_table(self):
        self.assertIn("Sandbox-4%2F5%20PASS", self.readme)
        section = self.readme.split("## Sandbox Test Results")[1]
        section = section.split("###")[0]
        # FLAG: table shows 3 PASS / 1 FAIL / 1 READY, not 4/5 PASS.
        self.assertEqual(section.count("✅ **PASS**"), 3)
        self.assertEqual(section.count("⚠️ **FAIL**"), 1)
        self.assertEqual(section.count("⏳ **READY**"), 1)

    def test_listed_sandbox_files_exist_one_unlisted(self):
        tree = self.readme.split("## Repository Structure")[1]
        tree = tree.split("```")[1]
        listed = re.findall(r"(C9-SANDBOX-[\w.-]+)", tree)
        self.assertEqual(len(listed), len(set(listed)), "duplicate listing")
        for name in listed:
            self.assertIn(name, SANDBOX_DIR, name)
        # FLAG: pre-FIXED entanglement script present but unlisted.
        self.assertEqual(set(SANDBOX_DIR) - set(listed),
                         {"C9-SANDBOX-003-ENTANGLEMENT.py"})
        # Quick Start commands reference only existing scripts.
        for name in re.findall(r"python3 sandbox/([\w.-]+)", self.readme):
            self.assertIn(name, SANDBOX_DIR, name)

    def test_flag5_structure_tree_and_dead_links(self):
        # FLAG: README.md/docs//data//LICENSE do not exist here.
        for absent in ("README.md", "docs/", "data/", "LICENSE"):
            self.assertNotIn(absent, COLLECTION_DIR)
        self.assertIn("├── README.md", self.readme)
        self.assertIn("](LICENSE)", self.readme)
        self.assertIn("](./docs/)", self.readme)      # dead badge link
        self.assertIn("](./sandbox/)", self.readme)   # this one resolves
        self.assertIn("sandbox/", COLLECTION_DIR)
        # FLAG: placeholder repo identity, twice.
        self.assertEqual(self.readme.count("yourusername/cloud9-assembly"), 2)
        self.assertNotIn("bordode/cloud9-assembly-index", self.readme)

    def test_meta_pattern_names_match_json(self):
        for m in self.data["meta_patterns"]:
            self.assertIn(m["id"], self.readme)
            self.assertIn(m["name"], self.readme)


if __name__ == "__main__":
    unittest.main()
