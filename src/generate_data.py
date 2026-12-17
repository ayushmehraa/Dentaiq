import numpy as np
import pandas as pd

from faker import Faker

from src.config import (
    RANDOM_SEED,
    NUM_PATIENTS,
    STATES
)

fake = Faker()
Faker.seed(RANDOM_SEED)
# state = rng

def generate_sample_patients():
    data = []
    
    for patient_id in range(1, NUM_PATIENTS+1):
        patient = {
            "patient_id" : patient_id,
            "name" : fake.name(),
            "age" : np.random.randint(12, 86),
            "city" : fake.city(),
        }
        data.append(patient)
        