import numpy as np
import pandas as pd
from src.config import RANDOM_SEED

SPENDING_CATEGORIES = [
    "near_full",
    "moderate_underspend",
    "significant_underspend",
    "slight_overspend"
]

SPENDING_PROBABILITIES = [0.60, 0.20, 0.10, 0.10]

SPENDING_RANGES = {
    "near_full": (0.90, 1.00),
    "moderate_underspend": (0.75, 0.90),
    "significant_underspend": (0.50, 0.75),
    "slight_overspend": (1.00, 1.10)
}

CPM_RANGES = {
    "Google Ads": (10.0, 25.0),
    "Meta Ads": (6.0, 18.0)
}

CTR_RANGES = {
    "Google Ads": (0.02, 0.08)
}

FREQUENCY_RANGES = {
    "Meta Ads": (1.5, 3.5)
}

CONVERSION_RATE_RANGES = {
    "Google Ads": (0.03, 0.12),
    "Meta Ads": (0.01, 0.06)
}


def generate_monthly_performance(
    campaign_definitions: pd.DataFrame, campaign_schedule:pd.DataFrame, seed = RANDOM_SEED, budget_overrides: dict | None = None, rng=None,)-> pd.DataFrame:
    """
    Generate monthly synthetic campaign performance.

    Generates:
    - Allocated budget
    - Spending category
    - Spending rate
    - Actual cost
    - CPM
    - Impressions
    - Google Ads clicks and CTR
    - Meta Ads reach and frequency

    Returns:
        pandas.DataFrame
    """
    
    
    required_campaign_columns = [
        "campaign_id",
        "office_id",
        "platform",
        "initial_monthly_budget"
    ]

    required_schedule_columns = [
        "campaign_id",
        "year",
        "month",
        "is_active"
    ]
    
    missing_campaign_columns = [
        col for col in required_campaign_columns
        if col not in campaign_definitions.columns
    ]

    missing_schedule_columns = [
        col for col in required_schedule_columns
        if col not in campaign_schedule.columns
    ]
    
    if missing_campaign_columns:
        raise ValueError(
            f"Missing campaign columns: {missing_campaign_columns}"
        )

    if missing_schedule_columns:
        raise ValueError(
            f"Missing schedule columns: {missing_schedule_columns}"
        )

    if campaign_definitions.empty or campaign_schedule.empty:
        raise ValueError("Input DataFrames cannot be empty.")

    if campaign_definitions["campaign_id"].duplicated().any():
        raise ValueError("Duplicate campaign IDs found.")

    if campaign_schedule.duplicated(
        ["campaign_id", "year", "month"]
    ).any():
        raise ValueError("Duplicate campaign-month records found.")
    
    if campaign_schedule["is_active"].isna().any():
        raise ValueError("Missing is_active values found.")

    if not campaign_schedule["is_active"].isin([True, False]).all():
        raise ValueError("is_active must contain boolean values.")

    if not campaign_definitions["platform"].isin(CPM_RANGES.keys()).all():
        raise ValueError("Unsupported platform found.")
    
    if (
        campaign_definitions["initial_monthly_budget"].isna().any()
        or
        (campaign_definitions["initial_monthly_budget"] <= 0).any()
    ):
        raise ValueError("Invalid initial campaign budget found.")
    
    if rng is None:
        rng = np.random.default_rng(seed)
    
    # Only active campaign-month combination generate performance
    active_schedule = campaign_schedule.loc[campaign_schedule["is_active"]].copy()

    # Remove columns already available in campaign_schedule
    active_schedule = active_schedule.drop(
        columns=["office_id", "platform"],
        errors="ignore"
    )

    # Attach campaign-level information
    monthly_data = active_schedule.merge(
        campaign_definitions[
            required_campaign_columns
        ],
        on="campaign_id",
        how="left",
        validate="many_to_one",
        indicator=True
    )
    
    if not (monthly_data["_merge"] == "both").all():
        raise ValueError(
            "Schedule contains campaign IDs missing from definitions."
        )
    
    monthly_data = monthly_data.drop(columns="_merge")
    
    monthly_data = monthly_data.sort_values(
        ["campaign_id", "year", "month"]
    ).reset_index(drop=True)
    
    # print("\nDEBUG - Monthly data columns:")
    # print(monthly_data.columns.tolist())

    # print("\nDEBUG - Campaign definition columns:")
    # print(campaign_definitions.columns.tolist())

    # print("\nDEBUG - Schedule columns:")
    # print(campaign_schedule.columns.tolist())

    records = []
    
    for _, row in monthly_data.iterrows():
        
        # print("\nDEBUG - Current row:")
        # print(row)
        # print("\nDEBUG - Row index:")
        # print(row.index.tolist())

        # platform = row["platform"]
        platform = row["platform"]

        if budget_overrides is not None:
            allocated_budget = float(
                budget_overrides.get(
                    row["campaign_id"],
                    row["initial_monthly_budget"]
                )
            )
        else:
            allocated_budget = float(row["initial_monthly_budget"])

        if not np.isfinite(allocated_budget) or allocated_budget <= 0:
            raise ValueError(
                f"Invalid allocated budget for campaign: {row['campaign_id']}"
            )
        
        spending_category = rng.choice(
            SPENDING_CATEGORIES,
            p = SPENDING_PROBABILITIES
        )
        
        min_rate, max_rate = SPENDING_RANGES[spending_category]
        
        spending_rate = round(rng.uniform(min_rate, max_rate), 4)
        
        actual_cost = round(allocated_budget * spending_rate, 2)
        
        # Generate platform specific CPM
        min_cpm, max_cpm = CPM_RANGES[platform]
        cpm = round(rng.uniform(min_cpm, max_cpm), 2)
        
        impressions = int(round((actual_cost / cpm) * 1000))
        
        if platform == "Google Ads":

            min_ctr, max_ctr = CTR_RANGES[platform]

            ctr = round(
                float(rng.uniform(min_ctr, max_ctr)),
                4
            )

            clicks = int(round(impressions * ctr))

            reach = None
            frequency = None

            # Generate platform-reported conversions
            min_conversion_rate, max_conversion_rate = (
                CONVERSION_RATE_RANGES[platform]
            )

            conversion_rate = float(
                rng.uniform(
                    min_conversion_rate,
                    max_conversion_rate
                )
            )

            conversions = int(
                round(clicks * conversion_rate)
            )


        # ----------------------------------------------
        # 6E. Generate Meta Ads reach and results
        # ----------------------------------------------

        elif platform == "Meta Ads":

            min_frequency, max_frequency = FREQUENCY_RANGES[platform]

            frequency = round(
                float(
                    rng.uniform(
                        min_frequency,
                        max_frequency
                    )
                ),
                4
            )

            reach = int(round(impressions / frequency))

            clicks = None
            ctr = None

            # Generate platform-reported results
            min_conversion_rate, max_conversion_rate = (
                CONVERSION_RATE_RANGES[platform]
            )

            conversion_rate = float(
                rng.uniform(
                    min_conversion_rate,
                    max_conversion_rate
                )
            )

            conversions = int(
                round(reach * conversion_rate)
            )
        
        # ----------------------------------------------
        # 6F. Calculate CPC and CPA
        # ----------------------------------------------

        if platform == "Google Ads":
            cpc = round(actual_cost / clicks, 2) if clicks > 0 else 0

        elif platform == "Meta Ads":
            cpc = round(actual_cost / reach, 2) if reach > 0 else 0

        cpa = (
            float(np.round(actual_cost / conversions, 2))
            if conversions > 0
            else 0.0
        )
        
        
        records.append({
            "campaign_id": row["campaign_id"],
            "office_id": row["office_id"],
            "platform": platform,
            "year": row["year"],
            "month": row["month"],
            "allocated_budget": round(allocated_budget, 2),
            "spending_category": spending_category,
            "spending_rate": round(spending_rate, 4),
            "actual_cost": actual_cost,
            "cpm": round(cpm, 2),
            "impressions": impressions,
            "clicks": clicks,
            "reach": reach,
            "ctr": round(clicks / impressions, 4) if clicks is not None else None,
            "frequency": round(impressions / reach, 4) if reach is not None else None,
            "conversions": conversions,
            "conversion_rate": round(conversion_rate, 4),
            "cpc": cpc,
            "cpa": cpa
        })
        
    performance_df = pd.DataFrame(records)
    # Use nullable integers because each platform has
    # one count metric that does not apply.
    performance_df["clicks"] = performance_df["clicks"].astype(
        "Int64"
    )

    performance_df["reach"] = performance_df["reach"].astype(
        "Int64"
    )
    return performance_df      
