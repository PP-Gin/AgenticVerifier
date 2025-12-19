#!/bin/bash

echo "============================================"
echo "Agentic Payment Verifier - Quick Setup"
echo "============================================"
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.10 or higher"
    exit 1
fi

echo "Step 1: Creating virtual environment..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to create virtual environment"
    exit 1
fi

echo "Step 2: Activating virtual environment..."
source venv/bin/activate

echo "Step 3: Upgrading pip..."
pip install --upgrade pip

echo "Step 4: Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo ""
echo "Step 5: Creating data directories..."
mkdir -p data/raw
mkdir -p data/synthetic/legitimate
mkdir -p data/synthetic/tampered
mkdir -p data/test
touch data/raw/.gitkeep
touch data/test/.gitkeep

echo ""
echo "Step 6: Generating sample data..."
python scripts/generate_dataset.py --samples 10
if [ $? -ne 0 ]; then
    echo "WARNING: Sample data generation failed"
    echo "You can generate it later with: python scripts/generate_dataset.py"
fi

echo ""
echo "============================================"
echo "Setup Complete!"
echo "============================================"
echo ""
echo "Quick Start:"
echo "  1. Test CLI:    python src/main.py --no-vlm data/synthetic/legitimate/payment_0000.png"
echo "  2. Launch demo: python demo/app.py"
echo "  3. Run tests:   pytest tests/ -v"
echo ""
echo "To activate the environment later, run:"
echo "  source venv/bin/activate"
echo ""
