"""
Categorical column EDA: value_counts, unique count, mode, null %, optional top-k.

Reusable for any EDA that needs categorical summary.
"""

from typing import Any, Dict, List, Optional

import pandas as pd


def analyze_categorical(
    series: pd.Series,
    top_n: int = 20,
) -> Dict[str, Any]:
    """
    Compute EDA summary for a categorical (or low-cardinality) column.

    Includes: count, null_count, null_pct, n_unique, mode, value_counts (top_n).

    Args:
        series: Categorical column (object/string).
        top_n: Number of top value_counts to include.

    Returns:
        Dict with count, null_count, null_pct, n_unique, mode, top_values
        (list of {"value": v, "count": c} for top_n).
    """
    n = len(series)
    count = int(series.count())
    null_count = n - count
    null_pct = (null_count / n * 100) if n else 0.0
    n_unique = int(series.nunique())

    mode_result = series.mode()
    mode_val: Optional[str] = None
    if len(mode_result) > 0 and pd.notna(mode_result.iloc[0]):
        mode_val = str(mode_result.iloc[0])

    vc = series.value_counts(dropna=False).head(top_n)
    top_values: List[Dict[str, Any]] = [
        {"value": (str(k) if pd.notna(k) else "<NA>"), "count": int(v)}
        for k, v in vc.items()
    ]

    return {
        "count": count,
        "null_count": null_count,
        "null_pct": round(null_pct, 2),
        "n_unique": n_unique,
        "mode": mode_val,
        "top_values": top_values,
    }
