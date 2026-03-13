"""
Aggregate EDA results and write summary CSV and optional plots to the given output directory.

Orchestrates load -> infer types -> run analyzers -> flatten results -> save.
"""

from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from scripts.eda.analyze_categorical import analyze_categorical
from scripts.eda.analyze_datetime import analyze_datetime
from scripts.eda.analyze_numeric import analyze_numeric
from scripts.eda.analyze_text import analyze_text, text_stats_series
from scripts.eda.infer_types import ColumnType, infer_column_types
from scripts.eda.load_data import load_table


def _flatten_stats(stats: Dict[str, Any], prefix: str = "") -> List[Dict[str, str]]:
    """Turn nested dict into rows with stat_key = prefix.key and stat_value (string)."""
    rows: List[Dict[str, str]] = []
    for k, v in stats.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict) and v and not isinstance(next(iter(v.values())), dict):
            for k2, v2 in v.items():
                rows.append({"stat_key": f"{key}.{k2}", "stat_value": str(v2)})
        elif isinstance(v, list):
            continue  # skip top_values etc. for CSV; could add later
        else:
            rows.append({"stat_key": key, "stat_value": str(v)})
    return rows


def _run_analyzers(
    df: pd.DataFrame,
    type_map: Dict[str, ColumnType],
) -> Dict[str, Dict[str, Any]]:
    """Run the appropriate analyzer for each column; return column -> stats."""
    results: Dict[str, Dict[str, Any]] = {}
    for col, ctype in type_map.items():
        ser = df[col]
        if ctype == ColumnType.NUMERIC:
            results[col] = analyze_numeric(ser)
        elif ctype == ColumnType.CATEGORICAL:
            results[col] = analyze_categorical(ser)
        elif ctype == ColumnType.LONG_TEXT:
            results[col] = analyze_text(ser)
        elif ctype == ColumnType.SHORT_STRING:
            results[col] = analyze_categorical(ser)
        elif ctype == ColumnType.DATETIME:
            results[col] = analyze_datetime(ser)
        else:
            results[col] = {"count": int(ser.count()), "null_count": ser.isna().sum()}
    return results


def _build_summary_rows(
    type_map: Dict[str, ColumnType],
    analysis: Dict[str, Dict[str, Any]],
) -> List[Dict[str, str]]:
    """Build flat rows for summary CSV: column_name, type, stat_key, stat_value."""
    rows: List[Dict[str, str]] = []
    for col, ctype in type_map.items():
        stats = analysis.get(col, {})
        for row in _flatten_stats(stats):
            rows.append({
                "column": col,
                "type": ctype.value,
                "stat_key": row["stat_key"],
                "stat_value": row["stat_value"],
            })
    return rows


def _save_plots(
    df: pd.DataFrame,
    type_map: Dict[str, ColumnType],
    analysis: Dict[str, Dict[str, Any]],
    output_dir: Path,
) -> None:
    """Save histograms/bar charts per column type to output_dir."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import seaborn as sns
    except ImportError:
        return

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for col, ctype in type_map.items():
        ser = df[col].dropna()
        if len(ser) == 0:
            continue
        safe_name = "".join(c if c.isalnum() or c in "._-" else "_" for c in col)
        if ctype == ColumnType.NUMERIC:
            fig, ax = plt.subplots(figsize=(6, 4))
            ser = pd.to_numeric(ser, errors="coerce").dropna()
            if len(ser) > 0:
                sns.histplot(ser, ax=ax, kde=False)
                ax.set_title(f"Numeric: {col}")
                fig.tight_layout()
                fig.savefig(output_dir / f"{safe_name}_numeric.png", dpi=100)
                plt.close(fig)
        elif ctype == ColumnType.CATEGORICAL or ctype == ColumnType.SHORT_STRING:
            vc = ser.astype(str).value_counts().head(20)
            if len(vc) == 0:
                continue
            fig, ax = plt.subplots(figsize=(8, 5))
            vc.plot(kind="barh", ax=ax)
            ax.set_title(f"Categorical: {col}")
            ax.set_ylabel("")
            fig.subplots_adjust(left=0.25)
            try:
                fig.tight_layout()
            except Exception:
                pass
            fig.savefig(output_dir / f"{safe_name}_cat.png", dpi=100, bbox_inches="tight")
            plt.close(fig)
        elif ctype == ColumnType.LONG_TEXT:
            chars, words, sents = text_stats_series(df[col])
            for name, data in [
                ("chars", chars.dropna()),
                ("words", words.dropna()),
                ("sentences", sents.dropna()),
            ]:
                if len(data) == 0:
                    continue
                fig, ax = plt.subplots(figsize=(6, 4))
                sns.histplot(data, ax=ax, kde=False)
                ax.set_title(f"Long text '{col}': {name}")
                fig.tight_layout()
                fig.savefig(output_dir / f"{safe_name}_{name}.png", dpi=100)
                plt.close(fig)


def run_eda_pipeline(
    input_path: Path,
    output_dir: Path,
    plots: bool = True,
) -> pd.DataFrame:
    """
    Load file, infer types, run analyzers, write summary CSV and optionally plots.

    Args:
        input_path: Path to CSV or Excel file.
        output_dir: Directory for eda_summary.csv and optional PNGs.
        plots: Whether to save histogram/bar chart PNGs.

    Returns:
        Summary DataFrame (long format: column, type, stat_key, stat_value).

    Raises:
        FileNotFoundError: If input_path does not exist.
        ValueError: If file is empty or unreadable.
    """
    df = load_table(input_path)
    type_map = infer_column_types(df)
    analysis = _run_analyzers(df, type_map)
    rows = _build_summary_rows(type_map, analysis)
    summary_df = pd.DataFrame(rows)

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    summary_path = out / "eda_summary.csv"
    summary_df.to_csv(summary_path, index=False, encoding="utf-8")

    if plots:
        _save_plots(df, type_map, analysis, out)

    return summary_df
