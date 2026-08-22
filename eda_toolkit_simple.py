"""
EDA Toolkit
Just some helper functions I use to explore a new dataset before doing
anything else. Not fancy, but covers the basics: structure, quality,
distributions, correlations, outliers.

How to use:
    import pandas as pd
    from eda_toolkit import run_eda

    df = pd.read_csv("data.csv")
    run_eda(df)
    run_eda(df, key_col="user_id")   # if you know the primary key
"""

import pandas as pd
import numpy as np


# list of common placeholder values people put in when data is missing
# not perfect but catches most of the obvious ones
PLACEHOLDER_VALUES = ["n/a", "na", "tbd", "test", "xxx", "999999", "-1", "null", "none", ""]


def check_structure(df, key_col=None):
    # basic shape info first
    print("Number of rows:", len(df))
    print("Number of columns:", df.shape[1])

    # check the primary key if we know which column it is
    if key_col is not None:
        unique_count = df[key_col].nunique()
        total_count = len(df)
        if unique_count == total_count:
            print(f"{key_col} looks like a valid primary key (no duplicates)")
        else:
            n_dupes = total_count - unique_count
            print(f"WARNING: {key_col} has {n_dupes} duplicate values, might not be a real key")

    # types breakdown, just to know what we're dealing with
    print("\nColumn types:")
    print(df.dtypes.value_counts())


def check_quality(df):
    # going column by column, this is probably not the most efficient
    # way but it's easy to follow and debug
    results = []

    for col in df.columns:
        column_data = df[col]
        n_missing = column_data.isna().sum()
        pct_missing = n_missing / len(df) * 100

        # count how many placeholder-looking values there are
        # (only makes sense for text columns)
        n_placeholders = 0
        if column_data.dtype == "object":
            for val in column_data.dropna().astype(str):
                if val.strip().lower() in PLACEHOLDER_VALUES:
                    n_placeholders += 1

        # decide on a warning flag based on missing rate
        if pct_missing > 20:
            flag = "high missing rate"
        elif pct_missing > 5:
            flag = "some missing values"
        else:
            flag = ""

        if n_placeholders > 0:
            flag += f" / {n_placeholders} placeholder values found"

        results.append({
            "column": col,
            "pct_missing": round(pct_missing, 2),
            "n_unique": column_data.nunique(),
            "flag": flag
        })

    quality_df = pd.DataFrame(results)
    # sort so the worst columns show up first
    quality_df = quality_df.sort_values("pct_missing", ascending=False)
    return quality_df


def check_distributions(df):
    # split columns by type so we can treat them differently
    numeric_cols = df.select_dtypes(include=np.number).columns
    text_cols = df.select_dtypes(include="object").columns
    date_cols = df.select_dtypes(include="datetime64[ns]").columns

    if len(numeric_cols) > 0:
        print("--- Numeric columns ---")
        # describe() does most of the work, just adding skew on top
        stats = df[numeric_cols].describe()
        print(stats.round(2))
        print("\nSkewness (>1 or <-1 means pretty skewed):")
        for col in numeric_cols:
            print(f"  {col}: {df[col].skew():.2f}")

    if len(text_cols) > 0:
        print("\n--- Categorical / text columns ---")
        for col in text_cols:
            n_unique = df[col].nunique()
            # if there's way too many unique values it's probably not
            # a real category, more like free text or an ID
            if n_unique > 50:
                print(f"  {col}: {n_unique} unique values (probably not categorical)")
            else:
                top_values = df[col].value_counts(normalize=True).head(3)
                print(f"  {col}: {n_unique} unique values, top 3:")
                print(top_values.round(3))

    if len(date_cols) > 0:
        print("\n--- Date columns ---")
        for col in date_cols:
            print(f"  {col}: from {df[col].min()} to {df[col].max()}")


def check_correlations(df, threshold=0.7):
    numeric_cols = df.select_dtypes(include=np.number).columns

    if len(numeric_cols) < 2:
        print("Not enough numeric columns to compute correlations")
        return None

    corr_matrix = df[numeric_cols].corr()

    # loop through the upper triangle of the matrix so we don't
    # print the same pair twice (a-b and b-a)
    strong_pairs = []
    for i in range(len(numeric_cols)):
        for j in range(i + 1, len(numeric_cols)):
            col_a = numeric_cols[i]
            col_b = numeric_cols[j]
            corr_value = corr_matrix.loc[col_a, col_b]
            if abs(corr_value) > threshold:
                strong_pairs.append((col_a, col_b, round(corr_value, 3)))

    if len(strong_pairs) == 0:
        print(f"No strong correlations found (threshold = {threshold})")
    else:
        print(f"Strong correlations found (threshold = {threshold}):")
        print("(remember: correlation is not causation)")
        for col_a, col_b, val in strong_pairs:
            print(f"  {col_a} <-> {col_b}: {val}")

    return strong_pairs


def check_outliers(df, iqr_multiplier=1.5):
    numeric_cols = df.select_dtypes(include=np.number).columns
    outlier_summary = []

    for col in numeric_cols:
        clean_col = df[col].dropna()
        if len(clean_col) == 0:
            continue

        q1 = clean_col.quantile(0.25)
        q3 = clean_col.quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - iqr_multiplier * iqr
        upper_bound = q3 + iqr_multiplier * iqr

        n_outliers = ((clean_col < lower_bound) | (clean_col > upper_bound)).sum()

        if n_outliers > 0:
            pct = n_outliers / len(clean_col) * 100
            outlier_summary.append({
                "column": col,
                "n_outliers": n_outliers,
                "pct_outliers": round(pct, 2),
                "lower_bound": round(lower_bound, 2),
                "upper_bound": round(upper_bound, 2)
            })

    if len(outlier_summary) == 0:
        print("No outliers detected using IQR method")
        return None

    result_df = pd.DataFrame(outlier_summary).sort_values("pct_outliers", ascending=False)
    print(result_df.to_string(index=False))
    return result_df


def run_eda(df, key_col=None):
    # main function that just calls everything above in order
    # not the most elegant but does the job

    print("=" * 40)
    print("STRUCTURE")
    print("=" * 40)
    check_structure(df, key_col)

    print("\n" + "=" * 40)
    print("QUALITY")
    print("=" * 40)
    quality_result = check_quality(df)
    print(quality_result.to_string(index=False))

    print("\n" + "=" * 40)
    print("DISTRIBUTIONS")
    print("=" * 40)
    check_distributions(df)

    print("\n" + "=" * 40)
    print("CORRELATIONS")
    print("=" * 40)
    check_correlations(df)

    print("\n" + "=" * 40)
    print("OUTLIERS")
    print("=" * 40)
    check_outliers(df)
