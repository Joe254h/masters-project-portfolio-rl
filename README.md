# Model-Free Deep Reinforcement Learning for Portfolio Allocation

Runnable MVP for the first two months of the master's project: project setup,
Dow Jones 30 data, a portfolio allocation environment, classical portfolio
baselines, Nairobi Securities Exchange collection scaffolding, and short
CPU-friendly reinforcement-learning smoke runs.

The copied proposal is kept as `proposal.pdf`.

## Quick Start

```bash
make setup
make test
make download-dow30
make prepare-dow30
make run-baselines
make smoke-rl
```

The project pins Python 3.11 through `uv` because the host system Python is
newer than many reinforcement-learning libraries currently support.

## Layout

- `src/portfolio_rl/`: package source code.
- `configs/`: experiment defaults and smoke-run settings.
- `scripts/`: command-line entry points used by the Makefile.
- `tests/`: pytest coverage for environment, data, baselines, and scripts.
- `data/manifests/`: tracked market-universe manifests.
- `data/raw/`, `data/processed/`, `results/`, `models/`, `reports/`: generated
  artifacts, ignored by Git except placeholder files.

## Current Scope

This MVP is intentionally small and reproducible. It verifies the pipeline with
short CPU runs. Full multi-seed sweeps, GPU training, and final thesis figures
belong to the next phase after this pipeline is stable.

