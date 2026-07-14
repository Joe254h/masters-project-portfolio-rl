"""Shared interfaces for classical and learning portfolio agents."""

from __future__ import annotations

from typing import Protocol

import numpy as np
import pandas as pd


class BaseAgent(Protocol):
    """Minimal interface for portfolio agents used by the backtester."""

    name: str

    def reset(self, n_assets: int) -> None:
        """Reset state before a new backtest."""

    def select_weights(
        self,
        history: pd.DataFrame,
        previous_weights: np.ndarray,
    ) -> np.ndarray:
        """Return target portfolio weights for the next trading day."""

