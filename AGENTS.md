# Agent Coordination

This repository may be edited by multiple coding agents. Keep changes small,
run the relevant Makefile target before handing off, and do not overwrite work
you did not create.

## Ground Rules

- Work from `/home/joe/data-science-projects/masters_project/project`.
- Prefer package code under `src/portfolio_rl/` over notebooks.
- Keep raw data, processed data, model artifacts, and result tables out of Git.
- Add tests when changing environment accounting, portfolio optimization, data
  preparation, or command-line behavior.
- Before major edits, check `git status --short`.

## Useful Commands

```bash
make setup
make test
make download-dow30
make prepare-dow30
make run-baselines
make smoke-rl
```

