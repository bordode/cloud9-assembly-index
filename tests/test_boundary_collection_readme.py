"""Correspondence guard for docs/README_C9-COLLECTION-2026-0715-BOUNDARY.md.

What this computes
------------------
Checks the Boundary Manipulation collection README (compiled
2026-07-15) against the files fetched from master 2026-12-16:
the collection manifest data/weekly/C9-COLLECTION-2026-0715-
BOUNDARY.json (the only place the manifest actually lives), the
data/entries/ directory listing (36 files), the docs/ listing
(134 entries), and code search over the repo.  Files resolve
repo-layout first (parents[1] of tests/), then the sandbox
sources/boundary-collection/ fallback.

Checked: the 4 listed entries parse with score/layer/clusters,
no duplicates, stated layer distribution and mean audit score
recompute exactly, every entry matches the manifest on ID,
score, layer and primary clusters, the meta-pattern table and
sandbox table cover exactly the listed entries, cross-domain
links resolve to listed entries, and the Files/Integration
paths are checked against where things actually are.

What this does NOT show
-----------------------
Anything about the underlying papers (entanglement reservoirs,
truncated photons, thermal cloaks, FRB baryons) or whether the
scores/layers are deserved.  No source is fetched or verified;
this only guards README <-> manifest <-> repo correspondence.
Scores are audit scores assigned by the compiler, not measured
assembly indices, and nothing here recomputes them from physics.

Flags found (asserted at their true values below, not fudged):
  * FILES SECTION POINTS NOWHERE: of the 3 listed files, the
    manifest JSON lives at data/weekly/ (not beside the README
    in docs/, and the README never says so), c9_deploy_
    collection.sh exists nowhere in the repo (code search finds
    only this README mentioning it), and "README.md # This
    file" is wrong -- this file is docs/README_C9-COLLECTION-
    2026-0715-BOUNDARY.md; docs/README.md is a different file.
    Integration step 1 ("Upload ... to your repo") is stale:
    the manifest is already in the repo, under data/weekly/.
  * ENTRY IDs DO NOT RESOLVE TO ENTRY FILES: none of the 4 IDs
    has a dedicated file in data/entries/.  QG-007, MATSCI-008
    and COSMO-009 appear only inside collection/report files.
    Worse, QINFO-006 DOES resolve -- to a different entry:
    data/entries/C9-2026-QINFO-006_temporal.json is "Multi-time
    Quantum Correlations..." (score 0.91, 2026-07-13 temporal
    collection), not this README's "Autonomous Distributed
    Entanglement" (0.94).  The same ID is reused again in the
    2026-08-05 weekly collection for a third title (0.92), and
    QG-007 is reused there for a quark-gluon-plasma entry
    (0.86) instead of the truncated photon (0.91).  IDs are not
    unique keys across collections.
  * CROSS-LINK GRAPH INCOMPLETE VS MANIFEST: the README draws
    5 edges; the manifest's cross_links give all 6 undirected
    pairs (the QG-007<->COSMO-009 "vacuum_physics" edge is
    omitted), plus 2 external links the README never mentions
    (to C9-2021-QG-005 -- note the 2021 year, almost certainly
    a typo for C9-2026-QG-005, which the README hook itself
    cites -- and C9-2026-COSMO-004).  One relation name also
    differs: README "transformation_physics" vs manifest
    "transformation_physics_analog".
  * CLUSTERS SHOWN ARE PRIMARY ONLY, UNLABELLED: each entry's
    secondary cluster (QINFO-006: 6, QG-007: 5, MATSCI-008: 2,
    COSMO-009: 5) is dropped without saying so, so the Cluster
    6 hook in QINFO-006's own text looks unsupported by its
    listed clusters 1, 3, 5, 7.  The manifest's cluster_
    coverage (which counts secondaries) cannot be reproduced
    from the README alone.
  * MOJIBAKE: the README is double-encoded UTF-8 (24 "a-circum-
    flex" sequences where em dashes/arrows belong, "Andres"
    mangled, ">=" mangled); the manifest JSON is clean.
  * ADDRESSEE: "Compiled for Jason / Cloud-9 Assembly Project"
    and second-person hooks ("your SNN reservoir work", "your
    INRC submission") -- the repo owner is Dean; nothing in the
    file explains Jason.
  * TITLES SHORTENED: README entry titles are abbreviations of
    the manifest titles (e.g. "Truncated Photon" vs "Truncated
    Photon: Vacuum Photon Creation via Mirror Boundary
    Removal"), unmarked as such.
"""

import json
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_SLUG = "boundary-collection"
_FILES = {  # repo path -> basename in sources fallback
    "docs/README_C9-COLLECTION-2026-0715-BOUNDARY.md":
        "README_C9-COLLECTION-2026-0715-BOUNDARY.md",
    "data/weekly/C9-COLLECTION-2026-0715-BOUNDARY.json":
        "C9-COLLECTION-2026-0715-BOUNDARY.json",
    "data/entries/C9-2026-QINFO-006_temporal.json":
        "C9-2026-QINFO-006_temporal.json",
    "data/entries/C9-2026-QG-005.json": "C9-2026-QG-005.json",
}

# Verified live 2026-12-16 from master listings / code search.
DOCS_LISTING_HAS = {  # name -> present in docs/ (134 entries)
    "README_C9-COLLECTION-2026-0715-BOUNDARY.md": True,
    "README.md": True,  # a different file, not this README
    "C9-COLLECTION-2026-0715-BOUNDARY.json": False,
    "c9_deploy_collection.sh": False,
}
ENTRIES_DIR = {  # data/entries/ listing, 36 files, relevant names
    "C9-2026-QINFO-006_temporal.json",
    "C9-2026-QG-005.json",
    "C9-2026-COSMO-004.json",
    "C9-2026-LING-010.json",
}
SEARCH_HITS = {  # code search total_count, 2026-12-16
    "c9_deploy_collection": 1,   # only this README mentions it
    "C9-2026-MATSCI-008": 6,     # no dedicated entry file
    "C9-2026-COSMO-009": 14,     # no dedicated entry file
}


def load(repo_path):
    for cand in (_HERE.parent / repo_path,
                 _HERE.parent / "sources" / _SLUG
                 / _FILES[repo_path]):
        if cand.is_file():
            return cand.read_bytes()
    raise FileNotFoundError(repo_path)


def parse_entries(readme):
    """(id, title, score, layer, clusters) per #### entry block."""
    entries = []
    blocks = re.split(r"^#### ", readme, flags=re.M)[1:]
    for block in blocks:
        head = block.splitlines()[0]
        m = re.match(r"(C9-2026-[A-Z]+-\d+)\s+\S+\s+(.*)", head)
        score = re.search(r"\*\*Score\*\*: ([\d.]+) \| "
                          r"\*\*Layer\*\*: (L\d)", block)
        clusters = re.search(r"\*\*Clusters\*\*: ([\d, ]+)", block)
        entries.append({
            "id": m.group(1), "title": m.group(2).strip(),
            "score": float(score.group(1)),
            "layer": score.group(2),
            "clusters": [int(c) for c in
                         clusters.group(1).split(",")],
            "block": block,
        })
    return entries


class TestBoundaryCollectionReadme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load(
            "docs/README_C9-COLLECTION-2026-0715-BOUNDARY.md"
        ).decode("utf-8")
        cls.manifest = json.loads(load(
            "data/weekly/C9-COLLECTION-2026-0715-BOUNDARY.json"))
        cls.entries = parse_entries(cls.readme)
        cls.ids = [e["id"] for e in cls.entries]

    # -- identity, counts, arithmetic -----------------------------------

    def test_identity_matches_manifest(self):
        self.assertIn("C9-COLLECTION-2026-0715-BOUNDARY",
                      self.readme)
        self.assertEqual(self.manifest["collection_id"],
                         "C9-COLLECTION-2026-0715-BOUNDARY")
        self.assertIn("Boundary Manipulation & Emergent States",
                      self.readme)
        self.assertEqual(self.manifest["collection_name"],
                         "Boundary Manipulation & Emergent States")
        self.assertIn("2026-07-15 20:18 UTC", self.readme)
        self.assertEqual(self.manifest["date_compiled"],
                         "2026-07-15T20:18:00Z")
        self.assertIn("Kimi K2.6 / Cloud-9 Librarian", self.readme)
        self.assertEqual(self.manifest["compiler"],
                         "Kimi K2.6 / Cloud-9 Librarian")

    def test_entry_count_no_duplicates(self):
        # Stated distribution L1=4, L2=0, L3=0 implies 4 entries;
        # the README lists exactly 4, all distinct, and the
        # manifest's article_count agrees.
        self.assertIn("**Layer Distribution**: L1=4, L2=0, L3=0",
                      self.readme)
        self.assertEqual(len(self.entries), 4)
        self.assertEqual(len(set(self.ids)), 4)
        self.assertEqual(self.manifest["article_count"], 4)
        self.assertEqual(len(self.manifest["entries"]), 4)
        self.assertEqual(self.manifest["layer_distribution"],
                         {"L1": 4, "L2": 0, "L3": 0})
        self.assertTrue(all(e["layer"] == "L1"
                            for e in self.entries))

    def test_mean_score_recomputes(self):
        scores = [e["score"] for e in self.entries]
        self.assertEqual(scores, [0.94, 0.91, 0.86, 0.85])
        self.assertIn("**Mean Audit Score**: 0.89", self.readme)
        self.assertAlmostEqual(sum(scores) / len(scores), 0.89,
                               places=12)
        stats = self.manifest["score_statistics"]
        self.assertEqual(stats, {"mean": 0.89, "min": 0.85,
                                 "max": 0.94})
        self.assertEqual(min(scores), stats["min"])
        self.assertEqual(max(scores), stats["max"])
        # Footer claim "All entries scored >= 0.85" holds, with
        # COSMO-009 exactly on the boundary (mojibake aside).
        self.assertTrue(all(s >= 0.85 for s in scores))
        self.assertIn("Layer 1 verified", self.readme)

    # -- README <-> manifest correspondence ------------------------------

    def test_entries_match_manifest(self):
        man = {e["entry_id"]: e
               for e in self.manifest["entries"]}
        self.assertEqual(self.ids, list(man))  # same order too
        for e in self.entries:
            m = man[e["id"]]
            self.assertEqual(e["score"], m["audit_score"])
            self.assertEqual(e["layer"], m["layer_assignment"])
            self.assertEqual(e["clusters"], m["primary_clusters"])
            # FLAG: README title is an unmarked shortening /
            # paraphrase of the manifest title in all 4 cases
            # (prefix for QINFO-006/QG-007, reworded for
            # MATSCI-008 "3D Thermal Cloak" and COSMO-009
            # "Missing Baryons via FRBs").
            self.assertNotEqual(e["title"], m["title"])
            self.assertLess(len(e["title"]), len(m["title"]))

    def test_meta_pattern_table_covers_entries(self):
        rows = re.findall(r"^\| (Quantum Info|Quantum Gravity|"
                          r"Materials|Cosmology) \|", self.readme,
                          flags=re.M)
        self.assertEqual(len(rows), 4)
        self.assertIn("Meta-Pattern: Boundary Manipulation",
                      self.readme)
        self.assertEqual(self.manifest["meta_pattern"],
                         "Boundary Manipulation")
        # README description is the manifest's first sentence;
        # the manifest adds a per-entry sentence the README drops.
        desc = self.manifest["meta_pattern_description"]
        first = desc.split(". ")[0] + "."
        self.assertIn(first, self.readme)
        self.assertGreater(len(desc), len(first))

    def test_sandbox_table_covers_entries(self):
        section = self.readme.split("### Sandbox Tests Proposed")[1]
        rows = re.findall(r"^\| ([A-Z]+-\d+) \| ([^|]+) \| "
                          r"(PROPOSED) \|", section, flags=re.M)
        short = [i.replace("C9-2026-", "") for i in self.ids]
        self.assertEqual([r[0] for r in rows], short)
        for e in self.manifest["entries"]:
            self.assertEqual(e["sandbox_test"]["status"],
                             "PROPOSED")

    def test_cross_links_resolve_but_graph_incomplete_flag(self):
        edges = re.findall(r"^([A-Z]+-\d+) \S+\[([a-z_]+)\]\S+ "
                           r"([A-Z]+-\d+)$", self.readme, flags=re.M)
        self.assertEqual(len(edges), 5)
        short = {i.replace("C9-2026-", "") for i in self.ids}
        pairs = set()
        for a, _rel, b in edges:
            self.assertIn(a, short)
            self.assertIn(b, short)
            self.assertNotEqual(a, b)
            pairs.add(frozenset((a, b)))
        self.assertEqual(len(pairs), 5)  # no duplicate edge
        # FLAG: manifest cross_links contain all 6 undirected
        # internal pairs; the README omits QG-007<->COSMO-009
        # ("vacuum_physics"), and never mentions the 2 external
        # links (C9-2021-QG-005, C9-2026-COSMO-004).
        man_pairs, external = set(), set()
        for e in self.manifest["entries"]:
            for link in e["cross_links"]:
                if link["entry_id"] in self.ids:
                    man_pairs.add(frozenset(
                        (e["entry_id"], link["entry_id"])))
                else:
                    external.add(link["entry_id"])
        self.assertEqual(len(man_pairs), 6)
        self.assertEqual(external,
                         {"C9-2021-QG-005", "C9-2026-COSMO-004"})
        self.assertNotIn("vacuum_physics", self.readme)
        self.assertNotIn("C9-2021-QG-005", self.readme)
        self.assertNotIn("C9-2026-COSMO-004", self.readme)
        # FLAG: relation-name drift on one edge.
        self.assertIn("[transformation_physics]", self.readme)
        self.assertNotIn("transformation_physics_analog",
                         self.readme)
        # The hook cites the presumably-intended QG-005 with the
        # 2026 year, and that entry file does exist.
        self.assertIn("C9-2026-QG-005", self.readme)
        self.assertIn("C9-2026-QG-005.json", ENTRIES_DIR)
        qg5 = json.loads(load("data/entries/C9-2026-QG-005.json"))
        self.assertEqual(qg5["entry_id"], "C9-2026-QG-005")

    def test_secondary_clusters_dropped_flag(self):
        # FLAG: README cluster lists are primary-only and never
        # say so; QINFO-006's hook invokes Cluster 6, which is
        # only its (unlisted) secondary cluster.
        man = {e["entry_id"]: e
               for e in self.manifest["entries"]}
        secondaries = {i: man[i]["secondary_clusters"]
                       for i in self.ids}
        self.assertEqual(secondaries, {
            "C9-2026-QINFO-006": [6], "C9-2026-QG-007": [5],
            "C9-2026-MATSCI-008": [2], "C9-2026-COSMO-009": [5]})
        self.assertNotIn("secondary", self.readme.lower())
        qinfo = self.entries[0]
        self.assertNotIn(6, qinfo["clusters"])
        self.assertIn("Cluster 6", qinfo["block"])
        # Manifest coverage counts primary+secondary (cluster 5
        # covers all 4); from the README alone cluster 5 covers 2.
        coverage = self.manifest["cluster_coverage"]
        self.assertEqual(len(coverage["5"]), 4)
        self.assertEqual(
            sum(5 in e["clusters"] for e in self.entries), 2)
        self.assertEqual(coverage["8"], [])

    # -- files section / repo resolution ---------------------------------

    def test_files_section_does_not_resolve_as_written_flag(self):
        for name in ("C9-COLLECTION-2026-0715-BOUNDARY.json",
                     "c9_deploy_collection.sh", "README.md"):
            self.assertIn(name, self.readme)
        # FLAG: none of the three is where a reader would look.
        # The manifest is at data/weekly/, not docs/ beside this
        # README, and the README never gives that path; the
        # deploy script exists nowhere (1 search hit = this
        # file); "README.md # This file" names a different file
        # -- this README's real name is the long one.
        self.assertFalse(
            DOCS_LISTING_HAS["C9-COLLECTION-2026-0715-BOUNDARY.json"])
        self.assertFalse(DOCS_LISTING_HAS["c9_deploy_collection.sh"])
        self.assertEqual(SEARCH_HITS["c9_deploy_collection"], 1)
        self.assertTrue(DOCS_LISTING_HAS[
            "README_C9-COLLECTION-2026-0715-BOUNDARY.md"])
        self.assertNotIn("data/weekly", self.readme)
        self.assertIn("README.md                                "
                      "# This file", self.readme)
        # Integration step 1 is stale for the same reason: the
        # manifest is already uploaded (data/weekly/), and step
        # 2's Termux script cannot be run -- it is not in the repo.
        self.assertIn("Upload `C9-COLLECTION-2026-0715-BOUNDARY"
                      ".json` to your Cloud-9 Assembly repo",
                      self.readme)
        self.assertIn("bash c9_deploy_collection.sh", self.readme)

    def test_entry_ids_have_no_dedicated_files_flag(self):
        # FLAG: 3 of 4 IDs have no entry file anywhere (they live
        # only inside collection/report JSONs and READMEs), and
        # the 4th resolves to a different entry altogether.
        for absent in ("C9-2026-QG-007.json",
                       "C9-2026-MATSCI-008.json",
                       "C9-2026-COSMO-009.json"):
            self.assertNotIn(absent, ENTRIES_DIR)
        temporal = json.loads(load(
            "data/entries/C9-2026-QINFO-006_temporal.json"))
        self.assertEqual(temporal["entry_id"], "C9-2026-QINFO-006")
        self.assertTrue(temporal["title"].startswith(
            "Multi-time Quantum Correlations"))
        self.assertEqual(temporal["audit_score"], 0.91)
        self.assertEqual(
            temporal["collection_metadata"]["collection_id"],
            "C9-COLLECTION-2026-0713-TEMPORAL")
        # Same ID, different title/score/collection than here.
        self.assertNotEqual(temporal["title"],
                            self.entries[0]["title"])
        self.assertNotEqual(temporal["audit_score"],
                            self.entries[0]["score"])

    # -- encoding / addressee ---------------------------------------------

    def test_mojibake_flag(self):
        # FLAG: double-encoded UTF-8 throughout the README (em
        # dashes, arrows, ">=", "Andres-Juanes" all mangled);
        # the manifest JSON carries the clean characters.
        self.assertEqual(self.readme.count("â"), 24)
        self.assertIn("AndrÃ©s-Juanes", self.readme)
        self.assertNotIn("—", self.readme)
        manifest_text = load(
            "data/weekly/C9-COLLECTION-2026-0715-BOUNDARY.json"
        ).decode("utf-8")
        self.assertIn("Andrés-Juanes", manifest_text)
        self.assertNotIn("â", manifest_text)

    def test_compiled_for_jason_flag(self):
        # FLAG: addressed to "Jason" with second-person hooks
        # about "your" SNN/INRC/TNG work; the repo is Dean's and
        # no Jason is identified anywhere in the file.
        self.assertIn("Compiled for Jason / Cloud-9 Assembly "
                      "Project", self.readme)
        self.assertIn("your INRC neuromorphic submission",
                      self.readme)
        self.assertNotIn("Dean", self.readme)


if __name__ == "__main__":
    unittest.main()
