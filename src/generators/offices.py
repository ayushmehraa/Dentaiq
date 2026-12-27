
import numpy as np
import pandas as pd

from faker import Faker

from src.config import (
    RANDOM_SEED,
    NUM_OFFICES,
    OFFICE_PROFILES,
    OFFICE_TYPES,
    STATES,
    SYNTHETIC_DIR,
    GROUND_TRUTH_DIR,
)


def generate_offices():

    # Independent, reproducible random generators
    rng = np.random.default_rng(RANDOM_SEED)

    fake = Faker("en_US")
    fake.seed_instance(RANDOM_SEED)

    # Create office personalities
    profiles = []

    for profile, count in OFFICE_PROFILES.items():
        profiles.extend([profile] * count)

    rng.shuffle(profiles)

    if len(profiles) != NUM_OFFICES:
        raise ValueError(
            "Office profile counts must equal NUM_OFFICES"
        )

    office_records = []
    hidden_records = []

    for i in range(NUM_OFFICES):

        office_id = i + 1
        profile = profiles[i]

        # Office characteristics
        office_type = rng.choice(
            OFFICE_TYPES,
            p=[0.7, 0.3]
        )

        state = rng.choice(STATES)

        opened_date = pd.Timestamp(
            "2010-01-01"
        ) + pd.Timedelta(
            days=int(rng.integers(0, 14 * 365))
        )

        office_name = (
            f"{fake.company()} Dental Office {office_id:02d}"
        )

        # Hidden operational characteristics
        # These are NOT exported to the normal office table.

        quality_ranges = {
            "high_performing": (0.80, 0.95),
            "average": (0.45, 0.70),
            "struggling": (0.20, 0.40),
            "operational_challenges": (0.15, 0.55),
        }

        q_low, q_high = quality_ranges[profile]

        operational_quality = float(
            rng.uniform(q_low, q_high)
        )

        staffing_stability = float(
            np.clip(
                operational_quality
                + rng.normal(0, 0.10),
                0,
                1
            )
        )

        scheduling_efficiency = float(
            np.clip(
                operational_quality
                + rng.normal(0, 0.10),
                0,
                1
            )
        )

        office_records.append({
            "office_id": office_id,
            "office_name": office_name,
            "office_type": office_type,
            "state": state,
            "opened_date": opened_date.date(),
        })

        hidden_records.append({
            "office_id": office_id,
            "office_profile": profile,
            "operational_quality": operational_quality,
            "staffing_stability": staffing_stability,
            "scheduling_efficiency": scheduling_efficiency,
        })

    offices_df = pd.DataFrame(office_records)

    hidden_df = pd.DataFrame(hidden_records)

    # Create output directories
    SYNTHETIC_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    GROUND_TRUTH_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Export separate datasets
    offices_df.to_csv(
        SYNTHETIC_DIR / "offices.csv",
        index=False
    )

    hidden_df.to_csv(
        GROUND_TRUTH_DIR / "office_traits.csv",
        index=False
    )

    return offices_df, hidden_df


if __name__ == "__main__":

    offices, hidden = generate_offices()

    print("\nGenerated offices:")
    print(offices)

    print("\nOffice count:")
    print(len(offices))

    print("\nOffice types:")
    print(offices["office_type"].value_counts())

    print("\nFiles generated successfully.")
    print(offices.columns)
    print(offices.shape)
    print(offices.isnull().sum())
    print(offices["office_id"].is_unique)