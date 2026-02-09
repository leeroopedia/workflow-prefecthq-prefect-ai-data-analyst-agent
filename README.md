# AI Data Analyst Agent

> Build a resilient AI data analyst using Prefect and pydantic-ai that analyzes datasets, detects anomalies, and generates structured insights with automatic retry handling.

## Overview

### What is this?

An AI-powered data analysis pipeline that uses a large language model (LLM) to automatically inspect a dataset, calculate statistics, detect anomalies, and produce actionable recommendations. The agent decides which analyses to run on its own -- you provide the data and a prompt, and it returns structured results.

### Why use this?

Writing custom analysis code for every new dataset is slow and repetitive. This workflow lets an LLM-powered agent choose and execute the right analyses automatically, while Prefect handles the hard parts of production reliability: automatic retries on LLM failures, timeouts, full observability of every decision the agent makes, and idempotent re-runs so you never duplicate work.

### When to use this?

Use this workflow when you need to:

- Analyze tabular data without writing bespoke analysis scripts
- Generate automated data quality or anomaly detection reports
- Build LLM-based pipelines that must be resilient to API failures
- Get full observability into what an AI agent is doing at each step

**Example use cases:**
- Automated daily sales data quality reports
- Anomaly detection across multiple datasets in a data warehouse
- On-demand dataset profiling triggered from a Prefect deployment
- Building blocks for more complex multi-agent data pipelines

---

## Quick Start

### Prerequisites

- Python 3.10+
- An [OpenAI API key](https://platform.openai.com/api-keys) (the default model is `gpt-4o`)
- (Optional) A running [Prefect server](https://docs.prefect.io/v3/get-started/install) for the UI dashboard

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-prefecthq-prefect-ai-data-analyst-agent.git
cd workflow-prefecthq-prefect-ai-data-analyst-agent
pip install -r requirements.txt
```

### Set your API key

```bash
export OPENAI_API_KEY="your-key-here"
```

### Run locally (quick test)

```bash
python scripts/run_local.py
```

### Deploy as a Prefect service

```bash
# Start the Prefect server (separate terminal)
prefect server start

# Serve the flow as a deployment
python scripts/run_analysis.py --config config/default.yaml
```

Then trigger a run from the Prefect UI at `http://localhost:4200` or via CLI:

```bash
prefect deployment run ai-data-analyst/ai-data-analyst-deployment --watch
```

---

## Project Structure

```
workflow-prefecthq-prefect-ai-data-analyst-agent/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Agent, retry, and deployment settings
├── src/
│   ├── __init__.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py            # DataAnalysis Pydantic output model
│   ├── tools/
│   │   ├── __init__.py
│   │   └── analysis.py           # Tools the AI agent can invoke
│   ├── agent/
│   │   ├── __init__.py
│   │   └── analyst.py            # Agent factory and configuration
│   └── data/
│       ├── __init__.py
│       └── dataset.py            # Dataset preparation (sample data)
├── scripts/
│   ├── run_analysis.py           # Serve as Prefect deployment
│   └── run_local.py              # Local execution for testing
└── tests/
    ├── __init__.py
    └── test_tools.py             # Unit tests for tool functions
```

**Why this structure?** The workflow combines AI agent orchestration with data analysis. Separating tools, models, agent configuration, and data loading into their own modules makes each concern independently testable and swappable -- for example, you can replace `src/data/dataset.py` with your own data loader without touching the agent logic.

---

## Configuration

All settings live in `config/default.yaml`. You can also pass `--config path/to/custom.yaml` to the scripts.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `llm.model` | pydantic-ai model identifier | `openai:gpt-4o` |
| `llm.system_prompt` | Instructions given to the agent | See `config/default.yaml` |
| `retry.model.retries` | Max retries for LLM calls | `3` |
| `retry.model.retry_delay_seconds` | Backoff schedule for LLM retries | `[1.0, 2.0, 4.0]` |
| `retry.model.timeout_seconds` | Timeout per LLM call | `60.0` |
| `retry.tool.retries` | Max retries for tool calls | `2` |
| `retry.tool.retry_delay_seconds` | Backoff schedule for tool retries | `[0.5, 1.0]` |
| `anomaly_detection.threshold` | Std-dev threshold for anomaly detection | `3.0` |
| `analysis.prompt` | The prompt sent to the AI agent | See `config/default.yaml` |
| `deployment.name` | Prefect deployment name | `ai-data-analyst-deployment` |
| `deployment.tags` | Prefect deployment tags | `[ai, pydantic-ai, data-analysis]` |

---

## Detailed Usage

### Step-by-Step Guide

1. **Prepare Dataset** -- The `create_sample_dataset` task generates a 100-row sales DataFrame with intentional anomalies. Replace `src/data/dataset.py` with your own data source for production use.

2. **Configure Agent** -- A pydantic-ai `Agent` is created with three tools (`get_column_info`, `calculate_statistics`, `detect_anomalies`) and a system prompt that guides analysis strategy.

3. **Wrap for Durability** -- The agent is wrapped with `PrefectAgent`, which turns every LLM call and tool invocation into a Prefect task with its own retry policy and timeout.

4. **Run Analysis** -- The agent is invoked with a prompt and the DataFrame. It autonomously decides which tools to call, in what order, and generates structured findings.

5. **Return Results** -- A validated `DataAnalysis` Pydantic model is returned, containing a summary, 3-5 key findings, 3-5 recommendations, and the list of columns analyzed.

### Using a Different LLM

Edit `config/default.yaml` (or create a new YAML file):

```yaml
llm:
  model: "anthropic:claude-sonnet-4-5-20250929"
```

Then run:

```bash
python scripts/run_local.py --config config/custom.yaml
```

### Using Your Own Data

Replace the `create_sample_dataset` function in `src/data/dataset.py` with your data loading logic. The function must return a `pd.DataFrame` and be decorated with `@task`.

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/
```

Tests verify the tool functions independently of any LLM, using a fake `RunContext` with a small DataFrame.

### Code Style

The project follows standard Python conventions with type hints on all function signatures. Format with:

```bash
pip install ruff
ruff format .
ruff check .
```

---

## References

- [Prefect Documentation](https://docs.prefect.io)
- [pydantic-ai Documentation](https://ai.pydantic.dev)
- [PrefectAgent / Durable Execution](https://ai.pydantic.dev/durable_execution/prefect/)
- [Source Example](https://github.com/PrefectHQ/prefect/blob/main/examples/ai_data_analyst_with_pydantic_ai.py)

---

## License

This project is provided as a reference implementation. See the [Prefect repository](https://github.com/PrefectHQ/prefect) for license details.
