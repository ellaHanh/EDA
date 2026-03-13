"""
Load tabular data from a single CSV or Excel file (first sheet).

Reads from path; Excel uses the first tab. Used by the EDA pipeline and reusable
for other scripts that need to load input data.
"""

from pathlib import Path
from typing import Union

import pandas as pd


def load_table(input_path: Union[str, Path]) -> pd.DataFrame:
    """
    Load a CSV or Excel file into a pandas DataFrame.

    - CSV: read with pandas.read_csv (UTF-8).
    - Excel: first sheet only (sheet_name=0).

    Args:
        input_path: Path to .csv, .xlsx, or .xls file.

    Returns:
        DataFrame with no type coercion; dtypes as inferred by pandas.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is empty, or format is unsupported.
    """
    path = Path(input_path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    suffix = path.suffix.lower()
    try:
        if suffix == ".csv":
            df = pd.read_csv(path, encoding="utf-8")
        elif suffix in (".xlsx", ".xls"):
            df = pd.read_excel(path, sheet_name=0)
        else:
            raise ValueError(
                f"Unsupported format: {suffix}. Use .csv, .xlsx, or .xls."
            )
    except Exception as e:
        raise ValueError(f"Failed to read {path}: {e}") from e

    if df.empty:
        raise ValueError(f"File is empty: {path}")

    return df
