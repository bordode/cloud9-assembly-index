"""Correspondence guard for research/collections/2026-09/README-C9-COLLECTION-2026-0913-0918.md.

What this computes
------------------
Checks the weekly collection README (Sep 13-18, 2026, stated 22
entries) against the files fetched from master 2026-12-16: the
collection JSON it names
(C9-COLLECTION-2026-0913-0918-WEEKLYSCIENCE.json, 22 entries),
the sibling September collection JSON and the 0918 manifest in
the same directory, the BIO-006 individual entry file, and the
live listings of research/collections/2026-09/ (5 files +
entries/) and entries/ (7 files).  Files resolve repo-layout
first (parents[1] of tests/), then the sandbox
sources/collection-0913-0918/ fallback.

Checked structurally: stated 22 vs the All Entries table and
vs the JSON (IDs, order, layer/score/clusters per row), no
duplicates, layer/cluster/average arithmetic recomputed,
High-Priority (>= 0.90) membership, the Files/Sandbox sections
against the fetched tree, manifest correspondence, and ID
collisions with the sibling September collection.  Stdlib
only, deterministic, no network.

What this does NOT show
-----------------------
Anything about the science in the entries, or whether the
SmartNews/Space.com sources support the summaries: the README
carries no URLs, and entry URLs in the JSON are counted, not
fetched.  Scores/layers/clusters are bookkeeping labels; only
their internal arithmetic is checked.  The PNG artifact is
verified as a listed file (78,698 bytes in entries/), not
opened, so "4/4 PASS validation" is unchecked here.

Flags found (asserted at their true values below, not fudged):
  * CLUSTER STATS EXCLUDE BIO-006: stated by-cluster counts
    (1:4, 7:1, 8:1, ...) recompute exactly only over the
    first 21 entries.  Including BIO-006 [1,7,8] the true
    counts are 1:5, 7:2, 8:2 (others as stated).  The layer
    table, by contrast, DOES include BIO-006 (16/4/2 needs
    it as Layer 1), and the 0.78 average includes its 0.78.
  * BIO-006 SCHEMA BREAK: 21 entries share one schema
    (layer/score/url/...); BIO-006 has audit_score and
    layer_assignment instead, no layer/score/url keys.  The
    README table silently normalises it to Layer 1 / 0.78.
  * BIO-006 DISAGREES WITH ITS OWN ENTRY FILE: collection
    clusters [1,7,8] vs entries/ file [1,4,7,8] (cluster 4
    dropped), and titles differ ("Quantum Coherence in
    Cellular Energy Production" vs "A Structure-Dependent
    71 THz Signature in Living Cells").
  * FILES SECTION WRONG NAMES/PLACES: it lists
    README_C9-COLLECTION-2026-0913-0918.md (underscore) --
    the real file is README-C9-... (hyphen) -- and lists the
    BIO-006 JSON/README/PNG as if beside it, when all three
    live in entries/.  The manifest in the same directory is
    never mentioned.
  * MANIFEST IS A DIFFERENT COLLECTION: C9-COLLECTION-2026-
    0918_manifest.json claims collection_id ...0918-
    WEEKLYSCIENCE with total_entries=1 (BIO-006 only), a
    third identity for the same week beside this 22-entry
    collection; nothing cross-references it.
  * PRIORITY THRESHOLD CONTRADICTION: High-Priority section
    is Score >= 0.90 (5 entries, correct), but Metadata says
    Priority Threshold: 0.70 (18 entries qualify) and the
    JSON high_priority_entries adds BIO-006 (0.78) as a 6th.
  * ID COLLISIONS WITH SIBLING COLLECTION: COSMO-007..016
    (10 IDs) denote different entries in the September
    collection in the same directory; Chariklo is COSMO-007
    here but COSMO-016 there.
  * FORMAT: no markdown at all (no headings/tables/links),
    titles truncated with "…" in All Entries, an HTML entity
    (&amp;) in a cluster name, and run-on lines ("2026-09-18
    Curated By: ... Average Audit Score: 0.78" with no
    separators).  Score printed as 0.9, not 0.90, twice.
  * AVERAGE IS SKEWED, UNDISCLOSED: mean 0.7791 rounds to
    the stated 0.78, but median is 0.845; the two Layer-3
    fiction entries (0.35, 0.15) drag the mean below 19 of
    the 22 scores.  No score range is stated in the README
    (JSON: 0.15-0.93).
"""

import collections
import json
import re
import statistics
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("research") / "collections" / "2026-09"
_CANDIDATES = [
    _HERE.parent / _REL,  # repo layout
    _HERE.parent / "sources" / "collection-0913-0918",  # sandbox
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


def score_of(entry):
    return entry.get("score", entry.get("audit_score"))


def layer_of(entry):
    return entry.get("layer", entry.get("layer_assignment"))


class TestCollection09130918Readme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme_bytes = load(
            "README-C9-COLLECTION-2026-0913-0918.md")
        cls.readme = cls.readme_bytes.decode("utf-8")
        cls.data = json.loads(load(
            "C9-COLLECTION-2026-0913-0918-WEEKLYSCIENCE.json"))
        cls.sibling = json.loads(
            load("C9-COLLECTION-2026-09-SCIENCE.json"))
        cls.manifest = json.loads(
            load("C9-COLLECTION-2026-0918_manifest.json"))
        cls.bio006_file = json.loads(load(
            "entries/C9-2026-BIO-006_mitochondrial_polariton.json"))
        cls.entries = cls.data["entries"]
        cls.by_id = {e["entry_id"]: e for e in cls.entries}

    def _all_entries_rows(self):
        sec = self.readme.split("All Entries\n")[1]
        sec = sec.split("Sandbox Artifacts")[0]
        rows = re.findall(
            r"^(C9-2026-[A-Z]+-\d+)\n([^\n]+)\n(\d)\n([\d.]+)\n"
            r"\[([\d, ]+)\]$", sec, re.M)
        return [(eid, title, int(layer), float(score),
                 [int(c) for c in clusters.split(",")])
                for eid, title, layer, score, clusters in rows]

    # -- identity / stated count vs listed ------------------------------

    def test_identity_and_header(self):
        self.assertTrue(self.readme.startswith(
            "C9-COLLECTION-2026-0913-0918-WEEKLYSCIENCE\n"))
        self.assertIn("Weekly Science Collection: "
                      "September 13-18, 2026", self.readme)
        self.assertIn("comprises 22 entries", self.readme)
        self.assertIn("Total Entries: 22", self.readme)
        self.assertEqual(self.data["collection_id"],
                         "C9-COLLECTION-2026-0913-0918-"
                         "WEEKLYSCIENCE")
        self.assertEqual(self.data["total_entries"], 22)
        self.assertEqual(len(self.readme_bytes), DIR_LISTING[
            "README-C9-COLLECTION-2026-0913-0918.md"])

    def test_all_entries_table_matches_json_exactly(self):
        rows = self._all_entries_rows()
        # Stated 22 = rows listed = JSON entries, same order,
        # no duplicates in either.
        self.assertEqual(len(rows), 22)
        self.assertEqual(len(self.entries), 22)
        self.assertEqual(len({r[0] for r in rows}), 22)
        self.assertEqual(len(self.by_id), 22)
        self.assertEqual([r[0] for r in rows],
                         [e["entry_id"] for e in self.entries])
        # Every row's layer/score/clusters match the JSON
        # (BIO-006 via its audit_score/layer_assignment).
        for eid, _title, layer, score, clusters in rows:
            entry = self.by_id[eid]
            self.assertEqual(layer, layer_of(entry), eid)
            self.assertEqual(score, score_of(entry), eid)
            self.assertEqual(clusters, entry["clusters"], eid)
        # All 22 unique IDs named in the README resolve to JSON
        # entries (30 mentions: 5 high-priority repeats + table
        # + BIO-006 file/artifact mentions).
        named = ID_RE.findall(self.readme)
        self.assertEqual(len(named), 30)
        self.assertEqual(set(named), set(self.by_id))

    def test_titles_truncated_flag(self):
        rows = self._all_entries_rows()
        truncated = [r for r in rows if r[1].endswith("…")]
        # FLAG: 15 of 22 titles are cut with an ellipsis
        # (including BIO-006, COSMO-014 and BIO-025); the 7
        # untruncated titles match the JSON exactly.
        full = [r[0] for r in rows if not r[1].endswith("…")]
        self.assertEqual(len(truncated), 15)
        self.assertEqual(full, [
            "C9-2026-COSMO-007", "C9-2026-PHYS-017",
            "C9-2026-PHYS-020", "C9-2026-PHYS-021",
            "C9-2026-PHYS-023", "C9-2026-MATSCI-024",
            "C9-2026-SPEC-027"])
        def norm(s):
            return (s.replace("’", "'").replace("‘", "'")
                     .replace("“", '"').replace("”", '"'))
        for eid, title, *_ in rows:
            json_title = norm(self.by_id[eid]["title"])
            title = norm(title)
            if title.endswith("…"):
                self.assertTrue(
                    json_title.startswith(title[:-1]), eid)
                self.assertLess(len(title), len(json_title), eid)
            else:
                # Equal modulo curly vs straight quotes
                # (README and JSON mix ’/' and ‘/' differently).
                self.assertEqual(title, json_title, eid)

    # -- statistics -------------------------------------------------------

    def test_layer_statistics(self):
        # Stated 16/4/2, sums to 22, and recomputes -- but only
        # counting BIO-006 as Layer 1 via layer_assignment,
        # since it has no "layer" key (see schema flag).
        self.assertIn("1 (Established)\n16\n", self.readme)
        self.assertIn("2 (Speculative)\n4\n", self.readme)
        self.assertIn("3 (Fiction)\n2\n", self.readme)
        self.assertEqual(self.data["statistics"]["by_layer"],
                         {"1": 16, "2": 4, "3": 2})
        self.assertEqual(16 + 4 + 2, 22)
        raw = collections.Counter(e.get("layer")
                                  for e in self.entries)
        self.assertEqual(raw, {1: 15, 2: 4, 3: 2, None: 1})
        normalised = collections.Counter(layer_of(e)
                                         for e in self.entries)
        self.assertEqual(normalised, {1: 16, 2: 4, 3: 2})

    def test_cluster_statistics_flag(self):
        stated = {1: 4, 2: 2, 3: 15, 4: 4, 5: 6, 6: 7, 7: 1, 8: 1}
        self.assertEqual(
            {int(k): v for k, v in
             self.data["statistics"]["by_cluster"].items()}, stated)
        for cluster, count in stated.items():
            self.assertRegex(
                self.readme,
                rf"(?m)^{cluster}: [^\n]+\n{count}\n")
        # FLAG: stated counts recompute only over the first 21
        # entries.  Including BIO-006 [1,7,8], clusters 1, 7, 8
        # are each one higher; total assignments 43, not 40.
        first21 = collections.Counter(
            c for e in self.entries[:21] for c in e["clusters"])
        self.assertEqual(dict(first21), stated)
        actual = collections.Counter(
            c for e in self.entries for c in e["clusters"])
        self.assertEqual(dict(actual), {1: 5, 2: 2, 3: 15, 4: 4,
                                        5: 6, 6: 7, 7: 2, 8: 2})
        self.assertEqual(sum(stated.values()), 40)
        self.assertEqual(sum(actual.values()), 43)
        self.assertEqual(self.entries[-1]["entry_id"],
                         "C9-2026-BIO-006")

    def test_average_score_and_skew_flag(self):
        self.assertIn("Average Audit Score: 0.78", self.readme)
        scores = [score_of(e) for e in self.entries]
        mean = sum(scores) / len(scores)
        self.assertAlmostEqual(mean, 0.7790909091, places=9)
        self.assertEqual(round(mean, 2), 0.78)
        self.assertAlmostEqual(
            self.data["statistics"]["average_score"], mean,
            places=12)
        # FLAG: mean includes BIO-006 (unlike cluster stats)
        # and is dragged by the two Layer-3 scores; median
        # 0.845 sits far above it.  No range stated in README.
        self.assertAlmostEqual(statistics.median(scores), 0.845,
                               places=9)
        self.assertEqual(sorted(scores)[:2], [0.15, 0.35])
        self.assertEqual(self.data["statistics"]["score_range"],
                         [0.15, 0.93])
        self.assertNotIn("0.15", self.readme.split(
            "All Entries")[0])
        # Excluding BIO-006 the mean is 0.7790 -- also rounds
        # to 0.78, so the average cannot show which was used.
        self.assertAlmostEqual(sum(scores[:21]) / 21,
                               0.7790476190, places=9)

    # -- high priority -----------------------------------------------------

    def test_high_priority_section(self):
        sec = self.readme.split(
            "High-Priority Entries (Score ≥ 0.90)")[1]
        sec = sec.split("All Entries")[0]
        rows = re.findall(
            r"^(C9-2026-[A-Z]+-\d+): [^\n]+\nScore: ([\d.]+) \| "
            r"Layer: (\d) \| Clusters: \[([\d, ]+)\]$",
            sec, re.M)
        self.assertEqual([r[0] for r in rows], [
            "C9-2026-COSMO-007", "C9-2026-COSMO-014",
            "C9-2026-PHYS-020", "C9-2026-PHYS-021",
            "C9-2026-BIO-025"])
        for eid, score, layer, clusters in rows:
            entry = self.by_id[eid]
            self.assertEqual(float(score), entry["score"], eid)
            self.assertEqual(int(layer), entry["layer"], eid)
            self.assertEqual(
                [int(c) for c in clusters.split(",")],
                entry["clusters"], eid)
            self.assertGreaterEqual(float(score), 0.90)
        # Membership is exactly the >= 0.90 set, no omissions.
        self.assertEqual(
            {e["entry_id"] for e in self.entries
             if score_of(e) >= 0.90},
            {r[0] for r in rows})
        # FLAG: printed in ID order, not score order (0.93 is
        # fourth), and 0.9 is printed without trailing zero.
        printed = [float(r[1]) for r in rows]
        self.assertNotEqual(printed, sorted(printed, reverse=True))
        self.assertEqual(self.readme.count("Score: 0.9 |"), 2)

    def test_priority_threshold_contradiction_flag(self):
        # FLAG: Metadata threshold 0.70 vs section >= 0.90;
        # 18 entries meet 0.70.  JSON high_priority_entries
        # lists the 5 section entries plus BIO-006 (0.78),
        # which meets neither the section rule nor any stated
        # exception.
        self.assertIn("Priority Threshold: 0.70", self.readme)
        self.assertEqual(self.data["metadata"]
                         ["priority_threshold"], 0.7)
        self.assertEqual(
            sum(1 for e in self.entries if score_of(e) >= 0.70),
            18)
        self.assertEqual(
            self.data["metadata"]["high_priority_entries"], [
                "C9-2026-COSMO-007", "C9-2026-COSMO-014",
                "C9-2026-PHYS-020", "C9-2026-PHYS-021",
                "C9-2026-BIO-025", "C9-2026-BIO-006"])
        self.assertEqual(score_of(self.by_id["C9-2026-BIO-006"]),
                         0.78)

    # -- BIO-006 schema / entry file ---------------------------------------

    def test_bio006_schema_break_flag(self):
        # FLAG: 21 entries share one schema; BIO-006 alone
        # lacks layer/score/url and uses audit_score /
        # layer_assignment.  Any consumer keying on "score"
        # or "layer" silently drops it -- as the cluster
        # statistics in fact did.
        schemas = collections.Counter(
            tuple(sorted(e)) for e in self.entries)
        self.assertEqual(sorted(schemas.values()), [1, 21])
        bio = self.by_id["C9-2026-BIO-006"]
        for absent in ("layer", "score", "url", "summary",
                       "key_points", "tags"):
            self.assertNotIn(absent, bio)
        self.assertEqual(bio["audit_score"], 0.78)
        self.assertEqual(bio["layer_assignment"], 1)
        self.assertEqual(bio["clusters"], [1, 7, 8])
        # The other 21 all carry a URL; the README carries none.
        self.assertTrue(all(e.get("url", "").startswith("http")
                            for e in self.entries[:21]))

    def test_bio006_entry_file_disagrees_flag(self):
        # FLAG: the individual entry file in entries/ gives
        # clusters [1,4,7,8] and a different title; the
        # collection dropped cluster 4.  Score/layer agree.
        self.assertEqual(self.bio006_file["entry_id"],
                         "C9-2026-BIO-006")
        self.assertEqual(self.bio006_file["clusters"],
                         [1, 4, 7, 8])
        self.assertEqual(self.bio006_file["audit_score"], 0.78)
        self.assertEqual(self.bio006_file["layer_assignment"], 1)
        self.assertNotEqual(self.bio006_file["title"],
                            self.by_id["C9-2026-BIO-006"]["title"])
        self.assertIn("71 THz", self.bio006_file["title"])

    # -- files / manifest / collisions / format ----------------------------

    def test_files_section_flag(self):
        for name in (
                "C9-COLLECTION-2026-0913-0918-WEEKLYSCIENCE.json",
                "README_C9-COLLECTION-2026-0913-0918.md",
                "C9-2026-BIO-006_mitochondrial_polariton.json",
                "README_C9-2026-BIO-006.md",
                "c9_sandbox_mitochondrial_polariton.png"):
            self.assertIn(name, self.readme)
        # The collection JSON resolves beside the README.
        self.assertIn(
            "C9-COLLECTION-2026-0913-0918-WEEKLYSCIENCE.json",
            DIR_LISTING)
        # FLAG: the README's own name is wrong here (underscore
        # for hyphen) and does not exist in the directory.
        self.assertNotIn("README_C9-COLLECTION-2026-0913-0918.md",
                         DIR_LISTING)
        self.assertIn("README-C9-COLLECTION-2026-0913-0918.md",
                      DIR_LISTING)
        # FLAG: the three BIO-006 files live in entries/, not
        # beside the README as the flat list implies.
        for name in ("C9-2026-BIO-006_mitochondrial_polariton.json",
                     "README_C9-2026-BIO-006.md",
                     "c9_sandbox_mitochondrial_polariton.png"):
            self.assertNotIn(name, DIR_LISTING)
            self.assertIn(name, ENTRIES_LISTING)
        self.assertNotIn("entries/", self.readme)
        # JSON "files" list repeats the wrong README name and
        # omits the BIO-006 JSON/README the README lists.
        self.assertEqual(self.data["files"], [
            "C9-COLLECTION-2026-0913-0918-WEEKLYSCIENCE.json",
            "README_C9-COLLECTION-2026-0913-0918.md",
            "c9_sandbox_mitochondrial_polariton.png"])
        # Sandbox claim: artifact listed, "4/4 PASS" unchecked.
        self.assertIn("c9_sandbox_mitochondrial_polariton.png — "
                      "4/4 PASS validation for C9-2026-BIO-006",
                      self.readme)
        self.assertEqual(ENTRIES_LISTING[
            "c9_sandbox_mitochondrial_polariton.png"], 78698)

    def test_manifest_is_third_identity_flag(self):
        # FLAG: same directory, overlapping week, different
        # collection: 0918 manifest, 1 entry (BIO-006).  The
        # README never mentions it; its files list matches the
        # entries/ contents for BIO-006 exactly.
        self.assertNotIn("manifest", self.readme)
        self.assertIn("C9-COLLECTION-2026-0918_manifest.json",
                      DIR_LISTING)
        self.assertEqual(self.manifest["collection_id"],
                         "C9-COLLECTION-2026-0918-WEEKLYSCIENCE")
        self.assertEqual(self.manifest["total_entries"], 1)
        self.assertEqual(self.manifest["entries"],
                         ["C9-2026-BIO-006"])
        self.assertEqual(self.manifest["average_score"], 0.78)
        for name in self.manifest["files"]:
            self.assertIn(name, ENTRIES_LISTING)

    def test_id_collisions_with_sibling_september(self):
        # FLAG: COSMO-007..016 denote different entries in the
        # September collection sharing this directory.
        sib = {e["entry_id"]: e for e in self.sibling["entries"]}
        overlap = sorted(set(self.by_id) & set(sib))
        self.assertEqual(overlap, [
            f"C9-2026-COSMO-{n:03d}" for n in range(7, 17)])
        for eid in overlap:
            self.assertNotEqual(self.by_id[eid]["title"],
                                sib[eid]["title"])
            self.assertNotEqual(score_of(self.by_id[eid]),
                                sib[eid]["score"])
        self.assertIn("Chariklo",
                      self.by_id["C9-2026-COSMO-007"]["title"])
        self.assertIn("Chariklo",
                      sib["C9-2026-COSMO-016"]["title"])
        # Date ranges are adjacent (Sep 1-12 vs 13-18) yet the
        # COSMO numbering restarted instead of continuing.
        self.assertEqual(self.data["date_range"],
                         "2026-09-13 to 2026-09-18")

    def test_dates_within_range(self):
        dates = collections.Counter(e["date_added"]
                                    for e in self.entries)
        self.assertEqual(dates, {"2026-09-13": 7, "2026-09-14": 5,
                                 "2026-09-15": 1, "2026-09-16": 4,
                                 "2026-09-17": 3, "2026-09-18": 2})
        self.assertTrue(all("2026-09-13" <= d <= "2026-09-18"
                            for d in dates))

    def test_format_flags(self):
        # FLAG: plain-text dump, not markdown: no headings,
        # tables, links or URLs; HTML entity left in; run-on
        # header lines with no separators.
        self.assertNotRegex(self.readme, r"(?m)^#")
        self.assertNotIn("|---", self.readme)
        self.assertEqual(re.findall(r"\]\(", self.readme), [])
        self.assertNotIn("http", self.readme)
        self.assertIn("Quantum Info &amp; Complexity", self.readme)
        self.assertIn("2026-09-13 to 2026-09-18Curated By: "
                      "C9 Autonomous CuratorAverage Audit Score: "
                      "0.78", self.readme)


if __name__ == "__main__":
    unittest.main()
