# EDA — Exploratory Data Analysis

A lightweight, reusable Python package for automated EDA. Load a single CSV or Excel file, get automatic column-type inference, type-specific statistics, and optional plots — all in one command.

For full details, see [`docs/README_eda.md`](docs/README_eda.md).

---

## Features

- **Single-file input** — CSV or Excel (first sheet only).
- **Automatic type inference** — detects `numeric`, `categorical`, `long_text`, `short_string`, and `datetime` columns.
- **Type-specific analysis**:
  - **Numeric**: count, null %, mean, std, min, quartiles, max.
  - **Categorical / short_string**: null %, unique count, mode, top value counts.
  - **Long text**: categorical-style stats plus per-row character, word, and sentence counts with summary statistics.
  - **Datetime**: count, null %, min/max (ISO format).
- **Structured output**:
  - `eda_summary.csv` — tidy, column-wise stats (one row per `column × stat_key`).
  - Optional PNG plots — histograms and bar charts per column type.

---

## Quickstart

```bash
# Basic usage
python scripts/run_eda.py --input /path/to/your_data.csv --output-dir /path/to/output

# Summary only (skip PNG plots)
python scripts/run_eda.py --input data/file.csv --output-dir output/eda --no-plots

# With a virtual environment
./venv/bin/python scripts/run_eda.py --input data/file.csv --output-dir output/eda
```

---

## Programmatic Usage

Run the full pipeline:

```python
from pathlib import Path
from scripts.eda import run_eda_pipeline

summary_df = run_eda_pipeline(
    input_path=Path("/path/to/input.csv"),
    output_dir=Path("/path/to/output"),
    plots=True,
)
# Returns a DataFrame with columns: column, type, stat_key, stat_value
```

Use individual building blocks:

```python
from pathlib import Path
from scripts.eda import load_table, infer_column_types, ColumnType

df = load_table(Path("/path/to/input.csv"))
type_map = infer_column_types(df)
# e.g. type_map["question"] -> ColumnType.LONG_TEXT
```

---

## Output

| Path | Description |
|------|-------------|
| `{output_dir}/eda_summary.csv` | One row per `(column, type, stat_key)`. Columns: `column`, `type`, `stat_key`, `stat_value`. |
| `{output_dir}/{col}_numeric.png` | Histogram for numeric columns (when plots enabled). |
| `{output_dir}/{col}_cat.png` | Horizontal bar chart of top values for categorical/short_string columns. |
| `{output_dir}/{col}_chars.png` | Per-row character count histogram for long-text columns. |
| `{output_dir}/{col}_words.png` | Per-row word count histogram for long-text columns. |
| `{output_dir}/{col}_sentences.png` | Per-row sentence count histogram for long-text columns. |

---

## Repository Structure

```
scripts/
├── run_eda.py              # CLI entrypoint (--input, --output-dir, --no-plots)
└── eda/
    ├── load_data.py        # load_table(path) — CSV or Excel loader
    ├── infer_types.py      # infer_column_types(df) → dict[str, ColumnType]
    ├── analyze_numeric.py  # analyze_numeric(series)
    ├── analyze_categorical.py  # analyze_categorical(series)
    ├── analyze_text.py     # analyze_text(series), text_stats_series(series)
    ├── analyze_datetime.py # analyze_datetime(series)
    └── report.py           # run_eda_pipeline(...) — orchestration
```

---

## Installation

```bash
pip install -r requirements.txt
```

Dependencies: `pandas`, `openpyxl`, `matplotlib`, `seaborn`.

---

## Documentation

See [`docs/README_eda.md`](docs/README_eda.md) for detailed behavior, including text and sentence statistics.
