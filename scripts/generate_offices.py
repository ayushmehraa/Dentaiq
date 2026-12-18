
from pathlib import Path

from src.generators.offices import generate_offices


def main():
    # Generate office data
    offices = generate_offices()

    # Define output directory
    output_dir = Path("data/synthetic/ground_truth")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save generated offices
    output_path = output_dir / "offices.csv"
    offices.to_csv(output_path, index=False)

    print(f"Generated {len(offices)} offices.")
    print(f"Saved to: {output_path}")


if __name__ == "__main__":
    main()
