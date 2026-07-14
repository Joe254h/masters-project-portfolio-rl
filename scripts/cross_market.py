"""Cross-market comparison of baselines + RL agents on Dow30 and NSE.

This is the Month 5 headline table: one row per (agent, market), pooled across
seeds with IQM Sharpe and a 95% bootstrap CI.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

from portfolio_rl.agents.training import evaluate_baselines, restrict_returns, train_multi_seed
from portfolio_rl.evaluation import aggregate_across_seeds

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / "configs" / "cross_market.yaml"
RESULTS_DIR = PROJECT_ROOT / "results"
REPORTS_DIR = PROJECT_ROOT / "reports"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG_PATH)
    parser.add_argument("--skip-missing", action="store_true", help="Skip markets whose returns CSV is missing.")
    return parser.parse_args()


def _load_returns(returns_path: Path) -> pd.DataFrame:
    return pd.read_csv(returns_path, parse_dates=["date"], index_col="date").sort_index()


def main() -> None:
    args = parse_args()
    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    all_rows: list[pd.DataFrame] = []
    seeds = list(config["seeds"])
    agents = list(config["agents"])
    reward_mode = str(config["reward_mode"])
    timesteps = int(config["timesteps"])
    lookback = int(config["lookback"])

    for market, market_cfg in config["markets"].items():
        returns_path = PROJECT_ROOT / market_cfg["returns_path"]
        if not returns_path.exists():
            if args.skip_missing:
                print(f"[skip] {market}: {returns_path} not found")
                continue
            raise FileNotFoundError(f"{market} returns not found: {returns_path}")

        returns = _load_returns(returns_path)
        returns = restrict_returns(
            returns,
            max_assets=market_cfg.get("max_assets"),
            max_rows=market_cfg.get("max_rows"),
        )
        cost_rate = float(market_cfg["cost_rate"])

        baseline_rows = evaluate_baselines(
            returns,
            market=market,
            cost_rate=cost_rate,
            lookback=lookback,
        )
        all_rows.append(baseline_rows)

        rl_rows = train_multi_seed(
            returns,
            market=market,
            agents=agents,
            seeds=seeds,
            cost_rate=cost_rate,
            reward_mode=reward_mode,
            timesteps=timesteps,
            lookback=lookback,
        )
        all_rows.append(rl_rows)

    if not all_rows:
        raise RuntimeError("no market produced results; check --skip-missing and configs")

    combined = pd.concat(all_rows, ignore_index=True)
    per_run_path = RESULTS_DIR / "cross_market_per_run.csv"
    combined.to_csv(per_run_path, index=False)

    aggregated = aggregate_across_seeds(combined, metric="sharpe", group_by=("agent", "market"))
    aggregated_path = RESULTS_DIR / "cross_market_aggregated.csv"
    aggregated.to_csv(aggregated_path, index=False)

    report_path = REPORTS_DIR / "cross_market_summary.md"
    report_path.write_text(
        "\n".join(
            [
                "# Cross-Market Summary",
                "",
                f"- Config: `{args.config}`",
                f"- Seeds: {seeds}",
                f"- Timesteps per run: {timesteps}",
                f"- Reward mode: {reward_mode}",
                f"- Per-run table: `{per_run_path}`",
                f"- Aggregated table: `{aggregated_path}`",
                "",
                "## IQM Sharpe by (agent, market)",
                "",
                aggregated.to_markdown(index=False),
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(f"Wrote per-run -> {per_run_path}")
    print(f"Wrote aggregated -> {aggregated_path}")
    print(aggregated[["agent", "market", "n_runs", "iqm_sharpe", "iqm_sharpe_low", "iqm_sharpe_high"]].to_string(index=False))


if __name__ == "__main__":
    main()
