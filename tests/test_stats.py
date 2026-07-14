from __future__ import annotations

import numpy as np
import pandas as pd

from portfolio_rl.evaluation import (
    aggregate_across_seeds,
    bootstrap_iqm_ci,
    interquartile_mean,
    probability_of_improvement,
)


def test_interquartile_mean_ignores_extremes() -> None:
    values = np.array([-100.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 100.0])
    iqm = interquartile_mean(values)
    assert 1.0 <= iqm <= 5.0


def test_interquartile_mean_handles_small_samples() -> None:
    assert interquartile_mean([1.0, 2.0]) == 1.5
    assert np.isnan(interquartile_mean([]))


def test_bootstrap_iqm_ci_brackets_point_estimate() -> None:
    rng = np.random.default_rng(0)
    values = rng.normal(0.5, 1.0, size=20)
    ci = bootstrap_iqm_ci(values, n_resamples=200, seed=7)
    assert ci.n_resamples == 200
    assert ci.low <= ci.point <= ci.high


def test_probability_of_improvement_ordering() -> None:
    a = np.array([1.0, 2.0, 3.0])
    b = np.array([0.0, 1.0, 2.0])
    assert probability_of_improvement(a, b) > 0.5
    assert probability_of_improvement(b, a) < 0.5
    assert probability_of_improvement(a, a) == 0.5


def test_aggregate_across_seeds_groups_correctly() -> None:
    per_seed = pd.DataFrame(
        [
            {"agent": "ppo", "sharpe": 0.4},
            {"agent": "ppo", "sharpe": 0.6},
            {"agent": "ppo", "sharpe": 0.5},
            {"agent": "sac", "sharpe": -0.1},
            {"agent": "sac", "sharpe": 0.0},
            {"agent": "sac", "sharpe": 0.1},
        ]
    )
    aggregated = aggregate_across_seeds(per_seed, metric="sharpe", n_resamples=200, seed=1)
    assert set(aggregated["agent"]) == {"ppo", "sac"}
    ppo_row = aggregated[aggregated["agent"] == "ppo"].iloc[0]
    sac_row = aggregated[aggregated["agent"] == "sac"].iloc[0]
    assert ppo_row["iqm_sharpe"] > sac_row["iqm_sharpe"]
