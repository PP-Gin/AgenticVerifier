"""
Quick validation script to test the installation
Run this after setup to verify everything is working
"""

import sys
from pathlib import Path

print("="*80)
print("Agentic Payment Verifier - Installation Validation")
print("="*80)
print()

errors = []
warnings = []

# Test 1: Python version
print("✓ Test 1: Python version")
if sys.version_info < (3, 10):
    errors.append("Python 3.10+ required")
else:
    print(f"  Python {sys.version_info.major}.{sys.version_info.minor} detected")

# Test 2: Core imports
print("✓ Test 2: Core imports")
try:
    from src.config import settings
    print("  - config ✓")
except Exception as e:
    errors.append(f"Config import failed: {e}")

try:
    from src.tools.ocr_tool import OCRTool
    print("  - OCR tool ✓")
except Exception as e:
    errors.append(f"OCR import failed: {e}")

try:
    from src.tools.consistency_checker import ConsistencyChecker
    print("  - Consistency checker ✓")
except Exception as e:
    errors.append(f"Consistency checker import failed: {e}")

try:
    from src.agents.fraud_agent import FraudDetectionAgent
    print("  - Fraud agent ✓")
except Exception as e:
    errors.append(f"Agent import failed: {e}")

# Test 3: Optional dependencies
print("✓ Test 3: Optional dependencies")
try:
    import torch
    print(f"  - PyTorch {torch.__version__} ✓")
    if torch.cuda.is_available():
        print(f"    CUDA available: {torch.cuda.get_device_name(0)}")
    else:
        warnings.append("CUDA not available - will use CPU mode")
except Exception as e:
    errors.append(f"PyTorch import failed: {e}")

try:
    import easyocr
    print("  - EasyOCR ✓")
except Exception as e:
    warnings.append("EasyOCR not installed - OCR will fail")

try:
    import gradio
    print(f"  - Gradio {gradio.__version__} ✓")
except Exception as e:
    warnings.append("Gradio not installed - demo will fail")

try:
    from PIL import Image
    print("  - Pillow ✓")
except Exception as e:
    errors.append("Pillow not installed - image processing will fail")

try:
    import cv2
    print("  - OpenCV ✓")
except Exception as e:
    errors.append("OpenCV not installed - visualization will fail")

# Test 4: Directory structure
print("✓ Test 4: Directory structure")
required_dirs = [
    "src/agents",
    "src/tools", 
    "src/models",
    "src/utils",
    "data",
    "demo",
    "scripts",
    "tests"
]

for dir_path in required_dirs:
    if Path(dir_path).exists():
        print(f"  - {dir_path}/ ✓")
    else:
        errors.append(f"Missing directory: {dir_path}")

# Test 5: Key files
print("✓ Test 5: Key files")
required_files = [
    "src/main.py",
    "src/config.py",
    "demo/app.py",
    "scripts/generate_dataset.py",
    ".env",
    "requirements.txt"
]

for file_path in required_files:
    if Path(file_path).exists():
        print(f"  - {file_path} ✓")
    else:
        errors.append(f"Missing file: {file_path}")

# Test 6: Quick functionality test
print("✓ Test 6: Quick functionality test")
try:
    from src.utils.template_generator import PaymentTemplateGenerator
    generator = PaymentTemplateGenerator()
    payment = generator.generate_random_payment()
    print(f"  - Generated test payment ✓")
    print(f"    Amount: {payment.currency} {payment.amount:,.2f}")
except Exception as e:
    errors.append(f"Payment generation failed: {e}")

# Summary
print()
print("="*80)
print("VALIDATION SUMMARY")
print("="*80)

if errors:
    print(f"❌ {len(errors)} ERROR(S) FOUND:")
    for error in errors:
        print(f"  - {error}")
    print()
    print("Please fix errors before proceeding.")
    sys.exit(1)

if warnings:
    print(f"⚠ {len(warnings)} WARNING(S):")
    for warning in warnings:
        print(f"  - {warning}")
    print()
    print("System will work with reduced functionality.")

print()
print("✅ Installation validated successfully!")
print()
print("Next steps:")
print("  1. Generate sample data: python scripts/generate_dataset.py --samples 10")
print("  2. Test CLI: python src/main.py --no-vlm data/synthetic/legitimate/payment_0000.png")
print("  3. Launch demo: python demo/app.py")
print()
