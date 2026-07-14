"""Multi-seed training and evaluation over a returns table.

Bridges the smoke-run helpers in :mod:`portfolio_rl.agents.rl` with the
statistical protocol in :mod:`portfolio_rl.evaluation.stats` so that the
Month 4 cross-market sweep can be produced with a single call.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from portfolio_rl.agents.baselines import build_default_baselines
from portfolio_rl.agents.rl import SmokeResult, run_rl_smoke
from portfolio_rl.evaluation.backtest import run_agent_backtest


@dataclass(frozen=True)
class RunSpec:
    """One training/evaluation configuration for a single agent."""

    agent: str
    market: str
    cost_rate: float
    reward_mode: str
    seed: int
    timesteps: int
    lookback: int


def _rl_metric_row(spec: RunSpec, result: SmokeResult) -> dict[str, Any]:
    row: dict[str, Any] = {
        "agent": spec.agent,
        "market": spec.market,
        "cost_rate": spec.cost_rate,
        "reward_mode": spec.reward_mode,
        "seed": spec.seed,
        "timesteps": spec.timesteps,
        "reward_sum": result.reward_sum,
    }
    row.update(result.metrics)
    return row


def _baseline_metric_row(
    agent_name: str,
    market: str,
    cost_rate: float,
    metrics: dict[str, float],
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "agent": agent_name,
        "market": market,
        "cost_rate": cost_rate,
        "reward_mode": "n/a",
        "seed": 0,
        "timesteps": 0,
        "reward_sum": float("nan"),
    }
    row.update(metrics)
    return row


def train_multi_seed(
    returns: pd.DataFrame,
    *,
    market: str,
    agents: list[str],
    seeds: list[int],
    cost_rate: float = 0.001,
    reward_mode: str = "log_return",
    timesteps: int = 5_000,
    lookback: int = 60,
) -> pd.DataFrame:
    """Train each agent under each seed on ``returns`` and return a per-seed table."""
    rows: list[dict[str, Any]] = []
    for agent in agents:
        for seed in seeds:
            spec = RunSpec(
                agent=agent,
                market=market,
                cost_rate=cost_rate,
                reward_mode=reward_mode,
                seed=seed,
                timesteps=timesteps,
                lookback=lookback,
            )
            result = run_rl_smoke(
                agent,
                returns,
                lookback=lookback,
                cost_rate=cost_rate,
                timesteps=timesteps,
                seed=seed,
            )
            rows.append(_rl_metric_row(spec, result))
    return pd.DataFrame(rows)


def evaluate_baselines(
    returns: pd.DataFrame,
    *,
    market: str,
    cost_rate: float = 0.001,
    lookback: int = 60,
    rolling_window: int = 60,
    risk_aversion: float = 10.0,
) -> pd.DataFrame:
    """Deterministic backtest of the six classical baselines for a market."""
    rows: list[dict[str, Any]] = []
    for agent in build_default_baselines(rolling_window=rolling_window, risk_aversion=risk_aversion):
        result = run_agent_backtest(agent, returns, lookback=lookback, cost_rate=cost_rate)
        rows.append(_baseline_metric_row(agent.name, market, cost_rate, result.metrics))
    return pd.DataFrame(rows)


def restrict_returns(
    returns: pd.DataFrame,
    *,
    start: str | None = None,
    end: str | None = None,
    max_assets: int | None = None,
    max_rows: int | None = None,
) -> pd.DataFrame:
    """Slice a returns table to a market-specific window and universe cap."""
    frame = returns.copy()
    if not isinstance(frame.index, pd.DatetimeIndex):
        frame.index = pd.to_datetime(frame.index)
    if start is not None:
        frame = frame.loc[pd.Timestamp(start) :]
    if end is not None:
        frame = frame.loc[: pd.Timestamp(end)]
    if max_assets is not None:
        frame = frame.iloc[:, : int(max_assets)]
    if max_rows is not None:
        frame = frame.iloc[: int(max_rows)]
    if not np.all(np.isfinite(frame.to_numpy(dtype=np.float64))):
        frame = frame.replace([np.inf, -np.inf], np.nan).dropna(how="any")
    return frame
