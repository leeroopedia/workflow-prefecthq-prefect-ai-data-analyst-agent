"""Structured output models for AI analysis results.

Defines Pydantic models that constrain and validate the AI agent's output,
ensuring consistent and parseable results regardless of LLM variance.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class DataAnalysis(BaseModel):
    """Structured analysis results from the AI agent.

    The agent must return results conforming to this schema. Pydantic
    validates the output, enforcing constraints like the number of
    findings and recommendations.

    Attributes:
        summary: High-level summary of the dataset.
        key_findings: 3-5 key findings discovered from the data.
        recommendations: 3-5 actionable recommendations based on findings.
        columns_analyzed: List of columns that were analyzed.
    """

    summary: str = Field(description="High-level summary of the dataset")
    key_findings: list[str] = Field(
        description="Key findings discovered from the data",
        min_length=3,
        max_length=5,
    )
    recommendations: list[str] = Field(
        description="Actionable recommendations based on the findings",
        min_length=3,
        max_length=5,
    )
    columns_analyzed: list[str] = Field(
        description="List of columns that were analyzed"
    )

    def __str__(self) -> str:
        """Format the analysis results for display."""
        findings = "\n".join(
            f"  {i}. {finding}" for i, finding in enumerate(self.key_findings, 1)
        )
        recommendations = "\n".join(
            f"  {i}. {rec}" for i, rec in enumerate(self.recommendations, 1)
        )

        return (
            f"\n{'=' * 80}\n"
            f"ANALYSIS RESULTS\n"
            f"{'=' * 80}\n\n"
            f"Summary:\n{self.summary}\n\n"
            f"Key Findings:\n{findings}\n\n"
            f"Recommendations:\n{recommendations}\n\n"
            f"Columns Analyzed: {', '.join(self.columns_analyzed)}\n"
            f"{'=' * 80}\n"
        )
