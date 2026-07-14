"""Write the Month 1 NSE data collection status document."""

from __future__ import annotations

from portfolio_rl.data.nse_scaffold import write_nse_collection_status


def main() -> None:
    output_path = write_nse_collection_status()
    print(f"Wrote NSE collection status -> {output_path}")


if __name__ == "__main__":
    main()

