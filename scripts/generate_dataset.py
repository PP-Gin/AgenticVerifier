import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.utils.template_generator import PaymentTemplateGenerator, PaymentData
import json
from tqdm import tqdm

def generate_dataset(n_samples: int = 100, output_dir: str = "data/synthetic"):
    """Generate synthetic payment dataset"""
    
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    legitimate_dir = output_path / "legitimate"
    tampered_dir = output_path / "tampered"
    legitimate_dir.mkdir(exist_ok=True)
    tampered_dir.mkdir(exist_ok=True)
    
    generator = PaymentTemplateGenerator()
    metadata = []
    
    tampering_types = ["amount_change", "date_change", "name_change"]
    
    print(f"Generating {n_samples} payment screenshots...")
    
    for i in tqdm(range(n_samples)):
        # Generate random payment
        payment = generator.generate_random_payment()
        
        # Create legitimate image
        img = generator.create_template(payment)
        legit_path = legitimate_dir / f"payment_{i:04d}.png"
        img.save(legit_path)
        
        # Create tampered version
        tampering_type = tampering_types[i % len(tampering_types)]
        tampered_img = generator.apply_tampering(img, tampering_type)
        tampered_path = tampered_dir / f"payment_{i:04d}_tampered.png"
        tampered_img.save(tampered_path)
        
        # Store metadata
        metadata.append({
            'id': i,
            'legitimate_path': str(legit_path),
            'tampered_path': str(tampered_path),
            'tampering_type': tampering_type,
            'amount': payment.amount,
            'currency': payment.currency,
            'date': payment.date.isoformat(),
            'reference': payment.reference,
            'sender': payment.sender_name,
            'recipient': payment.recipient_name,
            'bank': payment.bank_name
        })
    
    # Save metadata
    with open(output_path / "metadata.json", 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n✓ Generated {n_samples} legitimate + {n_samples} tampered images")
    print(f"✓ Saved to: {output_path}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--samples', type=int, default=50, help='Number of samples to generate')
    parser.add_argument('--output', type=str, default='data/synthetic', help='Output directory')
    
    args = parser.parse_args()
    
    generate_dataset(args.samples, args.output)
