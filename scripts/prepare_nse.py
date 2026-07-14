"""Prepare processed NSE returns with no-trade-day treatment."""

from __future__ import annotations

import argparse

from portfolio_rl.data.prepare_nse import prepare_nse_data


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--coverage-threshold", type=float, default=0.90)
    parser.add_argument("--min-assets", type=int, default=8)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = prepare_nse_data(
        coverage_threshold=args.coverage_threshold,
        min_assets=args.min_assets,
    )
    print(
        f"Prepared {report.assets} NSE assets, {report.rows} return rows -> "
        f"{report.returns_path}"
    )
    print(f"Coverage threshold met: {report.coverage_threshold_met}")
    if report.dropped_tickers:
        print("Dropped NSE tickers:", ", ".join(report.dropped_tickers))


if __name__ == "__main__":
    main()
