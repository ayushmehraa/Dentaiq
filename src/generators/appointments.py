import numpy as np
import pandas as pd

from faker import Faker

from src.config import RANDOM_SEED

def generate_provider_operatory_rosters(offices:pd.DataFrame, seed:int = RANDOM_SEED)-> tuple[pd.DataFrame, pd.DataFrame]:
    required_columns = {'office_id', 'office_name'}
    missing = required_columns - set(offices.columns)
    
    if missing:
        raise ValueError("Missing Office Columns {missing}")
    
    if offices.empty:
        raise ValueError("Offices cannot be empty.")

    if offices["office_id"].isna().any():
        raise ValueError("Office IDs cannot be null.")

    if offices["office_id"].duplicated().any():
        raise ValueError("Office IDs must be unique.")
    
    rng = np.random.default_rng(seed)
    
    fake = Faker("en_US")
    fake.seed_instance(seed)
    
    # Creating a shared pool of providers
    provider_pool_size = max(30, len(offices) * 3)
    provider_pool = []
    
    for i in range(provider_pool_size):
        provider_pool.append({
            "provider_id" : f"PROV {i + 1:03d}",
            "provider_name" : fake.unique.name(),
        })
    
    provider_records = []
    operatory_records = [] 
    
    for office in offices.itertuples(index=False):
        office_id = office.office_id
        office_name = office.office_name
        
        # Assign 3-6 providers to each office
        provider_count = int(rng.integers(3,7))
        
        selected_indices = rng.choice(provider_pool_size, size=provider_count, replace = False)
        
        for index in selected_indices:
            provider = provider_pool[index]
            
            provider_records.append({
                "office_id" : office_id,
                "office_name" : office_name,
                "provider_id" : provider["provider_id"],
                "provider_name" : provider["provider_name"],
                
            }) 
        
        operatory_count = int(rng.integers(4, 9))
        
        for i in range(1 , operatory_count + 1):
            
            operatory_records.append({
                "office_id" : office_id,
                                "office_name" : office_name,
                                "operatory_id" : f"OP{i:02d}",
                                "operatory_name" : f"Operatory {i}",
                                
            })
    providers_df = pd.DataFrame(provider_records)
    operatories_df = pd.DataFrame(operatory_records)
    
    return providers_df, operatories_df

def generate_appointment_detail_report(offices: pd.DataFrame, patients:pd.DataFrame, providers:pd.DataFrame, operatories: pd.DataFrame, start_date:str = "2024-01-01", end_date:str = "2026-12-31", n_appointments: int = 30_000, seed:int = RANDOM_SEED,)->pd.DataFrame:
    
    rng = np.random.default_rng(seed)
    
    # validate inputs
    if n_appointments < 0:
        raise ValueError("n_appointments must be greater than 0")
    
    required = {
        "offices" : (offices, {"office_id", "office_name"}),
        "patients" : (patients, {"person_id", "patient_name"}),
        "providers" : (providers, {"office_id" ,"provider_id", "provider_name"}),
        "operatories" : (operatories, {"office_id", "operatory_id", "operatory_name"})
    }
    
    for name, (df, columns) in required.items():
        missing = columns - set(df.columns)
        
        if missing:
            raise ValueError(f"{name} is missing columns: {missing}")
        
        if df.empty:
            raise ValueError(f"{name} cannot be empty")
        
        start = pd.Timestamp(start_date)
        end = pd.Timestamp(end_date)
        
        if start > end:
            raise ValueError("start_date cannot be after end_date")
        
        # prepare office, provider, and operatory looksup
        
        office_lookup = offices.set_index("office_id")["office_name"].to_dict()
        
        provider_lookup = {office_id: group.reset_index(drop=True) for office_id, group in providers.groupby("office_id")}
        
        operatory_lookup = {office_id: group.reset_index(drop=True) for office_id, group in operatories.groupby("office_id")}
        
        for office_id in offices["office_id"]:
            if office_id not in provider_lookup:
                raise ValueError(f"No providers found for office {office_id}")
        
            if office_id not in operatory_lookup:
                raise ValueError(f"No operatories found for office {office_id}")
        
        # Appointment status distribution
        statuses = [
            "Checked Out",
            "Scheduled Missed",
            "Unconfirmed Missed",
            "Confirmed Missed",
            "Left Msg Missed",
            "Scheduled",
            "Confirmed",
            "Left Msg",
        ]

        status_probabilities = [
            0.7225,
            0.0400,
            0.0300,
            0.0300,
            0.0275,
            0.0600,
            0.0600,
            0.0300,
        ]
        
        insurance_carriers = [
            "Delta Dental",
            "MetLife",
            "Cigna",
            "Aetna",
            "United Healthcare",
            "Guardian",
            "Humana",
            "Principal",
        ]
        
        # Synthetic procedure examples
        procedures = [
            "D0220 8 PA",
            "D2392 14 OL",
            "D4341 UL SRP",
            "D1351 12 O Sealant",
            "D1110 Adult Prophy",
            "D0150 Comprehensive Exam",
            "D2740 3 Crown",
            "D7140 Extraction",
            "ZNSEAT",
            "ZD0099 31",
            "ZFDPNPE",
        ]

        created_by_options = [
            "Front Desk",
            "Reception",
            "Office Admin",
            "Scheduling Team",
            "Staff Member",
        ]
        
        appointment_notes = [
            "Patient requested morning appointment",
            "Follow-up visit",
            "Patient confirmed appointment",
            "Rescheduled by patient",
            "Routine appointment",
        ]
    
    # Patient ID mapping:
    # Some patients retain the same PMS ID across offices.
    # Others receive different IDs at different offices.
    shared_patient_id = rng.random(len(patients)) < 0.70
    
    patient_id_map = {}
    chart_map = {}

    next_patient_id = 1
    next_chart_id = 1

    records = []

    total_days = (end - start).days + 1
    
    for i in range(n_appointments):
        office_index = int(rng.integers(0, len(offices)))
        office = offices.iloc[office_index]
        
        office_id = office['office_id']
        office_name = office_lookup[office_id]
        
        patient_index = int(rng.integers(0, (len(patients))))
        patient = patients.iloc[patient_index]
        
        person_id = patient["person_id"]
        
        # Assign PMS Patient ID
        if shared_patient_id[patient_index]:
            patient_key = ("shared", person_id)
        else:
            patient_key = (office_id, person_id)

        if patient_key not in patient_id_map:
            patient_id_map[patient_key] = f"PAT{next_patient_id:06d}"
            next_patient_id += 1
            
        patient_id = patient_id_map[patient_key]
        
        chart_key = (office_id, person_id)
        
        if chart_key not in chart_map:
            chart_map[chart_key] = f"CH{next_chart_id:06d}"
            next_chart_id += 1
        
        chart_number = chart_map[chart_key]
        
        # assign provider
        office_providers = provider_lookup[office_id]
        provider_index = int(rng.integers(0, len(office_providers)))
        
        provider = office_providers.iloc[provider_index]
        preferred_provider = office_providers.iloc[int(rng.integers(0, len(office_providers)))]["provider_name"]
        
        # Assign operatory
        office_operatories = operatory_lookup[office_id]

        operatory = office_operatories.iloc[int(rng.integers(0, len(office_operatories)))]

        # Generate appointment date
        appointment_date = start + pd.Timedelta(days=int(rng.integers(0, total_days)))
        appointment_datetime = appointment_date + pd.Timedelta(minutes=int(rng.integers(8 * 60, 17 * 60 + 1)))
        
        # Appointment choice
        status = rng.choice(
            statuses,
            p = status_probabilities
        )
        
        # Appointment creation date
        days_before = int(rng.integers(0,61))
        created_on = appointment_datetime - pd.Timedelta(days = days_before)
        
        # Insurance information
        def select_insurance(probability):
            if rng.random() < probability:
                return rng.choice(insurance_carriers)
            return ""

        dental_primary = select_insurance(0.65)
        dental_secondary = (select_insurance(0.20) if dental_primary else "")
        
        medical_primary = select_insurance(0.05)
        medical_secondary = (select_insurance(0.05) if medical_primary else "")
        
        # Patient balance
        if rng.random() < 0.20:
            patient_balance = 0.0
        else:
            patient_balance = round(
                float(rng.uniform(10, 1500)), 2
            )
        
        # One or two procedures per appointment
        procedure_count = int(rng.choice([1, 2], p=[0.80, 0.20]))

        selected_procedures = rng.choice(
            procedures,
            size=procedure_count,
            replace=False
        )

        procedure_text = " | ".join(selected_procedures)

        # Optional appointment notes
        if rng.random() < 0.20:
            notes = rng.choice(appointment_notes)
        else:
            notes = ""

        # Build report record
        records.append({
            "Office Name": office_name,
            "Appointment ID": f"APT{i + 1:07d}",
            "Appointment Date": appointment_datetime.strftime("%m/%d/%Y"),
            "Appointment Time": appointment_datetime.strftime(
                "%m/%d/%Y %I:%M %p"
            ),
            "Appointment Length (min)": int(
                rng.choice([30, 45, 60, 90, 120])
            ),
            "Appointment Status": status,
            "Operatory ID": operatory["operatory_id"],
            "Operatory Name": operatory["operatory_name"],
            "Patient ID": patient_id,
            "Patient Name": patient["patient_name"],
            "Chart#": chart_number,
            "Patient Balance": patient_balance,
            "Dental Primary Ins Carr": dental_primary,
            "Dental Secondary Ins Carr": dental_secondary,
            "Medical Primary Ins Carr": medical_primary,
            "Medical Secondary Ins Carr": medical_secondary,
            "Pref Provider": preferred_provider,
            "Provider Name": provider["provider_name"],
            "Procedure (Code Th Surf Descr)": procedure_text,
            "Appointment Notes": notes,
            "Created On": created_on.strftime("%m/%d/%Y"),
            "Created By": rng.choice(created_by_options),
        })

    return pd.DataFrame(records)