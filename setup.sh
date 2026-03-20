#!/bin/bash
# HMM Weather Predictor - Setup Script for macOS/Linux
# This script sets up the project structure and installs dependencies

echo ""
echo "========================================"
echo "HMM WEATHER STATE PREDICTOR - SETUP"
echo "========================================"
echo ""

# Create directories if they don't exist
echo "[1/5] Creating project directories..."
mkdir -p src data .streamlit
echo "   - Directories created: src/, data/, .streamlit/"
echo ""

# Copy configuration files
echo "[2/5] Setting up Streamlit configuration..."
if [ -f "config.toml.template" ]; then
    cp config.toml.template .streamlit/config.toml
    echo "   - Streamlit config created in .streamlit/config.toml"
else
    echo "   - Warning: config.toml.template not found"
fi
echo ""

# Check Python installation
echo "[3/5] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "   - ERROR: Python 3 is not installed"
    echo "   - Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi
python3 --version
echo ""

# Create virtual environment
echo "[4/5] Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "   - Virtual environment created: venv/"
else
    echo "   - Virtual environment already exists"
fi
echo ""

# Install dependencies
echo "[5/5] Installing Python dependencies..."
source venv/bin/activate
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "   - ERROR: Failed to install dependencies"
    exit 1
fi
echo "   - All dependencies installed successfully"
echo ""

echo "========================================"
echo "SETUP COMPLETE!"
echo "========================================"
echo ""
echo "Next steps:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run the application: streamlit run app.py"
echo "  3. Open browser at: http://localhost:8501"
echo ""
echo "For help, see README.md"
echo ""
