"""Download raw NSE Kenya prices via Yahoo Finance (.NR)."""

from __future__ import annotations

import argparse

from portfolio_rl.data.download_nse import download_nse_prices


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default="2014-01-01")
    parser.add_argument("--end", default="2024-12-31")
    parser.add_argument("--no-auto-adjust", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = download_nse_prices(
        start=args.start,
        end=args.end,
        auto_adjust=not args.no_auto_adjust,
    )
    print(
        f"Downloaded {len(report.downloaded_tickers)} NSE tickers, "
        f"{report.rows} rows -> {report.output_path}"
    )
    if report.missing_tickers:
        print("Missing NSE tickers:", ", ".join(report.missing_tickers))


if __name__ == "__main__":
    main()
