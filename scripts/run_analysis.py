#!/usr/bin/env python3
"""Serve the AI Data Analyst Agent as a Prefect deployment.

Creates a long-running deployment that listens for flow runs. Trigger
runs via the Prefect UI or CLI. Deployed flows gain full durable
execution semantics: completed tasks are skipped on retry, providing
automatic idempotency.

Usage:
    python scripts/run_analysis.py
    python scripts/run_analysis.py --config config/default.yaml
    python scripts/run_analysis.py --help
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

# Ensure the project root is on sys.path so ``src`` is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agent.analyst import create_data_analyst_agent, load_config
from src.data.dataset import create_sample_dataset
from src.models.schemas import DataAnalysis

from prefect import flow

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def build_flow(config_path: str | None = None):
    """Build the analysis flow with the given configuration.

    Args:
        config_path: Path to the YAML config file. None uses defaults.

    Returns:
        The Prefect flow function.
    """
    cfg = load_config(config_path)
    analysis_prompt = cfg.get("analysis", {}).get(
        "prompt",
        "Analyze this sales dataset. Identify patterns, anomalies, "
        "and provide recommendations.",
    )

    @flow(name="ai-data-analyst", log_prints=True)
    async def analyze_dataset_with_ai() -> DataAnalysis:
        """Run AI-powered data analysis with automatic retries and observability.

        Steps:
        1. Prepare the dataset (tracked as a Prefect task)
        2. Create the AI agent with durable execution wrapping
        3. Run the analysis -- all LLM and tool calls are retried on failure
        4. Return validated structured results
        """
        print("Preparing dataset...")
        df = create_sample_dataset()
        print(f"Dataset shape: {df.shape}\n")

        print("Initializing AI data analyst...")
        agent = create_data_analyst_agent(config_path)

        print("Running AI analysis...\n")
        result = await agent.run(analysis_prompt, deps=df)

        print(result.output)
        return result.output

    return analyze_dataset_with_ai


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to YAML configuration file (default: built-in defaults)",
    )
    args = parser.parse_args()

    if not os.getenv("OPENAI_API_KEY"):
        logger.error(
            "OPENAI_API_KEY environment variable not set. "
            "Set it with: export OPENAI_API_KEY='your-key-here'"
        )
        sys.exit(1)

    cfg = load_config(args.config)
    deployment_cfg = cfg.get("deployment", {})
    deployment_name = deployment_cfg.get("name", "ai-data-analyst-deployment")
    deployment_tags = deployment_cfg.get("tags", ["ai", "pydantic-ai", "data-analysis"])

    flow_fn = build_flow(args.config)

    logger.info("Serving flow as deployment '%s'...", deployment_name)
    flow_fn.serve(name=deployment_name, tags=deployment_tags)


if __name__ == "__main__":
    main()
