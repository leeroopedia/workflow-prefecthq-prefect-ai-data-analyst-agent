#!/usr/bin/env python3
"""Run the AI Data Analyst Agent locally for quick testing.

Executes the analysis flow directly without creating a Prefect
deployment. Useful for development and debugging.

Usage:
    python scripts/run_local.py
    python scripts/run_local.py --config config/default.yaml
    python scripts/run_local.py --help
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
import sys
from pathlib import Path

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


def build_local_flow(config_path: str | None = None):
    """Build the analysis flow for local execution.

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

    @flow(name="ai-data-analyst-local", log_prints=True)
    async def analyze_dataset_local() -> DataAnalysis:
        """Run AI analysis locally without deployment."""
        print("Preparing dataset...")
        df = create_sample_dataset()
        print(f"Dataset shape: {df.shape}\n")

        print("Initializing AI data analyst...")
        agent = create_data_analyst_agent(config_path)

        print("Running AI analysis...\n")
        result = await agent.run(analysis_prompt, deps=df)

        print(result.output)
        return result.output

    return analyze_dataset_local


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

    logger.info("Running AI data analyst locally...")
    flow_fn = build_local_flow(args.config)
    asyncio.run(flow_fn())


if __name__ == "__main__":
    main()
