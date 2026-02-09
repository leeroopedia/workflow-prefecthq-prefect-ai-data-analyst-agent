"""Dataset preparation and loading.

Provides utilities for creating or loading the pandas DataFrame that
the AI agent will analyze. In production, replace the sample generator
with your own data source (database, file, API, etc.).
"""

from __future__ import annotations

import pandas as pd
from prefect import task


@task
def create_sample_dataset() -> pd.DataFrame:
    """Generate a sample sales dataset with intentional anomalies.

    Creates a 100-row DataFrame with four columns (product, sales, region,
    month). The last two rows contain anomalous sales values (1000 and 2000)
    that the AI agent should detect.

    In production, replace this with real data loading logic.

    Returns:
        A pandas DataFrame with sample sales data.
    """
    data = {
        "product": ["Widget", "Gadget", "Doohickey", "Widget", "Gadget"] * 20,
        "sales": [100, 150, 200, 110, 145] * 19
        + [100, 150, 200, 1000, 2000],  # Last 2 are anomalies
        "region": ["North", "South", "East", "West", "Central"] * 20,
        "month": [1, 2, 3, 4, 5] * 20,
    }
    return pd.DataFrame(data)
