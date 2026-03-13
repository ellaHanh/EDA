# EDA (Exploratory Data Analysis) Package

## What it does

The `scripts/eda/` package loads a **single** CSV or Excel file (first sheet), infers column types, runs type-specific analyses, and writes:

- **`eda_summary.csv`** in the output folder you specify — flat summary (column, type, stat_key, stat_value).
- **PNG plots** (optional) in the same output folder — histograms for numeric and long-text stats; horizontal bar charts for categoricals.

It is built to be **reusable**: you can import `load_table`, `infer_column_types`, or individual analyzers for your own EDA scripts.

## Parameters

- **Input file** (`--input`): Path to a single CSV or Excel file (first sheet). Required.
- **Output folder** (`--output-dir`): Directory where `eda_summary.csv` and optional PNGs are written. Required.

## Data types and EDA

| Type          | How it's inferred | What is computed |
|---------------|-------------------|------------------|
| **numeric**   | pandas numeric dtype | count, null %, mean, std, min, q25, q50, q75, max |
| **categorical** | object/string, low unique count (≤ √n) | count, null %, n_unique, mode, top value_counts |
| **long_text** | object/string, mean length ≥ 50 chars and many rows with `. ! ? ;` | Same as categorical **plus** per-row **char count**, **word count**, **sentence count** (split on `. ! ? ;`), then their mean, std, min, q25, q50, q75, max |
| **short_string** | object/string, not long_text | Same stats as categorical (n_unique, value_counts, etc.) |
| **datetime**  | pandas datetime64 | count, null %, min, max (iso format) |

## Usage

### CLI (full pipeline)

From the **EDA repository root**:

```bash
# Input file and output folder are required
python scripts/run_eda.py --input /path/to/your_data.csv --output-dir /path/to/output

# Example: output to output/eda
python scripts/run_eda.py --input data/afrimedqa_sample.csv --output-dir output/eda

# Summary only (no PNGs)
python scripts/run_eda.py --input data/file.csv --output-dir output/eda --no-plots
```

With a virtualenv:

```bash
./venv/bin/python scripts/run_eda.py --input data/file.csv --output-dir output/eda
```

### Programmatic (reuse in other code)

Run the full pipeline from code:

```python
from pathlib import Path
from scripts.eda import run_eda_pipeline

summary_df = run_eda_pipeline(
    input_path=Path("/path/to/input.csv"),
    output_dir=Path("/path/to/output"),
    plots=True,
)
# summary_df has columns: column, type, stat_key, stat_value
```

Load data and infer types only:

```python
from pathlib import Path
from scripts.eda import load_table, infer_column_types, ColumnType

df = load_table(Path("/path/to/input.csv"))
type_map = infer_column_types(df)
# type_map["question"] -> ColumnType.LONG_TEXT, etc.
```

Run a single analyzer (e.g. for one column):

```python
from pathlib import Path
from scripts.eda.load_data import load_table
from scripts.eda.analyze_text import analyze_text, text_stats_series

df = load_table(Path("/path/to/your_file.csv"))
stats = analyze_text(df["answer_rationale"])
# stats["chars"]["mean"], stats["words"]["max"], stats["sentences"]["q50"], etc.

# For plotting your own figures:
chars, words, sents = text_stats_series(df["answer_rationale"])
```

## Output layout

- **{output_dir}/eda_summary.csv**  
  Rows: one per (column, type, stat_key). Columns: `column`, `type`, `stat_key`, `stat_value`.  
  For long_text columns you'll see rows like `question, long_text, chars.mean, 163.81` and `question, long_text, sentences.max, 5`.

- **{output_dir}/*.png**  
  - Numeric: `{column_safe_name}_numeric.png` (histogram).  
  - Categorical / short_string: `{column_safe_name}_cat.png` (top values, horizontal bar).  
  - Long text: `{column_safe_name}_chars.png`, `_words.png`, `_sentences.png` (histograms of per-row counts).

## Files in `scripts/`

| File | Role |
|------|------|
| `run_eda.py` | CLI: `--input` (file), `--output-dir` (folder), `--no-plots`. |
| `eda/load_data.py` | `load_table(path)` — CSV or Excel (first sheet). |
| `eda/infer_types.py` | `infer_column_types(df)` — returns dict[column_name, ColumnType]. |
| `eda/analyze_numeric.py` | `analyze_numeric(series)` — describe stats. |
| `eda/analyze_categorical.py` | `analyze_categorical(series)` — value_counts, n_unique, mode. |
| `eda/analyze_text.py` | `analyze_text(series)`, `text_stats_series(series)` — char/word/sentence (split on `. ! ? ;`). |
| `eda/analyze_datetime.py` | `analyze_datetime(series)` — min, max, null %. |
| `eda/report.py` | `run_eda_pipeline(input_path, output_dir, plots)` — orchestration, CSV + plots. |

## Dependencies

See `requirements.txt`: pandas, openpyxl (Excel), matplotlib, seaborn.

## Sentence count (business logic)

For **long_text** columns, "sentence count" is computed by splitting on one or more of the characters **`.` `!` `?` `;`**. The implementation is in `scripts/eda/analyze_text.py` (`_sentence_count` and `analyze_text`).
