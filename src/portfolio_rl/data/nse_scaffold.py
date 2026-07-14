"""NSE data collection scaffolding for Month 1."""

from __future__ import annotations

from pathlib import Path

from portfolio_rl.data.universes import NSE_MANIFEST

PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPORTS_DIR = PROJECT_ROOT / "reports"


def write_nse_collection_status(reports_dir: Path = REPORTS_DIR) -> Path:
    """Write a status document for the manual/official NSE collection step."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    output_path = reports_dir / "nse_collection_status.md"
    output_path.write_text(
        "\n".join(
            [
                "# NSE Collection Status",
                "",
                "This MVP tracks the expected Nairobi Securities Exchange basket, but it",
                "does not claim the official dataset is complete yet.",
                "",
                f"- Candidate basket manifest: `{NSE_MANIFEST}`",
                "- Primary source to collect: official NSE daily bulletin archive.",
                "- Secondary cross-checks: MyStocks and Rich Management historical archives.",
                "- Required audit fields: source, trade date, close, adjusted close if available,",
                "  volume/traded value, no-trade flag, corporate-action note.",
                "- Month 3 decision gate: at least 8 stocks with at least 90% daily-trade",
                "  coverage over the 2014-2024 window, otherwise use the JSE Top 40 fallback.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return output_path

