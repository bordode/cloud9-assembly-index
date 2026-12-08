"""Deterministic runner for the three-estimator KSG calibration protocol.

Pilot execution is allowed against a freeze candidate. Confirmatory execution is
blocked until the manifest is explicitly frozen and the preregistration gate is
opened. This script does not alter historical v3 files or archived results.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy
from scipy.special import expit

from research.validation.ksg_three_estimator_implementations import (
    historical_h_raw_diagnostic,
    ksg_type_i,
    ksg_type_ii,
)

ESTIMATORS = ("H", "I", "II")
PAIRS = (("H", "I"), ("H", "II"), ("I", "II"))


def _rng(seed_parts):
    return np.random.Generator(
        np.random.PCG64DXSM(np.random.SeedSequence([int(v) for v in seed_parts]))
    )


def _generate_continuous(rng, distribution, n):
    z = rng.standard_normal((n, 2), dtype=np.float64)
    rho = float(distribution["parameters"].get("rho", 0.0))
    if distribution["family"] == "independent_gaussian":
        x, y = z[:, 0], z[:, 1]
    else:
        x = z[:, 0]
        y = rho * z[:, 0] + math.sqrt(1.0 - rho * rho) * z[:, 1]
    if distribution["family"] == "invertibly_transformed_gaussian_copula":
        x = np.exp(x)
        y = expit(y)
    return np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)


def _truth_bits(distribution):
    rho = float(distribution["parameters"].get("rho", 0.0))
    return 0.0 if rho == 0.0 else -0.5 * math.log2(1.0 - rho * rho)


def _evaluate(x, y, k):
    outputs = {}
    failures = {}
    for name, function in (
        ("H", historical_h_raw_diagnostic),
        ("I", ksg_type_i),
        ("II", ksg_type_ii),
    ):
        try:
            result = function(x, y, k=k)
            raw_nats = float(result["raw_nats"])
            raw_bits = raw_nats / math.log(2.0)
            if name == "H":
                clipped_bits = float(result["bits"])
            else:
                clipped_bits = max(0.0, raw_bits)
            outputs[name] = {
                "status": "ok",
                "raw_nats": raw_nats,
                "raw_bits": raw_bits,
                "nonnegative_diagnostic_bits": clipped_bits,
            }
        except Exception as exc:  # failures are recorded, never silently dropped
            failures[name] = f"{type(exc).__name__}: {exc}"
            outputs[name] = {"status": "failed", "failure": failures[name]}
    return outputs


def _summarize(rows, truth):
    good = [r for r in rows if r["status"] == "ok"]
    raw = np.asarray([r["raw_bits"] for r in good], dtype=np.float64)
    clipped = np.asarray(
        [r["nonnegative_diagnostic_bits"] for r in good], dtype=np.float64
    )
    if not len(raw):
        return {
            "n_total": len(rows), "n_success": 0, "n_failed": len(rows),
            "failure_rate": 1.0, "reason": "no successful estimates",
        }
    errors = raw - truth
    clipped_errors = clipped - truth
    return {
        "n_total": len(rows),
        "n_success": len(good),
        "n_failed": len(rows) - len(good),
        "failure_rate": (len(rows) - len(good)) / len(rows),
        "mean_raw_bits": float(np.mean(raw)),
        "sd_raw_bits": float(np.std(raw, ddof=1)) if len(raw) > 1 else None,
        "median_raw_bits": float(np.median(raw)),
        "q05_raw_bits": float(np.quantile(raw, 0.05)),
        "q25_raw_bits": float(np.quantile(raw, 0.25)),
        "q75_raw_bits": float(np.quantile(raw, 0.75)),
        "q95_raw_bits": float(np.quantile(raw, 0.95)),
        "bias_raw_bits": float(np.mean(errors)),
        "rmse_raw_bits": float(np.sqrt(np.mean(errors ** 2))),
        "mae_raw_bits": float(np.mean(np.abs(errors))),
        "fraction_negative_raw": float(np.mean(raw < 0.0)),
        "mean_nonnegative_diagnostic_bits": float(np.mean(clipped)),
        "bias_nonnegative_diagnostic_bits": float(np.mean(clipped_errors)),
        "rmse_nonnegative_diagnostic_bits": float(
            np.sqrt(np.mean(clipped_errors ** 2))
        ),
        "clipping_change_in_bias_bits": float(np.mean(clipped_errors) - np.mean(errors)),
        "clipping_change_in_rmse_bits": float(
            np.sqrt(np.mean(clipped_errors ** 2)) - np.sqrt(np.mean(errors ** 2))
        ),
    }


def _bootstrap_pair(differences, seed_parts, count, confidence):
    values = np.asarray(differences, dtype=np.float64)
    if not len(values):
        return {"n_paired": 0, "mean_difference": None, "ci_low": None, "ci_high": None}
    rng = _rng(seed_parts)
    draws = rng.integers(0, len(values), size=(count, len(values)))
    boot_means = np.mean(values[draws], axis=1)
    alpha = (1.0 - confidence) / 2.0
    return {
        "n_paired": int(len(values)),
        "mean_difference": float(np.mean(values)),
        "ci_low": float(np.quantile(boot_means, alpha, method="linear")),
        "ci_high": float(np.quantile(boot_means, 1.0 - alpha, method="linear")),
    }


def _paired_availability_audit(records, first, second):
    """Count complete and unavailable replicate pairs without imputing failures.

    A first-only failure means the first estimator failed while the second
    succeeded; second-only is the converse. Failure reasons are retained
    separately for each estimator.
    """
    n_complete = n_first_only = n_second_only = n_both_failed = 0
    reasons = {first: defaultdict(int), second: defaultdict(int)}
    for outcomes in records:
        first_result = outcomes.get(first)
        second_result = outcomes.get(second)
        first_ok = first_result is not None and first_result.get("status") == "ok"
        second_ok = second_result is not None and second_result.get("status") == "ok"
        if first_ok and second_ok:
            n_complete += 1
        elif not first_ok and not second_ok:
            n_both_failed += 1
        elif not first_ok:
            n_first_only += 1
        else:
            n_second_only += 1
        for name, result, ok in (
            (first, first_result, first_ok), (second, second_result, second_ok)
        ):
            if not ok:
                reason = (
                    result.get("failure", "missing estimator result")
                    if result is not None else "missing estimator result"
                )
                reasons[name][reason] += 1
    return {
        "n_total_pairs": len(records),
        "n_complete_pairs": n_complete,
        "n_unpaired": len(records) - n_complete,
        "n_first_only_failures": n_first_only,
        "n_second_only_failures": n_second_only,
        "n_both_failed": n_both_failed,
        "failure_reasons": {
            name: dict(sorted(counts.items())) for name, counts in reasons.items()
        },
    }


def _assert_pair_accounting(audit, expected_total):
    """Fail closed if any planned replicate is absent or pair counts do not reconcile."""
    n_unavailable = (
        audit["n_first_only_failures"]
        + audit["n_second_only_failures"]
        + audit["n_both_failed"]
    )
    if audit["n_total_pairs"] != expected_total:
        raise RuntimeError(
            f"paired denominator mismatch: expected {expected_total}, "
            f"observed {audit['n_total_pairs']}"
        )
    if audit["n_complete_pairs"] + audit["n_unpaired"] != expected_total:
        raise RuntimeError("paired availability counts do not reconcile to planned denominator")
    if n_unavailable != audit["n_unpaired"]:
        raise RuntimeError("paired failure-pattern counts do not reconcile to unavailable pairs")


def run_continuous(manifest, phase):
    design = manifest["continuous_design"]
    seeds = design["pilot_seeds"] if phase == "pilot" else design["confirmatory_seeds"]
    rows = []
    grouped = defaultdict(list)
    paired_records = defaultdict(dict)
    for distribution in design["distributions"]:
        did = distribution["id"]
        truth = _truth_bits(distribution)
        for n in design["sample_sizes"]:
            for replicate_index, seed in enumerate(seeds):
                rng = _rng([seed, did, n])
                x, y = _generate_continuous(rng, distribution, n)
                for k in design["k_values"]:
                    evaluated = _evaluate(x, y, k)
                    for estimator in ESTIMATORS:
                        result = evaluated[estimator]
                        row = {
                            "distribution_id": did,
                            "distribution": distribution["name"],
                            "sample_size": n,
                            "k": k,
                            "replicate_index": replicate_index,
                            "seed": seed,
                            "estimator": estimator,
                            "truth_bits": truth,
                            **result,
                        }
                        rows.append(row)
                        grouped[(did, n, k, estimator)].append(row)
                        paired_records[(did, n, k, replicate_index, seed)][estimator] = result

    summaries = []
    for (did, n, k, estimator), values in sorted(grouped.items()):
        dist = next(d for d in design["distributions"] if d["id"] == did)
        summaries.append({
            "distribution_id": did,
            "distribution": dist["name"],
            "sample_size": n,
            "k": k,
            "estimator": estimator,
            "truth_bits": _truth_bits(dist),
            **_summarize(values, _truth_bits(dist)),
        })

    bootstrap = []
    if phase == "confirmatory":
        settings = manifest["paired_analysis"]
        keys = sorted(
            (distribution["id"], n, k)
            for distribution in design["distributions"]
            for n in design["sample_sizes"]
            for k in design["k_values"]
        )
        expected_replicates = {(index, seed) for index, seed in enumerate(seeds)}
        for did, n, k in keys:
            dist = next(d for d in design["distributions"] if d["id"] == did)
            truth = _truth_bits(dist)
            cell_keys = [
                key for key in paired_records
                if key[:3] == (did, n, k)
            ]
            observed_replicates = {(key[3], key[4]) for key in cell_keys}
            if observed_replicates != expected_replicates:
                missing = sorted(expected_replicates - observed_replicates)
                unexpected = sorted(observed_replicates - expected_replicates)
                raise RuntimeError(
                    f"replicate coverage mismatch for distribution={did}, N={n}, k={k}; "
                    f"missing={missing}, unexpected={unexpected}"
                )
            cell_records = [paired_records[key] for key in sorted(cell_keys)]
            for comparison_id, (first, second) in enumerate(PAIRS, start=1):
                audit = _paired_availability_audit(cell_records, first, second)
                _assert_pair_accounting(audit, len(seeds))
                for estimand_id, metric in enumerate(("absolute_error", "squared_error"), start=1):
                    diffs = []
                    for values in cell_records:
                        first_result = values.get(first)
                        second_result = values.get(second)
                        if (
                            first_result is None or second_result is None
                            or first_result.get("status") != "ok"
                            or second_result.get("status") != "ok"
                        ):
                            continue
                        e1 = first_result["raw_bits"] - truth
                        e2 = second_result["raw_bits"] - truth
                        if metric == "absolute_error":
                            diffs.append(abs(e1) - abs(e2))
                        else:
                            diffs.append(e1 * e1 - e2 * e2)
                    ci = _bootstrap_pair(
                        diffs,
                        [2026122001, did, n, k, comparison_id, estimand_id],
                        int(settings["replicates"]),
                        float(settings["confidence_level"]),
                    )
                    bootstrap.append({
                        "distribution_id": did, "sample_size": n, "k": k,
                        "first_estimator": first, "second_estimator": second,
                        "estimand": metric, **ci, **audit,
                    })
    return rows, summaries, bootstrap


def run_stress(manifest):
    cfg = manifest["stress_design"]["quantization"]
    rows = []
    for n in cfg["sample_sizes"]:
        for step_index, step in enumerate(cfg["rounding_steps"], start=1):
            for replicate_index, seed in enumerate(cfg["seeds"]):
                rng = _rng([seed, 8, n, step_index])
                z = rng.standard_normal((n, 2), dtype=np.float64)
                x = z[:, 0]
                y = 0.5 * z[:, 0] + math.sqrt(0.75) * z[:, 1]
                xq = step * np.rint(x / step)
                yq = step * np.rint(y / step)
                tie_metrics = {
                    "x_tie_fraction": float(1.0 - np.unique(xq).size / n),
                    "y_tie_fraction": float(1.0 - np.unique(yq).size / n),
                    "joint_duplicate_fraction": float(1.0 - np.unique(np.column_stack((xq, yq)), axis=0).shape[0] / n),
                }
                for k in manifest["continuous_design"]["k_values"]:
                    evaluated = _evaluate(xq, yq, k)
                    for estimator in ESTIMATORS:
                        result = evaluated[estimator]
                        rows.append({
                            "sample_size": n, "rounding_step": step, "k": k,
                            "replicate_index": replicate_index, "seed": seed,
                            "estimator": estimator, "truth_bits": None,
                            **tie_metrics,
                            "type_ii_ambiguous_boundary_rejection": bool(estimator == "II" and result.get("status") == "failed" and "ambiguous kth-neighbour tie" in result.get("failure", "")),
                            "zero_radius_rejection": bool(result.get("status") == "failed" and "zero kth radius" in result.get("failure", "")),
                            **result,
                        })
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--phase", choices=("pilot", "confirmatory", "stress"), required=True)
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if args.phase == "confirmatory":
        gate = manifest["preregistration_gate"]
        if manifest["status"] != "frozen" or not gate["confirmatory_runs_allowed"]:
            raise SystemExit("BLOCKED: confirmatory execution requires an explicitly frozen manifest and open gate.")
    if args.phase in ("pilot", "confirmatory", "stress"):
        if platform.python_version() != manifest["continuous_design"]["rng"]["python_version"]:
            raise SystemExit("Environment mismatch: exact Python version does not match manifest.")
        if np.__version__ != manifest["continuous_design"]["rng"]["numpy_version"]:
            raise SystemExit("Environment mismatch: NumPy version does not match manifest.")
        if scipy.__version__ != manifest["continuous_design"]["rng"]["scipy_version"]:
            raise SystemExit("Environment mismatch: SciPy version does not match manifest.")

    if args.phase == "stress":
        rows = run_stress(manifest)
        payload = {"phase": "stress", "manifest_status": manifest["status"], "rows": rows}
    else:
        rows, summaries, bootstrap = run_continuous(manifest, args.phase)
        payload = {
            "phase": args.phase,
            "manifest_status": manifest["status"],
            "environment": {
                "python": platform.python_version(),
                "numpy": np.__version__,
                "scipy": scipy.__version__,
            },
            "manifest_path": str(manifest_path),
            "rows": rows,
            "summaries": summaries,
            "paired_bootstrap": bootstrap,
        }
    repo_root = Path(__file__).resolve().parents[2]
    historical_path = repo_root / "research" / "null-ensemble" / "cloud9_null_ensemble_v3.py"
    lock_path = repo_root / manifest["execution"]["resolved_environment_lock_path"]
    schema_path = repo_root / manifest["execution"]["output_schema_path"]
    payload["integrity"] = {
        "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "environment_lock_sha256": hashlib.sha256(lock_path.read_bytes()).hexdigest(),
        "historical_source_sha256": hashlib.sha256(historical_path.read_bytes()).hexdigest(),
        "output_schema_sha256": hashlib.sha256(schema_path.read_bytes()).hexdigest(),
    }
    output = Path(args.output) if args.output else Path(
        f"ksg_three_estimator_calibration_{args.phase}.json"
    )
    output.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(payload['rows'])} replicate-estimator rows to {output}")


if __name__ == "__main__":
    main()
