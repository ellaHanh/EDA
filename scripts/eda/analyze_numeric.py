"""
Numeric column EDA: describe (count, mean, std, min, quartiles, max), null %, optional plots.

Reusable for any EDA that needs numeric summary statistics.
"""

from typing import Any, Dict

import pandas as pd


def analyze_numeric(series: pd.Series) -> Dict[str, Any]:
    """
    Compute EDA summary for a numeric column.

    Includes: count, null_count, null_pct, mean, std, min, 25%, 50%, 75%, max.

    Args:
        series: Numeric column.

    Returns:
        Dict with keys count, null_count, null_pct, mean, std, min, q25, q50, q75, max.
        All value keys are present; None for unavailable (e.g. std if n<2).
    """
    count = int(series.count())
    n = len(series)
    null_count = n - count
    null_pct = (null_count / n * 100) if n else 0.0

    out: Dict[str, Any] = {
        "count": count,
        "null_count": null_count,
        "null_pct": round(null_pct, 2),
        "mean": None,
        "std": None,
        "min": None,
        "q25": None,
        "q50": None,
        "q75": None,
        "max": None,
    }

    if count == 0:
        return out

    desc = series.describe()
    out["mean"] = float(desc.get("mean", desc.get("50%", 0)))
    if "std" in desc.index and pd.notna(desc["std"]):
        out["std"] = float(desc["std"])
    out["min"] = float(desc["min"])
    out["max"] = float(desc["max"])
    for q, key in [("25%", "q25"), ("50%", "q50"), ("75%", "q75")]:
        if q in desc.index and pd.notna(desc[q]):
            out[key] = float(desc[q])

    return out
