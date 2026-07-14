from __future__ import annotations

import numpy as np
import pandas as pd

from portfolio_rl.agents.baselines import build_default_baselines
from portfolio_rl.evaluation import run_agent_backtest


def make_returns(rows: int = 120, assets: int = 5) -> pd.DataFrame:
    rng = np.random.default_rng(321)
    values = rng.normal(0.0004, 0.012, size=(rows, assets))
    return pd.DataFrame(values, index=pd.bdate_range("2021-01-01", periods=rows))


def test_baselines_return_simplex_weights() -> None:
    returns = make_returns()
    history = returns.iloc[:60]
    previous = np.full(returns.shape[1], 1.0 / returns.shape[1])
    for agent in build_default_baselines(rolling_window=30):
        agent.reset(returns.shape[1])
        weights = agent.select_weights(history, previous)
        assert np.all(weights >= -1e-8), agent.name
        assert np.isclose(weights.sum(), 1.0), agent.name


def test_backtest_produces_metrics() -> None:
    returns = make_returns()
    agent = build_default_baselines(rolling_window=30)[0]
    result = run_agent_backtest(agent, returns, lookback=30, cost_rate=0.001)
    assert result.returns.shape[0] == returns.shape[0] - 30
    assert "sharpe" in result.metrics
    assert result.weights.shape[1] == returns.shape[1]

