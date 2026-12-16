"""Correspondence guard for docs/C9-COLLECTION-2026-0805-WEEKLYSCIENCE-README.md.

What this computes
------------------
Checks the August 5, 2026 weekly-science collection README
against the files fetched from master 2026-12-16: the manifest
and entries JSON, which actually live at data/weekly/C9-
COLLECTION-2026-0805-WEEKLYSCIENCE-{MANIFEST,ENTRIES}.json, the
data/entries/ listing (36 files), the docs/ listing (134
entries), and code search.  Files resolve repo-layout first
(parents[1] of tests/), then the sandbox sources/
weeklyscience-0805/ fallback.

Checked: the quick-reference table lists 17 distinct entries;
stated total, layer counts, domain breakdown, A_c range and
mean all recompute from the table and match the manifest and
entries files entry-for-entry (ID, score, layer, clusters,
domain); meta-pattern entry lists resolve into the table; the
file-structure tree and sync notes are checked against the
repo as fetched.

What this does NOT show
-----------------------
Anything about the 17 papers, whether Layer 1 / the scores are
deserved, or whether the meta-patterns are real.  No source is
fetched; several entries carry no DOI/arXiv in the entries
file and that provenance gap is only noted, not resolved.
"A_c" here is the curator's assembly/audit score (manifest:
"score", entries file: "assembly_score"), not a measured
assembly index, and nothing recomputes it from physics.

Flags found (asserted at their true values below, not fudged):
  * FILE-STRUCTURE TREE IS FICTIONAL AS DRAWN: it shows a
    folder C9-COLLECTION-2026-0805-WEEKLYSCIENCE/ containing
    MANIFEST.json, ENTRIES.json and "README.md # This file".
    No such folder exists; the two JSONs are in data/weekly/,
    this README is flat in docs/ under its long name, and the
    README never gives the data/weekly/ path.  (Code search
    for the MANIFEST filename finds only this README, because
    the JSONs' own text never names themselves.)
  * ENTRY IDs COLLIDE WITH OTHER ENTRIES: only 3 of the 17 IDs
    have anything in data/entries/, and all 3 are different
    entries -- QINFO-006 there is "Multi-time Quantum
    Correlations" (0.91; here "Reversal of Quantum Scrambling",
    0.92, and a third title in the 2026-07-15 boundary
    collection, 0.94); QG-006 there is "Ghost Murmur" (0.71,
    clusters 2,3,6,7; here "Maximum-Entropy Conjecture for
    Binary Black Hole Mergers", 0.91, clusters 2,7); COSMO-005
    there is "Persistent Homology of Cosmic Web Filaments"
    (0.81, layer L1/L2, 2026-08-13 cosmology collection; here
    "Supermassive Stars... Little Red Dots", 0.86, L1).
    ASTROBIO-006 has only a suffixed namesake, ASTROBIO-006-
    KDWARF (K-dwarf biospheres, 0.91), not the erythrulose
    entry (0.84).  The other 13 IDs have no entry file at all.
    QG-007 likewise means the truncated photon in the boundary
    collection and a quark-gluon-plasma entry here.
  * META-PATTERN 2 CITES A MATERIAL NO ENTRY COVERS: the prose
    (and manifest description) invoke "magnetic entropy
    switches sharply in Sr3CuIrO6", but no listed entry is
    about Sr3CuIrO6 -- the linked MATSCI-005 is plasmonic
    dipole synchronization, and the magnetism entry MATSCI-006
    (RuO2 altermagnetism) is not linked to the pattern.
    MATSCI-005 is also double-booked into patterns 1 and 2.
  * CURATOR NAME DRIFT: README "C9 Assembly Engine (Kimi
    K2.7)" vs manifest generated_by "C9 Assembly Curator
    (Kimi)" -- same session timestamp, different name/version.
  * TITLES TRUNCATED IN TABLE: 14 of 17 quick-reference titles
    end in "..." cut mid-phrase (full titles are in the JSONs);
    the 3 untruncated ones are exactly the shortest.
  * MOJIBAKE: double-encoded UTF-8 in the README (15 mangled
    sequences; box-drawing tree, en dash, RuO2 subscript,
    Sr3CuIrO6 subscripts); the JSONs are clean.
  * PRIORITISATION VS PRIORITY SCORES: sync notes prioritise
    QINFO-007, QINFO-009, QG-006; in the entries file 007/009
    top the priority scores (4.9) but QG-006 (4.85) is tied
    with QINFO-008, which is not mentioned.
  * SCORE NAME DRIFT: README calls the numbers "A_c"; the
    manifest calls them "score", the entries file
    "assembly_score".  Nothing defines A_c in the package.
"""

import json
import re
import statistics
import unittest
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_SLUG = "weeklyscience-0805"
_FILES = {
    "docs/C9-COLLECTION-2026-0805-WEEKLYSCIENCE-README.md":
        "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-README.md",
    "data/weekly/C9-COLLECTION-2026-0805-WEEKLYSCIENCE-"
    "MANIFEST.json":
        "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-MANIFEST.json",
    "data/weekly/C9-COLLECTION-2026-0805-WEEKLYSCIENCE-"
    "ENTRIES.json":
        "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-ENTRIES.json",
    "data/entries/C9-2026-QG-006.json": "C9-2026-QG-006.json",
    "data/entries/C9-2026-COSMO-005.json":
        "C9-2026-COSMO-005.json",
    "data/entries/C9-2026-ASTROBIO-006-KDWARF.json":
        "C9-2026-ASTROBIO-006-KDWARF.json",
}

# Verified live 2026-12-16: docs/ (134 entries) and root listings
# contain neither JSON nor a collection folder; data/weekly/
# contains both JSONs; data/entries/ (36 files) contains only
# the three colliding namesakes below for these 17 IDs.
DOCS_HAS = {
    "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-README.md": True,
    "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-MANIFEST.json": False,
    "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-ENTRIES.json": False,
    "C9-COLLECTION-2026-0805-WEEKLYSCIENCE": False,  # no folder
}
ENTRIES_DIR_RELEVANT = {
    "C9-2026-QINFO-006_temporal.json",
    "C9-2026-QG-006.json",
    "C9-2026-COSMO-005.json",
    "C9-2026-ASTROBIO-006-KDWARF.json",
}
PRIOR_COLLECTION = ("data/weekly/C9-COLLECTION-2026-0614-"
                    "WEEKLYSCIENCE-FULL.json")  # exists, per search


def load(repo_path):
    for cand in (_HERE.parent / repo_path,
                 _HERE.parent / "sources" / _SLUG
                 / _FILES[repo_path]):
        if cand.is_file():
            return cand.read_bytes()
    raise FileNotFoundError(repo_path)


def parse_table(readme):
    rows = []
    for line in readme.splitlines():
        m = re.match(r"\| (C9-2026-[A-Z]+-\d+) \| ([^|]+?) \| "
                     r"([\d.]+) \| (L\d) \| ([^|]+?) \|", line)
        if m:
            rows.append({
                "id": m.group(1), "title": m.group(2).strip(),
                "score": float(m.group(3)),
                "layer": m.group(4),
                "clusters": [int(c[1:]) for c in
                             m.group(5).split(", ")],
            })
    return rows


class TestWeeklyscience0805Readme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = load(
            "docs/C9-COLLECTION-2026-0805-WEEKLYSCIENCE-"
            "README.md").decode("utf-8")
        cls.manifest = json.loads(load(
            "data/weekly/C9-COLLECTION-2026-0805-"
            "WEEKLYSCIENCE-MANIFEST.json"))
        cls.entries_file = json.loads(load(
            "data/weekly/C9-COLLECTION-2026-0805-"
            "WEEKLYSCIENCE-ENTRIES.json"))
        cls.rows = parse_table(cls.readme)
        cls.ids = [r["id"] for r in cls.rows]

    # -- counts and arithmetic -------------------------------------------

    def test_total_and_layers_recompute(self):
        self.assertIn("| Total Entries | 17 |", self.readme)
        self.assertEqual(len(self.rows), 17)
        self.assertEqual(len(set(self.ids)), 17)  # no duplicates
        self.assertEqual(self.manifest["entry_count"], 17)
        self.assertEqual(len(self.manifest["entries"]), 17)
        self.assertEqual(len(self.entries_file["entries"]), 17)
        for label, n in (("Layer 1 (Established Physics)", 17),
                         ("Layer 2 (Speculative)", 0),
                         ("Layer 3 (Mathematical Fiction)", 0)):
            self.assertIn(f"| {label} | {n} |", self.readme)
        self.assertTrue(all(r["layer"] == "L1" for r in self.rows))
        self.assertEqual(self.manifest["layer_distribution"],
                         {"L1": 17, "L2": 0, "L3": 0})
        self.assertIn("All entries assigned Layer 1", self.readme)
        self.assertIn("No Layer 3 items included", self.readme)

    def test_score_range_and_mean_recompute(self):
        scores = [r["score"] for r in self.rows]
        self.assertIn("| Mean A_c | 0.887 |", self.readme)
        self.assertAlmostEqual(sum(scores), 15.08, places=9)
        self.assertAlmostEqual(sum(scores) / len(scores),
                               0.8870588235294118, places=12)
        self.assertEqual(round(sum(scores) / len(scores), 3),
                         0.887)
        self.assertEqual((min(scores), max(scores)), (0.84, 0.93))
        self.assertIn("0.84", self.readme)
        self.assertIn("0.93", self.readme)
        stats = self.manifest["score_statistics"]
        self.assertEqual(stats, {"min": 0.84, "max": 0.93,
                                 "mean": 0.887, "median": 0.89})
        self.assertEqual(statistics.median(scores), 0.89)

    def test_domain_breakdown_recomputes(self):
        stated = dict(re.findall(
            r"- \*\*([^*]+)\*\*: (\d+) entries", self.readme))
        stated = {k: int(v) for k, v in stated.items()}
        self.assertEqual(sum(stated.values()), 17)
        self.assertEqual(stated, self.manifest[
            "domain_distribution"])
        actual = Counter(e["domain"] for e in
                         self.entries_file["entries"])
        self.assertEqual(dict(actual), stated)
        # ID prefixes corroborate the split: 7 QINFO, 3 MATSCI,
        # 3 COSMO, 2 QG (split across the two QG domain labels),
        # 1 MATH, 1 ASTROBIO.
        prefixes = Counter(i.split("-")[2] for i in self.ids)
        self.assertEqual(prefixes, {"QINFO": 7, "MATSCI": 3,
                                    "COSMO": 3, "QG": 2,
                                    "MATH": 1, "ASTROBIO": 1})

    # -- README <-> JSON correspondence -----------------------------------

    def test_table_matches_manifest_and_entries(self):
        man = {e["entry_id"]: e for e in self.manifest["entries"]}
        ent = {e["entry_id"]: e
               for e in self.entries_file["entries"]}
        self.assertEqual(self.ids, list(man))
        self.assertEqual(self.ids, list(ent))
        for r in self.rows:
            m, e = man[r["id"]], ent[r["id"]]
            self.assertEqual(r["score"], m["score"])
            self.assertEqual(r["score"], e["assembly_score"])
            self.assertEqual(r["layer"], f"L{m['layer']}")
            self.assertEqual(r["layer"], f"L{e['layer']}")
            self.assertEqual(r["clusters"], m["clusters"])
            self.assertEqual(r["clusters"], e["clusters"])
            self.assertEqual(m["title"], e["title"])
            # FLAG: table title is the full title truncated with
            # "..." (14 of 17) or, for the 3 shortest, verbatim.
            if r["title"].endswith("..."):
                self.assertTrue(m["title"].startswith(
                    r["title"][:-3].rstrip()))
            elif r["id"] == "C9-2026-MATSCI-006":
                # Untruncated but mojibake: RuO<sub>2> mangled,
                # so it does not string-equal the JSON title.
                self.assertIn("RuO", r["title"])
                self.assertNotEqual(r["title"], m["title"])
            else:
                self.assertEqual(r["title"], m["title"])
        truncated = sum(r["title"].endswith("...")
                        for r in self.rows)
        self.assertEqual(truncated, 14)

    def test_identity_and_curator_drift_flag(self):
        self.assertIn("# C9-COLLECTION-2026-0805-WEEKLYSCIENCE",
                      self.readme)
        self.assertEqual(self.manifest["collection_id"],
                         "C9-COLLECTION-2026-0805-WEEKLYSCIENCE")
        self.assertEqual(self.entries_file["collection_id"],
                         "C9-COLLECTION-2026-0805-WEEKLYSCIENCE")
        self.assertIn("Generated: 2026-08-05", self.readme)
        self.assertIn("Session: 2026-08-05 22:53 PDT", self.readme)
        self.assertEqual(self.manifest["session_timestamp"],
                         "2026-08-05T22:53:00-07:00")
        # FLAG: same session, two curator identities.
        self.assertIn("Curator: C9 Assembly Engine (Kimi K2.7)",
                      self.readme)
        self.assertEqual(self.manifest["generated_by"],
                         "C9 Assembly Curator (Kimi)")

    def test_meta_patterns_resolve(self):
        blocks = re.findall(r"\*\*Entries:\*\* ([^\n]+)",
                            self.readme)
        self.assertEqual(len(blocks), 3)
        linked = [[i.strip() for i in b.split(",")]
                  for b in blocks]
        man = [p["linked_entries"]
               for p in self.manifest["meta_patterns"]]
        self.assertEqual(linked, man)
        for group in linked:
            for entry_id in group:
                self.assertIn(entry_id, self.ids)
            self.assertEqual(len(group), len(set(group)))
        names = [p["pattern_name"]
                 for p in self.manifest["meta_patterns"]]
        for name in names:
            self.assertIn(name, self.readme)
        # FLAG: MATSCI-005 is double-booked (patterns 1 and 2);
        # 9 distinct entries are linked, 8 are in no pattern.
        flat = [i for g in linked for i in g]
        self.assertEqual(Counter(flat)["C9-2026-MATSCI-005"], 2)
        self.assertEqual(len(set(flat)), 9)

    def test_meta_pattern2_orphan_material_flag(self):
        # FLAG: Sr3CuIrO6 magnetic-entropy prose (mojibake
        # subscripts in README, plain in manifest) matches no
        # listed entry; the magnetism entry MATSCI-006 (RuO2)
        # is not linked to pattern 2, whose materials link is
        # the plasmonic MATSCI-005.
        self.assertIn("Sr3CuIrO6",
                      self.manifest["meta_patterns"][1]
                      ["description"])
        titles = " ".join(e["title"] for e in
                          self.entries_file["entries"])
        self.assertNotIn("Sr3CuIrO6", titles)
        self.assertNotIn("entropy switch", titles.lower())
        pattern2 = self.manifest["meta_patterns"][1]
        self.assertNotIn("C9-2026-MATSCI-006",
                         pattern2["linked_entries"])
        self.assertIn("C9-2026-MATSCI-005",
                      pattern2["linked_entries"])

    # -- file structure / repo resolution ---------------------------------

    def test_file_structure_tree_does_not_resolve_flag(self):
        for name in ("C9-COLLECTION-2026-0805-WEEKLYSCIENCE-"
                     "MANIFEST.json",
                     "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-"
                     "ENTRIES.json", "README.md"):
            self.assertIn(name, self.readme)
        # FLAG: no such folder, JSONs are in data/weekly/ (path
        # never given), and "README.md # This file" is not this
        # file's name or location.
        self.assertFalse(DOCS_HAS[
            "C9-COLLECTION-2026-0805-WEEKLYSCIENCE"])
        self.assertFalse(DOCS_HAS[
            "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-MANIFEST.json"])
        self.assertFalse(DOCS_HAS[
            "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-ENTRIES.json"])
        self.assertTrue(DOCS_HAS[
            "C9-COLLECTION-2026-0805-WEEKLYSCIENCE-README.md"])
        self.assertNotIn("data/weekly", self.readme)
        self.assertIn("# This file", self.readme)

    def test_prior_collection_reference_resolves(self):
        # The one outward reference that does resolve: the
        # 2026-06-14 collection exists at data/weekly/ (path
        # again not given in the README).
        self.assertIn("C9-COLLECTION-2026-0614-WEEKLYSCIENCE-"
                      "FULL", self.readme)
        self.assertTrue(PRIOR_COLLECTION.startswith("data/weekly/"))

    def test_entry_id_collisions_flag(self):
        # FLAG: 13 of 17 IDs have no data/entries/ file; the
        # remaining namesakes are different entries (see module
        # docstring).  Asserted at true values:
        qg6 = json.loads(load("data/entries/C9-2026-QG-006.json"))
        self.assertEqual(qg6["entry_id"], "C9-2026-QG-006")
        self.assertTrue(qg6["title"].startswith("Ghost Murmur"))
        self.assertEqual(qg6["audit_score"], 0.71)
        self.assertEqual(qg6["clusters"], [2, 3, 6, 7])
        row = self.rows[self.ids.index("C9-2026-QG-006")]
        self.assertEqual(row["score"], 0.91)
        self.assertEqual(row["clusters"], [2, 7])

        cosmo = json.loads(load(
            "data/entries/C9-2026-COSMO-005.json"))
        self.assertTrue(cosmo["title"].startswith(
            "Persistent Homology"))
        self.assertEqual(cosmo["assembly_index_score"], 0.81)
        self.assertEqual(cosmo["layer_assignment"], "L1/L2")
        row = self.rows[self.ids.index("C9-2026-COSMO-005")]
        self.assertEqual((row["score"], row["layer"]), (0.86, "L1"))

        kdwarf = json.loads(load(
            "data/entries/C9-2026-ASTROBIO-006-KDWARF.json"))
        self.assertEqual(kdwarf["entry_id"],
                         "C9-2026-ASTROBIO-006-KDWARF")
        self.assertEqual(kdwarf["audit_score"], 0.91)
        row = self.rows[self.ids.index("C9-2026-ASTROBIO-006")]
        self.assertEqual(row["score"], 0.84)
        self.assertIn("Erythrulose", row["title"])
        # QINFO-006's namesake is the temporal entry (checked in
        # the boundary-collection guard); here it is a third
        # distinct title/score for the same ID.
        self.assertIn("C9-2026-QINFO-006_temporal.json",
                      ENTRIES_DIR_RELEVANT)
        row = self.rows[self.ids.index("C9-2026-QINFO-006")]
        self.assertTrue(row["title"].startswith(
            "Reversal of Quantum Scrambling"))
        self.assertEqual(row["score"], 0.92)

    # -- sync notes, encoding, naming --------------------------------------

    def test_sandbox_priorities_flag(self):
        self.assertIn("Sandbox tests pending for all entries; "
                      "prioritize QINFO-007, QINFO-009, QG-006",
                      self.readme)
        statuses = Counter(e["sandbox_status"] for e in
                           self.entries_file["entries"])
        self.assertEqual(statuses, {"NOT_TESTED": 17})
        prio = {e["entry_id"]: e["priority"] for e in
                self.entries_file["entries"]}
        self.assertEqual(prio["C9-2026-QINFO-007"], 4.9)
        self.assertEqual(prio["C9-2026-QINFO-009"], 4.9)
        # FLAG: QG-006 (4.85) is tied with unmentioned QINFO-008.
        self.assertEqual(prio["C9-2026-QG-006"], 4.85)
        self.assertEqual(prio["C9-2026-QINFO-008"], 4.85)
        self.assertEqual(max(prio.values()), 4.9)

    def test_mojibake_flag(self):
        # FLAG: double-encoded UTF-8 (tree glyphs, en dash,
        # subscripts); JSONs carry clean characters.
        self.assertEqual(self.readme.count("â"), 15)
        self.assertNotIn("—", self.readme)
        entries_text = load(
            "data/weekly/C9-COLLECTION-2026-0805-"
            "WEEKLYSCIENCE-ENTRIES.json").decode("utf-8")
        self.assertIn("RuO₂", entries_text)
        self.assertNotIn("â", entries_text)

    def test_score_naming_drift_flag(self):
        # FLAG: README "A_c" = manifest "score" = entries
        # "assembly_score"; A_c is never defined in the package.
        self.assertIn("A_c Range", self.readme)
        self.assertIn("Mean A_c", self.readme)
        self.assertNotIn("assembly_score", self.readme)
        self.assertNotIn("audit_score", self.readme)
        self.assertIn("score", self.manifest["entries"][0])
        self.assertIn("assembly_score",
                      self.entries_file["entries"][0])


if __name__ == "__main__":
    unittest.main()
