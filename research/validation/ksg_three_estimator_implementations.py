"""Three-estimator KSG implementation and independent reference helpers.

This module is a research diagnostic. It does not alter the archived v3
estimator or certify statistical/domain validity. The historical arm below
is an exact, separately exposed transcription of the recovered function.
"""
from __future__ import annotations

import numpy as np
from scipy.spatial import cKDTree
from scipy.special import digamma


def _paired_float64(x, y):
    x = np.asarray(x, dtype=np.float64).reshape(-1)
    y = np.asarray(y, dtype=np.float64).reshape(-1)
    if x.shape != y.shape:
        raise ValueError("x and y must have the same number of observations")
    if x.size < 2:
        raise ValueError("at least two observations are required")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("x and y must contain only finite values")
    return x, y


def _validate_k(n, k):
    if isinstance(k, bool) or not isinstance(k, (int, np.integer)):
        raise ValueError("k must be an integer")
    if not 1 <= int(k) < n:
        raise ValueError("require 1 <= k < number of observations")


def historical_h_raw_diagnostic(x, y, k=3):
    """Reproduce recovered v3 exactly; return raw/clipped nats and bits.

    The historical public function returns clipped bits. Its N < k+2
    early-return is preserved. Do not convert returned bits a second time.
    """
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n = len(x)
    if n < k + 2:
        return {"raw_nats": 0.0, "clipped_nats": 0.0, "bits": 0.0, "early_return": True}

    data = np.column_stack([x, y])
    joint = cKDTree(data)
    tx = cKDTree(x.reshape(-1, 1))
    ty = cKDTree(y.reshape(-1, 1))
    distances, _ = joint.query(data, k=k + 1, p=np.inf)
    eps = distances[:, k] + 1e-12
    nx = np.asarray([
        tx.query_ball_point([x[i]], r=eps[i], p=np.inf, return_length=True) - 1
        for i in range(n)
    ])
    ny = np.asarray([
        ty.query_ball_point([y[i]], r=eps[i], p=np.inf, return_length=True) - 1
        for i in range(n)
    ])
    raw_nats = float(digamma(k) - np.mean(digamma(nx + 1) + digamma(ny + 1)) + digamma(n))
    clipped_nats = max(0.0, raw_nats)
    return {
        "raw_nats": raw_nats,
        "clipped_nats": clipped_nats,
        "bits": clipped_nats / np.log(2.0),
        "early_return": False,
    }


def ksg_type_i(x, y, k=3):
    """Complete KSG Algorithm 1; raw estimate in nats.

    Joint max-norm kth radius; strict marginal counts exclude the anchor.
    No epsilon expansion and no non-negative clipping.
    """
    x, y = _paired_float64(x, y)
    n = x.size
    _validate_k(n, k)
    joint = np.column_stack((x, y))
    distances, _ = cKDTree(joint).query(joint, k=k + 1, p=np.inf)
    kth = distances[:, k]
    if np.any(kth <= 0):
        raise ValueError("zero kth radius: duplicate/tied data require an explicit stress policy")
    strict_r = np.nextafter(kth, -np.inf)
    tx, ty = cKDTree(x[:, None]), cKDTree(y[:, None])
    nx_other = np.fromiter(
        (tx.query_ball_point([x[i]], r=strict_r[i], p=np.inf, return_length=True) - 1
         for i in range(n)), dtype=np.int64, count=n
    )
    ny_other = np.fromiter(
        (ty.query_ball_point([y[i]], r=strict_r[i], p=np.inf, return_length=True) - 1
         for i in range(n)), dtype=np.int64, count=n
    )
    estimate = digamma(k) + digamma(n) - np.mean(
        digamma(nx_other + 1) + digamma(ny_other + 1)
    )
    return {
        "raw_nats": float(estimate),
        "bits": float(estimate / np.log(2.0)),
        "kth_radius": kth,
        "nx_other": nx_other,
        "ny_other": ny_other,
    }


def ksg_type_ii(x, y, k=3):
    """Complete KSG Algorithm 2; raw estimate in nats.

    Separate marginal radii are maxima of X/Y projections across the k
    selected joint neighbours. Marginal counts are inclusive and include
    the anchor. Ambiguous kth-distance ties are rejected rather than jittered.
    """
    x, y = _paired_float64(x, y)
    n = x.size
    _validate_k(n, k)
    joint = np.column_stack((x, y))
    distances, indices = cKDTree(joint).query(joint, k=k + 1, p=np.inf)
    if not np.array_equal(indices[:, 0], np.arange(n)):
        raise ValueError("joint-neighbour ordering does not place each anchor first")
    if k + 1 < n:
        next_distance = cKDTree(joint).query(joint, k=k + 2, p=np.inf)[0][:, k + 1]
        if np.any(distances[:, k] == next_distance):
            raise ValueError("ambiguous kth-neighbour tie: Type-II selected set is not unique")

    neighbours = indices[:, 1:k + 1]
    eps_x = np.max(np.abs(x[:, None] - x[neighbours]), axis=1)
    eps_y = np.max(np.abs(y[:, None] - y[neighbours]), axis=1)
    tx, ty = cKDTree(x[:, None]), cKDTree(y[:, None])
    nx = np.fromiter(
        (tx.query_ball_point([x[i]], r=eps_x[i], p=np.inf, return_length=True)
         for i in range(n)), dtype=np.int64, count=n
    )
    ny = np.fromiter(
        (ty.query_ball_point([y[i]], r=eps_y[i], p=np.inf, return_length=True)
         for i in range(n)), dtype=np.int64, count=n
    )
    estimate = digamma(k) - 1.0 / k + digamma(n) - np.mean(digamma(nx) + digamma(ny))
    return {
        "raw_nats": float(estimate),
        "bits": float(estimate / np.log(2.0)),
        "eps_x": eps_x,
        "eps_y": eps_y,
        "nx_inclusive": nx,
        "ny_inclusive": ny,
    }


def brute_force_type_i(x, y, k=3):
    """Independent O(N^2) Type-I reference; no cKDTree and no shared helpers.

    This reference validates its own inputs instead of calling the
    production helpers _paired_float64 / _validate_k, so the reference
    path stays independent of production.

    Boundary and tie policy is the Type-I policy, kept separate from
    Type II: strict marginal inequality excluding the anchor, the
    kth-neighbour distance is used directly (a tie at the kth distance
    does not change the strict counts and is not rejected), zero-radius
    duplicate data is rejected, and no random jitter is applied.
    """
    x = np.asarray(x, dtype=np.float64).reshape(-1)
    y = np.asarray(y, dtype=np.float64).reshape(-1)
    if x.shape != y.shape:
        raise ValueError("reference: x and y must have the same number of observations")
    if x.size < 2:
        raise ValueError("reference: at least two observations are required")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("reference: x and y must contain only finite values")
    n = x.size
    if isinstance(k, bool) or not isinstance(k, (int, np.integer)):
        raise ValueError("reference: k must be an integer")
    if not 1 <= int(k) < n:
        raise ValueError("reference: require 1 <= k < number of observations")

    dx = np.abs(x[:, None] - x[None, :])
    dy = np.abs(y[:, None] - y[None, :])
    joint = np.maximum(dx, dy)
    np.fill_diagonal(joint, np.inf)
    sorted_d = np.sort(joint, axis=1)
    kth = sorted_d[:, k - 1]
    if np.any(kth <= 0):
        raise ValueError(
            "reference: zero kth radius; duplicate data require an explicit stress policy"
        )
    nx_i = np.count_nonzero(dx < kth[:, None], axis=1) - 1
    ny_i = np.count_nonzero(dy < kth[:, None], axis=1) - 1
    estimate = digamma(k) + digamma(n) - np.mean(digamma(nx_i + 1) + digamma(ny_i + 1))
    return {
        "raw_nats": float(estimate),
        "kth_radius": kth,
        "nx_other": nx_i,
        "ny_other": ny_i,
    }


def brute_force_type_ii(x, y, k=3):
    """Independent O(N^2) Type-II reference; no cKDTree and no shared helpers.

    This reference validates its own inputs instead of calling the
    production helpers _paired_float64 / _validate_k.

    Boundary and tie policy is the Type-II policy, kept separate from
    Type I: inclusive marginal counts that include the anchor, and an
    ambiguous kth-boundary tie (kth distance equal to the next) is
    rejected because the selected k-neighbour set would not be unique.
    """
    x = np.asarray(x, dtype=np.float64).reshape(-1)
    y = np.asarray(y, dtype=np.float64).reshape(-1)
    if x.shape != y.shape:
        raise ValueError("reference: x and y must have the same number of observations")
    if x.size < 2:
        raise ValueError("reference: at least two observations are required")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("reference: x and y must contain only finite values")
    n = x.size
    if isinstance(k, bool) or not isinstance(k, (int, np.integer)):
        raise ValueError("reference: k must be an integer")
    if not 1 <= int(k) < n:
        raise ValueError("reference: require 1 <= k < number of observations")

    dx = np.abs(x[:, None] - x[None, :])
    dy = np.abs(y[:, None] - y[None, :])
    joint = np.maximum(dx, dy)
    np.fill_diagonal(joint, np.inf)
    order = np.argsort(joint, axis=1, kind="stable")
    sorted_d = np.take_along_axis(joint, order, axis=1)
    if np.any(sorted_d[:, k - 1] <= 0):
        raise ValueError(
            "reference: zero kth radius; duplicate data require an explicit stress policy"
        )
    if np.any(sorted_d[:, k - 1] == sorted_d[:, k]):
        raise ValueError(
            "reference: ambiguous kth-neighbour tie; the Type-II selected set is not unique"
        )
    selected = order[:, :k]
    eps_x = np.max(np.take_along_axis(dx, selected, axis=1), axis=1)
    eps_y = np.max(np.take_along_axis(dy, selected, axis=1), axis=1)
    nx_ii = np.count_nonzero(dx <= eps_x[:, None], axis=1)
    ny_ii = np.count_nonzero(dy <= eps_y[:, None], axis=1)
    estimate = digamma(k) - 1.0 / k + digamma(n) - np.mean(
        digamma(nx_ii) + digamma(ny_ii)
    )
    return {
        "raw_nats": float(estimate),
        "eps_x": eps_x,
        "eps_y": eps_y,
        "nx_inclusive": nx_ii,
        "ny_inclusive": ny_ii,
    }


def brute_force_references(x, y, k=3):
    """Backward-compatible wrapper returning both independent reference arms.

    Note: on data with an ambiguous kth-boundary tie the Type-II arm raises
    (its declared policy), so this combined call raises; use
    brute_force_type_i directly for Type-I-only agreement checks.
    """
    return {
        "type_i": brute_force_type_i(x, y, k=k),
        "type_ii": brute_force_type_ii(x, y, k=k),
    }
