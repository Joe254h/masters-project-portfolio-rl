"""Clean and split Nairobi Securities Exchange data.

Applies the proposal's no-trade-day treatment: on days a stock does not trade,
the previous close is forward-filled, a per-asset ``is_no_trade`` indicator is
recorded, and a per-asset stale-price counter (days since last real trade) is
maintained. Downstream code can concatenate these signals with the returns.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TypedDict

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
RAW_PRICES = PROJECT_ROOT / "data" / "raw" / "nse" / "nse_prices.csv"
PROCESSED_NSE_DIR = PROJECT_ROOT / "data" / "processed" / "nse"
REPORTS_DIR = PROJECT_ROOT / "reports"


@dataclass
class NSEPreparationReport:
    """Quality report for processed NSE data."""

    input_path: str
    prices_path: str
    returns_path: str
    is_no_trade_path: str
    stale_counter_path: str
    split_summary_path: str
    rows: int
    assets: int
    dropped_tickers: list[str]
    min_coverage: float
    coverage_by_ticker: dict[str, float]
    train_rows: int
    validation_rows: int
    test_rows: int
    coverage_threshold_met: bool


class SplitSummaryItem(TypedDict):
    start: str
    end: str
    rows: int
    assets: int


def load_price_csv(path: Path = RAW_PRICES) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"raw NSE price file not found: {path}")
    prices = pd.read_csv(path, parse_dates=["date"], index_col="date")
    prices = prices.sort_index()
    prices = prices.apply(pd.to_numeric, errors="coerce")
    prices = prices.loc[:, ~prices.columns.duplicated()]
    return prices


def _stale_counter(is_no_trade: pd.DataFrame) -> pd.DataFrame:
    """Days since the last real trade, per asset. 0 on days the stock traded."""
    counter = np.zeros(is_no_trade.shape, dtype=np.int64)
    running = np.zeros(is_no_trade.shape[1], dtype=np.int64)
    values = is_no_trade.to_numpy()
    for row in range(values.shape[0]):
        running = np.where(values[row], running + 1, 0)
        counter[row] = running
    return pd.DataFrame(counter, index=is_no_trade.index, columns=is_no_trade.columns)


def make_split_summary(returns: pd.DataFrame) -> dict[str, SplitSummaryItem]:
    splits = {
        "split_i_train": ("2014-01-01", "2019-12-31"),
        "split_i_validation": ("2020-01-01", "2020-12-31"),
        "split_i_test": ("2021-01-01", "2024-12-31"),
        "split_ii_train": ("2014-01-01", "2020-12-31"),
        "split_ii_validation": ("2021-01-01", "2021-12-31"),
        "split_ii_test": ("2022-01-01", "2024-12-31"),
    }
    summary: dict[str, SplitSummaryItem] = {}
    date_index = pd.DatetimeIndex(returns.index)
    for name, (start, end) in splits.items():
        mask = (date_index >= pd.Timestamp(start)) & (date_index <= pd.Timestamp(end))
        frame = returns.loc[mask]
        summary[name] = {
            "start": start,
            "end": end,
            "rows": int(frame.shape[0]),
            "assets": int(frame.shape[1]),
        }
    return summary


def prepare_nse_data(
    *,
    input_path: Path = RAW_PRICES,
    output_dir: Path = PROCESSED_NSE_DIR,
    reports_dir: Path = REPORTS_DIR,
    coverage_threshold: float = 0.90,
    min_assets: int = 8,
) -> NSEPreparationReport:
    """Clean raw NSE prices, forward-fill no-trade days, produce return outputs."""
    output_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    prices = load_price_csv(input_path)
    if prices.empty:
        raise ValueError("raw NSE price file is empty")

    coverage_by_ticker = prices.notna().mean().to_dict()
    kept_columns = [ticker for ticker, cov in coverage_by_ticker.items() if cov >= coverage_threshold]
    dropped = sorted(set(prices.columns) - set(kept_columns))
    if len(kept_columns) < min_assets:
        raise ValueError(
            f"only {len(kept_columns)} NSE tickers meet the {coverage_threshold:.0%} coverage "
            f"threshold; need at least {min_assets}. Consider the JSE Top 40 fallback."
        )
    prices = prices[kept_columns]

    is_no_trade = prices.isna()
    prices_ffilled = prices.ffill().bfill()
    prices_ffilled = prices_ffilled.dropna(axis=1, how="any")
    is_no_trade = is_no_trade.loc[:, prices_ffilled.columns]

    returns = prices_ffilled.pct_change(fill_method=None).replace([np.inf, -np.inf], pd.NA).dropna()
    common_index = returns.index
    is_no_trade = is_no_trade.loc[common_index]
    prices_ffilled = prices_ffilled.loc[common_index]
    stale_counter = _stale_counter(is_no_trade)

    prices_path = output_dir / "prices.csv"
    returns_path = output_dir / "returns.csv"
    is_no_trade_path = output_dir / "is_no_trade.csv"
    stale_counter_path = output_dir / "stale_counter.csv"
    split_summary_path = output_dir / "split_summary.json"

    prices_ffilled.to_csv(prices_path)
    returns.to_csv(returns_path)
    is_no_trade.astype(int).to_csv(is_no_trade_path)
    stale_counter.to_csv(stale_counter_path)
    split_summary = make_split_summary(returns)
    split_summary_path.write_text(json.dumps(split_summary, indent=2), encoding="utf-8")

    kept_coverage = {ticker: float(coverage_by_ticker[ticker]) for ticker in returns.columns}
    min_coverage = float(min(kept_coverage.values())) if kept_coverage else 0.0
    coverage_threshold_met = (len(kept_coverage) >= min_assets) and (min_coverage >= coverage_threshold)

    report = NSEPreparationReport(
        input_path=str(input_path),
        prices_path=str(prices_path),
        returns_path=str(returns_path),
        is_no_trade_path=str(is_no_trade_path),
        stale_counter_path=str(stale_counter_path),
        split_summary_path=str(split_summary_path),
        rows=int(returns.shape[0]),
        assets=int(returns.shape[1]),
        dropped_tickers=dropped,
        min_coverage=min_coverage,
        coverage_by_ticker=kept_coverage,
        train_rows=int(split_summary["split_i_train"]["rows"]),
        validation_rows=int(split_summary["split_i_validation"]["rows"]),
        test_rows=int(split_summary["split_i_test"]["rows"]),
        coverage_threshold_met=coverage_threshold_met,
    )
    (reports_dir / "nse_preparation_report.json").write_text(
        json.dumps(asdict(report), indent=2),
        encoding="utf-8",
    )
    markdown = [
        "# NSE Preparation Report",
        "",
        f"- Input: `{input_path}`",
        f"- Processed prices: `{prices_path}`",
        f"- Processed returns: `{returns_path}`",
        f"- Is-no-trade flags: `{is_no_trade_path}`",
        f"- Stale-price counter: `{stale_counter_path}`",
        f"- Rows: {report.rows}",
        f"- Assets kept: {report.assets}",
        f"- Minimum coverage among kept assets: {min_coverage:.3f}",
        f"- Coverage threshold met (>= {coverage_threshold:.0%} on >= {min_assets} tickers): "
        f"**{'YES' if coverage_threshold_met else 'NO — trigger JSE fallback'}**",
        "",
        "## Dropped Tickers",
        "",
    ]
    markdown.extend([f"- `{t}`" for t in dropped] or ["None"])
    (reports_dir / "nse_preparation_report.md").write_text(
        "\n".join(markdown) + "\n",
        encoding="utf-8",
    )
    return report
