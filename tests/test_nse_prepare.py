from __future__ import annotations

import numpy as np
import pandas as pd

from portfolio_rl.data.prepare_nse import prepare_nse_data


def test_nse_preparation_handles_no_trade_days(tmp_path) -> None:
    dates = pd.bdate_range("2014-01-01", periods=300)
    prices = pd.DataFrame(
        {
            "SCOM": np.linspace(10.0, 20.0, len(dates)),
            "EQTY": np.linspace(30.0, 33.0, len(dates)),
            "KCB": np.linspace(40.0, 44.0, len(dates)),
            "COOP": np.linspace(50.0, 55.0, len(dates)),
            "SCBK": np.linspace(60.0, 66.0, len(dates)),
            "EABL": np.linspace(70.0, 77.0, len(dates)),
            "BAT": np.linspace(80.0, 88.0, len(dates)),
            "BAMB": np.linspace(90.0, 99.0, len(dates)),
            "KEGN": np.linspace(100.0, 110.0, len(dates)),
        },
        index=dates,
    )
    prices.index.name = "date"
    # Punch some no-trade holes into EABL (still >= 90% coverage)
    prices.loc[dates[10:15], "EABL"] = np.nan
    prices.loc[dates[100], "EABL"] = np.nan

    raw_path = tmp_path / "nse_prices.csv"
    prices.to_csv(raw_path)

    report = prepare_nse_data(
        input_path=raw_path,
        output_dir=tmp_path / "processed",
        reports_dir=tmp_path / "reports",
        coverage_threshold=0.90,
        min_assets=8,
    )
    assert report.coverage_threshold_met
    is_no_trade = pd.read_csv(report.is_no_trade_path, parse_dates=["date"], index_col="date")
    assert int(is_no_trade["EABL"].sum()) >= 5  # holes preserved as flags
    stale = pd.read_csv(report.stale_counter_path, parse_dates=["date"], index_col="date")
    assert stale["EABL"].max() >= 1
    returns = pd.read_csv(report.returns_path, parse_dates=["date"], index_col="date")
    assert not returns.isna().any().any()
