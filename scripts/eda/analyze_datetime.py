"""
Datetime column EDA: min, max, null count and percent.

Reusable for any EDA that needs datetime range summary.
"""

from typing import Any, Dict

import pandas as pd


def analyze_datetime(series: pd.Series) -> Dict[str, Any]:
    """
    Compute EDA summary for a datetime column.

    Args:
        series: Datetime64 column.

    Returns:
        Dict with count, null_count, null_pct, min, max (iso format strings).
    """
    n = len(series)
    count = int(series.count())
    null_count = n - count
    null_pct = (null_count / n * 100) if n else 0.0

    out: Dict[str, Any] = {
        "count": count,
        "null_count": null_count,
        "null_pct": round(null_pct, 2),
        "min": None,
        "max": None,
    }

    if count > 0:
        out["min"] = str(pd.Timestamp(series.min()))
        out["max"] = str(pd.Timestamp(series.max()))

    return out
