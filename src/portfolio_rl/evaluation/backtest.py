"""Backtesting utilities for classical portfolio agents."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from portfolio_rl.agents.base import BaseAgent
from portfolio_rl.evaluation.metrics import compute_metrics
from portfolio_rl.utils.math import normalize_weights, project_to_simplex


@dataclass
class BacktestResult:
    """Result bundle for one agent backtest."""

    agent_name: str
    returns: pd.Series
    weights: pd.DataFrame
    turnovers: pd.Series
    metrics: dict[str, float]


def run_agent_backtest(
    agent: BaseAgent,
    returns: pd.DataFrame,
    *,
    lookback: int = 60,
    cost_rate: float = 0.001,
) -> BacktestResult:
    """Run a daily long-only backtest for a classical portfolio agent."""
    if returns.shape[0] <= lookback + 1:
        raise ValueError("returns must contain more rows than lookback + 1")
    if not np.all(np.isfinite(returns.to_numpy(dtype=np.float64))):
        raise ValueError("returns must be finite")

    n_assets = returns.shape[1]
    agent.reset(n_assets)
    drifted_weights = np.full(n_assets, 1.0 / n_assets, dtype=np.float64)

    net_returns: list[float] = []
    weight_rows: list[np.ndarray] = []
    turnovers: list[float] = []
    index_values: list[pd.Timestamp] = []

    for row_idx in range(lookback, len(returns)):
        history = returns.iloc[:row_idx]
        target = project_to_simplex(agent.select_weights(history, drifted_weights))
        turnover = float(np.abs(target - drifted_weights).sum())
        trading_cost = cost_rate * turnover
        asset_returns = returns.iloc[row_idx].to_numpy(dtype=np.float64)
        gross_return = float(target @ asset_returns)
        net_return = gross_return - trading_cost
        growth = max(1.0 + gross_return, 1e-12)
        drifted_weights = normalize_weights(target * (1.0 + asset_returns) / growth)

        net_returns.append(net_return)
        weight_rows.append(target)
        turnovers.append(turnover)
        index_values.append(returns.index[row_idx])

    returns_series = pd.Series(net_returns, index=index_values, name=agent.name)
    weights_frame = pd.DataFrame(weight_rows, index=index_values, columns=returns.columns)
    turnover_series = pd.Series(turnovers, index=index_values, name=f"{agent.name}_turnover")
    return BacktestResult(
        agent_name=agent.name,
        returns=returns_series,
        weights=weights_frame,
        turnovers=turnover_series,
        metrics=compute_metrics(returns_series, turnovers=turnover_series, weights=weights_frame.to_numpy()),
    )

