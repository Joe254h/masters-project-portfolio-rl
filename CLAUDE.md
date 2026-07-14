# Claude Code Notes

Codex created this repository scaffold for the Month 1-2 runnable MVP. Please
coordinate through Git and keep generated artifacts out of tracked files.

Primary interfaces to preserve:

- `portfolio_rl.envs.PortfolioEnv`
- `portfolio_rl.agents.BaseAgent`
- `portfolio_rl.agents.baselines`
- `portfolio_rl.agents.rl`
- `portfolio_rl.data.download_dow30`
- `portfolio_rl.evaluation.metrics`

When improving the project, prefer incremental commits and update tests for
behavior changes. The current implementation targets short CPU smoke runs, not
the full multi-seed thesis sweep.

