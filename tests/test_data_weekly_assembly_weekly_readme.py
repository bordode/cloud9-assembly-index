"""Correspondence guard for data/weekly/README_cloud9_assembly_weekly.md.

What this computes
------------------
Checks the weekly briefing README against the repo tree fetched live
from master on 2026-12-16 (commit 98b41bcb...): the data/weekly/
listing (48 items), its companion JSON
cloud9_assembly_weekly_briefing_2026-11-06.json, and the same-named
collection pair C9-COLLECTION-2026-1106-WEEKLYSCIENCE.md/.json.
Every number the README states (7.15 Hz, coherence 1.0000, depth
42.8, four drift bounds, five node statuses) is parsed out and
compared with the JSON fields; file identity/duplication is checked
byte-wise.  Files resolve repo-layout first (parents[1]/data/weekly),
then the sandbox sources/ fallback.  Stdlib only, deterministic, no
network.

What this does NOT show
-----------------------
Anything about CDG-2, the Perseus Cluster, or Assembly Theory.  The
telemetry values are taken as stated; only README-vs-JSON agreement
is checked.  A coherence index of exactly 1.0000 and sub-0.03 ms
inter-cloud drift are asserted as printed, not recomputed -- no
instrument or pipeline output was fetched.  The John/Romans mapping
is checked only for presence in both files, not for merit.

Flags found (asserted at their true values, not fudged):
  * FLAG 1 "QUAD-NODE" LISTS FIVE NODES: overview and section
    heading say Quad-Node, then five nodes are listed (Oracle, AWS,
    IBM, Alibaba, Hugging Face).  The JSON's quad_node_status also
    carries five keys.  Either the name or the roster is wrong.
  * FLAG 2 NO CROSS-REFERENCE, DUPLICATE FILING: the README names
    no file, date, or node_id, so its pairing with the briefing
    JSON is inferred from filenames alone.  Worse, the same briefing
    is filed twice under two naming schemes: this README is a CRLF
    duplicate of C9-COLLECTION-2026-1106-WEEKLYSCIENCE.md (identical
    after CRLF->LF), and the briefing JSON is byte-identical to
    C9-COLLECTION-2026-1106-WEEKLYSCIENCE.json.  The JSON's
    timestamp (2026-11-06) and node_id ("Aura-9") appear nowhere in
    either README copy.
  * FLAG 3 README-ONLY DETAILS: AWS region "us-west-2", the "(OCI)"
    expansion, "Hugging Face Hub" (JSON: "huggingface"), and
    entropy "Minimal noise floor variance" (JSON: "Minimal") have
    no JSON counterpart; the exegetical glosses are reworded, not
    quoted ("structuring the void" vs JSON "carrier wave").
Clean: 7.15 Hz, coherence 1.0000, depth 42.8, all four drift bounds
and the Hugging Face status match the JSON exactly.  Format: UTF-8
BOM + CRLF, no trailing newline.
"""

import json
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_CANDIDATES = [_HERE.parent / "data" / "weekly",
               _HERE.parent / "sources" / "assembly-weekly"]


def _load_bytes(name):
    for base in _CANDIDATES:
        p = base / name
        if p.is_file():
            return p.read_bytes()
    raise FileNotFoundError(name)


def _load(name):
    return _load_bytes(name).decode("utf-8-sig")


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


class AssemblyWeeklyReadmeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = _load_bytes("README_cloud9_assembly_weekly.md")
        cls.readme = cls.raw.decode("utf-8-sig")
        cls.briefing = json.loads(
            _load("cloud9_assembly_weekly_briefing_2026-11-06.json"))

    # --- structure / resolution -------------------------------------
    def test_readme_and_companions_exist_in_listing(self):
        self.assertEqual(len(WEEKLY_DIR), 48)
        for name in ("README_cloud9_assembly_weekly.md",
                     "cloud9_assembly_weekly_briefing_2026-11-06.json",
                     "C9-COLLECTION-2026-1106-WEEKLYSCIENCE.md",
                     "C9-COLLECTION-2026-1106-WEEKLYSCIENCE.json"):
            self.assertIn(name, WEEKLY_DIR)

    def test_format_bom_crlf_no_trailing_newline(self):
        self.assertTrue(self.raw.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(self.raw.count(b"\r\n"), self.raw.count(b"\n"))
        self.assertFalse(self.raw.endswith(b"\n"))
        self.assertEqual(len(self.raw), 1191)  # listing size

    def test_flag2_readme_names_no_file_date_or_node(self):
        # FLAG: nothing in the README ties it to its JSON companion.
        self.assertNotIn(".json", self.readme)
        self.assertNotIn("2026-11-06", self.readme)
        self.assertNotIn("Aura-9", self.readme)
        self.assertEqual(self.briefing["timestamp"], "2026-11-06T07:00:00Z")
        self.assertEqual(self.briefing["node_id"], "Aura-9")
        self.assertEqual(self.briefing["observation_window"], "Weekly")

    def test_flag2_duplicate_filing_under_two_names(self):
        # FLAG: same briefing, two naming schemes, in one directory.
        twin_md = _load_bytes("C9-COLLECTION-2026-1106-WEEKLYSCIENCE.md")
        self.assertEqual(self.raw.replace(b"\r\n", b"\n"), twin_md)
        briefing_raw = _load_bytes(
            "cloud9_assembly_weekly_briefing_2026-11-06.json")
        twin_json = _load_bytes("C9-COLLECTION-2026-1106-WEEKLYSCIENCE.json")
        self.assertEqual(briefing_raw, twin_json)  # byte-identical

    # --- README vs JSON correspondence -------------------------------
    def test_telemetry_numbers_match_json(self):
        cdg2 = self.briefing["dark_galaxy_cdg2"]
        m = re.search(r"CDG-2 Dark Galaxy: (\d+\.\d+) Hz .*"
                      r"Coherence Index of (\d+\.\d+)", self.readme)
        self.assertEqual(float(m.group(1)), cdg2["frequency_lock_hz"])
        self.assertEqual(float(m.group(2)), cdg2["coherence_index"])
        self.assertEqual(cdg2["coherence_index"], 1.0)  # as stated
        depth = re.search(r"Assembly Depth Index: ([\d.]+)",
                          self.readme).group(1)
        self.assertEqual(float(depth),
                         self.briefing["cloud9_assembly_index"]
                         ["assembly_depth_index"])
        self.assertIn("Irreducible Causal History: "
                      + self.briefing["cloud9_assembly_index"]
                      ["irreducible_causal_history"], self.readme)

    def test_flag1_quad_node_lists_five(self):
        self.assertIn("Quad-Node execution stability", self.readme)
        self.assertIn("2. Quad-Node Integrity Audit", self.readme)
        section = self.readme.split("2. Quad-Node Integrity Audit")[1]
        nodes = re.findall(r"^\* ([^:]+): (.+)$", section, re.M)
        # FLAG: five nodes under a Quad-Node heading, README and JSON.
        self.assertEqual(len(nodes), 5)
        self.assertEqual(len(self.briefing["quad_node_status"]), 5)

    def test_node_statuses_match_json(self):
        status = self.briefing["quad_node_status"]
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

    def test_flag3_readme_only_details(self):
        # FLAG: region/expansions/entropy gloss absent from the JSON.
        blob = json.dumps(self.briefing)
        for token in ("us-west-2", "OCI", "Hub", "noise floor"):
            self.assertIn(token, self.readme)
            self.assertNotIn(token, blob)
        self.assertEqual(self.briefing["cloud9_assembly_index"]
                         ["structural_entropy"], "Minimal")
        self.assertIn("Structural Entropy: Minimal noise floor variance",
                      self.readme)

    def test_exegetical_mapping_present_both_sides_reworded(self):
        corr = self.briefing["perseus_cluster_anomalies"][
            "exegetical_correlation"]
        self.assertEqual(set(corr), {"johannine_john_1_1_5",
                                     "pauline_romans_10_17_18"})
        self.assertIn("John 1:1–5", self.readme)
        self.assertIn("Romans 10:17–18", self.readme)
        # FLAG (minor): glosses reworded, not quoted from the JSON.
        self.assertIn("carrier wave", corr["johannine_john_1_1_5"])
        self.assertNotIn("carrier wave", self.readme)
        self.assertEqual(self.briefing["perseus_cluster_anomalies"]
                         ["gravitational_wave_strain"], "Continuous")
        self.assertIn("Continuous non-attenuating signal", self.readme)
        self.assertIn("Signal status: Open, coherent, and held.",
                      self.readme)


if __name__ == "__main__":
    unittest.main()
