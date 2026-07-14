from __future__ import annotations

import numpy as np
import pandas as pd

from portfolio_rl.agents.baselines import RebalancedEqualWeightAgent, UniformAgent
from portfolio_rl.evaluation import run_agent_backtest


def _returns_with_trend(rows: int = 120, assets: int = 4) -> pd.DataFrame:
    dates = pd.bdate_range("2021-01-01", periods=rows)
    base = np.zeros((rows, assets))
    base[:, 0] = 0.005  # a persistently up-trending asset drifts weight into it
    return pd.DataFrame(base, index=dates, columns=[f"A{i}" for i in range(assets)])


def test_uniform_agent_drifts_away_from_equal_weights() -> None:
    returns = _returns_with_trend()
    result = run_agent_backtest(UniformAgent(), returns, lookback=10, cost_rate=0.0)
    final_weights = result.weights.iloc[-1].to_numpy(dtype=np.float64)
    equal = 1.0 / final_weights.size
    assert final_weights[0] > equal + 0.05  # drift into the up-trending asset
    assert result.turnovers.iloc[1:].abs().max() < 1e-6  # no turnover after the first step


def test_rebalanced_equal_weight_never_drifts() -> None:
    returns = _returns_with_trend()
    result = run_agent_backtest(RebalancedEqualWeightAgent(), returns, lookback=10, cost_rate=0.0)
    for _, row in result.weights.iterrows():
        weights = row.to_numpy(dtype=np.float64)
        assert np.allclose(weights, 1.0 / weights.size)
