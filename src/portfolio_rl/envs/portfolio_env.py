"""Gymnasium-compatible portfolio allocation environment."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import gymnasium as gym
import numpy as np
import pandas as pd
from gymnasium import spaces

from portfolio_rl.utils.math import normalize_weights, softmax


@dataclass(frozen=True)
class StepAccounting:
    """Transparent accounting for one environment step."""

    gross_simple_return: float
    net_simple_return: float
    log_return: float
    trading_cost: float
    turnover: float
    hhi: float


class PortfolioEnv(gym.Env):
    """Long-only, fully-invested daily portfolio allocation environment.

    Actions are unconstrained logits. The environment projects them to portfolio
    weights with softmax, applies proportional turnover cost, then advances one
    daily return.
    """

    metadata = {"render_modes": []}

    def __init__(
        self,
        returns: pd.DataFrame | np.ndarray,
        *,
        lookback: int = 60,
        cost_rate: float = 0.001,
        reward_mode: str = "log_return",
        reward_scale: float = 10_000.0,
        seed: int | None = None,
    ) -> None:
        super().__init__()
        if lookback < 2:
            raise ValueError("lookback must be at least 2")
        if cost_rate < 0:
            raise ValueError("cost_rate must be nonnegative")
        if reward_mode not in {"log_return", "differential_sharpe"}:
            raise ValueError("reward_mode must be 'log_return' or 'differential_sharpe'")

        self.asset_names = self._asset_names(returns)
        self.simple_returns = self._coerce_returns(returns)
        if self.simple_returns.shape[0] <= lookback + 1:
            raise ValueError("returns must contain more rows than lookback + 1")

        self.lookback = int(lookback)
        self.cost_rate = float(cost_rate)
        self.reward_mode = reward_mode
        self.reward_scale = float(reward_scale)
        self.n_assets = int(self.simple_returns.shape[1])
        self._rng = np.random.default_rng(seed)

        self.action_space = spaces.Box(
            low=-5.0,
            high=5.0,
            shape=(self.n_assets,),
            dtype=np.float32,
        )
        obs_dim = self.lookback * self.n_assets + 3 * self.n_assets + 2
        self.observation_space = spaces.Box(
            low=-np.inf,
            high=np.inf,
            shape=(obs_dim,),
            dtype=np.float32,
        )
        self._t = self.lookback
        self._weights = np.full(self.n_assets, 1.0 / self.n_assets, dtype=np.float64)
        self._cash_drag = 0.0
        self._sharpe_a = 0.0
        self._sharpe_b = 0.0

    @staticmethod
    def _asset_names(returns: pd.DataFrame | np.ndarray) -> list[str]:
        if isinstance(returns, pd.DataFrame):
            return [str(col) for col in returns.columns]
        array = np.asarray(returns)
        if array.ndim != 2:
            raise ValueError("returns must be two-dimensional")
        return [f"asset_{idx}" for idx in range(array.shape[1])]

    @staticmethod
    def _coerce_returns(returns: pd.DataFrame | np.ndarray) -> np.ndarray:
        if isinstance(returns, pd.DataFrame):
            array = returns.to_numpy(dtype=np.float64)
        else:
            array = np.asarray(returns, dtype=np.float64)
        if array.ndim != 2:
            raise ValueError("returns must be two-dimensional")
        if not np.all(np.isfinite(array)):
            raise ValueError("returns must be finite")
        if np.any(array <= -1.0):
            raise ValueError("simple returns must be greater than -100%")
        return array

    def reset(
        self,
        *,
        seed: int | None = None,
        options: dict[str, Any] | None = None,
    ) -> tuple[np.ndarray, dict[str, Any]]:
        super().reset(seed=seed)
        if seed is not None:
            self._rng = np.random.default_rng(seed)
        start = self.lookback
        if options and options.get("random_start"):
            max_start = max(self.lookback, self.simple_returns.shape[0] - 253)
            start = int(self._rng.integers(self.lookback, max_start + 1))
        self._t = start
        self._weights = np.full(self.n_assets, 1.0 / self.n_assets, dtype=np.float64)
        self._cash_drag = 0.0
        self._sharpe_a = 0.0
        self._sharpe_b = 0.0
        return self._observation(), {"date_index": self._t}

    def step(self, action: np.ndarray) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        if self._t >= self.simple_returns.shape[0]:
            raise RuntimeError("step called after episode termination")

        logits = np.asarray(action, dtype=np.float64).reshape(self.n_assets)
        weights = softmax(np.clip(logits, -5.0, 5.0))
        turnover = float(np.abs(weights - self._weights).sum())
        trading_cost = self.cost_rate * turnover

        asset_returns = self.simple_returns[self._t]
        gross_simple_return = float(np.dot(weights, asset_returns))
        net_simple_return = gross_simple_return - trading_cost
        safe_net_return = max(net_simple_return, -0.999999)
        log_return = float(np.log1p(safe_net_return))
        reward = self._reward(log_return, safe_net_return)

        gross_growth = max(1.0 + gross_simple_return, 1e-12)
        drifted_weights = weights * (1.0 + asset_returns) / gross_growth
        self._weights = normalize_weights(drifted_weights)
        self._cash_drag = trading_cost
        self._t += 1

        terminated = self._t >= self.simple_returns.shape[0]
        accounting = StepAccounting(
            gross_simple_return=gross_simple_return,
            net_simple_return=net_simple_return,
            log_return=log_return,
            trading_cost=trading_cost,
            turnover=turnover,
            hhi=float(np.square(weights).sum()),
        )
        info = {
            "date_index": self._t,
            "weights": weights.astype(np.float64),
            "post_drift_weights": self._weights.astype(np.float64),
            "accounting": accounting,
            "gross_simple_return": accounting.gross_simple_return,
            "net_simple_return": accounting.net_simple_return,
            "log_return": accounting.log_return,
            "trading_cost": accounting.trading_cost,
            "turnover": accounting.turnover,
            "hhi": accounting.hhi,
        }
        return self._observation(), float(reward), terminated, False, info

    def _reward(self, log_return: float, net_simple_return: float) -> float:
        if self.reward_mode == "log_return":
            return log_return * self.reward_scale

        eta = 0.01
        prev_a = self._sharpe_a
        prev_b = self._sharpe_b
        delta_a = net_simple_return - prev_a
        delta_b = net_simple_return**2 - prev_b
        denom = max(prev_b - prev_a**2, 1e-8) ** 1.5
        differential = (prev_b * delta_a - 0.5 * prev_a * delta_b) / denom
        self._sharpe_a = prev_a + eta * delta_a
        self._sharpe_b = prev_b + eta * delta_b
        return float(np.clip(differential, -10.0, 10.0))

    def _observation(self) -> np.ndarray:
        end = min(self._t, self.simple_returns.shape[0])
        start = end - self.lookback
        window = self.simple_returns[start:end]
        if window.shape[0] < self.lookback:
            padding = np.zeros((self.lookback - window.shape[0], self.n_assets), dtype=np.float64)
            window = np.vstack([padding, window])

        log_window = np.log1p(np.clip(window, -0.999999, None))
        mean = log_window.mean(axis=0, keepdims=True)
        std = log_window.std(axis=0, keepdims=True)
        standardized_window = (log_window - mean) / np.where(std < 1e-8, 1.0, std)

        recent = log_window[-min(20, self.lookback) :]
        volatility = recent.std(axis=0)
        volatility = (volatility - volatility.mean()) / max(float(volatility.std()), 1e-8)

        cumulative = recent.sum(axis=0)
        ranks = pd.Series(cumulative).rank(method="average", pct=True).to_numpy(dtype=np.float64)

        hhi = float(np.square(self._weights).sum())
        portfolio_features = np.array([hhi, self._cash_drag], dtype=np.float64)
        obs = np.concatenate(
            [
                standardized_window.reshape(-1),
                volatility,
                ranks,
                self._weights,
                portfolio_features,
            ]
        )
        return obs.astype(np.float32)

