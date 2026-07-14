"""Numerical helpers used across agents and environments."""

from __future__ import annotations

import numpy as np


def softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    """Convert unconstrained logits into nonnegative weights summing to one."""
    values = np.asarray(logits, dtype=np.float64).reshape(-1)
    if values.size == 0:
        raise ValueError("softmax requires at least one value")
    scaled = values / max(float(temperature), 1e-12)
    scaled = scaled - np.max(scaled)
    exp_values = np.exp(scaled)
    total = float(exp_values.sum())
    if not np.isfinite(total) or total <= 0:
        return np.full(values.shape, 1.0 / values.size, dtype=np.float64)
    return exp_values / total


def project_to_simplex(values: np.ndarray) -> np.ndarray:
    """Project a vector onto the probability simplex.

    Implements the Euclidean projection from Duchi et al. (2008). It is used as
    a defensive fallback when an optimizer returns slightly infeasible weights.
    """
    vector = np.asarray(values, dtype=np.float64).reshape(-1)
    if vector.size == 0:
        raise ValueError("simplex projection requires at least one value")
    if np.all(np.isfinite(vector)) and np.all(vector >= 0) and np.isclose(vector.sum(), 1.0):
        return vector / vector.sum()

    sorted_values = np.sort(vector)[::-1]
    cssv = np.cumsum(sorted_values) - 1.0
    indices = np.arange(1, vector.size + 1)
    support = sorted_values - cssv / indices > 0
    if not np.any(support):
        return np.full(vector.shape, 1.0 / vector.size, dtype=np.float64)
    rho = indices[support][-1]
    theta = cssv[support][-1] / rho
    projected = np.maximum(vector - theta, 0.0)
    total = projected.sum()
    if total <= 0 or not np.isfinite(total):
        return np.full(vector.shape, 1.0 / vector.size, dtype=np.float64)
    return projected / total


def normalize_weights(values: np.ndarray) -> np.ndarray:
    """Normalize nonnegative weights, falling back to equal weights."""
    weights = np.asarray(values, dtype=np.float64).reshape(-1)
    weights = np.where(np.isfinite(weights), weights, 0.0)
    weights = np.maximum(weights, 0.0)
    total = weights.sum()
    if total <= 0:
        return np.full(weights.shape, 1.0 / weights.size, dtype=np.float64)
    return weights / total

