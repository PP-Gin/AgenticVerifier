# Agentic Payment Verifier - Getting Started Notebook

This notebook demonstrates the complete workflow of the Agentic Payment Proof Verifier system.

## Setup

First, make sure you've installed all dependencies:
```bash
pip install -r requirements.txt
```

## 1. Generate Synthetic Dataset

```python
import sys
sys.path.append('..')

from src.utils.template_generator import PaymentTemplateGenerator
from IPython.display import Image, display

# Initialize generator
generator = PaymentTemplateGenerator()

# Generate a legitimate payment
payment = generator.generate_random_payment()
print(f"Generated Payment:")
print(f"  Bank: {payment.bank_name}")
print(f"  Amount: {payment.currency} {payment.amount:,.2f}")
print(f"  From: {payment.sender_name} → To: {payment.recipient_name}")
print(f"  Reference: {payment.reference}")

# Create template
img = generator.create_template(payment)
img.save("temp_legit.png")
display(Image("temp_legit.png"))
```

## 2. Create Tampered Version

```python
# Apply tampering
tampered = generator.apply_tampering(img, "amount_change")
tampered.save("temp_tampered.png")
display(Image("temp_tampered.png"))
```

## 3. Initialize Verifier

```python
from src.main import PaymentVerifier

# Initialize without VLM for faster testing
verifier = PaymentVerifier(load_vlm=False)
```

## 4. Analyze Legitimate Payment

```python
# Verify legitimate payment
result_legit = verifier.verify("temp_legit.png")

print(f"\\n{'='*80}")
print(f"RESULT: {result_legit['status']}")
print(f"Confidence: {result_legit['confidence']:.1%}")
print(f"{'='*80}")

if result_legit['fraud_indicators']:
    print("\\nFraud Indicators:")
    for indicator in result_legit['fraud_indicators']:
        print(f"  • {indicator}")
else:
    print("\\n✓ No fraud indicators detected")

print("\\nReasoning Chain:")
for step in result_legit['reasoning_steps']:
    print(f"  Step {step['step']}: {step['reasoning']}")
```

## 5. Analyze Tampered Payment

```python
# Verify tampered payment
result_tampered = verifier.verify("temp_tampered.png")

print(f"\\n{'='*80}")
print(f"RESULT: {result_tampered['status']}")
print(f"Confidence: {result_tampered['confidence']:.1%}")
print(f"{'='*80}")

if result_tampered['fraud_indicators']:
    print("\\nFraud Indicators:")
    for indicator in result_tampered['fraud_indicators']:
        print(f"  • {indicator}")

print("\\nReasoning Chain:")
for step in result_tampered['reasoning_steps']:
    print(f"  Step {step['step']}: {step['reasoning']}")
```

## 6. Visualize OCR Results

```python
from src.tools.ocr_tool import OCRTool
import cv2
from matplotlib import pyplot as plt

# Extract text
ocr = OCRTool()
ocr_results = ocr.extract_text("temp_legit.png")

# Visualize
viz = ocr.visualize_ocr("temp_legit.png", ocr_results)
viz_rgb = cv2.cvtColor(viz, cv2.COLOR_BGR2RGB)

plt.figure(figsize=(12, 8))
plt.imshow(viz_rgb)
plt.title("OCR Text Extraction")
plt.axis('off')
plt.show()

# Print extracted text
print("\\nExtracted Text:")
for i, result in enumerate(ocr_results, 1):
    print(f"{i}. {result.text} (confidence: {result.confidence:.2f})")
```

## 7. Visualize Tampering Detection

```python
from src.tools.tampering_detector import TamperingDetector

# Detect tampering
detector = TamperingDetector()
tampering_result = detector.detect("temp_tampered.png")

print(f"Tampering Confidence: {tampering_result.confidence:.2%}")
print(f"Is Tampered: {tampering_result.is_tampered}")
print(f"Tampered Regions: {len(tampering_result.tampered_regions)}")

# Visualize
viz = detector.visualize_tampering("temp_tampered.png", tampering_result)
viz_rgb = cv2.cvtColor(viz, cv2.COLOR_BGR2RGB)

plt.figure(figsize=(12, 8))
plt.imshow(viz_rgb)
plt.title("Tampering Detection Heatmap")
plt.axis('off')
plt.show()
```

## 8. Batch Processing

```python
from pathlib import Path
import json

# Process multiple images
image_paths = [
    "data/synthetic/legitimate/payment_0000.png",
    "data/synthetic/legitimate/payment_0001.png",
    "data/synthetic/tampered/payment_0000_tampered.png",
]

results = []
for img_path in image_paths:
    if Path(img_path).exists():
        result = verifier.verify(img_path)
        results.append({
            'image': img_path,
            'status': result['status'],
            'confidence': result['confidence']
        })

# Display summary
import pandas as pd
df = pd.DataFrame(results)
print("\\nBatch Processing Results:")
print(df)
```

## 9. Export Results

```python
# Export full results to JSON
with open("analysis_results.json", "w") as f:
    json.dump({
        'legitimate': result_legit,
        'tampered': result_tampered
    }, f, indent=2)

print("Results exported to analysis_results.json")
```

## Next Steps

1. **Generate more data:** Run `scripts/generate_dataset.py --samples 50`
2. **Test real images:** Add your own payment screenshots to `data/test/`
3. **Launch demo:** Run `python demo/app.py` for interactive interface
4. **Enable VLM:** Set `load_vlm=True` for AI-powered explanations
5. **Install TruFor:** For advanced tampering detection
6. **Install CLIP:** For template matching

## Troubleshooting

**Issue:** Import errors
- Solution: Make sure you're in the project root directory

**Issue:** Out of memory
- Solution: Use `load_vlm=False` or set `DEVICE=cpu` in .env

**Issue:** No sample data
- Solution: Run `python scripts/generate_dataset.py --samples 10`

## Resources

- [Documentation](../docs/)
- [Architecture](../docs/ARCHITECTURE.md)
- [API Reference](../docs/API.md)
- [GitHub Repository](https://github.com/yourusername/AgenticVerifier)
