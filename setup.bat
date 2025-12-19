@echo off
echo ============================================
echo Agentic Payment Verifier - Quick Setup
echo ============================================
echo.

REM Check Python version
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10 or higher
    pause
    exit /b 1
)

echo Step 1: Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

echo Step 2: Activating virtual environment...
call venv\Scripts\activate.bat

echo Step 3: Upgrading pip...
python -m pip install --upgrade pip

echo Step 4: Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Step 5: Creating data directories...
mkdir data\raw 2>nul
mkdir data\synthetic\legitimate 2>nul
mkdir data\synthetic\tampered 2>nul
mkdir data\test 2>nul
echo. > data\raw\.gitkeep
echo. > data\test\.gitkeep

echo.
echo Step 6: Generating sample data...
python scripts\generate_dataset.py --samples 10
if errorlevel 1 (
    echo WARNING: Sample data generation failed
    echo You can generate it later with: python scripts\generate_dataset.py
)

echo.
echo ============================================
echo Setup Complete!
echo ============================================
echo.
echo Quick Start:
echo   1. Test CLI:    python src\main.py --no-vlm data\synthetic\legitimate\payment_0000.png
echo   2. Launch demo: python demo\app.py
echo   3. Run tests:   pytest tests\ -v
echo.
echo To activate the environment later, run:
echo   venv\Scripts\activate
echo.
pause
