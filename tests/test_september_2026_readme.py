"""Correspondence guard for research/collections/2026-09/README_SEPTEMBER_2026.md.

What this computes
------------------
Checks the September 2026 collection README (stated 30 entries,
compiled 2026-09-12) against the files fetched from master
2026-12-16: the collection JSON it names
(C9-COLLECTION-2026-09-SCIENCE.json, 30 entries), the sibling
weekly collection JSON in the same directory, the one individual
entry file that resolves (entries/C9-2026-SUBHALO-009.json), and
the live directory listings of research/collections/2026-09/
(5 files + entries/) and entries/ (7 files).  Files resolve
repo-layout first (parents[1] of tests/), then the sandbox
sources/september-2026/ fallback.

Checked structurally: stated count vs entries actually in the
JSON and vs IDs actually named in the README, no duplicate IDs,
every README-named ID resolving (or flagged where it does not),
layer/score/cluster/domain arithmetic recomputed from the JSON
entries, Top-5 ordering and membership, the Files section
against the fetched tree, and ID collisions with the sibling
weekly collection.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about the science in the entries.  Scores, layers and
clusters are treated as bookkeeping labels whose internal
arithmetic can be checked; whether 0.87 for a Big Bounce or
"Layer 1" for a Millennium Prize claim is deserved cannot be
settled from these files, and no external source is consulted.
Entry titles are compared as strings, not verified as reports
of real papers.

Flags found (asserted at their true values below, not fudged):
  * README NAMES ONLY 15 OF 30: the README mentions 15 unique
    entry IDs (19 mentions); 16 of the 30 JSON entries are never
    named.  The stated 30 matches the JSON, not the README list.
  * TOP-5 ENTRY NOT IN COLLECTION: #3 C9-2026-SUBHALO-009
    (0.94, the stated score maximum) is absent from the
    collection JSON's 30 entries; it exists only as
    entries/C9-2026-SUBHALO-009.json.  The JSON maximum is
    0.91 (PHYS-005), which the Top 5 omits.
  * TOP 5 NOT IN SCORE ORDER: printed 0.88, 0.87, 0.94, 0.86,
    0.85 -- the highest score sits third.
  * LAYER COUNT WRONG: header/JSON say L1=28, L2=2, but the
    entries recompute to L1=26, L2=4, and the README's own
    Layer 2 section lists 4 entries, contradicting its header.
  * SCORE MEAN WRONG THREE WAYS: README mean 0.73, JSON
    average_audit_score 0.76, recomputed mean 0.7653 (0.77).
    Stated range max 0.94 is SUBHALO-009, not in the JSON.
  * CLUSTER TABLE IRRECONCILABLE: stated counts sum to 30
    (one cluster per entry) but entries carry 37 cluster
    assignments; recomputed membership is cluster 3=22 (stated
    12), 8=4 (5), 5=4 (4), 6=2 (4), 1=2 (2), 2=3 (3), and
    clusters 4 and 7 are absent from the table entirely.
    Primary-cluster-only counting (18/3/3/2/2/2) matches
    neither.  Percentages are correct for the stated counts.
  * DOMAIN TABLE UNVERIFIABLE: 9/8/10/3 sums to 30, but
    entries carry no domain field, and ID prefixes give
    COSMO=12, PHYS=7, NEURO=3, MATSCI=3, others 1 each --
    no obvious mapping yields Biology/Medicine=10.
  * "INDIVIDUAL ENTRY JSONS (30 FILES)" FALSE: entries/ holds
    7 files total (4 JSON, 2 README, 1 PNG); only SUBHALO-009
    -- the entry missing from the JSON -- is among them.
    29 of the 30 JSON entries have no individual file, and
    3 of the 4 entry JSONs present belong to no entry here.
  * ID COLLISIONS WITH SIBLING COLLECTION: COSMO-007..016
    (10 IDs) are reused in the Sep 13-18 weekly collection
    for entirely different titles/scores/layers, e.g.
    COSMO-014 is the universe portrait here (0.85) and
    black-hole winds there (0.90); COSMO-016 is Chariklo
    here, which the weekly calls COSMO-007.  IDs do not
    identify entries across the two collections in this dir.
  * DATE WINDOW: "September 1-12" but entry dates run only
    2026-09-06..12 (19 of 30 dated 09-11); none Sep 1-5.
  * STATUS STALE: "Ready for GitHub upload" / "Merge with
    existing collections" -- the file is already in the repo.
"""

import collections
import json
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("research") / "collections" / "2026-09"
_CANDIDATES = [
    _HERE.parent / _REL,                       # repo layout
    _HERE.parent / "sources" / "september-2026",  # sandbox fallback
]

# Live listings fetched 2026-12-16 from master (tree 323d4247...).
DIR_LISTING = {
    "C9-COLLECTION-2026-09-SCIENCE.json": 14540,
    "C9-COLLECTION-2026-0913-0918-WEEKLYSCIENCE.json": 27276,
    "C9-COLLECTION-2026-0918_manifest.json": 464,
    "README-C9-COLLECTION-2026-0913-0918.md": 5642,
    "README_SEPTEMBER_2026.md": 6735,
    "entries": 0,  # directory
}
ENTRIES_LISTING = {
    "C9-2026-BIO-006_mitochondrial_polariton.json": 13155,
    "C9-2026-LING-006.json": 3612,
    "C9-2026-SUBHALO-009.json": 5170,
    "C9-EXP-2026-0915-SNN-001.json": 3881,
    "README_C9-2026-BIO-006.md": 11697,
    "README_SUBHALO9.md": 7100,
    "c9_sandbox_mitochondrial_polariton.png": 78698,
}
ID_RE = re.compile(r"C9-2026-[A-Z]+-\d+")


def load(name):
    for root in _CANDIDATES:
        path = root / name
        if path.is_file():
            return path.read_bytes()
    raise FileNotFoundError(name)


class TestSeptember2026Readme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme_bytes = load("README_SEPTEMBER_2026.md")
        cls.readme = cls.readme_bytes.decode("utf-8")
        cls.data = json.loads(
            load("C9-COLLECTION-2026-09-SCIENCE.json"))
        cls.sibling = json.loads(load(
            "C9-COLLECTION-2026-0913-0918-WEEKLYSCIENCE.json"))
        cls.subhalo = json.loads(
            load("entries/C9-2026-SUBHALO-009.json"))
        cls.entries = cls.data["entries"]
        cls.by_id = {e["entry_id"]: e for e in cls.entries}
        cls.named = ID_RE.findall(cls.readme)

    # -- identity / stated count vs listed ------------------------------

    def test_identity_and_header(self):
        self.assertIn("# Cloud-9 September 2026 Science Collection",
                      self.readme)
        self.assertIn("C9-COLLECTION-2026-09-SCIENCE", self.readme)
        self.assertIn("**Date Compiled:** 2026-09-12", self.readme)
        self.assertEqual(self.data["collection_id"],
                         "C9-COLLECTION-2026-09-SCIENCE")
        self.assertEqual(self.data["date_compiled"], "2026-09-12")
        self.assertEqual(len(self.readme_bytes),
                         DIR_LISTING["README_SEPTEMBER_2026.md"])

    def test_stated_30_matches_json_not_readme_list(self):
        m = re.search(r"\*\*Total Entries:\*\* (\d+)", self.readme)
        self.assertEqual(int(m.group(1)), 30)
        self.assertEqual(self.data["total_entries"], 30)
        self.assertEqual(len(self.entries), 30)
        # No duplicate IDs in the JSON.
        self.assertEqual(len(self.by_id), 30)
        # FLAG: the README itself names only 15 unique IDs in 19
        # mentions; 16 of 30 JSON entries are never listed in it
        # (the 15th named ID, SUBHALO-009, is not in the JSON).
        self.assertEqual(len(self.named), 19)
        self.assertEqual(len(set(self.named)), 15)
        unnamed = set(self.by_id) - set(self.named)
        self.assertEqual(len(unnamed), 16)

    def test_named_ids_resolve_except_subhalo(self):
        # FLAG: 14 of 15 named IDs are JSON entries; SUBHALO-009
        # is not, though its individual file exists in entries/.
        resolved = set(self.named) & set(self.by_id)
        self.assertEqual(len(resolved), 14)
        self.assertEqual(set(self.named) - set(self.by_id),
                         {"C9-2026-SUBHALO-009"})
        self.assertIn("C9-2026-SUBHALO-009.json", ENTRIES_LISTING)
        self.assertEqual(self.subhalo["entry_id"],
                         "C9-2026-SUBHALO-009")
        self.assertEqual(self.subhalo["audit_score"], 0.94)
        self.assertEqual(self.subhalo["layer"], 1)
        self.assertEqual(self.subhalo["cluster_assignments"],
                         [3, 4, 6])

    def test_entry_schema_uniform(self):
        keys = {tuple(sorted(e)) for e in self.entries}
        self.assertEqual(len(keys), 1)
        self.assertEqual(keys.pop(), (
            "clusters", "date", "entry_id", "key_finding", "layer",
            "score", "significance", "source", "title"))
        for e in self.entries:
            self.assertIn(e["layer"], (1, 2))
            self.assertGreaterEqual(e["score"], 0.0)
            self.assertLessEqual(e["score"], 1.0)
            self.assertTrue(e["clusters"])

    # -- Top 5 -----------------------------------------------------------

    def _top5(self):
        sec = self.readme.split("## 🔥 Top 5")[1].split("---")[0]
        rows = re.findall(
            r"### (\d)\. (C9-2026-[A-Z]+-\d+):[^\n]*\n"
            r"- \*\*Score:\*\* ([\d.]+)\n- \*\*Layer:\*\* (\d)",
            sec)
        return [(int(n), i, float(s), int(layer))
                for n, i, s, layer in rows]

    def test_top5_membership_order_and_scores(self):
        top = self._top5()
        self.assertEqual([t[0] for t in top], [1, 2, 3, 4, 5])
        self.assertEqual([t[1] for t in top], [
            "C9-2026-MATH-001", "C9-2026-COSMO-006",
            "C9-2026-SUBHALO-009", "C9-2026-NEURO-004",
            "C9-2026-COSMO-014"])
        self.assertEqual([t[2] for t in top],
                         [0.88, 0.87, 0.94, 0.86, 0.85])
        # FLAG: not in descending score order (0.94 is third).
        scores = [t[2] for t in top]
        self.assertNotEqual(scores, sorted(scores, reverse=True))
        # Printed score/layer match the JSON for the 4 members
        # present, and the entry file for SUBHALO-009.
        for _, eid, score, layer in top:
            src = self.by_id.get(eid, self.subhalo)
            self.assertEqual(src.get("score",
                                     src.get("audit_score")), score)
            self.assertEqual(src["layer"], layer)
        # FLAG: the JSON's actual highest score, PHYS-005 0.91,
        # is not in the Top 5 (it appears only in highlights).
        best = max(self.entries, key=lambda e: e["score"])
        self.assertEqual((best["entry_id"], best["score"]),
                         ("C9-2026-PHYS-005", 0.91))
        self.assertNotIn("C9-2026-PHYS-005", [t[1] for t in top])

    # -- layers / scores -------------------------------------------------

    def test_layer_distribution_flag(self):
        self.assertIn("**Layer Distribution:** L1=28, L2=2",
                      self.readme)
        self.assertEqual(self.data["layer_distribution"],
                         {"L1": 28, "L2": 2})
        # FLAG: recomputed from the 30 entries it is 26/4.
        actual = collections.Counter(e["layer"]
                                     for e in self.entries)
        self.assertEqual(actual, {1: 26, 2: 4})
        self.assertEqual(28 + 2, 30)  # sums right, split wrong
        # The README's own Layer 2 section lists the true 4.
        sec = self.readme.split("Layer 2 (Speculative) Entries")[1]
        sec = sec.split("---")[0]
        listed = ID_RE.findall(sec)
        self.assertEqual(listed, ["C9-2026-COSMO-006",
                                  "C9-2026-PHYS-008",
                                  "C9-2026-ASTROBIO-006",
                                  "C9-2026-SETI-002"])
        self.assertEqual(
            {e["entry_id"] for e in self.entries
             if e["layer"] == 2}, set(listed))
        for eid in listed:  # printed scores match JSON
            self.assertIn(f"({self.by_id[eid]['score']:.2f})", sec)

    def test_score_range_and_mean_flag(self):
        self.assertIn("**Score Range:** 0.55–0.94 (mean 0.73)",
                      self.readme)
        self.assertEqual(self.data["score_range"],
                         {"min": 0.55, "max": 0.94, "mean": 0.73})
        scores = [e["score"] for e in self.entries]
        self.assertEqual(min(scores), 0.55)
        # FLAG: JSON max is 0.91; 0.94 is SUBHALO-009, absent.
        self.assertEqual(max(scores), 0.91)
        mean = sum(scores) / len(scores)
        self.assertAlmostEqual(mean, 0.7653333333, places=9)
        self.assertEqual(round(mean, 2), 0.77)
        # FLAG: three different means -- README 0.73, JSON
        # average_audit_score 0.76, recomputed 0.77.  Adding
        # SUBHALO-009 as a 31st entry gives 0.7710, still not
        # 0.73 or 0.76, so no inclusion choice reconciles them.
        self.assertEqual(self.data["average_audit_score"], 0.76)
        self.assertAlmostEqual((sum(scores) + 0.94) / 31,
                               0.7709677419, places=9)

    def test_highlight_scores_match_json(self):
        # Every "**Entry:** ID / **Score:** x" pair in the
        # highlight sections matches the JSON entry.
        pairs = re.findall(
            r"\*\*Entry:\*\* (C9-2026-[A-Z]+-\d+)\s*\n"
            r"\*\*Score:\*\* ([\d.]+)", self.readme)
        self.assertEqual(len(pairs), 9)
        for eid, score in pairs:
            self.assertEqual(self.by_id[eid]["score"], float(score))

    # -- domain / cluster tables -----------------------------------------

    def test_domain_table_flag(self):
        rows = re.findall(r"\| \*\*([^*]+)\*\* \| (\d+) \|",
                          self.readme)
        self.assertEqual([(d, int(n)) for d, n in rows], [
            ("Space/Cosmology", 9), ("Physics/Quantum", 8),
            ("Biology/Medicine", 10), ("Materials/Energy", 3)])
        self.assertEqual(sum(int(n) for _, n in rows), 30)
        self.assertEqual(self.data["domains"], {
            "space_cosmology": 9, "physics_quantum": 8,
            "biology_medicine": 10, "materials_energy": 3})
        # FLAG: entries have no domain field to recompute from,
        # and ID prefixes (the only domain signal present) give
        # COSMO=12 alone > Space/Cosmology=9, NEURO+BIO=4 vs
        # Biology/Medicine=10.  The table is unverifiable as
        # filed and inconsistent with the prefix signal.
        self.assertTrue(all("domain" not in e
                            for e in self.entries))
        prefixes = collections.Counter(
            e["entry_id"].split("-")[2] for e in self.entries)
        self.assertEqual(prefixes, {
            "COSMO": 12, "PHYS": 7, "NEURO": 3, "MATSCI": 3,
            "MATH": 1, "BIO": 1, "ASTROBIO": 1, "ASTRO": 1,
            "SETI": 1})

    def test_cluster_table_flag(self):
        rows = re.findall(
            r"\| Cluster (\d) \([^)]+\) \| (\d+) \| (\d+)% \|",
            self.readme)
        stated = {int(c): int(n) for c, n, _ in rows}
        self.assertEqual(stated,
                         {3: 12, 8: 5, 5: 4, 6: 4, 1: 2, 2: 3})
        self.assertEqual(sum(stated.values()), 30)
        # Percentages are correct roundings of stated/30.
        for c, n, pct in rows:
            self.assertEqual(int(pct), round(int(n) / 30 * 100))
        # FLAG: entries carry 37 assignments, so a table summing
        # to 30 cannot be membership counts; recomputed
        # membership disagrees on clusters 3, 8 and 6, and
        # primary-cluster-only counting matches neither.
        actual = collections.Counter(
            c for e in self.entries for c in e["clusters"])
        self.assertEqual(dict(actual),
                         {1: 2, 2: 3, 3: 22, 5: 4, 6: 2, 8: 4})
        self.assertEqual(sum(actual.values()), 37)
        primary = collections.Counter(e["clusters"][0]
                                      for e in self.entries)
        self.assertEqual(dict(primary),
                         {1: 2, 2: 2, 3: 18, 5: 3, 6: 2, 8: 3})
        self.assertNotEqual(stated, dict(actual))
        self.assertNotEqual(stated, dict(primary))
        # Clusters 4 and 7 never appear (SUBHALO-009, absent
        # from the JSON, is the only cluster-4 carrier named).
        self.assertNotIn(4, actual)
        self.assertNotIn(7, actual)

    # -- files / links / dates / collisions ------------------------------

    def test_files_section_flag(self):
        self.assertIn("`C9-COLLECTION-2026-09-SCIENCE.json`",
                      self.readme)
        self.assertIn("`README_SEPTEMBER_2026.md`", self.readme)
        self.assertIn("Individual entry JSONs (30 files)",
                      self.readme)
        for name in ("C9-COLLECTION-2026-09-SCIENCE.json",
                     "README_SEPTEMBER_2026.md"):
            self.assertIn(name, DIR_LISTING)
        # FLAG: entries/ holds 7 files, not 30 entry JSONs:
        # 4 JSON + 2 README + 1 PNG.  Only SUBHALO-009 (not a
        # JSON-collection entry) matches a named ID; 29 of 30
        # JSON entries have no individual file, and the other
        # 3 entry JSONs (BIO-006, LING-006, EXP SNN) belong to
        # no entry in this collection.
        self.assertEqual(len(ENTRIES_LISTING), 7)
        jsons = [n for n in ENTRIES_LISTING if n.endswith(".json")]
        self.assertEqual(len(jsons), 4)
        matched = [n for n in jsons
                   if any(n.startswith(eid) for eid in self.by_id)]
        self.assertEqual(matched, [])
        # The README also never mentions the sibling weekly
        # collection or the manifest sharing its directory.
        self.assertNotIn("0913-0918", self.readme)
        self.assertNotIn("manifest", self.readme)

    def test_no_links_at_all(self):
        # No markdown links, no URLs: nothing to go dead, but
        # also no source link for any entry in the README
        # (JSON entries likewise carry no url field).
        self.assertEqual(re.findall(r"\]\(", self.readme), [])
        self.assertNotIn("http", self.readme)
        self.assertTrue(all("url" not in e for e in self.entries))

    def test_date_window_flag(self):
        self.assertIn("September 1–12, 2026", self.readme)
        dates = collections.Counter(e["date"] for e in self.entries)
        self.assertEqual(dates, {"2026-09-06": 1, "2026-09-07": 6,
                                 "2026-09-08": 3, "2026-09-11": 19,
                                 "2026-09-12": 1})
        # FLAG: no entry is dated Sep 1-5; the window's first
        # five days are empty and 19/30 share one date.
        self.assertEqual(min(dates), "2026-09-06")
        self.assertEqual(max(dates), "2026-09-12")

    def test_id_collisions_with_sibling_weekly(self):
        # FLAG: 10 IDs (COSMO-007..016) denote different
        # entries in the two collections sharing this directory.
        sib = {e["entry_id"]: e for e in self.sibling["entries"]}
        overlap = sorted(set(self.by_id) & set(sib))
        self.assertEqual(overlap, [
            f"C9-2026-COSMO-{n:03d}" for n in range(7, 17)])
        for eid in overlap:
            self.assertNotEqual(self.by_id[eid]["title"],
                                sib[eid]["title"])
            self.assertNotEqual(self.by_id[eid]["score"],
                                sib[eid]["score"])
        # Chariklo is COSMO-016 here (0.72) but COSMO-007 in
        # the weekly (0.92); COSMO-014 changes subject entirely.
        self.assertIn("Chariklo", self.by_id["C9-2026-COSMO-016"]
                      ["title"])
        self.assertIn("Chariklo", sib["C9-2026-COSMO-007"]["title"])
        self.assertIn("Portrait",
                      self.by_id["C9-2026-COSMO-014"]["title"])
        self.assertIn("Black Hole Winds",
                      sib["C9-2026-COSMO-014"]["title"])

    def test_status_stale_flag(self):
        # FLAG: integration notes describe a pre-upload state;
        # the file was fetched from the repo it says to merge
        # into.  Guarded so a silent status edit is noticed.
        self.assertIn("Ready for GitHub upload", self.readme)
        self.assertIn("Merge with existing collections",
                      self.readme)
        self.assertIn("README_SEPTEMBER_2026.md", DIR_LISTING)


if __name__ == "__main__":
    unittest.main()
