# Progress Report — Master's Thesis

**Candidate:** Joel Nyongesa
**Programme:** MSc, AIMS Senegal, Cohort 2025–2026
**Thesis title:** *Model-Free Deep Reinforcement Learning for Portfolio
Allocation: A Cross-Market Benchmark on the Dow Jones 30 and the Nairobi
Securities Exchange*
**Reporting period:** Months 1–2 (setup, Dow Jones pipeline, initial RL agents)
**Repository:** https://github.com/Joe254h/masters-project-portfolio-rl
**Report date:** 2026-07-14

---

## 1. Executive summary

The reproducible codebase specified in the proposal is now built end-to-end.
All eight reinforcement-learning agents, all six classical baselines, and the
Dow Jones 30 data pipeline are running against a single Gymnasium
environment. The Nairobi Securities Exchange (NSE) pipeline is implemented at
the code level but has not yet been executed against live NSE data — that is
the Month 3 gate.

- 29 of the 30 Dow Jones constituents downloaded and cleaned over
  2014-01-01 to 2024-12-31 (2 766 daily return rows).
- Six classical baselines run to completion. Ranked Sharpe over an 8-asset,
  690-row slice: `minimum_variance ≈ 1/N_rebalanced` (0.67) >
  `uniform` (0.65) > `equal_risk_contribution` (0.62) > `buy_and_hold` (0.37)
  > `markowitz_ledoit_wolf` (-0.21). The Markowitz result is consistent with
  the DeMiguel–Garlappi–Uppal (2009) finding cited in the proposal.
- Eight RL agents (PPO, A2C, SAC, DDPG, TD3, TRPO, REINFORCE, NAF) train and
  evaluate cleanly on the Dow environment. Numbers are still at smoke-run
  budgets (64–5 000 steps) and are **not** thesis results yet.
- Multi-seed training, IQM + bootstrap 95% CI aggregation, and a single-command
  cross-market runner are implemented and unit-tested.
- Automated test suite: 17 tests, all passing.

The three risks I want to flag to the supervisor before Month 3 are:
(i) NSE data availability, (ii) compute budget for the full sweep, and
(iii) a subtle baseline-definition issue that I have already fixed but that
would have contaminated the U.S. benchmark table.

---

## 2. What has been completed

### 2.1 Project scaffold

- `uv`-managed Python 3.11 virtual environment, pinned in `pyproject.toml`.
- CPU-only PyTorch install path in the Makefile (a GPU switch is one line).
- `pytest`, `ruff`, and `mypy` configured; `make test` and `make lint` pass.
- Single-command reproducibility: every Month 1–5 stage is a `make` target
  that writes a Markdown report to `reports/` and a CSV to `results/`.

### 2.2 Environment

Implemented `PortfolioEnv` (Gymnasium) with:

- Softmax projection from unconstrained logits onto the unit simplex — the
  action interface stays identical for stochastic actor-critics (A2C, PPO,
  TRPO), off-policy actor-critics (DDPG, TD3, SAC), NAF, and REINFORCE.
- Per-step accounting: gross simple return, net-of-cost simple return, log
  return, turnover (L1 change in weights), trading cost, and
  Herfindahl-Hirschman concentration.
- Two reward modes: log-return (scaled to basis points) and the differential
  Sharpe ratio of Moody and Saffell (2001), with the online update for the
  first two moments and a clip range for training stability.
- Observation vector: standardised rolling window of log returns, 20-day
  volatility, cross-sectional rank of 20-day cumulative return, previous
  weights, HHI, and prior-step cash drag.

The environment matches the specification in proposal §5.1 module-for-module,
including the choice of softmax projection with a fixed last logit (used
implicitly by clamping logits) to keep the action distribution identified.

### 2.3 Classical baselines (all six)

- `UniformAgent` — 1/N held constant and allowed to drift.
- `RebalancedEqualWeightAgent` — rebalanced to 1/N daily.
- `BuyAndHoldAgent` — initial mean-return-weighted allocation, then hold.
- `MinimumVarianceAgent` — long-only, Ledoit–Wolf shrinkage covariance,
  SLSQP on the simplex.
- `EqualRiskContributionAgent` — Maillard–Roncalli–Teïletche risk parity.
- `MarkowitzAgent` — long-only, Ledoit–Wolf shrinkage, mean–variance utility
  with configurable risk aversion.

### 2.4 Reinforcement-learning agents (all eight)

- Six via `stable-baselines3` and `sb3-contrib`: PPO, A2C, SAC, DDPG, TD3,
  TRPO.
- Two implemented from scratch in PyTorch: REINFORCE-with-baseline (Williams,
  1992) and NAF (Gu, Lillicrap, Sutskever, Levine, 2016).
- All eight agents implement the same `run_rl_smoke` interface and produce
  metrics via the same evaluation loop as the baselines.

### 2.5 Data pipelines

- **Dow Jones 30.** yfinance-based downloader with per-ticker retry and a
  MultiIndex-aware adjusted-close extractor. Cleaning stage forward/backfills
  missing values within the coverage threshold, computes simple returns,
  writes both Split I (2020 as validation) and Split II (2021 as validation)
  summaries. 29 of 30 requested tickers landed successfully; the missing
  ticker is UTX (United Technologies), which merged into RTX in April 2020
  and is correctly absent from Yahoo Finance for the last four years of the
  window.
- **NSE Kenya.** yfinance-based downloader using the `.NR` Nairobi suffix,
  with coverage-by-ticker reporting. Preparation stage forward-fills no-trade
  days, produces both a per-asset `is_no_trade` indicator and a per-asset
  stale-price counter (days since last real trade), and enforces the
  ≥ 8 assets ≥ 90% coverage gate documented in proposal §7. **This pipeline
  has not yet been executed against live NSE data.** That is a Month 3
  deliverable.

### 2.6 Evaluation

- Backtester for the classical baselines: identical accounting to the RL
  environment, so ranking comparisons are internally consistent.
- Metric module: annualised return, annualised volatility, Sharpe, Sortino,
  Calmar, maximum drawdown, 5% value-at-risk, average turnover, average HHI,
  and the diversification ratio of Choueifaty and Coignard (2008).
- Aggregation module: interquartile mean, stratified bootstrap 95%
  confidence interval, and pairwise probability of improvement, following
  Agarwal, Schwarzer, Castro, Courville and Bellemare (2021, NeurIPS). This
  is the pre-registered protocol from proposal §5.4.

### 2.7 Cross-market infrastructure

- Multi-seed training runner (`scripts/train_multi_seed.py`).
- Cross-market comparison runner (`scripts/cross_market.py`) that consumes
  the Dow and NSE processed tables under matched hyperparameters but
  divergent cost regimes.
- YAML configs for both. The current defaults are bounded for CPU; the
  proposal's full sweep is one config-level change.

### 2.8 Automated tests

Seventeen tests across five files cover: environment observation shape,
step accounting, reward modes, simplex projection, baseline correctness on
the simplex, Dow 30 preparation, NSE preparation with holes, IQM,
bootstrap CI containment, probability of improvement, and the corrected
Uniform-baseline drift behaviour. All 17 pass.

---

## 3. Baseline result on the Dow Jones 30 (indicative slice)

Run over an 8-asset, 690-day slice with 10 bp cost and a 60-day lookback:

| Agent                          | Sharpe  | Cumulative return | Max drawdown | Avg turnover |
| ------------------------------ | ------- | ----------------- | ------------ | ------------ |
| minimum_variance_ledoit_wolf   | 0.667   | 0.253             | -0.169       | 0.006        |
| equal_weight_rebalanced        | 0.667   | 0.253             | -0.169       | 0.006        |
| uniform                        | 0.652   | 0.241             | -0.157       | ~0.000       |
| equal_risk_contribution        | 0.621   | 0.220             | -0.162       | 0.015        |
| buy_and_hold                   | 0.365   | 0.146             | -0.321       | 0.002        |
| markowitz_ledoit_wolf          | -0.214  | -0.103            | -0.238       | 0.253        |

Three observations.

1. **Markowitz loses in this window.** This is consistent with the
   DeMiguel–Garlappi–Uppal (2009) result and gives the deep-RL agents a
   non-trivial but not unfalsifiable benchmark to beat, which is exactly the
   framing used in the proposal.
2. **Minimum-variance and 1/N-rebalanced are numerically identical here.**
   With Ledoit–Wolf shrinkage and only eight similar Dow constituents on a
   60-day window, the minimum-variance solution truly converges to equal
   weights. Not a bug; it is a real consequence of the shrinkage regime. On
   the NSE, where Safaricom drives 40–50% of market capitalisation, I expect
   the two to separate.
3. **Uniform now differs from 1/N-rebalanced.** In the first cut of the
   codebase these two agents produced identical numbers because the Uniform
   implementation was accidentally rebalancing daily. I caught this in the
   report, fixed it, and added a regression test. Uniform now has near-zero
   turnover, as its definition requires.

---

## 4. Preliminary RL smoke result on the Dow Jones 30

Trained for 64 timesteps each on a 5-asset, 320-row slice — the purpose is
pipeline validation, not thesis-quality performance:

| Agent      | Reward sum | Sharpe  |
| ---------- | ---------- | ------- |
| PPO        | 410        | 0.32    |
| A2C        | 293        | 0.24    |
| NAF        | 223        | 0.20    |
| TRPO       | 69         | 0.11    |
| SAC        | -286       | -0.11   |
| REINFORCE  | -384       | -0.16   |
| DDPG       | -829       | -0.25   |
| TD3        | -890       | -0.27   |

These numbers are consistent with the qualitative literature — off-policy
deterministic algorithms (DDPG, TD3) are the last to stabilise; on-policy
policy-gradient methods (PPO, A2C, TRPO) train fastest under small budgets.
They are not the numbers I will report in the thesis.

---

## 5. Design decisions I want to raise

Each of these is documented and defensible, but I would like the supervisor
to sign off before Month 3.

- **Softmax action projection with clipped logits.** The proposal mentions a
  Dirichlet-policy variant of PPO/SAC as a sanity check. I have not
  implemented that yet; the current codebase uses softmax + logit clamp for
  all agents. If the supervisor wants the Dirichlet variant as part of the
  Month 4 sweep, that adds two new configurations.
- **Reward scale of 10 000 (log return in basis points).** Matches proposal
  §5.1 and keeps the log-return reward on the same magnitude as SAC's default
  entropy term and PPO's value-loss coefficient. I want to confirm this is
  the reward scale to run the multi-seed sweep with.
- **Baseline coverage.** I have implemented six classical baselines exactly as
  in the proposal. The proposal also lists an unshrunk Markowitz variant as
  a "documented worst case." I have not built that. Do we want it in the
  headline table, or only in an appendix?
- **NSE data source.** I have provisionally used Yahoo Finance's `.NR`
  Nairobi suffix as the automated primary source. The proposal names the
  official NSE daily bulletin archive as primary and Yahoo/`mystocks.co.ke`
  as secondary cross-checks. Which order should I run them in for the
  archived thesis dataset?

---

## 6. Challenges

### 6.1 NSE data access (most acute)

- The NSE does not publish a machine-readable historical price API. Their
  daily bulletin archive is a PDF/HTML directory. Yahoo Finance carries most
  liquid NSE names under the `.NR` suffix but coverage is uneven and I have
  not been able to verify it exhaustively without running the downloader
  against the live archive, which is a network operation I have not yet done
  from the AIMS environment.
- If the ≥ 8 assets ≥ 90% coverage gate fails at end of Month 3, the
  proposal pre-registers a switch to the Johannesburg Stock Exchange (JSE)
  Top 40. That is a legitimate scientific fallback but it changes the
  "frontier-market" framing of the thesis. I would prefer to exhaust the NSE
  option first — including manual scraping of the official bulletins — before
  triggering the fallback.
- **Ask:** does the supervisor have a contact at the NSE, at the Central
  Bank of Kenya, or in the AIMS network who can share a licensed historical
  file? Even a one-off dump would remove the largest risk in the plan.

### 6.2 Compute budget

- The proposal specifies 8 agents × 5 seeds × 2 splits × 2 rewards × 3 costs
  × 2 markets = 960 training runs, roughly 6 GPU-weeks on an RTX 3090.
- My current work environment is CPU-only. I am running smoke budgets
  (64–5 000 steps) which do not exercise the reproducibility protocol at the
  scale it needs.
- The codebase is written so that scaling up is a config change (`timesteps`
  in `configs/train.yaml`) plus a GPU-enabled PyTorch install, but I still
  need to secure the GPU. The proposal mentions "a single mid-range GPU
  (RTX 3090-class, or equivalent cloud instance)" without specifying which
  one.
- **Ask:** does AIMS Senegal have GPU allocation I can use, or do we need to
  budget for a cloud spend (Lambda Labs, Vast.ai, Paperspace)?

### 6.3 Corrected but important bug

- The first cut of the codebase had `UniformAgent` returning 1/N every day,
  which the backtester rebalanced daily. That would have led to identical
  numbers in the "Uniform" and "1/N-rebalanced" rows of the U.S. baseline
  table — which would have contaminated the RQ1 comparison and been visible
  in the first result the supervisor read.
- I caught it in the intermediate report, changed the agent to hold the
  first 1/N allocation and let it drift with returns, and added a
  regression test.
- The lesson I take from this is that I need at least one baseline-specific
  test per agent that pins down *behaviour*, not just simplex membership.
- **Ask:** would the supervisor like me to add a paragraph to the thesis
  Results chapter documenting this fix explicitly, or is a footnote enough?

### 6.4 Multi-seed variance and the reproducibility protocol

- I have implemented IQM + bootstrap 95% CI as the primary aggregation, as
  proposal §5.4 pre-registers. I have not yet checked whether the seed-level
  variance of PPO and SAC on the Dow 30 is large enough at my chosen
  timesteps that the CI bands overlap all the baselines — in which case the
  ranking would be inconclusive.
- Under the proposal's protocol, an inconclusive ranking is itself a valid
  finding. But it would be an unhappy one for the RQ1 headline result. The
  fix is more seeds and longer training, i.e. compute.
- **Ask:** if the Dow 30 headline table shows CI overlap between the leading
  RL agent and the leading baseline, is a null result acceptable for the
  thesis, or does the supervisor expect me to burn additional compute to
  separate them?

### 6.5 Thesis-scope temptation

- The proposal is disciplined about what the thesis is *not*: not a new
  algorithm, not a new reward function, not a new optimisation technique.
- I have caught myself wanting to add a Dirichlet-policy variant, a
  transformer-based feature encoder, and a hierarchical top-level regime
  detector. None of these are in the proposal. I have not added them.
- **Ask:** confirmation from the supervisor that I should stay in scope and
  push these into "Future work" — proposal §9 — rather than smuggling any of
  them into the Month 4 sweep.

### 6.6 Personal / logistical

- I have concurrent coursework this semester (documented in the AIMS
  schedule). Weeks in which coursework deadlines land are weeks in which the
  thesis makes no progress. This is a known constraint but I mention it here
  so the supervisor can factor it in when we discuss milestones.

---

## 7. Immediate next steps (Weeks 1–4 of Month 3)

In priority order:

1. Run `make download-nse` from a networked environment, inspect the
   coverage report, and decide by end of Month 3 whether the NSE basket
   meets the pre-registered gate or whether the JSE fallback is triggered.
2. If NSE passes, cross-check against `mystocks.co.ke` and the NSE daily
   bulletin archive for any material discrepancy, then archive the audited
   file.
3. If NSE fails, add a JSE manifest to `data/manifests/jse_top40.csv`,
   swap it into the NSE downloader, and re-run.
4. Run `make train-dow30` with the full seeds list at 5 000 timesteps to
   produce a first honest multi-seed table on the Dow. This is still not
   thesis-final but tells me how much CI overlap I can expect.
5. Secure GPU access for Months 4–5.
6. Book a supervisor meeting to review the three "Ask" bullets in §6.

---

## 8. Deliverables in the current repository

- `src/portfolio_rl/` — package source (environment, agents, evaluation,
  data pipelines, math utilities).
- `scripts/` — one CLI per pipeline stage.
- `configs/` — YAML configs matching each pipeline stage.
- `tests/` — 17 unit tests, all passing.
- `reports/` — Markdown reports for every stage that has been run.
- `results/` — CSV result tables for every stage that has been run.
- `README.md` — a maneuvering guide for the codebase.
- `proposal.pdf` — the original approved proposal.
- `PROGRESS_REPORT.md` — this document.

---

*Prepared for the Month 2 supervisor check-in. Comments and corrections
welcome ahead of the meeting.*
