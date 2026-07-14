"""Market universe definitions."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DOW30_MANIFEST = PROJECT_ROOT / "data" / "manifests" / "dow30_2014.csv"
NSE_MANIFEST = PROJECT_ROOT / "data" / "manifests" / "nse_candidate_basket.csv"


def load_dow30_manifest(path: Path = DOW30_MANIFEST) -> pd.DataFrame:
    return pd.read_csv(path)


def dow30_tickers(path: Path = DOW30_MANIFEST) -> list[str]:
    manifest = load_dow30_manifest(path)
    return manifest["ticker"].astype(str).tolist()


def load_nse_manifest(path: Path = NSE_MANIFEST) -> pd.DataFrame:
    return pd.read_csv(path)


def nse_tickers(path: Path = NSE_MANIFEST) -> list[str]:
    manifest = load_nse_manifest(path)
    return manifest["ticker"].astype(str).tolist()

