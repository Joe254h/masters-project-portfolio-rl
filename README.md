# Model-Free Deep Reinforcement Learning for Portfolio Allocation

A cross-market benchmark of eight model-free deep RL agents on the **Dow Jones 30**
and the **Nairobi Securities Exchange (NSE)**, following the thesis proposal in
[`proposal.pdf`](proposal.pdf).

**Repository:** https://github.com/Joe254h/masters-project-portfolio-rl

## What this project answers

1. **RQ1 (U.S. benchmark):** Do NAF, REINFORCE, DDPG, TD3, A2C, SAC, TRPO, and
   PPO beat the six classical baselines (Uniform, Buy-and-Hold, 1/N rebalanced,
   Minimum-Variance with Ledoit–Wolf shrinkage, Equal-Risk-Contribution,
   Markowitz mean–variance) on the Dow 30 over 2014–2024?
2. **RQ2 (Cross-market transfer):** Do the same conclusions hold on the NSE
   Kenya, where liquidity is thinner, costs are ~10× higher, and Safaricom
   alone drives 40–50% of market capitalisation?
3. **RQ3 (Cost and concentration sensitivity):** Which agents survive when the
   trading cost regime changes?

## Repository layout

```
project/
├── configs/                       # experiment YAMLs
│   ├── default.yaml               # global project defaults
│   ├── smoke_rl.yaml              # 64-step CPU smoke run
│   ├── train.yaml                 # multi-seed training on one market
│   └── cross_market.yaml          # Dow30 + NSE side-by-side
├── data/
│   ├── manifests/                 # tracked market-universe manifests
│   ├── raw/                       # generated raw price CSVs (git-ignored)
│   └── processed/                 # generated returns + splits (git-ignored)
├── reports/                       # generated markdown/JSON reports
├── results/                       # generated CSV result tables
├── scripts/                       # CLI entry points invoked by the Makefile
├── src/portfolio_rl/
│   ├── agents/                    # baselines, RL wrappers, training loop
│   ├── data/                      # Dow30 + NSE downloaders and preparation
│   ├── envs/                      # PortfolioEnv (Gymnasium)
│   ├── evaluation/                # backtester, metrics, IQM + bootstrap
│   └── utils/                     # simplex projection, softmax, etc.
├── tests/
├── Makefile
├── pyproject.toml
├── proposal.pdf
└── README.md
```

## Setup (once)

The project pins **Python 3.11** via [`uv`](https://github.com/astral-sh/uv)
because several RL libraries lag the newest Python. On a fresh clone:

```bash
cd project/
make setup
make test          # sanity check: all 17 tests should pass
```

`make setup` creates `.venv/`, installs a CPU-only PyTorch wheel, and
installs the package with dev extras. Re-run it any time `pyproject.toml`
changes.

## The full pipeline, by proposal month

Each block is one Make target. Every target writes both a machine-readable
CSV/JSON under `results/` (or `data/processed/`) and a Markdown report under
`reports/`.

### Month 1 — Dow 30 pipeline + NSE scaffold

```bash
make download-dow30    # yfinance -> data/raw/dow30/dow30_prices.csv
make prepare-dow30     # clean, compute returns, produce train/val/test splits
make run-baselines     # backtest the six classical baselines
make nse-stub          # write reports/nse_collection_status.md
```

Expected outputs after this stage:

- `data/processed/dow30/returns.csv` (~2 766 rows × 29 assets from 2014-01-01
  to 2024-12-31, one Dow constituent — UTX / United Technologies — is
  correctly missing because it merged into RTX in 2020).
- `reports/dow30_download_report.md` + `reports/dow30_preparation_report.md`.
- `results/baseline_results.csv` — ranked Sharpe on the six classical agents.
- `reports/nse_collection_status.md` — a checklist for the manual NSE audit.

### Month 2 — Reinforcement-learning smoke run

```bash
make smoke-rl
```

- Trains all eight RL agents for **64 timesteps each** on a 5-asset, 320-row
  slice of the Dow. Its purpose is to verify that the interface, environment
  accounting, and reward pipeline are correct end-to-end. Do not read the
  Sharpe numbers as thesis results — they are noise at this budget.
- Config lives in [`configs/smoke_rl.yaml`](configs/smoke_rl.yaml).
- Output: `results/rl_smoke_results.csv`, `reports/rl_smoke_summary.md`.

### Month 3 — NSE Kenya pipeline

```bash
make download-nse      # yfinance .NR suffix -> data/raw/nse/nse_prices.csv
make prepare-nse       # forward-fill no-trade days, produce is_no_trade + stale counter
```

- The downloader uses Yahoo Finance with the `.NR` Nairobi suffix (e.g.
  `SCOM.NR`, `EQTY.NR`, `KCB.NR`). Coverage per ticker is reported.
- The preparation stage forward-fills no-trade days *and* writes:
  - `data/processed/nse/returns.csv`
  - `data/processed/nse/is_no_trade.csv` (per-asset binary flag)
  - `data/processed/nse/stale_counter.csv` (per-asset days since last real trade)
- `reports/nse_preparation_report.md` states whether the ≥ 8 assets ≥ 90%
  coverage gate is met. If not, trigger the **JSE Top 40 fallback** documented
  in the proposal.

### Month 4 — Multi-seed training

```bash
make train-dow30       # runs the eight RL agents x 5 seeds on Dow 30
make train-nse         # same, on NSE (requires Month 3 to have succeeded)
```

- Config: [`configs/train.yaml`](configs/train.yaml).
  - `seeds: [42, 43, 44, 45, 46]` — five seeds by default.
  - `timesteps: 5000` per run — bounded for CPU; scale up to
    500 000–1 000 000 for the GPU sweep specified in the proposal.
- Outputs, per market:
  - `results/train_<market>_per_seed.csv` — one row per (agent, seed).
  - `results/train_<market>_aggregated.csv` — IQM Sharpe + 95% bootstrap CI
    per agent, following Agarwal et al. (2021, NeurIPS).
  - `reports/train_<market>_summary.md`.

### Month 5 — Cross-market comparison

```bash
make cross-market
```

- Config: [`configs/cross_market.yaml`](configs/cross_market.yaml).
- Runs baselines + selected RL agents on both markets with matched protocol,
  differing only in the cost regime (Dow: 10 bp, NSE: 50 bp).
- `--skip-missing` is passed by default so the target works even before the
  NSE data is available.
- Outputs: `results/cross_market_per_run.csv`,
  `results/cross_market_aggregated.csv`, `reports/cross_market_summary.md`.

### Month 6 — Writing and defense

- Take the generated tables from `results/` and figures from your own
  notebooks into the thesis document.
- The repository is designed so that `make cross-market` reproduces every
  headline number from raw data with one command.

## Command cheat sheet

| Stage                             | Command                | Reads                                          | Writes                                                          |
| --------------------------------- | ---------------------- | ---------------------------------------------- | --------------------------------------------------------------- |
| Environment setup                 | `make setup`           | `pyproject.toml`                               | `.venv/`                                                        |
| Run all tests                     | `make test`            | `tests/`                                       | pytest output                                                   |
| Lint + type-check                 | `make lint`            | `src/`, `scripts/`, `tests/`                   | ruff + mypy output                                              |
| Download Dow 30                   | `make download-dow30`  | `data/manifests/dow30_2014.csv`, Yahoo Finance | `data/raw/dow30/`, `reports/dow30_download_report.md`           |
| Prepare Dow 30                    | `make prepare-dow30`   | `data/raw/dow30/dow30_prices.csv`              | `data/processed/dow30/`, `reports/dow30_preparation_report.md`  |
| Baselines on Dow 30               | `make run-baselines`   | `data/processed/dow30/returns.csv`             | `results/baseline_results.csv`, `reports/baseline_run_summary.md` |
| RL smoke run                      | `make smoke-rl`        | `configs/smoke_rl.yaml`                        | `results/rl_smoke_results.csv`, `reports/rl_smoke_summary.md`   |
| NSE collection status             | `make nse-stub`        | manifest                                       | `reports/nse_collection_status.md`                              |
| Download NSE                      | `make download-nse`    | `data/manifests/nse_candidate_basket.csv`      | `data/raw/nse/`, `reports/nse_download_report.md`               |
| Prepare NSE                       | `make prepare-nse`     | `data/raw/nse/nse_prices.csv`                  | `data/processed/nse/`, `reports/nse_preparation_report.md`      |
| Multi-seed training (Dow 30)      | `make train-dow30`     | `data/processed/dow30/returns.csv`             | `results/train_dow30_*.csv`, `reports/train_dow30_summary.md`   |
| Multi-seed training (NSE)         | `make train-nse`       | `data/processed/nse/returns.csv`               | `results/train_nse_*.csv`, `reports/train_nse_summary.md`       |
| Cross-market comparison           | `make cross-market`    | both processed markets                         | `results/cross_market_*.csv`, `reports/cross_market_summary.md` |

## Configuration reference

- **`configs/default.yaml`** — global defaults (lookback, cost, splits, seed).
- **`configs/smoke_rl.yaml`** — short CPU run for correctness testing.
- **`configs/train.yaml`** — multi-seed training on one market. Tune
  `timesteps` and `seeds` for the GPU sweep.
- **`configs/cross_market.yaml`** — a paired sweep across markets and cost
  regimes.

## Scaling to the full thesis sweep

The proposal specifies **8 agents × 5 seeds × 2 splits × 2 rewards × 3 costs ×
2 markets = 960 runs**, roughly 6 GPU-weeks on an RTX 3090. The current
codebase runs the pipeline end-to-end but at bounded step counts to fit CPU
budgets. To reach the thesis sweep:

1. Edit `configs/train.yaml`:
   - `timesteps: 500000` (or 1000000).
   - `seeds: [42, 43, 44, 45, 46]`.
2. Ensure CUDA-enabled PyTorch is installed (`make setup` picks the CPU wheel;
   swap `torch>=2.2,<3` install line in the Makefile if running on a GPU).
3. For each cost regime and reward mode, edit the config or copy it and run
   `python scripts/train_multi_seed.py --config configs/<variant>.yaml`.
4. Aggregate with `scripts/cross_market.py`, then produce plots in your own
   notebook using `results/cross_market_per_run.csv` and the stats helpers in
   `portfolio_rl.evaluation.stats`.

## Statistical protocol

Reported per (agent, market): **IQM Sharpe** with a **stratified bootstrap 95%
confidence interval**, following Agarwal et al. (2021, NeurIPS). Pairwise
claims of dominance require non-overlapping CIs. Single-best-seed numbers are
never reported, in line with Henderson et al. (2018).

Helpers live in [`src/portfolio_rl/evaluation/stats.py`](src/portfolio_rl/evaluation/stats.py):

- `interquartile_mean(values)`
- `bootstrap_iqm_ci(values, n_resamples=2000, alpha=0.05)`
- `probability_of_improvement(values_a, values_b)`
- `aggregate_across_seeds(per_seed, metric="sharpe", group_by=("agent",))`

## Troubleshooting

- **Yahoo Finance returns nothing.** Corporate networks and rate limits are
  the usual culprits. Retry, use a VPN, or replace `yfinance` with a local
  CSV — every downloader writes to `data/raw/<market>/*_prices.csv` and every
  downstream step consumes exactly that file.
- **UTX missing from Dow 30 download.** Expected — United Technologies became
  RTX in April 2020. The proposal explicitly documents the survivorship
  trade-off and the file freeze.
- **NSE coverage gate fails.** `reports/nse_preparation_report.md` will say so.
  Trigger the JSE Top 40 fallback: swap the manifest, re-run the download.
- **RL training diverges early.** Expected for DDPG/TD3 on tiny budgets. Raise
  `timesteps` in the config or expect the smoke run to reflect it as noise.
- **`stable-baselines3` complains about Gymnasium versions.** `pyproject.toml`
  pins `gymnasium>=0.29,<1.1`. Never upgrade past a 1.x major.

## Reproducibility

- All randomness flows through `--seed` args and YAML `seeds:` lists.
- No proprietary data. Dow 30 prices come from Yahoo Finance; the NSE archive
  is publicly linked in `reports/nse_collection_status.md`.
- Every generated artefact under `data/`, `results/`, `models/`, and
  `reports/` is git-ignored except tracked manifests. This is intentional —
  the repository ships the code and reproduces the numbers, it does not ship
  the numbers themselves.

## Citing

If you use this codebase, cite the thesis proposal:

> Nyongesa, J. (2026). *Model-Free Deep Reinforcement Learning for Portfolio
> Allocation: A Cross-Market Benchmark on the Dow Jones 30 and the Nairobi
> Securities Exchange.* MSc thesis, AIMS Senegal.
