"""What this module will do: Take our campaign definitions and generate one record per campaign per month, indicating whether the campaign is active.

It will not generate clicks, impressions, conversions, or costs"""

from src.config import RANDOM_SEED

import numpy as np 
import pandas as pd

MONTHS = list(range(1,13))

# Mild seasonal variation.
# These are provisional simulation weights, not industry benchmarks.
SEASONALITY_WEIGHTS = np.array([
    1.00,  # Jan
    0.99,  # Feb
    1.00,  # Mar
    1.01,  # Apr
    1.02,  # May
    1.03,  # Jun
    1.03,  # Jul
    1.02,  # Aug
    1.00,  # Sep
    0.99,  # Oct
    0.98,  # Nov
    0.99   # Dec
])

ACTIVITY_RANGES = {
    "continuous":{
        "Google Ads": (9, 12),
        "Meta Ads": (6, 12),
    },
    "periodic":{
        "Google Ads": (3, 7),
        "Meta Ads": (2 , 6),
    },
    "organic_referral":{
        "Google Ads": (0, 7),
        "Meta Ads": (0 , 2),
    },
}

def generate_campaign_schedule(campaign_definitions: pd.DataFrame, seed:int=RANDOM_SEED)->pd.DataFrame:
    required_columns = [
        "campaign_id",
        "office_id",
        "platform",
        "year",
        "marketing_strategy"
    ]
    
    missing_columns = [ column for column in required_columns if column not in campaign_definitions]
    if missing_columns:
        raise ValueError(f'Missing required columns: {missing_columns}')
    
    if campaign_definitions.empty:
        raise ValueError("campaign definitions cannot be empty")
    
    if campaign_definitions['campaign_id'].duplicated().any():
        raise ValueError("Duplicated camapgin id found")
    
    if campaign_definitions[required_columns].isnull().sum().any():
        raise ValueError("Required campaign fields contain null values.")
    
    valid_platforms = ["Google Ads", "Meta Ads"]
    
    if not campaign_definitions['platform'].isin(valid_platforms).all():
        raise ValueError("Invalid advertising platform found.")
    
    if not campaign_definitions['marketing_strategy'].isin(ACTIVITY_RANGES).all():
        raise ValueError("Invalid advertising platform found.")
    
    rng  = np.random.default_rng(seed)
    
    weights = SEASONALITY_WEIGHTS / SEASONALITY_WEIGHTS.sum()
    
    records = []
    
    for _, campaign in campaign_definitions.iterrows():
        campaign_id = campaign["campaign_id"]
        office_id = campaign["office_id"]
        platform = campaign['platform']
        year = int(campaign['year'])
        strategy = campaign["marketing_strategy"]
        
        min_month, max_month = ACTIVITY_RANGES[strategy][platform]
        
        # Randomly select how many months this campaigns operates
        active_month_count = int(
            rng.integers(min_month, max_month + 1)
        )
        
        # Select active months without replacement
        if active_month_count > 0:
            active_months = rng.choice(
                MONTHS,
                size = active_month_count,
                replace = False,
                p = weights,
            )
            active_months = set(active_months)
        else :
            active_months = set()
        
        # Create one record for every month.
        for month in MONTHS:
            
            records.append({
                "campaign_id" : campaign_id,
                "office_id" : office_id,
                "platform" : platform,
                "year" : year,
                "month" : month,
                "is_active" : month in active_months,
            })
            
        schedule_df = pd.DataFrame(records)
        
        # Final validation
        if schedule_df.duplicated(["campaign_id", "year", "month"]).any():
            raise ValueError("Duplicate campaign-month records found.")
            
        if not schedule_df.groupby("campaign_id").size().eq(12).all():
            raise ValueError("Every campaign must have 12 monthly records.")
            
    return schedule_df