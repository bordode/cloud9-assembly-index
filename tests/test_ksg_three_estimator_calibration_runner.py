"""Tests for deterministic KSG calibration orchestration and preregistration gates."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from jsonschema import Draft202012Validator

from research.validation.run_ksg_three_estimator_calibration import (
    _assert_pair_accounting,
    _bootstrap_pair,
    _evaluate,
    _generate_continuous,
    _paired_availability_audit,
    _rng,
    run_continuous,
)
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "research" / "validation" / "ksg_three_estimator_calibration_manifest_candidate_2026-12-01.json"


class KSGCalibrationRunnerTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_manifest_hashes_match_exact_repository_file_bytes(self):
        execution = self.manifest["execution"]
        estimator = self.manifest["estimators"]["H"]
        files = {
            "data_generation_code_sha256": ROOT / execution["data_generation_code_path"],
            "resolved_environment_lock_sha256": ROOT / execution["resolved_environment_lock_path"],
            "output_schema_sha256": ROOT / execution["output_schema_path"],
            "historical_source_sha256": ROOT / estimator["source_path"],
        }
        for field, path in files.items():
            self.assertTrue(path.is_file(), msg=str(path))
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(execution.get(field), actual, msg=field)


    def test_manifest_fixtures_are_executed_against_declared_estimators(self):
        # The machine-readable manifest is the source of fixture arrays and
        # expected values; this prevents the JSON fixtures and unit tests
        # from silently drifting into separate, unverified copies.
        from research.validation.ksg_three_estimator_implementations import (
            ksg_type_i,
            ksg_type_ii,
        )

        fixtures = self.manifest["fixtures"]
        self.assertGreaterEqual(len(fixtures), 3)
        for fixture in fixtures:
            with self.subTest(fixture=fixture["id"]):
                x = np.asarray(fixture["x"], dtype=np.float64)
                y = np.asarray(fixture["y"], dtype=np.float64)
                k = fixture["k"]
                anchor = fixture["anchor_index"]

                expected_i = fixture["expected_type_i"]
                actual_i = ksg_type_i(x, y, k=k)
                self.assertAlmostEqual(
                    float(actual_i["kth_radius"][anchor]),
                    float(expected_i["kth_radius"]),
                    places=12,
                )
                self.assertEqual(
                    int(actual_i["nx_other"][anchor]),
                    int(expected_i["nx_other"]),
                )
                self.assertEqual(
                    int(actual_i["ny_other"][anchor]),
                    int(expected_i["ny_other"]),
                )

                expected_ii = fixture["expected_type_ii"]
                if isinstance(expected_ii, dict):
                    actual_ii = ksg_type_ii(x, y, k=k)
                    for field in ("eps_x", "eps_y"):
                        self.assertAlmostEqual(
                            float(actual_ii[field][anchor]),
                            float(expected_ii[field]),
                            places=12,
                        )
                    for field in ("nx_inclusive", "ny_inclusive"):
                        self.assertEqual(
                            int(actual_ii[field][anchor]),
                            int(expected_ii[field]),
                        )
                else:
                    with self.assertRaisesRegex(
                        ValueError, "ambiguous kth-neighbour tie"
                    ):
                        ksg_type_ii(x, y, k=k)

    def test_seed_lists_are_disjoint_and_have_frozen_lengths(self):
        pilot = self.manifest["continuous_design"]["pilot_seeds"]
        confirmatory = self.manifest["continuous_design"]["confirmatory_seeds"]
        self.assertEqual(len(pilot), 20)
        self.assertEqual(len(confirmatory), 100)
        self.assertTrue(set(pilot).isdisjoint(confirmatory))

    def test_continuous_generation_is_deterministic(self):
        distribution = self.manifest["continuous_design"]["distributions"][2]
        x1, y1 = _generate_continuous(_rng([12345, 3, 1200]), distribution, 1200)
        x2, y2 = _generate_continuous(_rng([12345, 3, 1200]), distribution, 1200)
        np.testing.assert_array_equal(x1, x2)
        np.testing.assert_array_equal(y1, y2)

    def test_monotone_control_is_finite_and_strictly_inside_logistic_range(self):
        distribution = self.manifest["continuous_design"]["distributions"][5]
        x, y = _generate_continuous(_rng([54321, 6, 1200]), distribution, 1200)
        self.assertTrue(np.all(np.isfinite(x)))
        self.assertTrue(np.all(np.isfinite(y)))
        self.assertTrue(np.all(x > 0.0))
        self.assertTrue(np.all((y > 0.0) & (y < 1.0)))

    def test_evaluator_runs_all_three_estimators_and_keeps_units(self):
        rng = _rng([98765, 3, 48])
        z = rng.standard_normal((48, 2), dtype=np.float64)
        x = z[:, 0]
        y = 0.45 * z[:, 0] + np.sqrt(1.0 - 0.45 ** 2) * z[:, 1]
        result = _evaluate(x, y, 3)
        self.assertEqual(set(result), {"H", "I", "II"})
        for estimator in ("H", "I", "II"):
            self.assertEqual(result[estimator]["status"], "ok")
            self.assertTrue(np.isfinite(result[estimator]["raw_nats"]))
            self.assertTrue(np.isfinite(result[estimator]["raw_bits"]))
            self.assertAlmostEqual(
                result[estimator]["raw_bits"],
                result[estimator]["raw_nats"] / np.log(2.0),
                places=13,
            )

    def test_paired_availability_audit_reports_each_failure_pattern(self):
        records = [
            {"H": {"status": "ok", "raw_bits": 0.2},
             "I": {"status": "ok", "raw_bits": 0.3}},
            {"H": {"status": "failed", "failure": "ValueError: H radius"},
             "I": {"status": "ok", "raw_bits": 0.4}},
            {"H": {"status": "ok", "raw_bits": 0.5},
             "I": {"status": "failed", "failure": "ValueError: I boundary"}},
            {"H": {"status": "failed", "failure": "RuntimeError: H numeric"},
             "I": {"status": "failed", "failure": "ValueError: I tie"}},
        ]
        audit = _paired_availability_audit(records, "H", "I")
        self.assertEqual(audit["n_total_pairs"], 4)
        self.assertEqual(audit["n_complete_pairs"], 1)
        self.assertEqual(audit["n_unpaired"], 3)
        self.assertEqual(audit["n_first_only_failures"], 1)
        self.assertEqual(audit["n_second_only_failures"], 1)
        self.assertEqual(audit["n_both_failed"], 1)
        self.assertEqual(
            audit["failure_reasons"]["H"],
            {"RuntimeError: H numeric": 1, "ValueError: H radius": 1},
        )
        self.assertEqual(
            audit["failure_reasons"]["I"],
            {"ValueError: I boundary": 1, "ValueError: I tie": 1},
        )

    def test_pair_accounting_rejects_missing_or_inconsistent_replicates(self):
        audit = _paired_availability_audit(
            [
                {"H": {"status": "ok"}, "I": {"status": "ok"}},
                {"H": {"status": "failed"}, "I": {"status": "ok"}},
            ],
            "H",
            "I",
        )
        _assert_pair_accounting(audit, 2)
        with self.assertRaisesRegex(RuntimeError, "denominator mismatch"):
            _assert_pair_accounting(audit, 3)
        inconsistent = dict(audit)
        inconsistent["n_unpaired"] = 0
        with self.assertRaisesRegex(RuntimeError, "do not reconcile"):
            _assert_pair_accounting(inconsistent, 2)

    def test_confirmatory_pair_path_reconciles_all_planned_replicates(self):
        candidate = json.loads(json.dumps(self.manifest))
        design = candidate["continuous_design"]
        design["distributions"] = [design["distributions"][0]]
        design["sample_sizes"] = [48]
        design["k_values"] = [3]
        design["confirmatory_seeds"] = [2026121001, 2026121002, 2026121003]
        candidate["paired_analysis"]["replicates"] = 200

        _, _, paired = run_continuous(candidate, "confirmatory")
        self.assertEqual(len(paired), 6)  # three estimator pairs × two estimands
        for item in paired:
            self.assertEqual(item["n_total_pairs"], 3)
            self.assertEqual(
                item["n_complete_pairs"] + item["n_unpaired"], 3
            )
            self.assertEqual(
                item["n_first_only_failures"]
                + item["n_second_only_failures"]
                + item["n_both_failed"],
                item["n_unpaired"],
            )
            self.assertEqual(item["n_paired"], item["n_complete_pairs"])

    def test_confirmatory_pair_path_handles_zero_complete_pairs(self):
        candidate = json.loads(json.dumps(self.manifest))
        design = candidate["continuous_design"]
        design["distributions"] = [design["distributions"][0]]
        design["sample_sizes"] = [48]
        design["k_values"] = [3]
        design["confirmatory_seeds"] = [2026121001, 2026121002]
        candidate["paired_analysis"]["replicates"] = 100
        failed = {
            name: {"status": "failed", "failure": "ValueError: synthetic test failure"}
            for name in ("H", "I", "II")
        }
        with patch(
            "research.validation.run_ksg_three_estimator_calibration._evaluate",
            return_value=failed,
        ):
            _, _, paired = run_continuous(candidate, "confirmatory")
        self.assertEqual(len(paired), 6)
        for item in paired:
            self.assertEqual(item["n_total_pairs"], 2)
            self.assertEqual(item["n_complete_pairs"], 0)
            self.assertEqual(item["n_unpaired"], 2)
            self.assertEqual(item["n_both_failed"], 2)
            self.assertEqual(item["n_paired"], 0)
            self.assertIsNone(item["mean_difference"])
            self.assertIsNone(item["ci_low"])
            self.assertIsNone(item["ci_high"])

    def test_bootstrap_is_reproducible(self):
        values = [-0.2, 0.1, 0.4, -0.1, 0.05]
        a = _bootstrap_pair(values, [2026122001, 1, 1200, 3, 1, 1], 500, 0.95)
        b = _bootstrap_pair(values, [2026122001, 1, 1200, 3, 1, 1], 500, 0.95)
        self.assertEqual(a, b)

    def test_end_to_end_one_cell_pilot_dry_run_writes_provenance(self):
        candidate = json.loads(json.dumps(self.manifest))
        candidate["continuous_design"]["distributions"] = [
            candidate["continuous_design"]["distributions"][0]
        ]
        candidate["continuous_design"]["sample_sizes"] = [48]
        candidate["continuous_design"]["k_values"] = [3]
        candidate["continuous_design"]["pilot_seeds"] = [2026120101]
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            manifest_path = temp / "smoke_manifest.json"
            output_path = temp / "smoke_output.json"
            manifest_path.write_text(json.dumps(candidate), encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable, "-m",
                    "research.validation.run_ksg_three_estimator_calibration",
                    "--manifest", str(manifest_path),
                    "--phase", "pilot",
                    "--output", str(output_path),
                ],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            payload = json.loads(output_path.read_text(encoding="utf-8"))
            schema_path = ROOT / "research" / "validation" / "ksg_three_estimator_calibration_output.schema.json"
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            Draft202012Validator(schema).validate(payload)
            self.assertEqual(payload["phase"], "pilot")
            self.assertEqual(len(payload["rows"]), 3)
            self.assertEqual(len(payload["summaries"]), 3)
            self.assertEqual(payload["paired_bootstrap"], [])
            self.assertEqual(
                set(payload["integrity"]),
                {
                    "manifest_sha256", "runner_sha256",
                    "environment_lock_sha256", "historical_source_sha256",
                    "output_schema_sha256",
                },
            )
            self.assertTrue(
                all(len(value) == 64 for value in payload["integrity"].values())
            )

    def test_confirmatory_phase_is_blocked_for_unfrozen_candidate(self):
        result = subprocess.run(
            [
                sys.executable, "-m",
                "research.validation.run_ksg_three_estimator_calibration",
                "--manifest", str(MANIFEST),
                "--phase", "confirmatory",
            ],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("BLOCKED: confirmatory execution", result.stderr)

    def test_output_schema_is_valid_json_and_has_required_output_fields(self):
        schema_path = ROOT / "research" / "validation" / "ksg_three_estimator_calibration_output.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        self.assertEqual(schema["type"], "object")
        self.assertIn("rows", schema["required"])
        self.assertIn("summaries", schema["properties"])
        pair_schema = schema["properties"]["paired_bootstrap"]["items"]
        self.assertIn("n_unpaired", pair_schema["required"])
        self.assertIn("failure_reasons", pair_schema["required"])
        validator = Draft202012Validator(schema)
        valid_pair_output = {
            "phase": "confirmatory",
            "manifest_status": "frozen",
            "rows": [],
            "paired_bootstrap": [{
                "distribution_id": 1,
                "sample_size": 1200,
                "k": 3,
                "first_estimator": "H",
                "second_estimator": "I",
                "estimand": "absolute_error",
                "n_paired": 1,
                "mean_difference": 0.1,
                "ci_low": -0.1,
                "ci_high": 0.3,
                "n_total_pairs": 2,
                "n_complete_pairs": 1,
                "n_unpaired": 1,
                "n_first_only_failures": 1,
                "n_second_only_failures": 0,
                "n_both_failed": 0,
                "failure_reasons": {
                    "H": {"ValueError: radius": 1},
                    "I": {}
                }
            }]
        }
        self.assertTrue(validator.is_valid(valid_pair_output))
        invalid_pair_output = json.loads(json.dumps(valid_pair_output))
        del invalid_pair_output["paired_bootstrap"][0]["n_unpaired"]
        self.assertFalse(validator.is_valid(invalid_pair_output))


if __name__ == "__main__":
    unittest.main()
