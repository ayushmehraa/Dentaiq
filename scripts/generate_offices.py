from pathlib import Path

from src.generators.offices import generate_offices

def main():
    # Generate Office Data
    offices = generate_offices()
    
    # Define output path
    output_dir = Path('data/synthetic/ground_truth')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # save generated offices
    output_path = output_dir/"offices.csv"
    offices.to_csv(output_path, index = False)
    print(f'Generated {len(offices)} Offices')
    print(f'Saved toL {output_path}')
    
if __name__== "__main__":
    main()
    