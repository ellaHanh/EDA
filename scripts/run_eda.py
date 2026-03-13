"""
CLI entry point for EDA: input file and output folder as parameters.

Takes a single CSV/Excel file and an output directory; writes eda_summary.csv
and optional PNG plots to the output folder.

Usage:
    From EDA repo root:
        python scripts/run_eda.py --input /path/to/data.csv --output-dir /path/to/output
        python scripts/run_eda.py --input data.xlsx --output-dir output/eda --no-plots
"""

import argparse
import sys
from pathlib import Path

# Allow running as python scripts/run_eda.py from EDA repo root
_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.eda.report import run_eda_pipeline


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="EDA on a single CSV or Excel file (first sheet). "
        "Writes summary and optional plots to the given output folder.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--input",
        type=Path,
        required=True,
        metavar="FILE",
        help="Path to input CSV or Excel file.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        metavar="DIR",
        help="Output directory for eda_summary.csv and optional PNG plots.",
    )
    parser.add_argument(
        "--no-plots",
        action="store_true",
        help="Skip generating histogram/bar chart PNGs.",
    )
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    input_path = args.input.resolve()
    output_dir = args.output_dir.resolve()
    try:
        run_eda_pipeline(
            input_path=input_path,
            output_dir=output_dir,
            plots=not args.no_plots,
        )
        print(f"EDA summary written to {output_dir / 'eda_summary.csv'}")
        if not args.no_plots:
            print(f"Plots written to {output_dir}")
        return 0
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
