"""Correspondence guard for data/weekly/README_cloud9_assembly_weekly_discoveries.md.

What this computes
------------------
Checks the weekly discoveries README against the repo tree fetched
live from master on 2026-12-16 (commit 98b41bcb...): the
data/weekly/ listing (48 items), its companion JSON
cloud9_assembly_weekly_discoveries_2026-11-06.json, the duplicate
C9-COLLECTION-2026-1106-DISCOVERIES.json, and the sibling assembly-
weekly briefing JSON/README values for the shared-telemetry check.
Every number the README states (7.15 Hz, coherence 1.0000, depth
42.8, four drift bounds, five node statuses) is parsed out and
compared with the JSON fields.  Files resolve repo-layout first
(parents[1]/data/weekly), then the sandbox sources/ fallback.
Stdlib only, deterministic, no network.

What this does NOT show
-----------------------
Anything about CDG-2, the Perseus Cluster, or Assembly Theory, and
nothing that was actually "discovered": despite the filename, the
README lists no discovery, entry, or result -- it is a telemetry
briefing.  Values are taken as stated; only README-vs-JSON (and
discoveries-vs-briefing) agreement is checked.  Coherence of exactly
1.0000 is asserted as printed, not recomputed.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 SAME TELEMETRY AS THE BRIEFING: this "discoveries"
    report and the assembly-weekly briefing carry identical values
    at the identical timestamp (2026-11-06T07:00:00Z): same 7.15 Hz,
    coherence, depth, entropy, causal-history string and all five
    node statuses.  The discoveries JSON differs from the briefing
    JSON only by dropping node_id ("Aura-9") and the exegetical
    correlation, and adding a spectral_signature.  Two reports, one
    dataset; nothing in either file says so.
  * FLAG 2 NO CROSS-REFERENCE, DUPLICATE JSON, MISSING TWIN: the
    README names no file or date.  Its JSON is byte-identical to
    C9-COLLECTION-2026-1106-DISCOVERIES.json (filed twice), but
    unlike the briefing there is no C9-COLLECTION-2026-1106-
    DISCOVERIES.md twin in the listing -- the duplicate filing is
    asymmetric.
  * FLAG 3 "QUAD-NODE" JSON, FIVE NODES: the README avoids the
    Quad-Node label ("Infrastructure Node Stability") but lists the
    same five nodes, and the JSON key is still quad_node_status
    with five entries.
  * FLAG 4 PERSEUS WORDING MATCHES NO JSON FIELD: README says
    "flat phase drift"; the JSON says spectral_signature
    "Non-attenuated phase lock" and phase_stability "Locked (Zero
    Baseline Drift)".  "Flat phase drift" appears in neither file's
    JSON, and the briefing README's John/Romans mapping is dropped
    here without note.  README-only details as in the briefing:
    "us-west-2", "(OCI)", "Hub", "noise floor variance".
Clean: 7.15 Hz, coherence 1.0000, depth 42.8, all four drift bounds
and the Hugging Face status match the JSON exactly.  Format: UTF-8
BOM + CRLF, no trailing newline, no closing signal-status line
(unlike the briefing README).
"""

import json
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CANDIDATES = [_HERE.parent / "data" / "weekly",
               _HERE.parent / "sources" / "assembly-weekly-discoveries"]
_SIBLING = [_HERE.parent / "data" / "weekly",
            _HERE.parent / "sources" / "assembly-weekly"]


def _load_bytes(name, candidates=_CANDIDATES):
    for base in candidates:
        p = base / name
        if p.is_file():
            return p.read_bytes()
    raise FileNotFoundError(name)


def _load(name, candidates=_CANDIDATES):
    return _load_bytes(name, candidates).decode("utf-8-sig")


# data/weekly/ listing fetched 2026-12-16 from master (98b41bcb...):
# 47 files + the 2026-1020-entries directory.  Kept in full so the
# missing-twin assertion below is checked against the real listing.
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


class AssemblyWeeklyDiscoveriesReadmeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = _load_bytes(
            "README_cloud9_assembly_weekly_discoveries.md")
        cls.readme = cls.raw.decode("utf-8-sig")
        cls.disc = json.loads(_load(
            "cloud9_assembly_weekly_discoveries_2026-11-06.json"))
        cls.briefing = json.loads(_load(
            "cloud9_assembly_weekly_briefing_2026-11-06.json", _SIBLING))

    # --- structure / resolution -------------------------------------
    def test_readme_and_companions_exist_in_listing(self):
        self.assertEqual(len(WEEKLY_DIR), 48)
        for name in ("README_cloud9_assembly_weekly_discoveries.md",
                     "cloud9_assembly_weekly_discoveries_2026-11-06.json",
                     "C9-COLLECTION-2026-1106-DISCOVERIES.json"):
            self.assertIn(name, WEEKLY_DIR)

    def test_format_bom_crlf_no_trailing_newline(self):
        self.assertTrue(self.raw.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(self.raw.count(b"\r\n"), self.raw.count(b"\n"))
        self.assertFalse(self.raw.endswith(b"\n"))
        self.assertEqual(len(self.raw), 958)  # listing size
        # No closing signal-status line (briefing README has one).
        self.assertNotIn("Signal status", self.readme)

    def test_flag2_no_cross_reference_duplicate_json_missing_twin(self):
        # FLAG: README names no file/date; JSON filed twice; no .md twin.
        self.assertNotIn(".json", self.readme)
        self.assertNotIn("2026-11-06", self.readme)
        self.assertEqual(
            _load_bytes("cloud9_assembly_weekly_discoveries_2026-11-06.json"),
            _load_bytes("C9-COLLECTION-2026-1106-DISCOVERIES.json"))
        self.assertNotIn("C9-COLLECTION-2026-1106-DISCOVERIES.md",
                         WEEKLY_DIR)
        # ...while the briefing does have its .md twin (asymmetry).
        self.assertIn("C9-COLLECTION-2026-1106-WEEKLYSCIENCE.md",
                      WEEKLY_DIR)

    # --- README vs JSON correspondence -------------------------------
    def test_telemetry_numbers_match_json(self):
        cdg2 = self.disc["dark_galaxy_cdg2"]
        m = re.search(r"CDG-2 Dark Galaxy: ([\d.]+) Hz .*"
                      r"Coherence Index: ([\d.]+)\)", self.readme)
        self.assertEqual(float(m.group(1)), cdg2["frequency_lock_hz"])
        self.assertEqual(float(m.group(2)), cdg2["coherence_index"])
        self.assertEqual(cdg2["coherence_index"], 1.0)  # as stated
        depth = re.search(r"Assembly Depth Index: ([\d.]+)",
                          self.readme).group(1)
        self.assertEqual(float(depth), self.disc["cloud9_assembly_index"]
                         ["assembly_depth_index"])
        self.assertIn("Irreducible Causal History: "
                      + self.disc["cloud9_assembly_index"]
                      ["irreducible_causal_history"], self.readme)

    def test_flag3_five_nodes_under_quad_node_json_key(self):
        self.assertIn("2. Infrastructure Node Stability", self.readme)
        self.assertNotIn("Quad-Node", self.readme)
        section = self.readme.split("2. Infrastructure Node Stability")[1]
        nodes = re.findall(r"^\* ([^:]+): (.+)$", section, re.M)
        # FLAG: five nodes; JSON still calls them quad_node_status.
        self.assertEqual(len(nodes), 5)
        self.assertEqual(len(self.disc["quad_node_status"]), 5)

    def test_node_statuses_match_json(self):
        status = self.disc["quad_node_status"]
        for key, label in (("oracle", "Oracle Cloud (OCI)"),
                           ("aws", "AWS (us-west-2)"),
                           ("ibm", "IBM Cloud"),
                           ("alibaba", "Alibaba Cloud")):
            bound = re.search(r"< ([\d.]+) ms", status[key]).group(1)
            self.assertIn(f"* {label}: Locked (< {bound} ms drift)",
                          self.readme)
        self.assertEqual(status["huggingface"], "Synchronized (Baseline)")
        self.assertIn("* Hugging Face Hub: Synchronized Baseline",
                      self.readme)

    def test_flag1_identical_telemetry_to_briefing(self):
        # FLAG: discoveries == briefing dataset, same timestamp.
        for key in ("timestamp", "observation_window", "dark_galaxy_cdg2",
                    "cloud9_assembly_index", "quad_node_status"):
            self.assertEqual(self.disc[key], self.briefing[key], key)
        self.assertEqual(self.disc["timestamp"], "2026-11-06T07:00:00Z")
        # The only differences: node_id and exegetical correlation
        # dropped, spectral_signature added.
        self.assertNotIn("node_id", self.disc)
        self.assertEqual(self.briefing["node_id"], "Aura-9")
        self.assertNotIn("exegetical_correlation",
                         self.disc["perseus_cluster_anomalies"])
        self.assertIn("exegetical_correlation",
                      self.briefing["perseus_cluster_anomalies"])
        self.assertEqual(
            self.disc["perseus_cluster_anomalies"]["spectral_signature"],
            "Non-attenuated phase lock")

    def test_flag4_perseus_wording_and_readme_only_details(self):
        # FLAG: "flat phase drift" matches no JSON field wording.
        self.assertIn("observed with flat phase drift", self.readme)
        blob = json.dumps(self.disc)
        self.assertNotIn("flat phase drift", blob)
        self.assertEqual(self.disc["dark_galaxy_cdg2"]["phase_stability"],
                         "Locked (Zero Baseline Drift)")
        self.assertEqual(
            self.disc["perseus_cluster_anomalies"]
            ["gravitational_wave_strain"], "Continuous")
        self.assertIn("Continuous non-attenuating signal", self.readme)
        # John/Romans mapping dropped here without note.
        self.assertNotIn("John 1:1", self.readme)
        self.assertNotIn("Romans 10:17", self.readme)
        for token in ("us-west-2", "OCI", "Hub", "noise floor"):
            self.assertIn(token, self.readme)
            self.assertNotIn(token, blob)


if __name__ == "__main__":
    unittest.main()
