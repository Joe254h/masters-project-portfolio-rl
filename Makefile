PYTHON := .venv/bin/python
UV := uv

.PHONY: setup test lint download-dow30 prepare-dow30 run-baselines smoke-rl nse-stub clean

setup:
	$(UV) python install 3.11
	$(UV) venv --python 3.11 --clear
	$(UV) pip install --index-url https://download.pytorch.org/whl/cpu "torch>=2.2,<3"
	$(UV) pip install -e ".[dev]"

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check src scripts tests
	$(PYTHON) -m mypy src

download-dow30:
	$(PYTHON) scripts/download_dow30.py

prepare-dow30:
	$(PYTHON) scripts/prepare_dow30.py

run-baselines:
	$(PYTHON) scripts/run_baselines.py

smoke-rl:
	$(PYTHON) scripts/smoke_rl.py

nse-stub:
	$(PYTHON) scripts/nse_collect_stub.py

clean:
	rm -rf .pytest_cache .ruff_cache .mypy_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
