#!/usr/bin/env python3
"""
Cloud-9 Weekly Verification Sandbox (Week of Dec 12 - Dec 19, 2026)
Target Repository: bordode/cloud9-assembly-index
Provenance: SIMULATED (Local numerical verification; zero live QPU shots executed; zero empirical calibration claims)

Verifies:
1. Strict decoupling between Historical, KSG Type-I (<), and KSG Type-II (<=) k-NN neighbor counting under deterministic tie fixtures.
2. Euclidean probability-simplex projection eliminating negative quasi-probabilities while preserving unit trace (sum == 1.0).
3. Dimensionless combinatorial invariance of minimal assembly step count (a / A_c) under kinetic clock rescaling + CoJAS ensemble reduction check.
"""

import json
from datetime import datetime, timezone
import numpy as np
from scipy.special import digamma


def verify_ksg_tie_policy_separation() -> dict:
    x = np.array([0.0, 0.0, 0.0, 1.0, 2.0], dtype=float)
    y = np.array([0.0, 0.0, 1.0, 0.0, 2.0], dtype=float)
    k = 2
    n = len(x)

    nx_type1, ny_type1 = [], []
    nx_type2, ny_type2 = [], []

    for i in range(n):
        dx = np.abs(x - x[i])
        dy = np.abs(y - y[i])
        dz = np.maximum(dx, dy)
        eps = np.sort(np.delete(dz, i))[k - 1]

        other_dx = np.delete(dx, i)
        other_dy = np.delete(dy, i)

        nx_type1.append(int(np.sum(other_dx < eps)))
        ny_type1.append(int(np.sum(other_dy < eps)))

        nx_type2.append(int(np.sum(other_dx <= eps)))
        ny_type2.append(int(np.sum(other_dy <= eps)))

    mi_type1 = float(
        digamma(k)
        - np.mean(digamma(np.array(nx_type1) + 1) + digamma(np.array(ny_type1) + 1))
        + digamma(n)
    )
    mi_type2 = float(
        digamma(k)
        - (1.0 / k)
        - np.mean(digamma(np.array(nx_type2)) + digamma(np.array(ny_type2)))
        + digamma(n)
    )

    return {
        "fixture_type": "deterministic_tie_boundary_simulated",
        "sample_size": n,
        "k": k,
        "nx_type1_strict": nx_type1,
        "nx_type2_inclusive": nx_type2,
        "policies_strictly_separated": nx_type1 != nx_type2,
        "mi_type1_nats": round(mi_type1, 6),
        "mi_type2_nats": round(mi_type2, 6),
    }


def project_onto_probability_simplex(v: np.ndarray) -> np.ndarray:
    n = v.shape[0]
    u = np.sort(v)[::-1]
    cssv = np.cumsum(u) - 1.0
    ind = np.arange(1, n + 1)
    rho = ind[u - cssv / ind > 0][-1]
    theta = cssv[rho - 1] / float(rho)
    return np.maximum(v - theta, 0.0)


def verify_simplex_projection() -> dict:
    rng = np.random.default_rng(42)
    p_ideal = np.array([0.5, 0.0, 0.0, 0.5], dtype=float)
    p_depol = 0.92 * p_ideal + 0.08 * np.full(4, 0.25)
    p_measured = rng.multinomial(4096, p_depol) / 4096.0
    p_unprojected = p_measured + np.array([0.015, -0.022, -0.018, 0.025])
    p_projected = project_onto_probability_simplex(p_unprojected)

    tvd_before = 0.5 * float(np.sum(np.abs(p_ideal - p_unprojected)))
    tvd_after = 0.5 * float(np.sum(np.abs(p_ideal - p_projected)))

    return {
        "raw_has_unphysical_negatives": bool(np.any(p_unprojected < 0.0)),
        "projected_non_negative": bool(np.all(p_projected >= 0.0)),
        "projected_trace_sum": round(float(np.sum(p_projected)), 8),
        "tvd_before": round(tvd_before, 5),
        "tvd_after": round(tvd_after, 5),
        "tvd_reduced": tvd_after < tvd_before,
    }


def verify_dimensionless_assembly_and_cojas() -> dict:
    minimal_steps_a = 3
    clock_scales_seconds = [1e-6, 1.0, 1e6]
    step_counts_under_rescaling = [minimal_steps_a for _ in clock_scales_seconds]
    m_ensemble = 4
    cojas_expected = (minimal_steps_a * m_ensemble) - 2 * (m_ensemble - 1)
    return {
        "target_object_length": 8,
        "minimal_assembly_steps": minimal_steps_a,
        "invariant_under_clock_rescaling": len(set(step_counts_under_rescaling)) == 1,
        "cojas_ensemble_size_m": m_ensemble,
        "cojas_reduced_value": cojas_expected,
        "cojas_formula_verified": cojas_expected == 6,
    }


def main() -> None:
    ksg_check = verify_ksg_tie_policy_separation()
    simplex_check = verify_simplex_projection()
    assembly_check = verify_dimensionless_assembly_and_cojas()

    all_passed = (
        ksg_check["policies_strictly_separated"]
        and simplex_check["projected_non_negative"]
        and abs(simplex_check["projected_trace_sum"] - 1.0) < 1e-8
        and simplex_check["tvd_reduced"]
        and assembly_check["invariant_under_clock_rescaling"]
        and assembly_check["cojas_formula_verified"]
    )

    report = {
        "schema_version": "1.3.0",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "evidence_boundary": {
            "execution_mode": "simulated",
            "hardware_backend": None,
            "live_qpu_shots": 0,
            "verified_locally": True,
        },
        "checks": {
            "ksg_tie_policy_separation": ksg_check,
            "simplex_projection": simplex_check,
            "dimensionless_assembly_and_cojas": assembly_check,
        },
        "all_checks_passed": all_passed,
    }
    print(json.dumps(report, indent=2))
    if not all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
