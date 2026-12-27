import numpy as np
import pandas as pd

from faker import Faker

def generate_patients(n_patients:int = 10_000, seed:int=42)->pd.DataFrame:
    """
    Generate a synthetic master patient registry.

    Each row represents one unique synthetic person.
    This dataset is hidden ground truth and is not a PMS export.
    """
    if not isinstance(n_patients, int) or isinstance(n_patients, bool) or n_patients <= 0:
        raise ValueError("n_patients must be a positive integer.")
    
    if n_patients<=0:
        raise ValueError("n_patients should be greater than 0")
    
    # Reproducibility
    rng = np.random.default_rng(seed)
    faker = Faker("en_US")
    Faker.seed_instance(seed)
    
    patients = []
    
    for i in range(1, n_patients+1):
        patient = {
            "person_id": f"Person_{i:05d}",
            "patient_name":faker.name(),
            "phone_number": faker.numerify("##########"),
            "email": f"person_{i:05d}@example.com",
            "hidden_reliability": round(
                rng.beta(5, 2), 4
            )
        }
        patients.append(patient)
    
    return pd.DataFrame(patients) 


# patients = generate_patients()
# print("Shape:", patients.shape)

# print("Unique person IDs:",
#       patients["person_id"].nunique())

# print("Duplicate IDs:",
#       patients["person_id"].duplicated().sum())

# print("\nMissing values:")
# print(patients.isnull().sum())

# print("\nReliability statistics:")
# print(patients["hidden_reliability"].describe())

# print("\nSample records:")
# print(patients.head())

# print("Duplicate phone numbers:",
#       patients["phone_number"].duplicated().sum())

# print("Duplicate emails:",
#       patients["email"].duplicated().sum())