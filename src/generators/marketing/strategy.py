
import pandas as pd
import numpy as np

from src.config import RANDOM_SEED


def assign_marketing_strategies(
    offices: pd.DataFrame,
    seed: int = RANDOM_SEED
) -> pd.DataFrame:

    required_columns = ["office_id", "office_name"]

    missing_columns = [
        column for column in required_columns
        if column not in offices.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if offices["office_id"].duplicated().any():
        raise ValueError("Duplicate office_id values found.")

    if len(offices) != 15:
        raise ValueError(
            f"Expected 15 offices, received {len(offices)}."
        )

    strategies = (
        ["continuous"] * 4
        + ["periodic"] * 6
        + ["organic_referral"] * 5
    )

    rng = np.random.default_rng(seed)
    assigned_strategies = rng.permutation(strategies)

    result = offices[required_columns].copy()

    result["marketing_strategy"] = assigned_strategies

    return result
