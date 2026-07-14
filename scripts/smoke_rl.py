"""Run short CPU smoke training for RL agents."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

from portfolio_rl.agents.rl import run_rl_smoke

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / "configs" / "smoke_rl.yaml"
RETURNS_PATH = PROJECT_ROOT / "data" / "processed" / "dow30" / "returns.csv"
RESULTS_DIR = PROJECT_ROOT / "results"
REPORTS_DIR = PROJECT_ROOT / "reports"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG_PATH)
    parser.add_argument("--returns-path", type=Path, default=RETURNS_PATH)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.returns_path.exists():
        raise FileNotFoundError(f"processed returns not found: {args.returns_path}")
    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    returns = pd.read_csv(args.returns_path, parse_dates=["date"], index_col="date").sort_index()
    returns = returns.iloc[: int(config["max_rows"]), : int(config["max_assets"])]

    rows: list[dict[str, float | str]] = []
    for agent in config["agents"]:
        result = run_rl_smoke(
            agent,
            returns,
            lookback=int(config["lookback"]),
            cost_rate=float(config["cost_rate"]),
            timesteps=int(config["timesteps"]),
            seed=int(config["seed"]),
        )
        row: dict[str, float | str] = {
            "agent": result.agent,
            "timesteps": result.timesteps,
            "reward_sum": result.reward_sum,
        }
        row.update(result.metrics)
        rows.append(row)
        print(f"{result.agent}: reward_sum={result.reward_sum:.4f}, sharpe={result.metrics['sharpe']:.4f}")

    output = pd.DataFrame(rows)
    output_path = RESULTS_DIR / "rl_smoke_results.csv"
    output.to_csv(output_path, index=False)
    report_path = REPORTS_DIR / "rl_smoke_summary.md"
    report_path.write_text(
        "\n".join(
            [
                "# RL Smoke Summary",
                "",
                f"- Config: `{args.config}`",
                f"- Returns: `{args.returns_path}`",
                f"- Rows used: {returns.shape[0]}",
                f"- Assets used: {returns.shape[1]}",
                f"- Results: `{output_path}`",
                "",
                "## Config",
                "",
                "```yaml",
                yaml.safe_dump(config, sort_keys=False).strip(),
                "```",
                "",
                "## Results",
                "",
                output.to_markdown(index=False),
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(f"Wrote RL smoke results -> {output_path}")


if __name__ == "__main__":
    main()
