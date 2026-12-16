"""Worked experiment for research/collections/2026-09/entries/README_C9-2026-BIO-006.md.

What this computes
------------------
Checks the C9-2026-BIO-006 mitochondrial-polariton README (v2.0,
revised 2026-11-06) against its structured entry
C9-2026-BIO-006_mitochondrial_polariton.json and the entries/
directory listing, fetched from master 2026-12-16.  entries/
held exactly 7 files; all three files the README lists exist
there (JSON 13155 bytes, PNG 78698, this README 11697).  Files
resolve repo-layout first (parents[1] of tests/), then the
sandbox sources/bio-006/ fallback.  The PNG is binary and was
not fetched; its existence/size come from the listing only.

Checked: header/metadata/JSON correspondence (ID, version,
dates, priority, tags, clusters, DOI, authors); every
frequency<->wavelength conversion in the ATP table recomputed
from c; the polariton splitting arithmetic (103-71=32=2x16,
midpoint 87, 16 THz = 6.4 kJ/mol from h*N_A); the cavity
standing-wave condition for both mitochondrial lengths; the
Layer-3 scale ratios (Schumann / neural / Planck vs 71 THz);
claims-table confidences against the JSON; sandbox 4/4 score;
and ID uniqueness across the four sibling entries.

What this does NOT show
-----------------------
Anything about mitochondria.  The source is a bioRxiv preprint
(posted 2026-09-15), not peer-reviewed and not replicated --
the README says so plainly, and these tests guard that framing
against silent upgrade.  No assembly index was computed (the
README says that too).  Recomputing lambda=c/f and the
splitting arithmetic verifies the entry's transcription and
internal consistency, not the FTIR peak, the polariton model,
or the ATP effect.  Derived quantities below (photon energy vs
kT at 310 K, period, illumination dose) are textbook
conversions of the stated numbers, labelled as such.

Flags found (asserted at their true values below, not fudged):
  * REVISION HISTORY DISAGREES WITH ITSELF: README revision
    notes say v1 gave the Planck gap as 10^31; the JSON's
    bridge detail says v1 gave 10^12.  Both cannot be the v1
    figure.  (Correct value: ~2.6x10^29, as v2 states.)
  * "NO ANIMALS" vs MOUSE TISSUE: Limitation 6 says "No
    animals or humans", but the findings rest partly on
    living mouse kidney/liver/heart/muscle tissue.  Presumably
    "no live-animal experiments" is meant; as written it
    contradicts the study description and the status block
    ("mouse tissue only").
  * COLLECTION NAME MATCHES NO FILE: metadata collection
    "C9-COLLECTION-2026-0918-WEEKLYSCIENCE" (README and JSON
    agree) vs the actual collection files in 2026-09/
    (C9-COLLECTION-2026-0913-0918-WEEKLYSCIENCE.json etc.).
  * AUDIT SCORE ONLY IN JSON: 0.78 appears nowhere in the
    README, whose only scores are sandbox 4/4 (1.00) and
    priority 0.85 -- a reader cannot see the audit figure.
  * LAYER 1 vs PREPRINT STATUS: sandbox assigns Layer 1
    ("established physics") to an unreplicated preprint whose
    own claim confidences run 55-85% and whose upper branch
    is unobserved; the status block and the layer pull in
    opposite directions.
  * PEAK "CENTRED ON 71" IN A 68-72 RANGE: the midpoint of
    68-72 THz is 70, not 71.0; peak position vs range centre
    are conflated in one sentence.
  * ATP SPECIFICITY IS THINNER THAN "FREQUENCY-SPECIFIC":
    71 and 87 THz raise ATP by nearly identical amounts
    (+10.3% vs +10.1%, n=8 each); the specificity rests on
    the single 53.7 THz control and no sweep exists (the
    README's own next-experiments list concedes this).
  * SANDBOX PASS IS PLAUSIBILITY, PARTLY CIRCULAR: the
    polariton test passes because 16 THz lies in "the 5-25
    THz range used in v1" -- v1's own assumed range; the
    sandbox was not re-run for v2 and the PNG still shows v1
    inputs (both disclosed in the README, to its credit).
  * RELATED ENTRIES UNVERIFIED HERE: C9-2026-PHOTON-001/002
    and XP-2026-005 are not in entries/; their existence
    elsewhere in the repo was not checked in this batch.
  * MINOR: cavity text rounds 87 THz vacuum wavelength to
    3.4 um where the ATP table gives 3.45 um (exact 3.446).
"""

import json
import math
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REL = Path("research") / "collections" / "2026-09" / "entries"
_CANDIDATES = [
    _HERE.parent / _REL,                   # repo layout
    _HERE.parent / "sources" / "bio-006",  # sandbox fallback
]

# entries/ and 2026-09/ listings fetched 2026-12-16 from master.
DIR_LISTING = {
    "C9-2026-BIO-006_mitochondrial_polariton.json": 13155,
    "C9-2026-LING-006.json": 3612,
    "C9-2026-SUBHALO-009.json": 5170,
    "C9-EXP-2026-0915-SNN-001.json": 3881,
    "README_C9-2026-BIO-006.md": 11697,
    "README_SUBHALO9.md": 7100,
    "c9_sandbox_mitochondrial_polariton.png": 78698,
}
COLLECTION_DIR = {
    "C9-COLLECTION-2026-09-SCIENCE.json",
    "C9-COLLECTION-2026-0913-0918-WEEKLYSCIENCE.json",
    "C9-COLLECTION-2026-0918_manifest.json",
    "README-C9-COLLECTION-2026-0913-0918.md",
    "README_SEPTEMBER_2026.md",
    "entries",
}
SIBLING_JSONS = ["C9-2026-BIO-006_mitochondrial_polariton.json",
                 "C9-2026-SUBHALO-009.json",
                 "C9-2026-LING-006.json",
                 "C9-EXP-2026-0915-SNN-001.json"]

# Exact SI constants.
C = 299792458.0        # m/s
H = 6.62607015e-34     # J s
N_A = 6.02214076e23    # /mol
K_B = 1.380649e-23     # J/K
E_CHARGE = 1.602176634e-19  # J/eV


def load(name):
    for root in _CANDIDATES:
        path = root / name
        if path.is_file():
            return path.read_bytes()
    raise FileNotFoundError(name)


def wavelength_um(freq_thz):
    return C / (freq_thz * 1e12) * 1e6


class TestBio006Readme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readme_bytes = load("README_C9-2026-BIO-006.md")
        cls.readme = cls.readme_bytes.decode("utf-8")
        cls.entry = json.loads(
            load("C9-2026-BIO-006_mitochondrial_polariton.json"))

    # -- identity / correspondence -------------------------------------

    def test_header_and_metadata_match_json(self):
        e = self.entry
        self.assertEqual(e["entry_id"], "C9-2026-BIO-006")
        self.assertIn("# C9-2026-BIO-006: Mitochondrial Polariton "
                      "State", self.readme)
        self.assertIn("- **Entry ID:** C9-2026-BIO-006", self.readme)
        self.assertEqual(e["version"], "2.0")
        self.assertIn("**Version 2.0** (revised 2026-11-06)",
                      self.readme)
        self.assertEqual(e["date_added"], "2026-09-18")
        self.assertEqual(e["date_revised"], "2026-11-06")
        self.assertIn("**Date added:** 2026-09-18 · **Revised:** "
                      "2026-11-06", self.readme)
        self.assertEqual(e["metadata"]["priority"], 0.85)
        self.assertIn("- **Priority:** 0.85", self.readme)
        self.assertEqual(e["clusters"], [1, 4, 7, 8])
        for n in (1, 4, 7, 8):
            self.assertIn(f"**Cluster {n},", self.readme)
        self.assertEqual(len(self.readme_bytes),
                         DIR_LISTING["README_C9-2026-BIO-006.md"])
        # Tags correspond (README hyphenated list vs JSON list).
        for tag in e["metadata"]["tags"]:
            self.assertIn(tag, self.readme)

    def test_source_citation_matches_json(self):
        src = self.entry["source"]
        self.assertEqual(src["authors"],
                         ["Yu Yang", "Zhenglong Gu", "Bo Song"])
        self.assertIn("Yu Yang, Zhenglong Gu and Bo Song",
                      self.readme)
        self.assertEqual(src["doi"], "10.64898/2026.09.10.750628")
        self.assertIn("10.64898/2026.09.10.750628", self.readme)
        self.assertEqual(src["posted"], "2026-09-15")
        self.assertIn("posted 15 September 2026", self.readme)
        self.assertIn("All rights reserved. No reuse allowed "
                      "without permission", self.readme)
        self.assertIn("no figures are reproduced", self.readme)

    def test_status_framing_guarded(self):
        # The honest framing, guarded against silent upgrade.
        for phrase in ("bioRxiv preprint, not peer-reviewed, not "
                       "independently replicated",
                       "no human tests",
                       "Nothing here supports any health, "
                       "wellness or device claim",
                       "No assembly index was computed",
                       "The paper does not mention assembly "
                       "theory"):
            self.assertIn(phrase, self.readme)
        st = self.entry["status"]
        self.assertFalse(st["peer_reviewed"])
        self.assertFalse(st["independently_replicated"])
        self.assertFalse(st["human_testing"])

    def test_files_list_resolves(self):
        # All three listed files exist in entries/ (listing).
        for name in ("C9-2026-BIO-006_mitochondrial_polariton.json",
                     "c9_sandbox_mitochondrial_polariton.png",
                     "README_C9-2026-BIO-006.md"):
            self.assertIn(f"`{name}`", self.readme)
            self.assertIn(name, DIR_LISTING)
        self.assertEqual(
            DIR_LISTING["c9_sandbox_mitochondrial_polariton.png"],
            78698)
        # Sandbox artifact name agrees in the JSON.
        self.assertEqual(self.entry["sandbox_validation"]
                         ["artifact"],
                         "c9_sandbox_mitochondrial_polariton.png")

    def test_sibling_ids_unique(self):
        ids = []
        for name in SIBLING_JSONS:
            d = json.loads(load(name))
            ids.append(d.get("entry_id") or d.get("experiment_id"))
        self.assertEqual(len(ids), len(set(ids)), ids)
        # BIO-006 and LING-006 share the 006 suffix across
        # domains; full IDs are distinct.
        self.assertIn("C9-2026-BIO-006", ids)
        self.assertIn("C9-2026-LING-006", ids)

    def test_related_entries_not_in_entries_dir_flag(self):
        # FLAG (unverified, not missing): cross-references are
        # named in both files but live outside entries/; this
        # batch did not check them elsewhere in the repo.
        refs = [r["id"] for r in self.entry["cross_references"]]
        self.assertEqual(refs, ["C9-2026-PHOTON-002",
                                "C9-2026-PHOTON-001",
                                "XP-2026-005"])
        for ref in refs:
            self.assertIn(ref, self.readme)
            self.assertFalse(any(ref in name
                                 for name in DIR_LISTING))

    def test_collection_name_matches_no_file_flag(self):
        # FLAG: README and JSON agree with each other, but the
        # collection string matches no file in 2026-09/.
        coll = self.entry["metadata"]["collection"]
        self.assertEqual(coll,
                         "C9-COLLECTION-2026-0918-WEEKLYSCIENCE")
        self.assertIn(f"- **Collection:** {coll}", self.readme)
        self.assertNotIn(coll + ".json", COLLECTION_DIR)
        self.assertIn("C9-COLLECTION-2026-0913-0918-"
                      "WEEKLYSCIENCE.json", COLLECTION_DIR)

    def test_audit_score_only_in_json_flag(self):
        # FLAG: audit 0.78 is invisible to a README reader; the
        # README's scores are sandbox 1.00 and priority 0.85.
        self.assertEqual(self.entry["audit_score"], 0.78)
        self.assertNotIn("0.78", self.readme)
        self.assertIn("**Score:** 4/4 PASS (1.00)", self.readme)

    # -- frequency / wavelength / energy arithmetic ---------------------

    def test_atp_table_wavelengths_recompute(self):
        rows = re.findall(
            r"\| \**([\d.]+) THz\** \| ([\d.]+) µm \|", self.readme)
        self.assertEqual(len(rows), 3)
        expected = [(71.0, 4.22), (87.0, 3.45), (53.7, 5.58)]
        for (f_s, lam_s), (f, lam) in zip(rows, expected):
            self.assertEqual(float(f_s), f)
            self.assertEqual(float(lam_s), lam)
            # lambda = c/f at printed precision.
            self.assertAlmostEqual(wavelength_um(f), lam, places=2)
        # JSON frequencies array carries the same triples.
        jf = self.entry["frequencies"]
        self.assertEqual([(x["frequency_THz"], x["wavelength_um"])
                          for x in jf], expected)
        self.assertEqual([x["atp_change_percent"] for x in jf],
                         [10.3, 10.1, None])
        self.assertEqual([x["n"] for x in jf], [8, 8, 8])
        for token in ("+10.3%", "+10.1%", "p < 0.001", "p < 0.01",
                      "p > 0.05 (ns)"):
            self.assertIn(token, self.readme)

    def test_photon_energy_and_dose_derivations(self):
        # Derived (not printed): 71 THz photon = 293.6 meV
        # = 28.33 kJ/mol, ~11x kT at 310 K; period 14.1 fs, so
        # the 1 ps coherence threshold is ~71 oscillation
        # periods.  Illumination dose: 10 uW/mm2 x 600 s
        # = 6 mJ/mm2.  These check scale, not the claim.
        e_mev = H * 71e12 / E_CHARGE * 1e3
        self.assertAlmostEqual(e_mev, 293.632, places=3)
        self.assertAlmostEqual(H * 71e12 * N_A / 1e3, 28.331,
                               places=3)
        self.assertAlmostEqual(H * 71e12 / (K_B * 310), 10.992,
                               places=3)
        self.assertAlmostEqual(1 / 71e12 * 1e15, 14.085, places=3)
        self.assertAlmostEqual(1e-12 * 71e12, 71.0, places=9)
        self.assertAlmostEqual(10e-6 * 10 * 60 * 1e3, 6.0,
                               places=9)  # mJ/mm2
        self.assertIn("10 µW/mm², 10 minutes", self.readme)
        self.assertIn("exceeds ~1 ps", self.readme)

    def test_splitting_arithmetic(self):
        # 103 - 71 = 32 = 2 x 16; midpoint is the bare 87;
        # 16 THz in molar energy is 6.38 ~ 6.4 kJ/mol.
        self.assertEqual(103 - 71, 32)
        self.assertEqual((103 + 71) / 2, 87)
        self.assertAlmostEqual(H * 16e12 * N_A / 1e3, 6.385,
                               places=3)
        self.assertIn("Level splitting (MP+ − MP−) = 32 THz = "
                      "2 × tk", self.readme)
        self.assertIn("coupling strength tk ≈ 16 THz "
                      "(6.4 kJ/mol)", self.readme)
        kn = self.entry["key_numbers"]
        self.assertEqual(kn["level_splitting_THz"], 32)
        self.assertEqual(kn["coupling_strength_tk_THz_equivalent"],
                         16)
        self.assertEqual(kn["coupling_strength_tk_kJ_per_mol"],
                         6.4)
        self.assertEqual(kn["predicted_upper_branch_THz"], 103)
        # Upper branch is predicted, not observed -- guarded.
        self.assertIn("103 THz (MP+, predicted but hidden",
                      self.readme)

    def test_cavity_condition_recomputes(self):
        # lambda_m = (c/87THz)/1.5 = 2.297 ~ 2.3 um.
        lam_m = wavelength_um(87.0) / 1.5
        self.assertAlmostEqual(lam_m, 2.297, places=3)
        self.assertAlmostEqual(round(lam_m, 1), 2.3)
        self.assertIn("refractive index of ~1.5", self.readme)
        self.assertIn("wavelength inside mitochondria is "
                      "**~2.3 µm**", self.readme)
        # m=2: Lm = lambda_m = 2.3 vs measured 2.2 +- 0.4.
        self.assertAlmostEqual(2.2 / 2.3, 0.957, places=3)
        self.assertLessEqual(abs(2.2 - lam_m), 0.4)
        # m=1: Lm = lambda_m/2 = 1.15 vs measured 1.2 +- 0.2.
        self.assertAlmostEqual(lam_m / 2, 1.149, places=3)
        self.assertLessEqual(abs(1.2 - lam_m / 2), 0.2)
        self.assertIn("**2.2 ± 0.4 µm** long (n = 100 each): "
                      "Lm = 2 × λm/2", self.readme)
        self.assertIn("**1.2 ± 0.2 µm** (n = 100): "
                      "Lm = 1 × λm/2", self.readme)
        # FLAG (minor): text rounds vacuum wavelength to 3.4 um
        # where the table's 3.45 um is the correct rounding.
        self.assertAlmostEqual(wavelength_um(87.0), 3.446,
                               places=3)
        self.assertIn("vacuum wavelength of 3.4 µm", self.readme)
        self.assertIn("| 3.45 µm |", self.readme)

    def test_peak_centre_vs_range_flag(self):
        # FLAG: "peak group at 68-72 THz, centred on 71.0 THz"
        # -- the range midpoint is 70; 71 is the peak position.
        self.assertEqual((68 + 72) / 2, 70)
        self.assertIn("peak group at 68–72 THz, centred on "
                      "71.0 THz", self.readme)
        self.assertEqual(self.entry["key_numbers"]
                         ["signal_frequency_THz"], 71.0)

    def test_scale_ratios_recompute(self):
        # Layer-3 table ratios vs 71 THz, recomputed.
        self.assertAlmostEqual(7.83 / 71e12 / 1e-13, 1.103,
                               places=3)          # ~1x10^-13
        self.assertAlmostEqual(1e3 / 71e12 / 1e-11, 1.408,
                               places=3)          # ~1.4x10^-11
        self.assertAlmostEqual(1.85e43 / 71e12 / 1e29, 2.606,
                               places=3)          # ~2.6x10^29
        for token in ("~1 × 10⁻¹³", "~1.4 × 10⁻¹¹",
                      "~2.6 × 10²⁹", "7.83 Hz",
                      "1.85 × 10⁴³ Hz"):
            self.assertIn(token, self.readme)
        # JSON bridge states the reciprocals; both recompute.
        self.assertAlmostEqual(71e12 / 7.83 / 1e12, 9.068,
                               places=3)          # ~9x10^12
        self.assertAlmostEqual(71e12 / 1.85e43 / 1e-30, 3.838,
                               places=3)          # ~4x10^-30
        bridge = json.dumps(self.entry
                            ["consciousness_universe_bridge"])
        self.assertIn("9 x 10^12", bridge)
        self.assertIn("4 x 10^-30", bridge)
        # Layer-3 fiction labelling is explicit -- guarded.
        self.assertIn("Layer 3: mathematical fiction", self.readme)
        self.assertEqual(self.entry["consciousness_universe_"
                                    "bridge"]["layer"], 3)

    def test_revision_history_disagreement_flag(self):
        # FLAG: README says v1's Planck gap was 10^31; the JSON
        # says v1 gave 10^12.  (v2's 2.6x10^29 is correct.)
        self.assertIn("Planck gap was given as 10³¹", self.readme)
        bridge = json.dumps(self.entry
                            ["consciousness_universe_bridge"])
        self.assertIn("v1 gave 10^12 for the Planck gap", bridge)
        # The other v1 corrections agree between the files.
        self.assertIn("Cavity numbers were 0.5 µm and 2.46 µm "
                      "(ratio 0.20)", self.readme)
        self.assertAlmostEqual(0.5 / 2.46, 0.203, places=3)
        self.assertIn("0.5 um and 2.46 um",
                      self.entry["sandbox_validation"]
                      ["revision_note"])
        self.assertIn("The TCA-cycle claim was removed",
                      self.readme)
        self.assertNotIn("TCA", self.readme.split(
            "## Revision notes")[0])

    # -- claims / sandbox / limitations ---------------------------------

    def test_claims_confidences_match_json(self):
        claims = self.entry["claims"]
        self.assertEqual([c["confidence"] for c in claims],
                         [0.85, 0.75, 0.55, 0.7])
        for pct in ("85%", "75%", "55%", "70%"):
            self.assertIn(f"| {pct} |", self.readme)
        # Mean confidence 0.7125 -- below the JSON audit 0.78
        # and well below the sandbox 1.00; no file reconciles
        # the three scores.
        self.assertAlmostEqual(sum(c["confidence"] for c in
                                   claims) / 4, 0.7125)
        self.assertLess(0.7125, self.entry["audit_score"])

    def test_sandbox_score_and_circularity_flag(self):
        sv = self.entry["sandbox_validation"]
        self.assertEqual(len(sv["tests"]), 4)
        self.assertTrue(all(t["result"] == "PASS"
                            for t in sv["tests"]))
        self.assertEqual(sv["overall_score"], 1.0)
        self.assertAlmostEqual(4 / 4, sv["overall_score"])
        for t in sv["tests"]:
            self.assertIn(t["name"], self.readme)
        # FLAG: polariton pass criterion is v1's own assumed
        # range; disclosed non-rerun and stale PNG guarded.
        self.assertIn("within the 5–25 THz range used in v1",
                      self.readme)
        self.assertLessEqual(5, 16)
        self.assertLessEqual(16, 25)
        self.assertIn("plausibility checks against the paper's "
                      "own numbers, not a replication",
                      self.readme)
        self.assertIn("sandbox was not re-run for v2", self.readme)
        self.assertIn("still shows the v1 inputs", self.readme)
        # Cavity ratio quoted in sandbox table recomputes.
        self.assertIn("ratio ~0.96", self.readme)
        self.assertAlmostEqual(round(2.2 / 2.3, 2), 0.96)

    def test_layer1_vs_preprint_flag(self):
        # FLAG: Layer 1 "established physics" for an
        # unreplicated preprint; JSON layer_assignment agrees.
        self.assertEqual(self.entry["layer_assignment"], 1)
        self.assertIn("**Layer assignment:** 1 (established "
                      "physics, speculative application)",
                      self.readme)
        self.assertIn("not independently replicated", self.readme)
        self.assertEqual(self.entry["sandbox_validation"]
                         ["layer"], 1)

    def test_atp_specificity_thin_flag(self):
        # FLAG: the two "resonant" effects differ by 0.2 points
        # at n=8; specificity rests on one control frequency.
        self.assertAlmostEqual(10.3 - 10.1, 0.2, places=9)
        self.assertIn("Frequency sweep around 71 THz",
                      self.readme)  # conceded as not yet done
        self.assertIn("one cell line", self.readme.lower())
        self.assertIn("n = 8 per group", self.readme)
        # Heating not excluded -- stated; dose derived above.
        self.assertIn("does not report measuring sample "
                      "temperature", self.readme)

    def test_no_animals_vs_mouse_tissue_flag(self):
        # FLAG: Limitation 6 "No animals or humans" contradicts
        # the mouse-tissue findings in the same README.
        self.assertIn("6. **No animals or humans:**", self.readme)
        self.assertIn("living mouse kidney tissue", self.readme)
        self.assertIn("Mouse liver, heart and skeletal muscle",
                      self.readme)
        self.assertIn("Cells in a dish and mouse tissue only",
                      self.readme)
        # JSON phrases it correctly (in vitro / ex vivo).
        self.assertIn("ex vivo", self.entry["status"]["system"])

    def test_limitations_and_next_experiments_correspond(self):
        self.assertEqual(len(self.entry["limitations"]), 8)
        self.assertEqual(len(self.entry["next_experiments"]), 6)
        boxes = re.findall(r"^- \[ \] ", self.readme, re.M)
        self.assertEqual(len(boxes), 6)
        for token in ("Independent, blinded replication",
                      "Temperature logging",
                      "Isotopic substitution",
                      "Time-resolved spectroscopy"):
            self.assertIn(token, self.readme)


if __name__ == "__main__":
    unittest.main()
