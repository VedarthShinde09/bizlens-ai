"""
Core analysis engine: cleans uploaded data and produces a structured
summary (stats, trends, correlations, anomalies) that can be:
  1. Rendered directly as dashboard data (charts/KPIs)
  2. Sent to the AI layer to generate pros/cons/recommendations
"""

import pandas as pd
import numpy as np
from scipy import stats


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Basic automated cleaning: drop empty rows/cols, fix dtypes, trim strings."""
    df = df.copy()

    # Drop fully empty rows/columns
    df.dropna(how="all", axis=0, inplace=True)
    df.dropna(how="all", axis=1, inplace=True)

    # Strip whitespace from string/object columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()

    # Try to auto-detect date columns
    for col in df.columns:
        if df[col].dtype == "object":
            try:
                parsed = pd.to_datetime(df[col], errors="coerce", infer_datetime_format=True)
                # Only convert if most values parsed successfully
                if parsed.notna().mean() > 0.8:
                    df[col] = parsed
            except Exception:
                pass

    # Drop exact duplicate rows
    df.drop_duplicates(inplace=True)

    # Fill missing numeric values with column median (simple, transparent strategy)
    for col in df.select_dtypes(include=np.number).columns:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())

    return df


def detect_column_types(df: pd.DataFrame) -> dict:
    """Classify each column as numeric, datetime, or categorical."""
    types = {"numeric": [], "datetime": [], "categorical": []}
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            types["datetime"].append(col)
        elif pd.api.types.is_numeric_dtype(df[col]):
            types["numeric"].append(col)
        else:
            types["categorical"].append(col)
    return types


def compute_summary_stats(df: pd.DataFrame, numeric_cols: list) -> dict:
    """Basic descriptive stats for each numeric column."""
    summary = {}
    for col in numeric_cols:
        series = df[col].dropna()
        if series.empty:
            continue
        summary[col] = {
            "mean": round(float(series.mean()), 2),
            "median": round(float(series.median()), 2),
            "min": round(float(series.min()), 2),
            "max": round(float(series.max()), 2),
            "std": round(float(series.std()), 2) if len(series) > 1 else 0,
            "sum": round(float(series.sum()), 2),
        }
    return summary


def compute_correlations(df: pd.DataFrame, numeric_cols: list) -> list:
    """Find the strongest correlations between numeric columns."""
    results = []
    if len(numeric_cols) < 2:
        return results

    corr_matrix = df[numeric_cols].corr(numeric_only=True)
    seen = set()
    for col_a in numeric_cols:
        for col_b in numeric_cols:
            if col_a == col_b:
                continue
            pair = tuple(sorted([col_a, col_b]))
            if pair in seen:
                continue
            seen.add(pair)
            value = corr_matrix.loc[col_a, col_b]
            if pd.notna(value) and abs(value) >= 0.5:
                results.append({
                    "columns": list(pair),
                    "correlation": round(float(value), 2),
                    "strength": "strong" if abs(value) >= 0.7 else "moderate"
                })
    results.sort(key=lambda x: abs(x["correlation"]), reverse=True)
    return results[:10]


def detect_trend(df: pd.DataFrame, date_col: str, numeric_col: str) -> dict:
    """Detect whether a numeric column trends up/down over a date column."""
    sub = df[[date_col, numeric_col]].dropna().sort_values(date_col)
    if len(sub) < 3:
        return None

    x = np.arange(len(sub))
    y = sub[numeric_col].values
    slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

    first_val = y[0]
    last_val = y[-1]
    growth_pct = ((last_val - first_val) / first_val * 100) if first_val != 0 else 0

    direction = "increasing" if slope > 0 else "decreasing" if slope < 0 else "flat"

    return {
        "column": numeric_col,
        "direction": direction,
        "growth_percent": round(float(growth_pct), 2),
        "confidence_r2": round(float(r_value ** 2), 3),
    }


def detect_anomalies(df: pd.DataFrame, numeric_cols: list) -> list:
    """Flag values that are statistical outliers using z-score method."""
    anomalies = []
    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) < 5 or series.std() == 0:
            continue
        z_scores = np.abs(stats.zscore(series))
        outlier_count = int((z_scores > 3).sum())
        if outlier_count > 0:
            anomalies.append({
                "column": col,
                "outlier_count": outlier_count,
                "percent_of_data": round(outlier_count / len(series) * 100, 2)
            })
    return anomalies


def analyze(df: pd.DataFrame) -> dict:
    """Main entry point: runs the full analysis pipeline on a cleaned dataframe."""
    df = clean_dataframe(df)
    col_types = detect_column_types(df)

    numeric_cols = col_types["numeric"]
    datetime_cols = col_types["datetime"]

    summary_stats = compute_summary_stats(df, numeric_cols)
    correlations = compute_correlations(df, numeric_cols)
    anomalies = detect_anomalies(df, numeric_cols)

    trends = []
    if datetime_cols:
        date_col = datetime_cols[0]
        for num_col in numeric_cols:
            trend = detect_trend(df, date_col, num_col)
            if trend:
                trends.append(trend)

    return {
        "row_count": len(df),
        "column_types": col_types,
        "summary_stats": summary_stats,
        "correlations": correlations,
        "trends": trends,
        "anomalies": anomalies,
        "cleaned_preview": df.head(10).to_dict(orient="records"),
    }
