"""
EDA (Exploratory Data Analysis) package.

Reusable modules: load_data, infer_types, analyze_* (numeric, categorical, text, datetime),
report. Use run_eda.py for the full CLI; import submodules for custom EDA.
"""

from scripts.eda.load_data import load_table
from scripts.eda.infer_types import ColumnType, infer_column_types
from scripts.eda.report import run_eda_pipeline

__all__ = [
    "load_table",
    "infer_column_types",
    "ColumnType",
    "run_eda_pipeline",
]
