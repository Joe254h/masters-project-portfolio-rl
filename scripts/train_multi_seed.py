"""Train the RL agents on one market across multiple seeds.

Produces two artifacts:

- ``results/train_<market>_per_seed.csv`` — every (agent, seed) row.
- ``results/train_<market>_aggregated.csv`` — IQM Sharpe + bootstrap 95% CI.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

from portfolio_rl.agents.training import restrict_returns, train_multi_seed
from portfolio_rl.evaluation import aggregate_across_seeds

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / "configs" / "train.yaml"
RESULTS_DIR = PROJECT_ROOT / "results"
REPORTS_DIR = PROJECT_ROOT / "reports"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG_PATH)
    parser.add_argument(
        "--returns-path",
        type=Path,
        default=PROJECT_ROOT / "data" / "processed" / "dow30" / "returns.csv",
    )
    parser.add_argument("--market", default="dow30")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.returns_path.exists():
        raise FileNotFoundError(f"processed returns not found: {args.returns_path}")
    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    returns = pd.read_csv(args.returns_path, parse_dates=["date"], index_col="date").sort_index()
    returns = restrict_returns(
        returns,
        max_assets=config.get("max_assets"),
        max_rows=config.get("max_rows"),
    )

    per_seed = train_multi_seed(
        returns,
        market=args.market,
        agents=list(config["agents"]),
        seeds=list(config["seeds"]),
        cost_rate=float(config["cost_rate"]),
        reward_mode=str(config["reward_mode"]),
        timesteps=int(config["timesteps"]),
        lookback=int(config["lookback"]),
    )
    per_seed_path = RESULTS_DIR / f"train_{args.market}_per_seed.csv"
    per_seed.to_csv(per_seed_path, index=False)

    aggregated = aggregate_across_seeds(per_seed, metric="sharpe", group_by=("agent",))
    aggregated_path = RESULTS_DIR / f"train_{args.market}_aggregated.csv"
    aggregated.to_csv(aggregated_path, index=False)

    report_path = REPORTS_DIR / f"train_{args.market}_summary.md"
    report_path.write_text(
        "\n".join(
            [
                f"# Multi-Seed Training Summary ({args.market})",
                "",
                f"- Config: `{args.config}`",
                f"- Returns: `{args.returns_path}`",
                f"- Rows used: {returns.shape[0]}",
                f"- Assets used: {returns.shape[1]}",
                f"- Seeds: {config['seeds']}",
                f"- Timesteps per run: {config['timesteps']}",
                f"- Per-seed table: `{per_seed_path}`",
                f"- Aggregated table: `{aggregated_path}`",
                "",
                "## IQM Sharpe (95% bootstrap CI over seeds)",
                "",
                aggregated.to_markdown(index=False),
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(f"Wrote per-seed -> {per_seed_path}")
    print(f"Wrote aggregated -> {aggregated_path}")
    print(aggregated[["agent", "n_runs", "iqm_sharpe", "iqm_sharpe_low", "iqm_sharpe_high"]].to_string(index=False))


if __name__ == "__main__":
    main()
