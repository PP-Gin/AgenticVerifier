# 🔍 Agentic Payment Proof Verifier

An AI agent that performs multi-step forensic analysis of payment screenshots to detect fraud using computer vision, large language models, and agentic reasoning.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🎯 Key Features

- **Agentic Architecture**: ReAct-style agent orchestrates multiple specialized tools
- **Multi-Modal Analysis**: Combines OCR, image forensics, and VLM reasoning
- **Explainable Results**: Step-by-step reasoning chain shows how conclusions are reached
- **Production-Ready**: Modular design, comprehensive testing, and clear documentation

## 🏗️ Architecture

```
Payment Screenshot → Agent Controller
                        ↓
         ┌──────────────┼──────────────┐
         ↓              ↓              ↓
    OCR Tool    Tampering Detector  Template Matcher
         ↓              ↓              ↓
         └──────────────┼──────────────┘
                        ↓
            Consistency Checker
                        ↓
              VLM Reasoning Engine
                        ↓
          Fraud Report + Explanation
```

### Core Components

1. **OCR Tool** (EasyOCR): Extracts text and structured payment data
2. **Tampering Detector** (TruFor): Detects pixel-level image manipulation
3. **Template Matcher** (CLIP + FAISS): Compares against legitimate layouts
4. **Consistency Checker**: Validates internal logic of extracted data
5. **VLM Agent** (Qwen2.5-VL): Orchestrates tools and generates explanations

## 🚀 Quick Start

### 🎮 Option 1: Google Colab (Easiest - No Installation!)

**Click here to run in Colab:**  
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/yourusername/AgenticVerifier/blob/main/notebooks/Colab_Demo.ipynb)

- ✅ Free GPU included
- ✅ No local installation needed
- ✅ Interactive Gradio demo
- ✅ Pre-configured environment

### 💻 Option 2: Local Installation

#### Prerequisites

- Python 3.10 or higher
- CUDA-capable GPU (optional, for faster inference)
- 8GB+ RAM

#### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/AgenticVerifier
cd AgenticVerifier

# Create virtual environment
python -m venv venv

# Activate environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Optional: Setup TruFor

```bash
# Clone TruFor for advanced tampering detection
git clone https://github.com/grip-unina/TruFor.git external/TruFor
cd external/TruFor
pip install -r requirements.txt

# Download pretrained weights
# Follow: https://www.grip.unina.it/download/prog/TruFor/
```

### Optional: Install CLIP

```bash
# For template matching functionality
pip install git+https://github.com/openai/CLIP.git
```

## 📊 Usage

### Generate Synthetic Dataset

```bash
python scripts/generate_dataset.py --samples 50 --output data/synthetic
```

### Run CLI

```bash
# Analyze a payment screenshot
python src/main.py data/synthetic/legitimate/payment_0001.png

# Output as JSON
python src/main.py data/synthetic/legitimate/payment_0001.png --json

# Skip VLM loading (faster, uses fallback explanations)
python src/main.py data/synthetic/legitimate/payment_0001.png --no-vlm
```

### Launch Gradio Demo

```bash
python demo/app.py

# With public sharing link
python demo/app.py --share
```

### Run Tests

```bash
pytest tests/ -v
```

## 🎨 Example Output

```
================================================================================
FRAUD DETECTION RESULT: FRAUDULENT
Confidence: 65%
================================================================================

🚨 FRAUD INDICATORS:
  • Image tampering detected (confidence: 72%)
  • Layout does not match legitimate templates (similarity: 45%)

📋 REASONING CHAIN:

  Step 1: extract_text
  Extracted 12 text elements. Identified 4 key fields. Amount found: USD 9,999.99. 

  Step 2: detect_tampering
  Forensic analysis completed. Tampering confidence: 72%. ALERT: Detected 2 tampered regions. 

  Step 3: check_template
  Compared against known legitimate payment layouts. Best match: chase_template (similarity: 45%). WARNING: Layout differs from known templates. 

  Step 4: verify_consistency
  Consistency check completed. Found 0 issues. No critical inconsistencies found. 

📝 FINAL ASSESSMENT:
**Assessment: SUSPICIOUS**

The following red flags were identified:
- Image tampering detected (confidence: 72%)
- Layout does not match legitimate templates (similarity: 45%)

**Recommendation:** Manual review required. High risk of fraudulent payment proof.
================================================================================
```

## 📁 Project Structure

```
AgenticVerifier/
├── src/
│   ├── agents/          # Agent implementations
│   │   ├── base_agent.py
│   │   └── fraud_agent.py
│   ├── tools/           # Individual tool modules
│   │   ├── ocr_tool.py
│   │   ├── tampering_detector.py
│   │   ├── template_matcher.py
│   │   └── consistency_checker.py
│   ├── models/          # Model loaders
│   │   └── vlm_loader.py
│   ├── utils/           # Utilities
│   │   └── template_generator.py
│   ├── config.py        # Configuration
│   └── main.py          # Main pipeline
├── data/
│   ├── synthetic/       # Generated dataset
│   │   ├── legitimate/
│   │   ├── tampered/
│   │   └── metadata.json
│   ├── raw/             # Real payment screenshots (gitignored)
│   └── test/            # Test cases
├── demo/
│   └── app.py           # Gradio interface
├── tests/               # Unit tests
│   └── test_pipeline.py
├── scripts/             # Utility scripts
│   └── generate_dataset.py
├── docs/                # Documentation
├── notebooks/           # Jupyter notebooks
├── external/            # External dependencies (TruFor)
├── .env                 # Environment variables
├── .gitignore
├── requirements.txt
└── README.md
```

## 🔬 Key Technologies

- **Computer Vision**: TruFor, OpenCV, scikit-image
- **VLM**: Qwen2.5-VL-2B (document understanding)
- **OCR**: EasyOCR (multilingual text extraction)
- **Embeddings**: CLIP ViT-B/32, FAISS
- **Framework**: Custom agentic orchestration
- **Demo**: Gradio

## 📊 Project Highlights

### Why This Matters for Binance

1. **Addresses Core P2P Fraud Problem**: Fake payment proofs are a major issue in P2P trading
2. **Novel Approach**: First system combining agentic workflows with forensic analysis
3. **Explainable AI**: Every decision is transparent and auditable
4. **Scalable Architecture**: Can be extended with new tools and detection methods

### Technical Innovations

- **First agentic fraud investigation system** combining tool-calling with computer vision
- **Synthetic dataset generation** for payment proof fraud (addresses research gap)
- **Multi-step reasoning** that mimics human fraud investigator workflow
- **Efficient inference**: Runs on consumer hardware (Colab, RTX 3090)

## 🧪 Development

### Running in Mock Mode

The system can run without TruFor or CLIP installed (useful for development):

```bash
# Tools will automatically switch to mock mode if dependencies are missing
python src/main.py --no-vlm data/synthetic/legitimate/payment_0001.png
```

### Code Quality

```bash
# Format code
black src/ tests/ demo/

# Type checking
mypy src/

# Run tests with coverage
pytest tests/ --cov=src --cov-report=html
```

## 📈 Future Enhancements

- [ ] Add more template banks (international banks)
- [ ] Integrate blockchain verification for crypto payments
- [ ] Add adversarial robustness testing
- [ ] Deploy as REST API service
- [ ] Fine-tune VLM on fraud-specific data
- [ ] Support for video payment proofs
- [ ] Multi-language support (beyond English)

## 📝 Research Context

This project addresses a gap identified in current fraud detection research:

> "Current document fraud detection relies on black-box neural networks that detect tampering but cannot explain their reasoning. Meanwhile, agentic AI systems demonstrate remarkable ability to orchestrate vision tools and provide step-by-step reasoning—yet none have been applied to fraud investigation workflows."

### Key References

- **TruFor** (CVPR 2023): Forgery detection using Noiseprint++
- **Qwen2-VL** (2024): Vision-Language Model for document understanding
- **ReAct** (2023): Synergizing reasoning and acting in language models
- **CLIP** (OpenAI 2021): Vision-text embeddings

## 🤝 Contributing

This is a portfolio project. Feedback and suggestions are welcome!

## 📄 License

MIT License - See LICENSE file for details

## 🙋 Author

**Built for:** Binance Accelerator Program - Data Scientist Role  
**Demonstrates:** Agentic AI, Computer Vision, MLOps, Research Initiative

---

### Notes

- The system works in "mock mode" without TruFor/CLIP for development purposes
- VLM loading can be skipped with `--no-vlm` flag for faster testing
- Generated synthetic data is for demonstration purposes only
- For production use, integrate real payment template database

### Getting Help

For issues or questions:
1. Check existing issues in the repository
2. Review the documentation in `docs/`
3. Run tests to verify installation: `pytest tests/ -v`
