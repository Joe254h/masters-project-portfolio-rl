from __future__ import annotations

import numpy as np
import pandas as pd

from portfolio_rl.envs import PortfolioEnv


def make_returns(rows: int = 80, assets: int = 4) -> pd.DataFrame:
    rng = np.random.default_rng(123)
    values = rng.normal(0.0005, 0.01, size=(rows, assets))
    dates = pd.bdate_range("2020-01-01", periods=rows)
    return pd.DataFrame(values, index=dates, columns=[f"A{i}" for i in range(assets)])


def test_environment_observation_shape() -> None:
    env = PortfolioEnv(make_returns(), lookback=10, cost_rate=0.001)
    obs, info = env.reset(seed=7)
    assert obs.shape == env.observation_space.shape
    assert info["date_index"] == 10


def test_environment_step_accounting_and_weights() -> None:
    env = PortfolioEnv(make_returns(), lookback=10, cost_rate=0.001)
    env.reset(seed=7)
    obs, reward, terminated, truncated, info = env.step(np.zeros(env.n_assets))
    assert obs.shape == env.observation_space.shape
    assert isinstance(reward, float)
    assert not terminated
    assert not truncated
    assert np.isclose(info["weights"].sum(), 1.0)
    assert np.all(info["weights"] >= 0.0)
    assert np.isclose(info["turnover"], 0.0)


def test_differential_sharpe_reward_runs() -> None:
    env = PortfolioEnv(make_returns(), lookback=10, reward_mode="differential_sharpe")
    env.reset(seed=7)
    _, reward, *_ = env.step(np.zeros(env.n_assets))
    assert np.isfinite(reward)

