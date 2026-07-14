"""Nairobi Securities Exchange price downloader.

Uses Yahoo Finance's ``.NR`` suffix for NSE-listed equities as the automated
primary source. The exchange's official daily bulletins remain the authoritative
source and should be scraped during Month 3 for the archived thesis dataset;
this downloader gives an early, reproducible pull for pipeline development.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

from portfolio_rl.data.download_dow30 import extract_adjusted_close
from portfolio_rl.data.universes import NSE_MANIFEST, nse_tickers

PROJECT_ROOT = Path(__file__).resolve().parents[3]
RAW_NSE_DIR = PROJECT_ROOT / "data" / "raw" / "nse"
REPORTS_DIR = PROJECT_ROOT / "reports"

NSE_YAHOO_SUFFIX = ".NR"


@dataclass
class NSEDownloadReport:
    """Coverage report for an NSE download."""

    start: str
    end: str
    requested_tickers: list[str]
    downloaded_tickers: list[str]
    missing_tickers: list[str]
    coverage_by_ticker: dict[str, float]
    trading_day_estimate: int
    rows: int
    output_path: str


def _yahoo_symbol(ticker: str) -> str:
    upper = ticker.upper()
    if "." in upper:
        return upper
    return f"{upper}{NSE_YAHOO_SUFFIX}"


def _canonical_name(symbol: str) -> str:
    return symbol.upper().split(".")[0]


def _download_one(symbol: str, *, start: str, end: str, auto_adjust: bool) -> pd.Series | None:
    for attempt in range(3):
        try:
            raw = yf.download(
                tickers=symbol,
                start=start,
                end=end,
                auto_adjust=auto_adjust,
                progress=False,
                threads=False,
                group_by="column",
                timeout=30,
            )
            close = extract_adjusted_close(raw)
            if close.empty:
                raise ValueError("empty close series")
            series = close.iloc[:, 0].rename(_canonical_name(symbol)).dropna()
            if not series.empty:
                return series
        except Exception as exc:  # pragma: no cover - network-dependent
            if attempt == 2:
                print(f"Failed {symbol}: {exc}")
            else:
                time.sleep(1.5 * (attempt + 1))
    return None


def download_nse_prices(
    *,
    start: str = "2014-01-01",
    end: str = "2024-12-31",
    manifest_path: Path = NSE_MANIFEST,
    output_dir: Path = RAW_NSE_DIR,
    reports_dir: Path = REPORTS_DIR,
    auto_adjust: bool = True,
) -> NSEDownloadReport:
    """Download NSE prices via Yahoo Finance (.NR) and write a coverage report."""
    tickers = nse_tickers(manifest_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    series_by_ticker: list[pd.Series] = []
    downloaded: list[str] = []
    missing: list[str] = []
    for ticker in tickers:
        symbol = _yahoo_symbol(ticker)
        series = _download_one(symbol, start=start, end=end, auto_adjust=auto_adjust)
        if series is None:
            missing.append(ticker.upper())
            continue
        series.name = ticker.upper()
        series_by_ticker.append(series)
        downloaded.append(ticker.upper())

    if series_by_ticker:
        prices = pd.concat(series_by_ticker, axis=1).sort_index()
    else:
        prices = pd.DataFrame()
    prices = prices.replace([np.inf, -np.inf], pd.NA).dropna(axis=1, how="all")
    prices.index.name = "date"
    prices = prices.loc[:, ~prices.columns.duplicated()]

    trading_day_estimate = int(prices.shape[0]) if not prices.empty else 0
    coverage_by_ticker: dict[str, float] = {}
    if not prices.empty and trading_day_estimate > 0:
        for column in prices.columns:
            coverage_by_ticker[str(column)] = float(prices[column].notna().mean())

    output_path = output_dir / "nse_prices.csv"
    prices.to_csv(output_path)

    report = NSEDownloadReport(
        start=start,
        end=end,
        requested_tickers=[t.upper() for t in tickers],
        downloaded_tickers=downloaded,
        missing_tickers=missing,
        coverage_by_ticker=coverage_by_ticker,
        trading_day_estimate=trading_day_estimate,
        rows=int(prices.shape[0]),
        output_path=str(output_path),
    )
    (reports_dir / "nse_download_report.json").write_text(
        json.dumps(asdict(report), indent=2),
        encoding="utf-8",
    )

    markdown = [
        "# Nairobi Securities Exchange Download Report",
        "",
        f"- Date range: `{start}` to `{end}`",
        f"- Requested tickers: {len(report.requested_tickers)}",
        f"- Downloaded tickers: {len(report.downloaded_tickers)}",
        f"- Rows: {report.rows}",
        f"- Trading-day estimate: {report.trading_day_estimate}",
        f"- Output: `{output_path}`",
        "",
        "## Coverage By Ticker",
        "",
        "| ticker | non-missing fraction |",
        "|:-------|---------------------:|",
    ]
    for ticker, coverage in sorted(coverage_by_ticker.items()):
        markdown.append(f"| {ticker} | {coverage:.3f} |")
    markdown += ["", "## Missing Tickers", ""]
    markdown.extend([f"- `{ticker}`" for ticker in missing] or ["None"])
    (reports_dir / "nse_download_report.md").write_text("\n".join(markdown) + "\n", encoding="utf-8")
    return report
