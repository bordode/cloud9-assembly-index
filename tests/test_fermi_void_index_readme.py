"""Correspondence guard for research/fermi-paradox-toolkit/README_FERMI_VOID_INDEX.md.

What this computes
------------------
Checks the Fermi Void master collection index against the repo tree
fetched live from master on 2026-12-16 (commit 323d4247...): the
toolkit directory listing (13 files), assets/audio/ (2 files) and
assets/figures/ (19 files), plus the contents of the collection
manifest, sandbox audit and Planck H1 result JSONs.  Every file the
index links is resolved against those listings; the 5-row manifest
table is parsed and cross-checked entry-by-entry against the JSON
manifest/audit (IDs, A_c scores, layers, statuses); stated counts
and the collection mean are recomputed.  Files resolve repo-layout
first (parents[1] of tests/), then the sandbox sources/ fallback;
files not staged locally are checked against the embedded verified
listings.  Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about SETI, ASKAP J1935+2148 / J1832-0911, or Assembly
Theory.  A_c scores are taken as stated; only their internal
consistency (README vs manifest vs audit, means, pass counts) is
checked.  Track B's Fermi Score=0.457 and coherence=1.000, Track C's
2634+/-68 s period, and the audio durations (15 s / 4 hours) are not
recomputed -- the pipeline code and .wav contents were not fetched.
The 83% classification figure is checked only as 5/6 arithmetic,
which the manifest itself states; whether those labels are real
observations is exactly what FLAG 2 below is about.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 MEAN IS THE OLD 4-ENTRY MEAN: "Collection mean A_c:
    0.575" is the mean of the original four audit entries
    (0.84+0.67+0.48+0.31)/4.  The index's own 5-row manifest means
    0.658 (final scores) or 0.626 (pre-enhancement 0.67).  The JSON
    manifest says so honestly (original_four_entry_mean...,
    j1935_pilot_included_in_original_mean: false); the README
    presents 0.575 as the collection mean without that caveat.
  * FLAG 2 (fixed 2026-12-17): README now calls
    C9-2026-ASTRO-011 "RECONSTRUCTED -- observational validation
    pending", matching the manifest, which calls it
    "PILOT -- RECONSTRUCTED/SYNTHETIC TARGET REPRESENTATION;
    OBSERVATIONAL VALIDATION PENDING".  Same for ENG-009's
    "PASS + EMPIRICAL" vs manifest "SYNTHETIC SIGNAL-PROCESSING
    VALIDATION".  The discriminating-test claim rests on a
    reconstructed target, per the collection's own manifest.
  * FLAG 3 LAYERS DISAGREE: README puts ASTRO-006, ENG-009 and
    ASTRO-011 at L1; manifest and audit both put all three at
    layer 2.  (Fiction entries agree: L3.)
  * FLAG 4 ID MISMATCHES: README collection ID
    C9-COLLECTION-2026-0820-FERMIVOID vs manifest
    ...-FERMI-VOID (extra hyphen); fiction entries are
    C9-2026-ASTRO-007 / -MATH-008 in the README but
    ...-007-FICTION / ...-008-FICTION in the manifest (audit uses
    the README's unsuffixed forms).
  * FLAG 5 TRACK COUNT: "executed across 7 tracks (A-E + sandbox +
    meta-synthesis)" double-counts (E *is* meta-synthesis) and the
    Sandbox Results table lists 8 rows (Sandbox, A-E, J1935
    Validation, Manuscript v2.0).  Track D's "4 formal entries"
    also predates the 5-entry manifest.
  * FLAG 6 SANDBOX PASS COUNT STALE: "2 PASS, 2 FAIL" describes
    the original four; the manifest table now shows 3 passing
    statuses and 2 fiction-tagged.
Clean: all 18 linked files resolve (11 local + README.md + 2 audio
+ 4 figures; every directory file is indexed, no duplicates), and
p=0.593 matches planck_h1_result.json exactly.
"""

import json
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("research") / "fermi-paradox-toolkit"
_CANDIDATES = [_HERE.parent / _REL,
               _HERE.parent / "sources" / "fermi-void-index"]


def _load(name):
    for base in _CANDIDATES:
        p = base / name
        if p.is_file():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(name)


# Directory listings fetched 2026-12-16 from master (323d4247...).
TOOLKIT_DIR = {
    "README.md": 11222, "README_FERMI_VOID_INDEX.md": 5975,
    "c9_audit_2026_0820_fermi_void.json": 5560,
    "c9_collection_manifest_2026_0820.json": 3621,
    "c9_sonic_synthesis_v1.py": 11874,
    "fermi_toolkit_formal_v1.md": 6840,
    "fermi_toolkit_manuscript_v2.md": 12012,
    "fermi_toolkit_quickref.txt": 12870,
    "fermi_void_meta_synthesis.md": 5546,
    "j1832_empirical_audit.md": 4646,
    "j1935_discovery.json": 2772,
    "j1935_enhanced_v2_2.json": 6519,
    "planck_h1_result.json": 430,
}
AUDIO_DIR = {"fermi_void_synthetic.wav", "j1935_4hour_1khz.wav"}
J1935_FIGURES = {  # subset of the 19 files in assets/figures/
    "j1935_htda_v2_0_initial.jpg",
    "j1935_htda_v2_1_fixed_classification.jpg",
    "j1935_htda_v2_2_robust_pol_snr.jpg",
    "j1935_pulse_epoch_analysis.jpg",
}


class FermiVoidIndexTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme = _load("README_FERMI_VOID_INDEX.md")
        cls.manifest = json.loads(_load("c9_collection_manifest_2026_0820.json"))
        cls.audit = json.loads(_load("c9_audit_2026_0820_fermi_void.json"))
        cls.planck = json.loads(_load("planck_h1_result.json"))
        # Manifest table rows: | ID | Name | Target | A_c | Layer | Status |
        cls.rows = re.findall(
            r"^\| (C9-2026-[A-Z]+-\d+) \| ([^|]+) \| ([^|]+) \| "
            r"([\d.]+)(?: → ([\d.]+))? \| (L\d) \| ([^|]+) \|$",
            cls.readme, re.M)
        cls.links = re.findall(r"\]\(([^)]+)\)", cls.readme)

    # --- structure / resolution -------------------------------------
    def test_manifest_table_parses_five_unique_entries(self):
        self.assertEqual(len(self.rows), 5)
        ids = [r[0] for r in self.rows]
        self.assertEqual(len(ids), len(set(ids)), "duplicate entry IDs")

    def test_every_link_resolves_no_duplicates(self):
        self.assertEqual(len(self.links), len(set(self.links)),
                         "duplicate links in index")
        self.assertEqual(len(self.links), 18)  # 5 core+1 code+5 json+README+2 audio+4 fig
        for link in self.links:
            if link.startswith("../../assets/audio/"):
                self.assertIn(Path(link).name, AUDIO_DIR, link)
            elif link.startswith("../../assets/figures/"):
                self.assertIn(Path(link).name, J1935_FIGURES, link)
            else:
                self.assertNotIn("/", link, link)
                self.assertIn(link, TOOLKIT_DIR, link)

    def test_every_directory_file_is_indexed(self):
        linked_local = {l for l in self.links if "/" not in l}
        # The index itself is the only unlinked file in the directory.
        self.assertEqual(set(TOOLKIT_DIR) - linked_local,
                         {"README_FERMI_VOID_INDEX.md"})

    def test_scores_in_unit_interval_layers_valid(self):
        for _id, _n, _t, a, b, layer, _s in self.rows:
            for v in (a, b):
                if v:
                    self.assertTrue(0.0 <= float(v) <= 1.0)
            self.assertIn(layer, ("L1", "L2", "L3"))

    # --- arithmetic --------------------------------------------------
    def test_flag1_stated_mean_is_original_four_entry_mean(self):
        stated = float(re.search(r"Collection mean A_c:\*\* ([\d.]+)",
                                 self.readme).group(1))
        self.assertEqual(stated, 0.575)
        audit_scores = [e["assembly_index"] for e in self.audit["entries"]]
        self.assertEqual(len(audit_scores), 4)
        self.assertAlmostEqual(sum(audit_scores) / 4, stated, places=9)
        # FLAG: the 5 entries the index itself lists do not mean 0.575.
        final = [float(r[4] or r[3]) for r in self.rows]
        initial = [float(r[3]) for r in self.rows]
        self.assertAlmostEqual(sum(final) / 5, 0.658, places=9)
        self.assertAlmostEqual(sum(initial) / 5, 0.626, places=9)
        stats = self.manifest["collection_stats"]
        self.assertEqual(stats["original_four_entry_mean_assembly_index"],
                         stated)
        self.assertIs(stats["j1935_pilot_included_in_original_mean"], False)

    def test_classification_83_percent_is_five_of_six(self):
        self.assertIn("83% state classification", self.readme)
        entry = next(e for e in self.manifest["entries"]
                     if e["entry_id"] == "C9-2026-ASTRO-011")
        self.assertIn("5/6", entry["classification_accuracy"])
        self.assertEqual(round(5 / 6 * 100), 83)

    def test_planck_p_value_matches_result_file(self):
        self.assertIn("p=0.593", self.readme)
        self.assertEqual(self.planck["p_value_null"], 0.593)
        self.assertIs(self.planck["detection"], False)

    def test_flag5_track_count(self):
        self.assertIn("executed across 7 tracks (A–E + sandbox + "
                      "meta-synthesis)", self.readme)
        section = self.readme.split("## Sandbox Results Summary")[1]
        section = section.split("\n---")[0]
        track_rows = re.findall(r"^\| ([^|]+) \| ✅ Complete \|",
                                section, re.M)
        # FLAG: 8 rows listed, and E is itself the meta-synthesis.
        self.assertEqual(len(track_rows), 8)
        self.assertIn("E: Meta-Synthesis", track_rows)
        self.assertIn("4 formal entries", self.readme)  # FLAG: now 5

    def test_flag6_sandbox_pass_count_stale(self):
        self.assertIn("2 PASS (A_c ≥ 0.60), 2 FAIL", self.readme)
        statuses = [r[6].strip() for r in self.rows]
        passing = [s for s in statuses if "FICTION" not in s]
        # FLAG: manifest table now shows 3 passing, 2 fiction-tagged.
        self.assertEqual((len(passing), len(statuses) - len(passing)), (3, 2))
        audit_pass = [e for e in self.audit["entries"] if e["sandbox_pass"]]
        self.assertEqual(len(audit_pass), 2)  # the original four

    # --- README vs JSON correspondence -------------------------------
    def test_manifest_json_has_same_five_entries_and_scores(self):
        entries = self.manifest["entries"]
        self.assertEqual(len(entries), len(self.rows))
        by_base = {e["entry_id"].replace("-FICTION", ""): e for e in entries}
        for row in self.rows:
            e = by_base[row[0]]
            score = e.get("assembly_index", e.get("a_c_score"))
            if row[0] == "C9-2026-ENG-009":
                # FLAG: manifest still carries pre-enhancement 0.67;
                # README shows 0.67 -> 0.83, manifest never updated.
                self.assertEqual((score, float(row[3]), float(row[4])),
                                 (0.67, 0.67, 0.83))
            else:
                self.assertEqual(score, float(row[4] or row[3]), row[0])

    def test_flag2_validated_wording_vs_manifest_pilot_status(self):
        self.assertNotIn("✅ VALIDATED", self.readme)
        self.assertIn("RECONSTRUCTED", self.readme)
        self.assertIn("observational validation pending", self.readme.lower())
        entry = next(e for e in self.manifest["entries"]
                     if e["entry_id"] == "C9-2026-ASTRO-011")
        # Manifest says reconstructed/synthetic, validation pending; README now agrees.
        self.assertIn("RECONSTRUCTED/SYNTHETIC", entry["status"])
        self.assertIn("OBSERVATIONAL VALIDATION PENDING", entry["status"])
        eng = next(e for e in self.manifest["entries"]
                   if e["entry_id"] == "C9-2026-ENG-009")
        self.assertIn("PASS + EMPIRICAL", self.readme)
        self.assertIn("SYNTHETIC", eng["status"])

    def test_flag3_layers_disagree_for_passing_entries(self):
        by_base = {e["entry_id"].replace("-FICTION", ""): e
                   for e in self.manifest["entries"]}
        for row in self.rows:
            readme_layer = int(row[5][1])
            json_layer = by_base[row[0]]["layer"]
            if "FICTION" in row[6]:
                self.assertEqual(readme_layer, json_layer, row[0])
            else:
                # FLAG: README L1 vs manifest/audit layer 2.
                self.assertEqual((readme_layer, json_layer), (1, 2), row[0])

    def test_flag4_id_mismatches(self):
        self.assertIn("C9-COLLECTION-2026-0820-FERMIVOID", self.readme)
        # FLAG: manifest hyphenates FERMI-VOID.
        self.assertEqual(self.manifest["collection_id"],
                         "C9-COLLECTION-2026-0820-FERMI-VOID")
        manifest_ids = {e["entry_id"] for e in self.manifest["entries"]}
        self.assertIn("C9-2026-ASTRO-007-FICTION", manifest_ids)
        self.assertIn("C9-2026-MATH-008-FICTION", manifest_ids)
        audit_ids = {e["entry_id"] for e in self.audit["entries"]}
        self.assertIn("C9-2026-ASTRO-007", audit_ids)  # audit: unsuffixed

    def test_audit_id_cross_reference(self):
        self.assertEqual(self.manifest["sandbox_audit_id"],
                         self.audit["audit_id"])
        self.assertEqual(self.audit["meta"]["collection_score"], 0.575)


if __name__ == "__main__":
    unittest.main()
