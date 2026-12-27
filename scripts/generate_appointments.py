
from src.generators.offices import generate_offices
from src.generators.patients import generate_patients
from src.generators.appointments import (
    generate_provider_operatory_rosters,
    generate_appointment_detail_report,
)

from src.config import RANDOM_SEED, RAW_DIR


def main():
    # Generate base data
    offices, hidden_offices = generate_offices()

    patients = generate_patients(seed=RANDOM_SEED)

    # Generate provider and operatory rosters
    providers, operatories = generate_provider_operatory_rosters(
        offices,
        seed=RANDOM_SEED,
    )

    # Generate appointment report
    appointment_report = generate_appointment_detail_report(
        offices=offices,
        patients=patients,
        providers=providers,
        operatories=operatories,
        n_appointments=30_000,
        seed=RANDOM_SEED,
    )

    # Export Excel report
    output_dir = RAW_DIR / "appointments"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "Appointment_Detail_Report.xlsx"

    appointment_report.to_excel(
        output_path,
        index=False,
        engine="openpyxl",
    )

    print("Appointment report generated successfully!")
    print(f"Records: {len(appointment_report):,}")
    print(f"Columns: {len(appointment_report.columns)}")
    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    main()
