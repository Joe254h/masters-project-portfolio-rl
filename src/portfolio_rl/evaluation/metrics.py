"""Portfolio performance metrics."""

from __future__ import annotations

import numpy as np
import pandas as pd


def _as_series(returns: pd.Series | np.ndarray | list[float]) -> pd.Series:
    series = pd.Series(returns, dtype="float64").replace([np.inf, -np.inf], np.nan).dropna()
    return series


def annualized_return(returns: pd.Series | np.ndarray, periods_per_year: int = 252) -> float:
    series = _as_series(returns)
    if series.empty:
        return 0.0
    cumulative = float((1.0 + series).prod())
    years = len(series) / periods_per_year
    if years <= 0 or cumulative <= 0:
        return 0.0
    return cumulative ** (1.0 / years) - 1.0


def annualized_volatility(returns: pd.Series | np.ndarray, periods_per_year: int = 252) -> float:
    series = _as_series(returns)
    if len(series) < 2:
        return 0.0
    return float(series.std(ddof=1) * np.sqrt(periods_per_year))


def sharpe_ratio(
    returns: pd.Series | np.ndarray,
    periods_per_year: int = 252,
    risk_free_rate: float = 0.0,
) -> float:
    series = _as_series(returns)
    if len(series) < 2:
        return 0.0
    excess = series - risk_free_rate / periods_per_year
    denom = float(excess.std(ddof=1))
    if denom <= 1e-12:
        return 0.0
    return float(excess.mean() / denom * np.sqrt(periods_per_year))


def sortino_ratio(returns: pd.Series | np.ndarray, periods_per_year: int = 252) -> float:
    series = _as_series(returns)
    downside = series[series < 0.0]
    if downside.empty:
        return 0.0
    denom = float(downside.std(ddof=1))
    if denom <= 1e-12:
        return 0.0
    return float(series.mean() / denom * np.sqrt(periods_per_year))


def max_drawdown(returns: pd.Series | np.ndarray) -> float:
    series = _as_series(returns)
    if series.empty:
        return 0.0
    wealth = (1.0 + series).cumprod()
    running_max = wealth.cummax()
    drawdowns = wealth / running_max - 1.0
    return float(drawdowns.min())


def calmar_ratio(returns: pd.Series | np.ndarray, periods_per_year: int = 252) -> float:
    drawdown = abs(max_drawdown(returns))
    if drawdown <= 1e-12:
        return 0.0
    return annualized_return(returns, periods_per_year) / drawdown


def value_at_risk(returns: pd.Series | np.ndarray, alpha: float = 0.05) -> float:
    series = _as_series(returns)
    if series.empty:
        return 0.0
    return float(series.quantile(alpha))


def diversification_ratio(weights: np.ndarray, covariance: np.ndarray) -> float:
    weights = np.asarray(weights, dtype=np.float64)
    covariance = np.asarray(covariance, dtype=np.float64)
    asset_vol = np.sqrt(np.clip(np.diag(covariance), 0.0, None))
    weighted_vol = float(weights @ asset_vol)
    portfolio_vol = float(np.sqrt(max(weights @ covariance @ weights, 0.0)))
    if portfolio_vol <= 1e-12:
        return 0.0
    return weighted_vol / portfolio_vol


def compute_metrics(
    returns: pd.Series | np.ndarray,
    *,
    turnovers: pd.Series | np.ndarray | None = None,
    weights: np.ndarray | None = None,
    periods_per_year: int = 252,
) -> dict[str, float]:
    """Compute the core metrics used by the MVP result tables."""
    series = _as_series(returns)
    result = {
        "observations": float(len(series)),
        "cumulative_return": float((1.0 + series).prod() - 1.0) if not series.empty else 0.0,
        "annualized_return": annualized_return(series, periods_per_year),
        "annualized_volatility": annualized_volatility(series, periods_per_year),
        "sharpe": sharpe_ratio(series, periods_per_year),
        "sortino": sortino_ratio(series, periods_per_year),
        "calmar": calmar_ratio(series, periods_per_year),
        "max_drawdown": max_drawdown(series),
        "var_5": value_at_risk(series, 0.05),
    }
    if turnovers is not None:
        turnover_series = _as_series(turnovers)
        result["avg_turnover"] = float(turnover_series.mean()) if not turnover_series.empty else 0.0
    if weights is not None and weights.size:
        weight_array = np.asarray(weights, dtype=np.float64)
        result["avg_hhi"] = float(np.square(weight_array).sum(axis=1).mean())
    return result

