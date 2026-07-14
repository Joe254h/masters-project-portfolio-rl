"""Run classical baselines on processed Dow Jones returns."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from portfolio_rl.agents.baselines import build_default_baselines
from portfolio_rl.evaluation import run_agent_backtest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RETURNS_PATH = PROJECT_ROOT / "data" / "processed" / "dow30" / "returns.csv"
RESULTS_DIR = PROJECT_ROOT / "results"
REPORTS_DIR = PROJECT_ROOT / "reports"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--returns-path", type=Path, default=RETURNS_PATH)
    parser.add_argument("--lookback", type=int, default=60)
    parser.add_argument("--cost-rate", type=float, default=0.001)
    parser.add_argument("--max-assets", type=int, default=8)
    parser.add_argument("--max-rows", type=int, default=750)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.returns_path.exists():
        raise FileNotFoundError(f"processed returns not found: {args.returns_path}")
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    returns = pd.read_csv(args.returns_path, parse_dates=["date"], index_col="date").sort_index()
    returns = returns.iloc[: args.max_rows, : args.max_assets]
    agents = build_default_baselines(rolling_window=args.lookback)

    rows: list[dict[str, float | str]] = []
    for agent in agents:
        result = run_agent_backtest(agent, returns, lookback=args.lookback, cost_rate=args.cost_rate)
        row: dict[str, float | str] = {"agent": result.agent_name}
        row.update(result.metrics)
        rows.append(row)

    metrics = pd.DataFrame(rows).sort_values("sharpe", ascending=False)
    output_path = RESULTS_DIR / "baseline_results.csv"
    metrics.to_csv(output_path, index=False)

    report_path = REPORTS_DIR / "baseline_run_summary.md"
    report_path.write_text(
        "\n".join(
            [
                "# Baseline Run Summary",
                "",
                f"- Returns: `{args.returns_path}`",
                f"- Rows used: {returns.shape[0]}",
                f"- Assets used: {returns.shape[1]}",
                f"- Lookback: {args.lookback}",
                f"- Cost rate: {args.cost_rate}",
                f"- Results: `{output_path}`",
                "",
                "## Ranked Metrics",
                "",
                metrics.to_markdown(index=False),
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(f"Wrote baseline results -> {output_path}")
    print(metrics[["agent", "sharpe", "cumulative_return", "max_drawdown", "avg_turnover"]].to_string(index=False))


if __name__ == "__main__":
    main()

