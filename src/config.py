from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"
SYNTHETIC_DIR = DATA_DIR / "synthetic"
GROUND_TRUTH_DIR = SYNTHETIC_DIR / "ground_truth"

# Reproducibility
RANDOM_SEED = 42

# Simulation configuration
NUM_OFFICES = 15
NUM_PATIENTS = 10_000
SIMULATION_YEARS = 3

SIMULATION_START = "2024-01-01"
SIMULATION_END = "2026-12-31"

# Office configuration
OFFICE_PROFILES = {
    "high_performing": 2,
    "average": 8,
    "struggling": 2,
    "operational_challenges": 3,
}

OFFICE_TYPES = ["managed", "partner"]

REGIONS = [
    "North",
    "South",
    "East",
    "West",
    "Central",
]