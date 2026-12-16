"""Worked experiment for research/spatial-006/README_spatial_006.md.

What this computes
------------------
The README presents C9-2026-SPATIAL-006 (Bilawal Sidhu's
``gods-eye-view``, 12k stars, JavaScript, MIT, and
``see-through-walls``, 258 stars, Swift, MIT) as Layer 1 (Verified),
audit score 0.83, status ACTIVE, with cross-cluster relevance
4: 0.80, 5: 0.90, 6: 0.85, 8: 0.70, a sandbox transcript ending
"17/17 passed", an ``analog_query`` example returning
``pattern_match: 0.91``, and a collection impact of L1 entries
10 -> 11 with mean score 0.80 -> 0.802.

This test checks those quantitative claims for internal consistency
against the fetched package files in ../sources/spatial-006/
(README_spatial_006.md, c9_entry_spatial_006.json,
MANIFEST_SPATIAL_006.json, c9_sandbox_spatial_006.py,
c9_integration_spatial_006.py), with a repo-layout fallback
(research/spatial-006/).  The repo scripts are read as text / AST
only and never executed or imported; their cores are reimplemented
here: the sandbox's 21 named checks over the entry JSON, the
weighted audit score (weights 0.30/0.30/0.20/0.20), the collection
mean arithmetic, and the integration module's ``_compute_health``
heuristic.  Hardcoded constants in the integration module
(pattern_match, sensor-compatibility values) are extracted from its
AST so the test reports what the code actually contains.

What this does NOT show
-----------------------
Anything about the two upstream repos themselves: no network access
is used, so star counts, languages and licences are checked only as
snapshot constants recorded in the entry JSON (timestamped
2026-08-29), not against live GitHub, and nothing here verifies
that either repo does real-time ADS-B/AIS/TLE fusion or AR occlusion
collapse.  The cluster relevances, score-justification sub-scores,
pattern_match 0.91 and sensor-compatibility numbers are subjective
or hardcoded inputs, not measurements; the sandbox checks the entry
JSON against itself, so "Layer 1 (Verified)" is internal
consistency, not external verification.

Non-reproducing claims found (asserted at their true values below,
never silently fixed):
(1) The sandbox transcript lists 21 [PASS] lines and the sandbox
script contains 21 test() calls -- the manifest agrees, "21/21
passed" -- but the README summary says "17/17 passed" and the entry
JSON says sandbox tests_run/tests_passed = 8/8 (the 8 test groups).
(2) The weighted score from the entry's own sub-scores is 0.850,
not the declared 0.83; it passes only because the sandbox tolerance
is < 0.05.
(3) Mean 0.80 -> 0.802 reproduces only if the mean is over all
12 -> 13 entries; over the 10 -> 11 L1 entries the table headlines,
adding 0.83 gives 0.803.  The denominator is never stated.
(4) The README package list includes c9_sandbox_spatial_006_result
.json and README.md; the fetched directory has neither (the README
is README_spatial_006.md, and the manifest likewise lists a
MANIFEST.json that is actually MANIFEST_SPATIAL_006.json, plus the
same missing result artifact at 208 bytes).
(5) analog_query's 0.91 is a literal returned for any halo_id, and
the README's example recommendation string is a truncation, not
the string the code returns.
"""

import ast
import json
import re
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent


def _candidates(filename):
    return [
        _HERE.parent / "sources" / "spatial-006" / filename,
        _HERE.parent / "research" / "spatial-006" / filename,
        _HERE / filename,
    ]


def _find(filename):
    for path in _candidates(filename):
        if path.is_file():
            return path
    return None


def _read(filename):
    path = _find(filename)
    return None if path is None else path.read_text(encoding="utf-8")


README = _read("README_spatial_006.md")
ENTRY = json.loads(_read("c9_entry_spatial_006.json") or "null")
MANIFEST = json.loads(_read("MANIFEST_SPATIAL_006.json") or "null")
SANDBOX_SRC = _read("c9_sandbox_spatial_006.py") or ""
INTEGRATION_SRC = _read("c9_integration_spatial_006.py") or ""

ENTRY_ID = "C9-2026-SPATIAL-006"
WEIGHTS = {"verifiability": 0.30, "cross_cluster_fertility": 0.30,
           "speculative_load": 0.20, "continuity_relevance": 0.20}


def weighted_score(entry):
    """Reimplementation of the sandbox TEST 4 composite."""
    sj = entry.get("score_justification", {})
    return sum(sj.get(k, {}).get("score", 0) * w
               for k, w in WEIGHTS.items())


def sandbox_checks(entry):
    """Reimplementation of c9_sandbox_spatial_006.py's checks.

    Same 21 conditions, same order and names as the script's test()
    calls, evaluated on the entry dict instead of by running the
    script (which reads a cwd-relative file and writes an artifact).
    """
    assets = entry.get("assets", [])
    clusters = entry.get("cluster_analysis", {})
    found = {int(k.split("_")[1]) for k in clusters
             if k.startswith("cluster_")}
    meta = entry.get("meta_pattern", {})
    integ = entry.get("integration_notes", {})
    score = entry.get("audit_score", 0)
    return [
        ("entry_id matches", entry.get("entry_id") == ENTRY_ID),
        ("status is ACTIVE", entry.get("status") == "ACTIVE"),
        ("timestamp is ISO8601",
         bool(re.match(r"\d{4}-\d{2}-\d{2}T",
                       entry.get("timestamp_utc", "")))),
        ("at least 2 assets", len(assets) >= 2),
        ("all assets have public URLs",
         all("github.com" in a.get("url", "") for a in assets)),
        ("all assets MIT licensed",
         all(a.get("license") == "MIT" for a in assets)),
        ("gods-eye-view stars > 1000",
         any(a.get("stars", 0) > 1000 for a in assets)),
        ("clusters cover expected set", {4, 5, 6, 8}.issubset(found)),
        ("all cluster scores >= 0.5",
         all(v.get("relevance", 0) >= 0.5 for v in clusters.values())),
        ("score in valid range", 0.75 <= score <= 0.90),
        ("computed score matches declared",
         abs(weighted_score(entry) - score) < 0.05),
        ("layer is 1 (verified)", entry.get("layer") == 1),
        ("confidence is HIGH", entry.get("confidence") == "HIGH"),
        ("meta-pattern named", bool(meta.get("name"))),
        ("recurrence list >= 3 entries",
         len(meta.get("recurrence", [])) >= 3),
        ("includes self-reference",
         any(ENTRY_ID in r for r in meta.get("recurrence", []))),
        ("entry_id is valid C9 format",
         bool(re.match(r"C9-\d{4}-[A-Z]+-\d{3}", ENTRY_ID))),
        ("has related_entries array",
         isinstance(entry.get("related_entries"), list)),
        ("has tags array",
         isinstance(entry.get("tags"), list)
         and len(entry.get("tags", [])) >= 3),
        ("governance flag documented",
         "governance" in str(integ).lower()),
        ("cross-references sandbox IAI",
         "C9-2026-SANDBOX-IAI-001" in str(entry)),
    ]


def compute_health(data):
    """Reimplementation of Spatial006Module._compute_health."""
    stars = data.get("stargazers_count", 0)
    forks = data.get("forks_count", 0)
    issues = data.get("open_issues_count", 0)
    base = min(1.0, (stars / 10000) * 0.5 + (forks / 2000) * 0.3)
    penalty = min(0.2, issues / 100 * 0.05)
    return round(max(0.0, base - penalty), 3)


def _dict_literal_in_function(src, func_name, key):
    """AST-extract a literal value for `key` in a dict in a function."""
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == func_name:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Dict):
                    for k, v in zip(sub.keys, sub.values):
                        if isinstance(k, ast.Constant) and k.value == key:
                            return ast.literal_eval(v)
    return None


@unittest.skipUnless(README and ENTRY, "fetched spatial-006 sources absent")
class TestReadmeAgainstEntry(unittest.TestCase):
    def test_header_identity_layer_score_status(self):
        self.assertIn("Layer 1 (Verified)", README)
        self.assertIn("Audit Score: 0.83", README)
        self.assertIn("Status: ACTIVE", README)
        self.assertEqual(ENTRY["entry_id"], ENTRY_ID)
        self.assertEqual(ENTRY["layer"], 1)
        self.assertEqual(ENTRY["audit_score"], 0.83)
        self.assertEqual(ENTRY["status"], "ACTIVE")
        self.assertEqual(ENTRY["confidence"], "HIGH")
        self.assertEqual(ENTRY["timestamp_utc"], "2026-08-29T17:24:00Z")

    def test_asset_table_matches_entry_snapshot(self):
        # README table vs entry JSON snapshot constants.  This does
        # NOT verify live GitHub stars/language/licence (no network).
        assets = {a["repo"]: a for a in ENTRY["assets"]}
        self.assertEqual(set(assets), {"gods-eye-view", "see-through-walls"})
        self.assertEqual(assets["gods-eye-view"]["stars"], 12000)  # "12k"
        self.assertEqual(assets["gods-eye-view"]["language"], "JavaScript")
        self.assertEqual(assets["see-through-walls"]["stars"], 258)
        self.assertEqual(assets["see-through-walls"]["language"], "Swift")
        for asset in assets.values():
            self.assertEqual(asset["license"], "MIT")
            self.assertIn(asset["url"], README)
        self.assertIn("12k", README)
        self.assertIn("258", README)
        # FLAG (minor): subject reach total_stars=12000 is not the
        # sum of the two assets' stars (12000 + 258 = 12258).
        self.assertEqual(ENTRY["subject"]["reach"]["total_stars"], 12000)
        self.assertEqual(sum(a["stars"] for a in assets.values()), 12258)

    def test_cluster_relevance_table_matches_entry(self):
        expected = {4: 0.80, 5: 0.90, 6: 0.85, 8: 0.70}
        found = {}
        for key, value in ENTRY["cluster_analysis"].items():
            found[int(key.split("_")[1])] = value["relevance"]
        self.assertEqual(found, expected)
        for relevance in expected.values():
            self.assertIn(f"{relevance:.2f}", README)
            self.assertGreaterEqual(relevance, 0.5)
        self.assertAlmostEqual(sum(expected.values()) / 4, 0.8125)
        # The 0.85 cross_cluster_fertility sub-score is a separate
        # subjective input, not this 0.8125 mean.
        self.assertEqual(
            ENTRY["score_justification"]["cross_cluster_fertility"]["score"],
            0.85)


@unittest.skipUnless(ENTRY, "fetched c9_entry_spatial_006.json absent")
class TestScoreAndCollectionArithmetic(unittest.TestCase):
    def test_weighted_score_is_0_850_not_declared_0_83(self):
        # FLAG: 0.95*.30 + 0.85*.30 + 0.75*.20 + 0.80*.20 = 0.850.
        # Declared audit_score is 0.83; the sandbox passes it only
        # via its loose |computed - declared| < 0.05 tolerance.
        computed = weighted_score(ENTRY)
        self.assertAlmostEqual(computed, 0.850, places=9)
        self.assertAlmostEqual(computed - ENTRY["audit_score"], 0.02,
                               places=9)
        self.assertLess(abs(computed - ENTRY["audit_score"]), 0.05)
        self.assertTrue(0.75 <= ENTRY["audit_score"] <= 0.90)
        self.assertAlmostEqual(sum(WEIGHTS.values()), 1.0)

    def test_collection_mean_only_reproduces_over_all_entries(self):
        # FLAG: denominator unstated.  Over all entries
        # (12 -> 13): (12*0.80 + 0.83)/13 = 0.8023 -> 0.802, as
        # claimed.  Over L1 only (10 -> 11, the table's headline
        # row): (10*0.80 + 0.83)/11 = 0.8027 -> 0.803, not 0.802.
        impact = ENTRY["collection_impact"]
        self.assertEqual(impact["pre_addition"],
                         {"l1_count": 10, "l2_count": 1,
                          "l3_count": 1, "mean": 0.8})
        self.assertEqual(impact["post_addition"]["l1_count"], 11)
        self.assertEqual(impact["post_addition"]["mean"], 0.802)
        self.assertAlmostEqual((12 * 0.80 + 0.83) / 13, 0.8023, delta=1e-4)
        self.assertEqual(round((12 * 0.80 + 0.83) / 13, 3), 0.802)
        self.assertAlmostEqual((10 * 0.80 + 0.83) / 11, 0.8027, delta=1e-4)
        self.assertEqual(round((10 * 0.80 + 0.83) / 11, 3), 0.803)


@unittest.skipUnless(README and ENTRY and SANDBOX_SRC,
                     "fetched spatial-006 sources absent")
class TestSandboxTranscript(unittest.TestCase):
    def test_reimplemented_sandbox_checks_all_pass_21_of_21(self):
        checks = sandbox_checks(ENTRY)
        self.assertEqual(len(checks), 21)
        self.assertEqual([name for name, ok in checks if not ok], [])
        # Script really contains 21 test() calls (AST count, the
        # script itself is not run).
        tree = ast.parse(SANDBOX_SRC)
        calls = [n for n in ast.walk(tree)
                 if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Name) and n.func.id == "test"]
        self.assertEqual(len(calls), 21)
        script_names = [c.args[0].value for c in calls]
        self.assertEqual(script_names, [name for name, _ in checks])

    def test_readme_17_of_17_disagrees_with_21_pass_lines(self):
        # FLAG: transcript lists 21 [PASS] lines but summarises
        # 17/17; entry JSON says 8/8 (groups); manifest says 21/21,
        # agreeing with the script and the PASS lines.
        self.assertEqual(README.count("[PASS]"), 21)
        self.assertIn("RESULTS: 17/17 passed, 0/17 failed", README)
        self.assertEqual(ENTRY["sandbox_result"]["tests_run"], 8)
        self.assertEqual(ENTRY["sandbox_result"]["tests_passed"], 8)
        self.assertEqual(MANIFEST["sandbox_tests"], "21/21 passed")
        # FLAG: transcript timestamp is the entry timestamp
        # (17:24:00), not the manifest's sandbox run time
        # (17:27:53); the script prints datetime.now(), so a real
        # rerun would show neither.
        self.assertIn("Timestamp: 2026-08-29T17:24:00+00:00", README)
        self.assertEqual(MANIFEST["sandbox_run_at"],
                         "2026-08-29T17:27:53Z")

    def test_some_sandbox_checks_are_weaker_than_their_names(self):
        # "gods-eye-view stars > 1000" is any-asset, not that repo:
        weakened = json.loads(json.dumps(ENTRY))
        weakened["assets"][0]["stars"] = 0
        weakened["assets"][1]["stars"] = 2000
        checks = dict(sandbox_checks(weakened))
        self.assertTrue(checks["gods-eye-view stars > 1000"])
        # Timestamp check is a prefix regex: an impossible date passes.
        weakened["timestamp_utc"] = "9999-99-99Tgarbage"
        self.assertTrue(dict(sandbox_checks(weakened))
                        ["timestamp is ISO8601"])
        # Governance check passes on the key name alone.
        weakened["integration_notes"] = {"governance_flag": ""}
        self.assertTrue(dict(sandbox_checks(weakened))
                        ["governance flag documented"])
        # MIN_TESTS is defined but never enforced anywhere.
        self.assertEqual(SANDBOX_SRC.count("MIN_TESTS"), 1)


@unittest.skipUnless(INTEGRATION_SRC, "fetched integration script absent")
class TestIntegrationModuleCores(unittest.TestCase):
    def test_analog_query_pattern_match_is_hardcoded_literal(self):
        # FLAG: 0.91 is a literal in the returned dict; no halo data
        # is read and halo_id is not validated, so every query --
        # including the README's Halo_1_pri_4.945 example -- returns
        # the same score.  The README example recommendation is a
        # truncation, not the code's string.
        self.assertEqual(
            _dict_literal_in_function(INTEGRATION_SRC, "analog_query",
                                      "pattern_match"), 0.91)
        self.assertIn('"pattern_match": 0.91', README)
        self.assertIn("Apply gods-eye-view fusion architecture", README)
        self.assertNotIn("Apply gods-eye-view fusion architecture\"",
                         INTEGRATION_SRC)
        self.assertIn("Apply gods-eye-view multi-source fusion "
                      "architecture to ", INTEGRATION_SRC)
        # The 4-to-4 source mapping is the only quantitative content.
        self.assertEqual(
            _dict_literal_in_function(INTEGRATION_SRC, "analog_query",
                                      "clusters"), [4, 5, 6])

    def test_sensor_compatibility_hardcoded_values(self):
        compat = _dict_literal_in_function(
            INTEGRATION_SRC, "sensor_compatibility", "compatibility")
        self.assertEqual(sorted(compat.values()), [0.30, 0.40, 0.70, 0.95])
        self.assertAlmostEqual(sum(compat.values()) / len(compat), 0.5875)
        # Readiness "HIGH" is likewise a literal, with no threshold
        # on that 0.5875 mean anywhere in the module.
        self.assertEqual(
            _dict_literal_in_function(INTEGRATION_SRC,
                                      "sensor_compatibility", "readiness"),
            "HIGH")

    def test_health_heuristic_on_entry_snapshot_and_caps(self):
        # Entry snapshot has stars/forks but no open-issue count;
        # assuming 0 issues, the heuristic gives:
        self.assertEqual(compute_health(
            {"stargazers_count": 12000, "forks_count": 2400,
             "open_issues_count": 0}), 0.96)   # gods-eye-view
        self.assertEqual(compute_health(
            {"stargazers_count": 258, "forks_count": 75,
             "open_issues_count": 0}), 0.024)  # see-through-walls
        # Saturation: base caps at 1.0; issue penalty caps at 0.2;
        # floor at 0.0.
        self.assertEqual(compute_health(
            {"stargazers_count": 10 ** 7, "forks_count": 10 ** 7,
             "open_issues_count": 0}), 1.0)
        self.assertEqual(compute_health(
            {"stargazers_count": 10 ** 7, "forks_count": 10 ** 7,
             "open_issues_count": 10 ** 6}), 0.8)
        self.assertEqual(compute_health(
            {"stargazers_count": 0, "forks_count": 0,
             "open_issues_count": 10 ** 6}), 0.0)

    def test_script_problems_cwd_paths_fallback_and_license_none(self):
        # Both scripts open the entry by bare relative filename
        # (cwd-dependent, not relative to the script), so the
        # sandbox exits 1 and the integration module silently falls
        # back unless run from the package directory.
        for src in (SANDBOX_SRC, INTEGRATION_SRC):
            self.assertIn('"c9_entry_spatial_006.json"', src)
            self.assertNotIn("__file__", src)
        # FLAG: the integration fallback entry lacks confidence,
        # cluster_analysis, meta_pattern and per-asset
        # stars/language, so status() would report None/{} for them
        # with no warning.
        tree = ast.parse(INTEGRATION_SRC)
        # The fallback dict is not a pure literal (entry_id is the
        # ENTRY_ID name), so inspect its keys via AST.
        fallback_keys = None
        asset_keys = None
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) \
                    and node.name == "_load_entry":
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Dict):
                        keys = [k.value for k in sub.keys
                                if isinstance(k, ast.Constant)]
                        if "assets" in keys:
                            fallback_keys = keys
                            assets_node = sub.values[keys.index("assets")]
                            asset_keys = [k.value for k in
                                          assets_node.elts[0].keys
                                          if isinstance(k, ast.Constant)]
        self.assertIsNotNone(fallback_keys)
        self.assertNotIn("confidence", fallback_keys)
        self.assertNotIn("cluster_analysis", fallback_keys)
        self.assertNotIn("meta_pattern", fallback_keys)
        self.assertNotIn("stars", asset_keys)
        self.assertNotIn("language", asset_keys)
        # FLAG: validate_repo does data.get("license", {}).get(...);
        # GitHub returns "license": null for unlicensed repos, which
        # raises AttributeError, is swallowed by the generic except,
        # and is reported as exists=False / health 0.0.
        self.assertIn('data.get("license", {}).get("spdx_id"',
                      INTEGRATION_SRC)
        with self.assertRaises(AttributeError):
            {"license": None}.get("license", {}).get("spdx_id", "UNKNOWN")


@unittest.skipUnless(README and MANIFEST, "fetched spatial-006 sources absent")
class TestPackageFileList(unittest.TestCase):
    def test_listed_files_vs_fetched_directory(self):
        # FLAG: README lists README.md and the sandbox result
        # artifact; neither was in the fetched directory (README is
        # README_spatial_006.md).  The manifest lists MANIFEST.json
        # (actual: MANIFEST_SPATIAL_006.json) and the same missing
        # result artifact at 208 bytes.
        self.assertIn("c9_sandbox_spatial_006_result.json", README)
        self.assertIn("└── README.md", README)
        self.assertIsNone(_find("c9_sandbox_spatial_006_result.json"))
        self.assertIsNone(_find("README.md"))
        manifest_names = [f["filename"] for f in MANIFEST["files"]]
        self.assertIn("MANIFEST.json", manifest_names)
        self.assertIsNone(_find("MANIFEST.json"))
        self.assertIsNotNone(_find("MANIFEST_SPATIAL_006.json"))
        # Byte sizes in the manifest do match the fetched files
        # that exist under their listed names.
        for entry in MANIFEST["files"]:
            path = _find(entry["filename"])
            if path is not None:
                self.assertEqual(path.stat().st_size, entry["bytes"],
                                 entry["filename"])


if __name__ == "__main__":
    unittest.main()
