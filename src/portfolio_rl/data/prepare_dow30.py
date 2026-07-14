"""Clean and split Dow Jones 30 data."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TypedDict

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
RAW_PRICES = PROJECT_ROOT / "data" / "raw" / "dow30" / "dow30_prices.csv"
PROCESSED_DOW30_DIR = PROJECT_ROOT / "data" / "processed" / "dow30"
REPORTS_DIR = PROJECT_ROOT / "reports"


@dataclass
class PreparationReport:
    """Quality report for processed Dow Jones data."""

    input_path: str
    prices_path: str
    returns_path: str
    split_summary_path: str
    rows: int
    assets: int
    dropped_tickers: list[str]
    train_rows: int
    validation_rows: int
    test_rows: int


class SplitSummaryItem(TypedDict):
    start: str
    end: str
    rows: int
    assets: int


def load_price_csv(path: Path = RAW_PRICES) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"raw price file not found: {path}")
    prices = pd.read_csv(path, parse_dates=["date"], index_col="date")
    prices = prices.sort_index()
    prices = prices.apply(pd.to_numeric, errors="coerce")
    prices = prices.loc[:, ~prices.columns.duplicated()]
    return prices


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


def prepare_dow30_data(
    *,
    input_path: Path = RAW_PRICES,
    output_dir: Path = PROCESSED_DOW30_DIR,
    reports_dir: Path = REPORTS_DIR,
    max_missing_fraction: float = 0.10,
    min_assets: int = 8,
) -> PreparationReport:
    """Clean raw prices, compute simple returns, and write split metadata."""
    output_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    prices = load_price_csv(input_path)
    if prices.empty:
        raise ValueError("raw price file is empty")
    missing_fraction = prices.isna().mean()
    keep_columns = missing_fraction[missing_fraction <= max_missing_fraction].index.tolist()
    dropped = sorted(set(prices.columns) - set(keep_columns))
    prices = prices[keep_columns].ffill().bfill()
    prices = prices.dropna(axis=1, how="any")
    if prices.shape[1] < min_assets:
        raise ValueError(f"only {prices.shape[1]} assets remain after cleaning; need at least {min_assets}")

    returns = prices.pct_change(fill_method=None).replace([float("inf"), float("-inf")], pd.NA).dropna()
    returns = returns.dropna(axis=1, how="any")
    prices = prices.loc[returns.index.min() :, returns.columns]

    prices_path = output_dir / "prices.csv"
    returns_path = output_dir / "returns.csv"
    split_summary_path = output_dir / "split_summary.json"
    prices.to_csv(prices_path)
    returns.to_csv(returns_path)
    split_summary = make_split_summary(returns)
    split_summary_path.write_text(json.dumps(split_summary, indent=2), encoding="utf-8")

    report = PreparationReport(
        input_path=str(input_path),
        prices_path=str(prices_path),
        returns_path=str(returns_path),
        split_summary_path=str(split_summary_path),
        rows=int(returns.shape[0]),
        assets=int(returns.shape[1]),
        dropped_tickers=dropped,
        train_rows=int(split_summary["split_i_train"]["rows"]),
        validation_rows=int(split_summary["split_i_validation"]["rows"]),
        test_rows=int(split_summary["split_i_test"]["rows"]),
    )
    (reports_dir / "dow30_preparation_report.json").write_text(
        json.dumps(asdict(report), indent=2),
        encoding="utf-8",
    )
    markdown = [
        "# Dow Jones 30 Preparation Report",
        "",
        f"- Input: `{input_path}`",
        f"- Processed prices: `{prices_path}`",
        f"- Processed returns: `{returns_path}`",
        f"- Rows: {returns.shape[0]}",
        f"- Assets: {returns.shape[1]}",
        "",
        "## Dropped Tickers",
        "",
    ]
    markdown.extend([f"- `{ticker}`" for ticker in dropped] or ["None"])
    (reports_dir / "dow30_preparation_report.md").write_text(
        "\n".join(markdown) + "\n",
        encoding="utf-8",
    )
    return report
