# Installation Guide

## Prerequisites

- Python 3.10 or higher
- pip package manager
- (Optional) CUDA-capable GPU for faster inference

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/AgenticVerifier
cd AgenticVerifier
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Core Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- PyTorch and vision libraries
- Transformers (for Qwen2-VL)
- EasyOCR for text extraction
- Gradio for the demo interface
- All other required packages

### 4. Optional: Install TruFor

For advanced image tampering detection:

```bash
# Clone TruFor
git clone https://github.com/grip-unina/TruFor.git external/TruFor

# Install TruFor dependencies
cd external/TruFor
pip install -r requirements.txt

# Download pretrained weights
# Visit: https://www.grip.unina.it/download/prog/TruFor/
# Place weights in: external/TruFor/weights/trufor.pth.tar
```

### 5. Optional: Install CLIP

For template matching functionality:

```bash
pip install git+https://github.com/openai/CLIP.git
```

### 6. Verify Installation

```bash
# Test basic imports
python -c "from src.main import PaymentVerifier; print('✓ Installation successful')"

# Run test suite
pytest tests/ -v
```

## Troubleshooting

### Issue: CUDA/GPU not detected

**Solution:** Install PyTorch with CUDA support:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Issue: EasyOCR fails to download models

**Solution:** Manually download models:
```bash
python -c "import easyocr; reader = easyocr.Reader(['en'])"
```

### Issue: Out of memory errors

**Solution:** Use CPU-only mode:
```bash
# Edit .env file
DEVICE=cpu
```

### Issue: TruFor import errors

**Solution:** The system will run in mock mode without TruFor. For full functionality:
1. Ensure TruFor is cloned correctly
2. Install all TruFor dependencies
3. Check Python path includes external/TruFor

## Configuration

Edit `.env` file to customize settings:

```env
# Model Configuration
VLM_MODEL=Qwen/Qwen2-VL-2B-Instruct
DEVICE=cuda  # or 'cpu'

# Paths
TRUFOR_WEIGHTS=./external/TruFor/weights/trufor.pth.tar

# Agent Parameters
TEMPERATURE=0.1
TAMPERING_THRESHOLD=0.5

# Demo
DEMO_PORT=7860
SHARE_DEMO=false
```

## Next Steps

1. Generate synthetic data: `python scripts/generate_dataset.py`
2. Test CLI: `python src/main.py --help`
3. Launch demo: `python demo/app.py`

## System Requirements

**Minimum:**
- 8GB RAM
- 10GB disk space
- CPU: Modern x64 processor

**Recommended:**
- 16GB RAM
- NVIDIA GPU with 6GB+ VRAM
- 20GB disk space
