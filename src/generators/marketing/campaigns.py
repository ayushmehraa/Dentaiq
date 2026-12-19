import pandas as pd
from src.config import RANDOM_SEED

PLATFORMS = [
    "Google Ads",
    "Meta Ads"
]

def generate_campaign_definitions(
    marketing_strategy : pd.DataFrame,
    years : list,
    seed : int = RANDOM_SEED
) -> pd.DataFrame:
    
    required_columns = [
        "office_id",
        "office_name",
        "marketing_strategy"
    ]
    
    missing_columns = [
            column for column in required_columns
            if column not in marketing_strategy.columns
        ]
    
    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
            )
    
    if marketing_strategy["office_id"].duplicated().any():
            raise ValueError("Duplicate office_id values found.")
    
    
    if not marketing_strategy['marketing_strategy'].isin(
        ["continuous", "periodic", "organic_referral"]
    ).all():
        raise ValueError("Invalid marketing strategy found")
    
    records = []
    
    for year in years:
        for _, office in marketing_strategy.iterrows():
            office_id = office["office_id"]
            for platform in PLATFORMS:
                campaign_id = (
                    f"OFF{office_id:02d}_"
                    f"{'GGL' if platform == 'Google Ads' else 'META'}_"
                    f"{year}_01"
                )

                records.append({
                    "campaign_id": campaign_id,
                    "office_id": office_id,
                    "platform": platform,
                    "campaign_name": (
                        f"Office {office_id:02d} "
                        f"{platform} Campaign {year}"
                    ),
                    "year": year,
                    "initial_monthly_budget": 500.0
                })
    return pd.DataFrame(records)

