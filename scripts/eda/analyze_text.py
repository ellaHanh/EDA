"""
Long-text column EDA: character count, word count, sentence count per row and their distributions.

Sentence splitting uses . ! ? ; as delimiters. Reusable for any EDA on free-text columns.
"""

import re
from typing import Any, Dict, List, Tuple

import pandas as pd


# Sentence delimiters: . ! ? ;
_SENTENCE_PATTERN = re.compile(r"[.!?;]+")


def _sentence_count(s: str) -> int:
    """Count sentences by splitting on . ! ? ; (at least one such char = one boundary)."""
    if not isinstance(s, str) or not s.strip():
        return 0
    parts = _SENTENCE_PATTERN.split(s.strip())
    return max(1, sum(1 for p in parts if p.strip()))


def _word_count(s: str) -> int:
    """Count words (whitespace-split)."""
    if not isinstance(s, str) or not s.strip():
        return 0
    return len(s.split())


def text_stats_series(series: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Return (chars, words, sentences) series for each non-null value (for plotting).

    Same definitions as in analyze_text. Indices align with original series.
    """
    non_null = series.dropna().astype(str)
    chars = non_null.str.len()
    words = non_null.str.split().str.len()
    sentences = non_null.apply(_sentence_count)
    return chars, words, sentences


def analyze_text(series: pd.Series) -> Dict[str, Any]:
    """
    Compute EDA summary for a long-text column: char/word/sentence per row, then describe.

    For each non-null value computes: n_chars, n_words, n_sentences. Then reports
    count, null_count, null_pct, and for each of n_chars, n_words, n_sentences:
    mean, std, min, q25, q50, q75, max.

    Args:
        series: Object/string column (long text).

    Returns:
        Dict with count, null_count, null_pct, and nested stats for chars, words, sentences.
    """
    n = len(series)
    non_null = series.dropna().astype(str)
    count = len(non_null)
    null_count = n - count
    null_pct = (null_count / n * 100) if n else 0.0

    out: Dict[str, Any] = {
        "count": count,
        "null_count": null_count,
        "null_pct": round(null_pct, 2),
        "chars": {},
        "words": {},
        "sentences": {},
    }

    if count == 0:
        return out

    chars = non_null.str.len()
    words = non_null.apply(_word_count)
    sentences = non_null.apply(_sentence_count)

    def _describe(ser: pd.Series) -> Dict[str, float]:
        d = ser.describe()
        return {
            "mean": round(float(d["mean"]), 2),
            "std": round(float(d["std"]), 2) if "std" in d.index else 0.0,
            "min": int(d["min"]),
            "q25": int(d["25%"]) if "25%" in d.index else int(d["min"]),
            "q50": int(d["50%"]) if "50%" in d.index else int(d["min"]),
            "q75": int(d["75%"]) if "75%" in d.index else int(d["max"]),
            "max": int(d["max"]),
        }

    out["chars"] = _describe(chars)
    out["words"] = _describe(words)
    out["sentences"] = _describe(sentences)

    return out
