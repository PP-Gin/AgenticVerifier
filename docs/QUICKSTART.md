# Quick Start Guide

## 5-Minute Quickstart

### 1. Generate Test Data

```bash
python scripts/generate_dataset.py --samples 10
```

This creates 10 legitimate and 10 tampered payment screenshots in `data/synthetic/`.

### 2. Test the CLI

```bash
# Analyze a legitimate payment
python src/main.py data/synthetic/legitimate/payment_0000.png --no-vlm

# Analyze a tampered payment
python src/main.py data/synthetic/tampered/payment_0000_tampered.png --no-vlm
```

### 3. Launch the Demo

```bash
python demo/app.py
```

Open your browser to http://localhost:7860

### 4. Upload and Analyze

1. Upload a payment screenshot
2. Click "🔍 Analyze"
3. View the fraud detection results

## Common Use Cases

### CLI Analysis

```bash
# Basic analysis
python src/main.py path/to/payment.png

# JSON output for integration
python src/main.py path/to/payment.png --json > result.json

# Fast mode (without VLM)
python src/main.py path/to/payment.png --no-vlm
```

### Programmatic Usage

```python
from src.main import PaymentVerifier

# Initialize verifier
verifier = PaymentVerifier(load_vlm=False)

# Analyze image
result = verifier.verify("path/to/payment.png")

# Access results
print(f"Status: {result['status']}")
print(f"Confidence: {result['confidence']:.1%}")
print(f"Fraud indicators: {result['fraud_indicators']}")
```

### Batch Processing

```python
from pathlib import Path
from src.main import PaymentVerifier
import json

verifier = PaymentVerifier(load_vlm=False)

# Process all images in a folder
image_dir = Path("data/test")
results = []

for img_path in image_dir.glob("*.png"):
    result = verifier.verify(str(img_path))
    results.append(result)

# Save results
with open("batch_results.json", "w") as f:
    json.dump(results, f, indent=2)
```

## Understanding the Output

### Status Codes

- **LEGITIMATE**: No fraud indicators detected
- **FRAUDULENT**: 2+ fraud indicators detected

### Confidence Score

- `0.0 - 0.5`: Low risk (likely legitimate)
- `0.5 - 0.7`: Medium risk (review recommended)
- `0.7 - 1.0`: High risk (likely fraudulent)

### Fraud Indicators

Common indicators include:
- Image tampering detected
- Layout doesn't match templates
- Inconsistent date/amount format
- Sender and recipient are the same
- Future transaction date

### Reasoning Chain

Each analysis includes 4 steps:
1. **OCR Extraction**: Text and data extraction
2. **Tampering Detection**: Forensic analysis
3. **Template Matching**: Layout comparison
4. **Consistency Check**: Internal logic validation

## Tips

### Performance

- Use `--no-vlm` for 10x faster processing
- GPU acceleration: Set `DEVICE=cuda` in `.env`
- Batch processing: Initialize verifier once, reuse for multiple images

### Accuracy

- Add legitimate templates to improve matching
- Adjust `TAMPERING_THRESHOLD` in `.env` (default: 0.5)
- Review high-confidence (>0.8) results manually

### Integration

- Use JSON output for API integration
- Custom thresholds per use case
- Combine with external validation (blockchain, bank APIs)

## Next Steps

- Read [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- See [API.md](API.md) for detailed API reference
- Check [examples/](../examples/) for more use cases
