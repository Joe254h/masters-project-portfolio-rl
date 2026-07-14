"""Evaluation helpers."""

from portfolio_rl.evaluation.backtest import BacktestResult, run_agent_backtest
from portfolio_rl.evaluation.metrics import compute_metrics
from portfolio_rl.evaluation.stats import (
    BootstrapCI,
    aggregate_across_seeds,
    bootstrap_iqm_ci,
    interquartile_mean,
    probability_of_improvement,
)

__all__ = [
    "BacktestResult",
    "BootstrapCI",
    "aggregate_across_seeds",
    "bootstrap_iqm_ci",
    "compute_metrics",
    "interquartile_mean",
    "probability_of_improvement",
    "run_agent_backtest",
]
