"""Classical portfolio allocation baselines."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf

from portfolio_rl.agents.base import BaseAgent
from portfolio_rl.utils.math import normalize_weights, project_to_simplex


def _equal_weights(n_assets: int) -> np.ndarray:
    return np.full(n_assets, 1.0 / n_assets, dtype=np.float64)


def _safe_covariance(history: pd.DataFrame) -> np.ndarray:
    values = history.to_numpy(dtype=np.float64)
    if values.shape[0] < 3:
        return np.eye(values.shape[1], dtype=np.float64) * 1e-4
    try:
        covariance = LedoitWolf().fit(values).covariance_
    except ValueError:
        covariance = np.cov(values, rowvar=False)
    covariance = np.asarray(covariance, dtype=np.float64)
    covariance = np.nan_to_num(covariance, nan=0.0, posinf=0.0, neginf=0.0)
    covariance += np.eye(covariance.shape[0]) * 1e-8
    return covariance


def _simplex_optimize(objective, n_assets: int, initial: np.ndarray | None = None) -> np.ndarray:
    x0 = _equal_weights(n_assets) if initial is None else project_to_simplex(initial)
    constraints = {"type": "eq", "fun": lambda weights: np.sum(weights) - 1.0}
    bounds = [(0.0, 1.0) for _ in range(n_assets)]
    result = minimize(objective, x0, method="SLSQP", bounds=bounds, constraints=constraints)
    if not result.success or not np.all(np.isfinite(result.x)):
        return x0
    return project_to_simplex(result.x)


@dataclass
class UniformAgent:
    """Start at 1/N and let weights drift with the market (never rebalance).

    Matches the proposal's Uniform baseline: :math:`a_{t,i} = 1/M` held constant
    at t=0 and never re-set thereafter, so weights drift with returns. Distinct
    from :class:`RebalancedEqualWeightAgent`, which rebalances to 1/N daily.
    """

    name: str = "uniform"

    def reset(self, n_assets: int) -> None:
        self._initialized = False
        self._n_assets = n_assets

    def select_weights(self, history: pd.DataFrame, previous_weights: np.ndarray) -> np.ndarray:
        if not self._initialized:
            self._initialized = True
            return _equal_weights(self._n_assets)
        return normalize_weights(previous_weights)


@dataclass
class RebalancedEqualWeightAgent:
    """Rebalance to equal weights every trading day."""

    name: str = "equal_weight_rebalanced"

    def reset(self, n_assets: int) -> None:
        self._n_assets = n_assets

    def select_weights(self, history: pd.DataFrame, previous_weights: np.ndarray) -> np.ndarray:
        return _equal_weights(self._n_assets)


@dataclass
class BuyAndHoldAgent:
    """Allocate once from the initial history, then let weights drift."""

    name: str = "buy_and_hold"

    def reset(self, n_assets: int) -> None:
        self._initialized = False
        self._n_assets = n_assets

    def select_weights(self, history: pd.DataFrame, previous_weights: np.ndarray) -> np.ndarray:
        if self._initialized:
            return normalize_weights(previous_weights)
        means = history.mean(axis=0).clip(lower=0.0).to_numpy(dtype=np.float64)
        self._initialized = True
        if means.sum() <= 0:
            return _equal_weights(self._n_assets)
        return normalize_weights(means)


@dataclass
class MinimumVarianceAgent:
    """Long-only minimum-variance optimizer with Ledoit-Wolf covariance."""

    rolling_window: int = 60
    name: str = "minimum_variance_ledoit_wolf"

    def reset(self, n_assets: int) -> None:
        self._n_assets = n_assets

    def select_weights(self, history: pd.DataFrame, previous_weights: np.ndarray) -> np.ndarray:
        covariance = _safe_covariance(history.tail(self.rolling_window))
        return _simplex_optimize(lambda weights: float(weights @ covariance @ weights), self._n_assets)


@dataclass
class EqualRiskContributionAgent:
    """Risk parity baseline with equal variance contribution target."""

    rolling_window: int = 60
    name: str = "equal_risk_contribution"

    def reset(self, n_assets: int) -> None:
        self._n_assets = n_assets

    def select_weights(self, history: pd.DataFrame, previous_weights: np.ndarray) -> np.ndarray:
        covariance = _safe_covariance(history.tail(self.rolling_window))

        def objective(weights: np.ndarray) -> float:
            portfolio_variance = max(float(weights @ covariance @ weights), 1e-12)
            marginal = covariance @ weights
            contributions = weights * marginal / portfolio_variance
            target = np.full_like(contributions, 1.0 / contributions.size)
            return float(np.square(contributions - target).sum())

        return _simplex_optimize(objective, self._n_assets)


@dataclass
class MarkowitzAgent:
    """Long-only mean-variance optimizer with Ledoit-Wolf covariance."""

    rolling_window: int = 60
    risk_aversion: float = 10.0
    name: str = "markowitz_ledoit_wolf"

    def reset(self, n_assets: int) -> None:
        self._n_assets = n_assets

    def select_weights(self, history: pd.DataFrame, previous_weights: np.ndarray) -> np.ndarray:
        window = history.tail(self.rolling_window)
        covariance = _safe_covariance(window)
        mean_returns = window.mean(axis=0).to_numpy(dtype=np.float64)

        def objective(weights: np.ndarray) -> float:
            utility = float(mean_returns @ weights - 0.5 * self.risk_aversion * weights @ covariance @ weights)
            return -utility

        return _simplex_optimize(objective, self._n_assets)


def build_default_baselines(rolling_window: int = 60, risk_aversion: float = 10.0) -> list[BaseAgent]:
    """Return all MVP classical baselines."""
    return [
        UniformAgent(),
        BuyAndHoldAgent(),
        RebalancedEqualWeightAgent(),
        MinimumVarianceAgent(rolling_window=rolling_window),
        EqualRiskContributionAgent(rolling_window=rolling_window),
        MarkowitzAgent(rolling_window=rolling_window, risk_aversion=risk_aversion),
    ]
