"""Factory for creating the AI data analyst agent.

Configures a pydantic-ai Agent with analysis tools and wraps it with
PrefectAgent for durable execution. The PrefectAgent wrapper turns
every LLM call and tool invocation into a Prefect task with independent
retry tracking, timeouts, and observability.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import yaml
from pydantic_ai import Agent
from pydantic_ai.durable_exec.prefect import PrefectAgent, TaskConfig

from src.models.schemas import DataAnalysis
from src.tools.analysis import calculate_statistics, detect_anomalies, get_column_info


def load_config(config_path: str | None = None) -> dict[str, Any]:
    """Load configuration from a YAML file.

    Args:
        config_path: Path to the YAML configuration file.
            If None, returns default configuration values.

    Returns:
        Configuration dictionary.
    """
    if config_path is None:
        return {
            "llm": {
                "model": "openai:gpt-4o",
                "agent_name": "data-analyst-agent",
                "system_prompt": (
                    "You are an expert data analyst. Analyze the provided dataset "
                    "using the available tools. Focus on finding meaningful patterns, "
                    "anomalies, and actionable insights. Always start by understanding "
                    "the dataset structure with get_column_info."
                ),
            },
            "retry": {
                "model": {
                    "retries": 3,
                    "retry_delay_seconds": [1.0, 2.0, 4.0],
                    "timeout_seconds": 60.0,
                },
                "tool": {
                    "retries": 2,
                    "retry_delay_seconds": [0.5, 1.0],
                },
            },
        }

    with open(config_path) as f:
        return yaml.safe_load(f)


def create_data_analyst_agent(
    config_path: str | None = None,
) -> PrefectAgent[pd.DataFrame, DataAnalysis]:
    """Create an AI data analyst agent with Prefect durability.

    The PrefectAgent wrapper automatically:
    - Wraps ``agent.run`` as a Prefect flow
    - Wraps LLM calls as Prefect tasks with retries
    - Wraps tool calls as separate Prefect tasks

    Args:
        config_path: Optional path to a YAML config file.
            When None, built-in defaults are used.

    Returns:
        A PrefectAgent configured for data analysis.
    """
    config = load_config(config_path)
    llm_cfg = config["llm"]
    retry_cfg = config["retry"]

    # Create the base pydantic-ai agent
    agent = Agent(
        llm_cfg["model"],
        name=llm_cfg["agent_name"],
        output_type=DataAnalysis,
        deps_type=pd.DataFrame,
        tools=[calculate_statistics, detect_anomalies, get_column_info],
        system_prompt=llm_cfg["system_prompt"],
    )

    # Wrap with PrefectAgent for durable execution
    model_retry = retry_cfg["model"]
    tool_retry = retry_cfg["tool"]

    return PrefectAgent(
        agent,
        model_task_config=TaskConfig(
            retries=model_retry["retries"],
            retry_delay_seconds=model_retry["retry_delay_seconds"],
            timeout_seconds=model_retry["timeout_seconds"],
        ),
        tool_task_config=TaskConfig(
            retries=tool_retry["retries"],
            retry_delay_seconds=tool_retry["retry_delay_seconds"],
        ),
    )
