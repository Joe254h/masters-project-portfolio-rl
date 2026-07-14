"""Dow Jones 30 price downloader."""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

from portfolio_rl.data.universes import DOW30_MANIFEST, dow30_tickers

PROJECT_ROOT = Path(__file__).resolve().parents[3]
RAW_DOW30_DIR = PROJECT_ROOT / "data" / "raw" / "dow30"
REPORTS_DIR = PROJECT_ROOT / "reports"


@dataclass
class DownloadReport:
    """Quality report for a Dow Jones download."""

    start: str
    end: str
    requested_tickers: list[str]
    downloaded_tickers: list[str]
    missing_tickers: list[str]
    rows: int
    output_path: str


def extract_adjusted_close(data: pd.DataFrame) -> pd.DataFrame:
    """Extract adjusted-close-like prices from yfinance output."""
    if data.empty:
        return pd.DataFrame()

    if isinstance(data.columns, pd.MultiIndex):
        for field in ("Adj Close", "Close"):
            if field in data.columns.get_level_values(0):
                close = data[field]
                break
            if field in data.columns.get_level_values(-1):
                close = data.xs(field, axis=1, level=-1)
                break
        else:
            raise ValueError("could not find Adj Close or Close in yfinance output")
    else:
        field = "Adj Close" if "Adj Close" in data.columns else "Close"
        if field not in data.columns:
            raise ValueError("could not find Adj Close or Close in yfinance output")
        close = data[[field]].copy()
        close.columns = ["price"]

    close = close.copy()
    close.index = pd.to_datetime(close.index)
    close = close.sort_index()
    close = close.loc[:, ~close.columns.duplicated()]
    close = close.dropna(axis=1, how="all")
    close.columns = [str(col).upper() for col in close.columns]
    close.index.name = "date"
    return close


def _download_yfinance(tickers: list[str] | str, *, start: str, end: str, auto_adjust: bool) -> pd.DataFrame:
    return yf.download(
        tickers=tickers,
        start=start,
        end=end,
        auto_adjust=auto_adjust,
        progress=False,
        threads=False,
        group_by="column",
        timeout=30,
    )


def _download_one_ticker(ticker: str, *, start: str, end: str, auto_adjust: bool) -> pd.Series | None:
    for attempt in range(3):
        try:
            raw = _download_yfinance(ticker, start=start, end=end, auto_adjust=auto_adjust)
            close = extract_adjusted_close(raw)
            if close.empty:
                raise ValueError("empty close series")
            series = close.iloc[:, 0].rename(ticker.upper()).dropna()
            if not series.empty:
                return series
        except Exception as exc:  # pragma: no cover - network behavior is external
            if attempt == 2:
                print(f"Failed {ticker}: {exc}")
            else:
                time.sleep(1.5 * (attempt + 1))
    return None


def download_dow30_prices(
    *,
    start: str = "2014-01-01",
    end: str = "2024-12-31",
    manifest_path: Path = DOW30_MANIFEST,
    output_dir: Path = RAW_DOW30_DIR,
    reports_dir: Path = REPORTS_DIR,
    auto_adjust: bool = True,
) -> DownloadReport:
    """Download Dow Jones prices and write CSV plus quality reports."""
    tickers = dow30_tickers(manifest_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    try:
        raw = _download_yfinance(tickers, start=start, end=end, auto_adjust=auto_adjust)
        prices = extract_adjusted_close(raw)
    except Exception as exc:  # pragma: no cover - network behavior is external
        print(f"Batch download failed, falling back to sequential download: {exc}")
        prices = pd.DataFrame()

    requested = [ticker.upper() for ticker in tickers]
    prices = prices.dropna(axis=1, how="all")
    downloaded = [ticker.upper() for ticker in prices.columns]
    if len(downloaded) < max(5, len(requested) // 2):
        print("Batch download returned too few tickers; retrying missing tickers sequentially.")
        series_by_ticker = [prices[column].rename(str(column).upper()) for column in prices.columns]
        for ticker in requested:
            if ticker in downloaded:
                continue
            series = _download_one_ticker(ticker, start=start, end=end, auto_adjust=auto_adjust)
            if series is not None:
                series_by_ticker.append(series)
                downloaded.append(ticker)
        prices = pd.concat(series_by_ticker, axis=1).sort_index() if series_by_ticker else pd.DataFrame()
        prices = prices.replace([np.inf, -np.inf], pd.NA).dropna(axis=1, how="all")
        prices.index.name = "date"
        prices.columns = [str(col).upper() for col in prices.columns]
        prices = prices.loc[:, ~prices.columns.duplicated()]

    missing = sorted(set(requested) - set(downloaded))

    output_path = output_dir / "dow30_prices.csv"
    prices.to_csv(output_path)

    report = DownloadReport(
        start=start,
        end=end,
        requested_tickers=requested,
        downloaded_tickers=downloaded,
        missing_tickers=missing,
        rows=int(prices.shape[0]),
        output_path=str(output_path),
    )
    (reports_dir / "dow30_download_report.json").write_text(
        json.dumps(asdict(report), indent=2),
        encoding="utf-8",
    )
    markdown = [
        "# Dow Jones 30 Download Report",
        "",
        f"- Date range: `{start}` to `{end}`",
        f"- Requested tickers: {len(requested)}",
        f"- Downloaded tickers: {len(downloaded)}",
        f"- Rows: {prices.shape[0]}",
        f"- Output: `{output_path}`",
        "",
        "## Missing Tickers",
        "",
    ]
    markdown.extend([f"- `{ticker}`" for ticker in missing] or ["None"])
    (reports_dir / "dow30_download_report.md").write_text("\n".join(markdown) + "\n", encoding="utf-8")
    return report
