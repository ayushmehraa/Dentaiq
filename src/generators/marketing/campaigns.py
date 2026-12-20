import pandas as pd
import numpy as np
from src.config import RANDOM_SEED

PLATFORMS = [
    "Google Ads",
    "Meta Ads"
]

BASE_BUDGET = 500.0
BUDGET_STD = 75.0
MIN_BUDGET = 250.0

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
    
    if marketing_strategy.empty:
        raise ValueError("Marketing strategy DataFrame is empty.")
    
    valid_strategies = [
        "continuous",
        "periodic",
        "organic_referral"
    ]

    
    if marketing_strategy["office_id"].duplicated().any():
            raise ValueError("Duplicate office_id values found.")
        
    if not marketing_strategy['marketing_strategy'].isin(
      valid_strategies
    ).all():
        raise ValueError("Invalid marketing strategy found")
    
    rng = np.random.default_rng(seed)
    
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
                
                initial_budget = max(MIN_BUDGET,rng.normal(BASE_BUDGET, BUDGET_STD))

                records.append({
                    "campaign_id": campaign_id,
                    "office_id": office_id,
                    "platform": platform,
                    "campaign_name": (
                        f"Office {office_id:02d} "
                        f"{platform} Campaign {year}"
                    ),
                    "year": year,
                    "initial_monthly_budget": round(initial_budget, 2),
                    "marketing_strategy": office["marketing_strategy"],
                })
    return pd.DataFrame(records)

