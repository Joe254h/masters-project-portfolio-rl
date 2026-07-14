"""Prepare processed Dow Jones 30 returns."""

from __future__ import annotations

import argparse

from portfolio_rl.data.prepare_dow30 import prepare_dow30_data


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-missing-fraction", type=float, default=0.10)
    parser.add_argument("--min-assets", type=int, default=8)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = prepare_dow30_data(
        max_missing_fraction=args.max_missing_fraction,
        min_assets=args.min_assets,
    )
    print(
        f"Prepared {report.assets} assets, {report.rows} return rows -> "
        f"{report.returns_path}"
    )
    if report.dropped_tickers:
        print("Dropped tickers:", ", ".join(report.dropped_tickers))


if __name__ == "__main__":
    main()

