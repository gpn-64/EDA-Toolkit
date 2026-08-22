# EDA-Toolkit

A handful of helper functions to quickly explore a new dataset before diving into real analysis. Nothing fancy, but it covers the basics: structure, data quality, distributions, correlations, and outliers.

## Installation

No special dependencies besides `pandas` and `numpy`:

```bash
pip install pandas numpy
```

Then just copy `eda_toolkit_simple.py` into your project.

## Usage

```python
import pandas as pd
from eda_toolkit_simple import run_eda

df = pd.read_csv("data.csv")
run_eda(df)

# if you know the primary key column, you can pass it in
run_eda(df, key_col="user_id")
```

`run_eda` automatically runs all the checks below in order and prints a report to the console.

## Available functions

| Function | Description |
|---|---|
| `check_structure(df, key_col=None)` | Row/column counts, column type breakdown, and primary key validation if `key_col` is given. |
| `check_quality(df)` | Percentage of missing values per column, detection of "placeholder" values (`n/a`, `tbd`, `999999`, ...), and a warning flag per column. Returns a `DataFrame`. |
| `check_distributions(df)` | Descriptive stats and skewness for numeric columns, top values for categorical/text columns, and min/max range for date columns. |
| `check_correlations(df, threshold=0.7)` | Lists pairs of numeric columns whose correlation exceeds the given threshold. |
| `check_outliers(df, iqr_multiplier=1.5)` | Detects outliers per numeric column using the IQR method. Returns a summary `DataFrame`. |
| `run_eda(df, key_col=None)` | Runs all the checks above, in order. |

Each function can also be called on its own if you only want part of the report.

## Example output

```
========================================
STRUCTURE
========================================
Number of rows: 1000
Number of columns: 8
...

========================================
QUALITY
========================================
   column  pct_missing  n_unique                flag
      age         12.5        45  some missing values
...
```

## Limitations

- Placeholder value detection relies on a fixed list (`PLACEHOLDER_VALUES`), not exhaustive.
- Outlier detection only uses the IQR method (no z-score, isolation forest, etc.).
- Meant for quick console-based exploration, not for generating reports or charts.
