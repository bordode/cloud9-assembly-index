"""Correspondence guard for data/weekly/README-C9-COLLECTION-2026-0828.md.

What this computes
------------------
Checks the 0828 weekly-science collection README against the repo
tree fetched live from master on 2026-12-16 (commit 98b41bcb...):
the data/weekly/ listing (48 items) and the master collection JSON
C9-COLLECTION-2026-0828-WEEKLYSCIENCE.json it names.  The 12-row
quick-reference table and 8-row cluster-mapping table are parsed
and cross-checked entry-by-entry against the JSON (IDs, scores,
layers, clusters, confidences); stated count, mean, range and layer
distribution are recomputed; entry schema uniformity, duplicate
IDs, and file-manifest resolution are checked.  Files resolve
repo-layout first (parents[1]/data/weekly), then the sandbox
sources/ fallback.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about the 12 articles' science.  Scores, layers and
confidences are taken as stated; only README-vs-JSON agreement and
internal arithmetic are checked.  Source strings are outlet names,
not URLs, so no referenced entry file or link can be resolved --
provenance of each entry is unverified here.  Cross-collection ID
uniqueness (batch 7 found IDs are NOT unique across collections) is
checked only against the Fermi Void set at hand; the rest of the
repo was not fetched, so wider collisions are unverified.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 FILE MANIFEST NAMES A FILE THAT DOES NOT EXIST: the
    manifest lists `README.md` as "This file", but data/weekly/
    contains no README.md; the file's actual name is
    README-C9-COLLECTION-2026-0828.md.  Anyone following the
    manifest (or the Subhalo sync instructions, "place both
    files") will look for the wrong name.
  * FLAG 2 QUICK-REFERENCE TITLES ARE PARAPHRASES, ONE DROPS A
    HEDGE: 11 of 12 titles are shortened/rewritten vs the JSON
    (only COSMO-005 is verbatim).  QG-006's JSON title/summary say
    "Scientists May Have Proved..." / "may have been confirmed";
    the README prints "Vacuum Birefringence Proved (Magnetar
    Polarization)" -- the hedge is gone in the human-readable
    guide, for the collection's highest-scored entry.
  * FLAG 3 THREE ENTRY DATES PREDATE THE SOURCE BATCH: batch is
    stated as shared links 2026-08-26 to 2026-08-28, but COSMO-006
    is dated 2026-08-25, QM-001 2026-08-12 and MATSCI-005
    2026-07-30.  Article dates can predate sharing, but neither
    file says which date the field holds.
Clean: 12 entries both sides, same order, no duplicate IDs, uniform
12-field schema, scores/layers/clusters/confidences match exactly,
mean 9.65/12 = 0.804 -> stated 0.80, range 0.22-0.94, layers
10/1/1, all 8 cluster rows exact, quarantine source list matches
ARCH-001's JSON source string, priority targets QG-006/QM-001 do
carry 4 clusters each.
"""

import json
import re
import unittest
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CANDIDATES = [_HERE.parent / "data" / "weekly",
               _HERE.parent / "sources" / "collection-0828"]


def _load(name):
    for base in _CANDIDATES:
        p = base / name
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(name)


# data/weekly/ listing fetched 2026-12-16 from master (98b41bcb...):
# 47 files + the 2026-1020-entries directory.
WEEKLY_DIR = {
    "2026-1020-entries", "C9-BUS-2026-0816-AUGSCIENCE.jsonl",
    "C9-COLLECTION-2026-0608-SCIENCENEWS.json",
    "C9-COLLECTION-2026-0608-SCIENCENEWS.md",
    "C9-COLLECTION-2026-0611-SCIENCENEWS.json",
    "C9-COLLECTION-2026-0612-SCIENCENEWS.json",
    "C9-COLLECTION-2026-0614-WEEKLYSCIENCE-FULL.json",
    "C9-COLLECTION-2026-0614-WEEKLYSCIENCE.json",
    "C9-COLLECTION-2026-0621-WEEKLYSCIENCE-FULL.json",
    "C9-COLLECTION-2026-0625-0705.json",
    "C9-COLLECTION-2026-0625-WEEKLYSCIENCE-FULL.json",
    "C9-COLLECTION-2026-0628-SCIENCESTREAM.json",
    "C9-COLLECTION-2026-0708-WEEKLYSCIENCE-FULL.json",
    "C9-COLLECTION-2026-0715-BOUNDARY.json",
    "C9-COLLECTION-2026-0716-WEEKLYSCIENCE.json",
    "C9-COLLECTION-2026-0725-WEEKLYSCIENCE-FULL.json",
    "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-ENTRIES.json",
    "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-MANIFEST.json",
    "C9-COLLECTION-2026-0806-WEEKLYSCIENCE.json",
    "C9-COLLECTION-2026-0807-NEWBATCH.json",
    "C9-COLLECTION-2026-0816-AUGSCIENCE.json",
    "C9-COLLECTION-2026-0816-WEEKLYSCIENCE.json",
    "C9-COLLECTION-2026-0828-WEEKLYSCIENCE.json",
    "C9-COLLECTION-2026-1020-WEEKLYSCIENCE.json",
    "C9-COLLECTION-2026-1020-WEEKLYSCIENCE.md",
    "C9-COLLECTION-2026-1106-DISCOVERIES.json",
    "C9-COLLECTION-2026-1106-WEEKLYSCIENCE.json",
    "C9-COLLECTION-2026-1106-WEEKLYSCIENCE.md",
    "C9-COLLECTION-2026-AUGOCT-QUANTUMCOSMO.json",
    "C9-COLLECTION-2026-AUGOCT-QUANTUMCOSMO.md",
    "C9-COLLECTION-2026-OCT11-MISSING-PAIRS.json",
    "C9-COLLECTION-2026-OCT11-MISSING-PAIRS.md",
    "C9-DISCOVERY-LOG-2026-0807.json",
    "C9-GITHUB-MANIFEST-2026-0816-0341.json",
    "C9-MANIFEST-2026-0614.json", "C9-MANIFEST-2026-0816-PHASE2.json",
    "C9-SCIENCE-QUEUE-2026-1013-1019.md", "C9-VERIFICATION-2026-1020.md",
    "C9_DISCOVERY_REPORT.json", "C9_ORGANISM_v2.0_UPDATE_MANIFEST.json",
    "README-C9-COLLECTION-2026-0828.md",
    "README_cloud9_assembly_weekly.md",
    "README_cloud9_assembly_weekly_discoveries.md",
    "c9_bus_queue_C9-2026-PHYS-006.jsonl",
    "cloud9_assembly_weekly_briefing_2026-11-06.json",
    "cloud9_assembly_weekly_discoveries_2026-11-06.json",
    "cloud9_november2026_science_update_2026-11-12.json",
    "cloud9_november2026_science_update_v2_2026-11-14.json",
}

# Entry IDs of the Fermi Void collection (batch 7, fetched
# 2026-12-16) -- the only other collection at hand for the
# cross-collection collision check.
FERMI_VOID_IDS = {"C9-2026-ASTRO-006", "C9-2026-ASTRO-007",
                  "C9-2026-MATH-008", "C9-2026-ENG-009",
                  "C9-2026-ASTRO-011"}

ENTRY_FIELDS = {"assembly_index_score", "c9_relevance", "clusters",
                "confidence", "date", "entry_id", "key_risk", "layer",
                "next_experiment", "source", "summary", "title"}


class Collection0828ReadmeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = _load("README-C9-COLLECTION-2026-0828.md")
        cls.coll = json.loads(
            _load("C9-COLLECTION-2026-0828-WEEKLYSCIENCE.json"))
        cls.entries = cls.coll["entries"]
        cls.rows = re.findall(
            r"^\| (C9-2026-[A-Z]+-\d+) \| ([^|]+) \| "
            r"\*{0,2}([\d.]+)\*{0,2} \| (L\d) \| ([\d, ]+) \| "
            r"([^|]+) \|$", cls.readme, re.M)

    # --- structure / resolution -------------------------------------
    def test_header_matches_json_metadata(self):
        self.assertIn("**Collection ID:** "
                      "`C9-COLLECTION-2026-0828-WEEKLYSCIENCE`",
                      self.readme)
        self.assertEqual(self.coll["collection_id"],
                         "C9-COLLECTION-2026-0828-WEEKLYSCIENCE")
        self.assertIn("**Compiled:** 2026-08-28 19:03 PDT", self.readme)
        self.assertEqual(self.coll["collection_date"], "2026-08-28")
        self.assertIn("**Compiled By:** C9-Librarian", self.readme)
        self.assertEqual(self.coll["compiled_by"], "C9-Librarian")
        self.assertIn("Extreme-Environment Genesis & Quantum "
                      "Amplification", self.readme)
        self.assertEqual(self.coll["meta_pattern"],
                         "Extreme-Environment Genesis & Quantum "
                         "Amplification")

    def test_flag1_file_manifest_names_nonexistent_readme(self):
        manifest = re.findall(r"^\| `([^`]+)` \|", self.readme, re.M)
        self.assertEqual(manifest,
                         ["C9-COLLECTION-2026-0828-WEEKLYSCIENCE.json",
                          "README.md"])
        self.assertIn(manifest[0], WEEKLY_DIR)  # JSON resolves
        # FLAG: no README.md in data/weekly/; actual name differs.
        self.assertNotIn("README.md", WEEKLY_DIR)
        self.assertIn("README-C9-COLLECTION-2026-0828.md", WEEKLY_DIR)
        self.assertIn("Place both files in the C9 subhalo sync "
                      "directory", self.readme)

    def test_twelve_entries_same_ids_same_order_no_duplicates(self):
        self.assertIn("**Total Entries:** 12", self.readme)
        self.assertEqual(self.coll["total_entries"], 12)
        self.assertEqual(len(self.entries), 12)
        self.assertEqual(len(self.rows), 12)
        json_ids = [e["entry_id"] for e in self.entries]
        self.assertEqual(json_ids, [r[0] for r in self.rows])
        self.assertEqual(len(json_ids), len(set(json_ids)),
                         "duplicate entry IDs within collection")
        # No collision with the one other collection at hand
        # (Fermi Void, batch 7); wider repo unverified.
        self.assertFalse(set(json_ids) & FERMI_VOID_IDS)

    def test_uniform_schema_no_empty_fields(self):
        for e in self.entries:
            self.assertEqual(set(e), ENTRY_FIELDS, e["entry_id"])
            for k, v in e.items():
                self.assertNotIn(v, ("", None, []),
                                 f"{e['entry_id']}.{k}")
            self.assertIn(e["layer"], ("L1", "L2", "L3"))
            self.assertTrue(0.0 <= e["assembly_index_score"] <= 1.0)
            self.assertTrue(all(1 <= c <= 8 for c in e["clusters"]))
            self.assertEqual(len(e["clusters"]),
                             len(set(e["clusters"])))

    # --- arithmetic --------------------------------------------------
    def test_stated_statistics_recompute(self):
        scores = [e["assembly_index_score"] for e in self.entries]
        self.assertAlmostEqual(sum(scores), 9.65, places=9)
        self.assertAlmostEqual(sum(scores) / 12, 0.8041666667, places=9)
        self.assertIn("| Mean Assembly Index Score | **0.80** |",
                      self.readme)
        self.assertEqual(round(sum(scores) / 12, 2), 0.80)
        self.assertEqual(self.coll["score_range"],
                         {"min": 0.22, "max": 0.94, "mean": 0.8})
        self.assertEqual((min(scores), max(scores)), (0.22, 0.94))
        self.assertIn("| Score Range | 0.22 – 0.94 |", self.readme)
        layers = Counter(e["layer"] for e in self.entries)
        self.assertEqual(dict(layers), {"L1": 10, "L2": 1, "L3": 1})
        self.assertEqual(self.coll["layer_distribution"],
                         {"L1": 10, "L2": 1, "L3": 1})
        self.assertIn("| Layer 1 (Established Physics) | **10 entries** |",
                      self.readme)
        top = max(self.entries, key=lambda e: e["assembly_index_score"])
        low = min(self.entries, key=lambda e: e["assembly_index_score"])
        self.assertEqual((top["entry_id"], low["entry_id"]),
                         ("C9-2026-QG-006", "C9-2026-ARCH-001"))
        self.assertIn("**0.94** — Vacuum Birefringence (QG-006)",
                      self.readme)
        self.assertIn("**0.22** — True Tomb of Jesus (ARCH-001, "
                      "QUARANTINED)", self.readme)

    # --- README vs JSON correspondence -------------------------------
    def test_quick_reference_scores_layers_clusters_confidence(self):
        by_id = {e["entry_id"]: e for e in self.entries}
        for eid, _title, score, layer, clusters, conf in self.rows:
            e = by_id[eid]
            self.assertEqual(e["assembly_index_score"], float(score), eid)
            self.assertEqual(e["layer"], layer, eid)
            self.assertEqual(e["clusters"],
                             [int(c) for c in clusters.split(",")], eid)
            self.assertEqual(e["confidence"], conf.strip(), eid)

    def test_flag2_titles_paraphrased_qg006_hedge_dropped(self):
        by_id = {e["entry_id"]: e for e in self.entries}
        verbatim = [r[0] for r in self.rows
                    if by_id[r[0]]["title"] == r[1].strip()]
        # FLAG: only 1 of 12 quick-reference titles is verbatim.
        self.assertEqual(verbatim, ["C9-2026-COSMO-005"])
        qg = by_id["C9-2026-QG-006"]
        self.assertIn("May Have Proved", qg["title"])
        self.assertIn("may have been confirmed", qg["summary"])
        row = next(r for r in self.rows if r[0] == "C9-2026-QG-006")
        # FLAG: README firms the hedged claim up to "Proved".
        self.assertEqual(row[1].strip(),
                         "Vacuum Birefringence Proved "
                         "(Magnetar Polarization)")

    def test_cluster_mapping_table_exact(self):
        crows = re.findall(r"^\| \*\*(\d) — [^|]+\| ([^|]+) \|",
                           self.readme, re.M)
        self.assertEqual(len(crows), 8)
        for num, members in crows:
            claimed = {m.strip() for m in members.split(",")}
            actual = {e["entry_id"].replace("C9-2026-", "")
                      for e in self.entries if int(num) in e["clusters"]}
            self.assertEqual(claimed, actual, f"cluster {num}")

    def test_quarantine_and_priority_claims(self):
        arch = next(e for e in self.entries
                    if e["entry_id"] == "C9-2026-ARCH-001")
        self.assertEqual(arch["source"],
                         "NY Post, Express, The Sun, Daily Mail")
        self.assertIn("(NY Post, Express, The Sun, Daily Mail)",
                      self.readme)
        self.assertIn("**QUARANTINED in Layer 3** with a score of 0.22",
                      self.readme)
        self.assertEqual((arch["layer"], arch["assembly_index_score"],
                          arch["confidence"]), ("L3", 0.22, "VERY LOW"))
        for eid in ("C9-2026-QG-006", "C9-2026-QM-001"):
            e = next(x for x in self.entries if x["entry_id"] == eid)
            self.assertEqual(len(e["clusters"]), 4, eid)
        self.assertIn("**QG-006** (0.94, 4 clusters) and **QM-001** "
                      "(0.92, 4 clusters)", self.readme)
        self.assertIn("No sandbox artifacts are included", self.readme)

    def test_flag3_entry_dates_predate_source_batch(self):
        self.assertIn("**Source Batch:** Dean-Shared-Links 2026-08-26 "
                      "to 2026-08-28", self.readme)
        self.assertEqual(self.coll["source_batch"],
                         "Dean-Shared-Links-2026-08-26-to-08-28")
        early = {e["entry_id"]: e["date"] for e in self.entries
                 if e["date"] < "2026-08-26"}
        # FLAG: three entries dated before the stated batch window.
        self.assertEqual(early, {"C9-2026-COSMO-006": "2026-08-25",
                                 "C9-2026-MATSCI-005": "2026-07-30",
                                 "C9-2026-QM-001": "2026-08-12"})
        self.assertTrue(all(e["date"] <= "2026-08-28"
                            for e in self.entries))


if __name__ == "__main__":
    unittest.main()
