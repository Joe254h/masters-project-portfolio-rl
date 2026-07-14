PYTHON := .venv/bin/python
UV := uv

.PHONY: setup test lint \
        download-dow30 prepare-dow30 run-baselines smoke-rl \
        download-nse prepare-nse nse-stub \
        train-dow30 train-nse cross-market \
        clean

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

# --- Month 1: Dow Jones 30 pipeline -----------------------------------------
download-dow30:
	$(PYTHON) scripts/download_dow30.py

prepare-dow30:
	$(PYTHON) scripts/prepare_dow30.py

run-baselines:
	$(PYTHON) scripts/run_baselines.py

# --- Month 2: RL smoke run --------------------------------------------------
smoke-rl:
	$(PYTHON) scripts/smoke_rl.py

# --- Month 3: NSE Kenya pipeline --------------------------------------------
nse-stub:
	$(PYTHON) scripts/nse_collect_stub.py

download-nse:
	$(PYTHON) scripts/download_nse.py

prepare-nse:
	$(PYTHON) scripts/prepare_nse.py

# --- Month 4: multi-seed training ------------------------------------------
train-dow30:
	$(PYTHON) scripts/train_multi_seed.py \
		--market dow30 \
		--returns-path data/processed/dow30/returns.csv

train-nse:
	$(PYTHON) scripts/train_multi_seed.py \
		--market nse \
		--returns-path data/processed/nse/returns.csv

# --- Month 5: cross-market comparison --------------------------------------
cross-market:
	$(PYTHON) scripts/cross_market.py --skip-missing

clean:
	rm -rf .pytest_cache .ruff_cache .mypy_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
