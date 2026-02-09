"""Analysis tools that the AI agent can invoke autonomously.

Each function here is registered as a tool with the pydantic-ai Agent.
When wrapped with PrefectAgent, each tool invocation becomes a Prefect
task with its own retry policy and observability.

Tools receive the dataset via ``RunContext.deps`` (a pandas DataFrame)
and return serializable dicts/lists for the LLM to interpret.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
from pydantic_ai import RunContext


def calculate_statistics(
    ctx: RunContext[pd.DataFrame], column: str
) -> dict[str, Any]:
    """Calculate descriptive statistics for a single column.

    Args:
        ctx: Run context containing the DataFrame as deps.
        column: Name of the column to analyze.

    Returns:
        Dictionary of descriptive statistics including count, mean, std,
        min, max, quartiles, missing count, and unique count.
    """
    df = ctx.deps
    if column not in df.columns:
        return {"error": f"Column '{column}' not found. Available: {list(df.columns)}"}

    stats = df[column].describe().to_dict()
    stats["missing_count"] = int(df[column].isna().sum())
    stats["unique_count"] = int(df[column].nunique())
    return {
        k: (float(v) if isinstance(v, (int, float)) else v)
        for k, v in stats.items()
    }


def detect_anomalies(
    ctx: RunContext[pd.DataFrame],
    column: str,
    threshold: float = 3.0,
) -> list[dict[str, Any]]:
    """Detect anomalies using the standard-deviation method.

    Identifies values that are more than ``threshold`` standard deviations
    from the mean.

    Args:
        ctx: Run context containing the DataFrame as deps.
        column: Name of the numeric column to check.
        threshold: Number of standard deviations to use as the cutoff.

    Returns:
        List of anomaly dicts with index, value, and z-score.
    """
    df = ctx.deps
    if column not in df.columns:
        return [{"error": f"Column '{column}' not found"}]

    if not pd.api.types.is_numeric_dtype(df[column]):
        return [{"error": f"Column '{column}' is not numeric"}]

    mean = df[column].mean()
    std = df[column].std()

    if std == 0:
        return []

    anomalies = df[abs(df[column] - mean) > (threshold * std)]
    return [
        {
            "index": int(idx),
            "value": float(row[column]),
            "z_score": float((row[column] - mean) / std),
        }
        for idx, row in anomalies.head(10).iterrows()
    ]


def get_column_info(ctx: RunContext[pd.DataFrame]) -> dict[str, Any]:
    """Get an overview of all columns in the dataset.

    Provides the AI agent with dataset structure information so it can
    decide which columns to analyze.

    Args:
        ctx: Run context containing the DataFrame as deps.

    Returns:
        Dictionary with column names, shape, and data types.
    """
    df = ctx.deps
    return {
        "columns": list(df.columns),
        "shape": {"rows": len(df), "columns": len(df.columns)},
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
    }
