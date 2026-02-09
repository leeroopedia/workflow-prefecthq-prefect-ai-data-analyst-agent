"""Tests for the analysis tool functions.

These tests verify tool behaviour without calling an LLM, by
constructing a minimal RunContext-like object with a DataFrame.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
import pytest

from src.tools.analysis import calculate_statistics, detect_anomalies, get_column_info


@dataclass
class FakeRunContext:
    """Minimal stand-in for ``pydantic_ai.RunContext``."""

    deps: Any


@pytest.fixture
def sample_df() -> pd.DataFrame:
    data = {
        "product": ["A", "B", "C", "A", "B"],
        "sales": [100, 150, 200, 110, 1000],
        "region": ["N", "S", "E", "W", "N"],
    }
    return pd.DataFrame(data)


@pytest.fixture
def ctx(sample_df: pd.DataFrame) -> FakeRunContext:
    return FakeRunContext(deps=sample_df)


class TestGetColumnInfo:
    def test_returns_columns(self, ctx: FakeRunContext) -> None:
        result = get_column_info(ctx)
        assert set(result["columns"]) == {"product", "sales", "region"}

    def test_returns_shape(self, ctx: FakeRunContext) -> None:
        result = get_column_info(ctx)
        assert result["shape"] == {"rows": 5, "columns": 3}


class TestCalculateStatistics:
    def test_valid_column(self, ctx: FakeRunContext) -> None:
        result = calculate_statistics(ctx, "sales")
        assert "mean" in result
        assert "missing_count" in result
        assert result["missing_count"] == 0

    def test_missing_column(self, ctx: FakeRunContext) -> None:
        result = calculate_statistics(ctx, "nonexistent")
        assert "error" in result


class TestDetectAnomalies:
    def test_finds_anomalies(self, ctx: FakeRunContext) -> None:
        anomalies = detect_anomalies(ctx, "sales", threshold=2.0)
        values = [a["value"] for a in anomalies]
        assert 1000 in values

    def test_non_numeric_column(self, ctx: FakeRunContext) -> None:
        result = detect_anomalies(ctx, "product")
        assert result[0].get("error") is not None

    def test_missing_column(self, ctx: FakeRunContext) -> None:
        result = detect_anomalies(ctx, "nonexistent")
        assert result[0].get("error") is not None
