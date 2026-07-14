from __future__ import annotations

import json

import numpy as np
import pandas as pd

from portfolio_rl.data.download_dow30 import extract_adjusted_close
from portfolio_rl.data.prepare_dow30 import prepare_dow30_data


def test_extract_adjusted_close_from_multiindex() -> None:
    dates = pd.bdate_range("2020-01-01", periods=3)
    columns = pd.MultiIndex.from_product([["Close", "Volume"], ["AAA", "BBB"]])
    raw = pd.DataFrame(
        [[10.0, 20.0, 100, 200], [10.5, 20.5, 101, 201], [11.0, 21.0, 102, 202]],
        index=dates,
        columns=columns,
    )
    close = extract_adjusted_close(raw)
    assert list(close.columns) == ["AAA", "BBB"]
    assert close.index.name == "date"


def test_prepare_dow30_data_writes_outputs(tmp_path) -> None:
    dates = pd.bdate_range("2014-01-01", periods=260)
    prices = pd.DataFrame(
        {
            "date": dates,
            "AAA": np.linspace(10.0, 20.0, len(dates)),
            "BBB": np.linspace(30.0, 33.0, len(dates)),
            "DROP": [np.nan] * len(dates),
        }
    )
    raw_path = tmp_path / "prices.csv"
    prices.to_csv(raw_path, index=False)
    report = prepare_dow30_data(
        input_path=raw_path,
        output_dir=tmp_path / "processed",
        reports_dir=tmp_path / "reports",
        max_missing_fraction=0.5,
        min_assets=2,
    )
    returns = pd.read_csv(report.returns_path, parse_dates=["date"], index_col="date")
    assert returns.index.is_monotonic_increasing
    assert not returns.isna().any().any()
    assert "DROP" in report.dropped_tickers
    split_summary = json.loads((tmp_path / "processed" / "split_summary.json").read_text())
    assert "split_i_train" in split_summary

