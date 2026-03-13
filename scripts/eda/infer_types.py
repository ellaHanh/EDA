"""
Infer column types for EDA routing: categorical, numeric, long_text, short_string, datetime.

Uses pandas dtypes plus simple heuristics (e.g. long text = mean length and
sentence-ending punctuation). Reusable for any tabular EDA.
"""

from enum import Enum
from typing import Dict, Optional

import pandas as pd


class ColumnType(str, Enum):
    """Classification of a column for EDA."""

    CATEGORICAL = "categorical"
    NUMERIC = "numeric"
    LONG_TEXT = "long_text"
    SHORT_STRING = "short_string"
    DATETIME = "datetime"


# Default thresholds for long-text detection
DEFAULT_LONG_TEXT_MIN_MEAN_LEN = 50
DEFAULT_LONG_TEXT_SENTENCE_PCT = 0.5


def _has_sentence_end(s: str) -> bool:
    """True if string contains . ! ? or ; (used for sentence-like content)."""
    if not isinstance(s, str) or not s.strip():
        return False
    return any(c in s for c in ".!?;")


def _mean_str_length(series: pd.Series) -> float:
    """Mean length of non-null string values."""
    non_null = series.dropna().astype(str)
    if len(non_null) == 0:
        return 0.0
    return non_null.str.len().mean()


def _pct_with_sentence_end(series: pd.Series) -> float:
    """Proportion of non-null values that contain . ! ? or ;."""
    non_null = series.dropna().astype(str)
    if len(non_null) == 0:
        return 0.0
    return non_null.apply(_has_sentence_end).mean()


def infer_column_types(
    df: pd.DataFrame,
    long_text_min_mean_len: int = DEFAULT_LONG_TEXT_MIN_MEAN_LEN,
    long_text_sentence_pct: float = DEFAULT_LONG_TEXT_SENTENCE_PCT,
) -> Dict[str, ColumnType]:
    """
    Classify each column for EDA: categorical, numeric, long_text, short_string, datetime.

    - datetime: pandas datetime64.
    - numeric: number (int/float); all-null numeric columns stay numeric.
    - long_text: object/string with mean length >= long_text_min_mean_len and
      fraction of rows with .!?; >= long_text_sentence_pct.
    - categorical: object/string with low unique count (<= sqrt(n)) or not long_text.
    - short_string: object/string that is not long_text (IDs, codes, short labels).

    Args:
        df: Input DataFrame.
        long_text_min_mean_len: Minimum mean non-null length to consider long text.
        long_text_sentence_pct: Minimum fraction of rows with .!?; for long text.

    Returns:
        Dict mapping column name -> ColumnType.
    """
    n = len(df)
    result: Dict[str, ColumnType] = {}

    for col in df.columns:
        ser = df[col]
        dtype = ser.dtype

        if pd.api.types.is_datetime64_any_dtype(dtype):
            result[col] = ColumnType.DATETIME
            continue

        if pd.api.types.is_numeric_dtype(dtype):
            result[col] = ColumnType.NUMERIC
            continue

        if dtype != object and not pd.api.types.is_string_dtype(dtype):
            result[col] = ColumnType.SHORT_STRING
            continue

        # Object or string: decide long_text vs categorical vs short_string
        mean_len = _mean_str_length(ser)
        pct_sent = _pct_with_sentence_end(ser)
        n_unique = ser.nunique()

        if mean_len >= long_text_min_mean_len and pct_sent >= long_text_sentence_pct:
            result[col] = ColumnType.LONG_TEXT
        elif n_unique <= max(2, int(n ** 0.5)):
            result[col] = ColumnType.CATEGORICAL
        else:
            result[col] = ColumnType.SHORT_STRING

    return result
