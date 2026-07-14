"""Aggregate statistics across training seeds and splits.

Implements a subset of the reporting protocol of Agarwal, Schwarzer, Castro,
Courville and Bellemare (2021, NeurIPS):

- Interquartile mean (IQM) as the primary aggregation over seeds.
- Stratified bootstrap 95% confidence intervals on the IQM.
- Pairwise probability of improvement P(X_A > X_B).

The proposal pre-registers *IQM annualized Sharpe ratio net of trading cost* as
the primary endpoint; this module produces exactly that quantity.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


def interquartile_mean(values: np.ndarray | list[float]) -> float:
    """Mean of the middle 50% of the sample. Falls back to plain mean on <4 points."""
    array = np.asarray(values, dtype=np.float64)
    array = array[np.isfinite(array)]
    if array.size == 0:
        return float("nan")
    if array.size < 4:
        return float(array.mean())
    q25, q75 = np.quantile(array, [0.25, 0.75])
    middle = array[(array >= q25) & (array <= q75)]
    if middle.size == 0:
        return float(array.mean())
    return float(middle.mean())


@dataclass(frozen=True)
class BootstrapCI:
    """Bootstrap confidence interval for a scalar statistic."""

    point: float
    low: float
    high: float
    n_resamples: int


def bootstrap_iqm_ci(
    values: np.ndarray | list[float],
    *,
    n_resamples: int = 2000,
    alpha: float = 0.05,
    seed: int = 0,
) -> BootstrapCI:
    """Percentile bootstrap CI on the IQM of a single agent's seed distribution."""
    array = np.asarray(values, dtype=np.float64)
    array = array[np.isfinite(array)]
    if array.size == 0:
        return BootstrapCI(point=float("nan"), low=float("nan"), high=float("nan"), n_resamples=0)
    point = interquartile_mean(array)
    rng = np.random.default_rng(seed)
    resamples = np.empty(n_resamples, dtype=np.float64)
    for idx in range(n_resamples):
        draw = rng.choice(array, size=array.size, replace=True)
        resamples[idx] = interquartile_mean(draw)
    low = float(np.quantile(resamples, alpha / 2))
    high = float(np.quantile(resamples, 1 - alpha / 2))
    return BootstrapCI(point=point, low=low, high=high, n_resamples=n_resamples)


def probability_of_improvement(
    values_a: np.ndarray | list[float],
    values_b: np.ndarray | list[float],
) -> float:
    """P(X_A > X_B) with ties counted as 1/2, over the paired seed distribution."""
    a = np.asarray(values_a, dtype=np.float64)
    b = np.asarray(values_b, dtype=np.float64)
    if a.size == 0 or b.size == 0:
        return float("nan")
    wins = 0.0
    total = 0
    for xa in a:
        if not np.isfinite(xa):
            continue
        for xb in b:
            if not np.isfinite(xb):
                continue
            total += 1
            if xa > xb:
                wins += 1.0
            elif xa == xb:
                wins += 0.5
    if total == 0:
        return float("nan")
    return wins / total


def aggregate_across_seeds(
    per_seed: pd.DataFrame,
    *,
    metric: str = "sharpe",
    group_by: tuple[str, ...] = ("agent",),
    n_resamples: int = 2000,
    alpha: float = 0.05,
    seed: int = 0,
) -> pd.DataFrame:
    """Aggregate a per-seed metrics table by group with IQM + bootstrap CI."""
    if metric not in per_seed.columns:
        raise KeyError(f"metric '{metric}' not in table")
    rows: list[dict[str, float | str]] = []
    for keys, group in per_seed.groupby(list(group_by), dropna=False):
        ci = bootstrap_iqm_ci(
            group[metric].to_numpy(),
            n_resamples=n_resamples,
            alpha=alpha,
            seed=seed,
        )
        row: dict[str, float | str] = {}
        keys_tuple = keys if isinstance(keys, tuple) else (keys,)
        for column, value in zip(group_by, keys_tuple, strict=True):
            row[column] = value
        row["n_runs"] = int(group.shape[0])
        row[f"iqm_{metric}"] = ci.point
        row[f"iqm_{metric}_low"] = ci.low
        row[f"iqm_{metric}_high"] = ci.high
        row[f"mean_{metric}"] = float(group[metric].mean())
        row[f"std_{metric}"] = float(group[metric].std(ddof=1)) if group.shape[0] > 1 else 0.0
        rows.append(row)
    return pd.DataFrame(rows).sort_values(f"iqm_{metric}", ascending=False).reset_index(drop=True)
