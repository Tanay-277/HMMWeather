#!/bin/bash
# Quick run script for HMM Weather Predictor

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║        HMM WEATHER STATE PREDICTOR - STARTING...          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check if virtual environment exists
if [ ! -f "venv/Scripts/activate" ]; then
    echo "❌ Virtual environment not found!"
    echo ""
    echo "Please run ./setup.sh first to create the environment."
    echo ""
    exit 1
fi

# Activate virtual environment
echo "[1/2] Activating virtual environment..."
source venv/Scripts/activate

# Run Streamlit app
echo "[2/2] Starting Streamlit application..."
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "   🌐 Application will open at: http://localhost:8501"
echo "   📊 Use Ctrl+C to stop the server"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

streamlit run app.py

# If Streamlit exits
echo ""
echo "Application stopped."
