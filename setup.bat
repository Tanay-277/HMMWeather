@echo off
REM HMM Weather Predictor - Setup Script for Windows
REM This script sets up the project structure and installs dependencies

echo.
echo ========================================
echo HMM WEATHER STATE PREDICTOR - SETUP
echo ========================================
echo.

REM Create directories if they don't exist
echo [1/5] Creating project directories...
if not exist "src" mkdir src
if not exist "data" mkdir data
if not exist ".streamlit" mkdir .streamlit
echo    - Directories created: src/, data/, .streamlit/
echo.

REM Copy configuration files
echo [2/5] Setting up Streamlit configuration...
if exist "config.toml.template" (
    copy "config.toml.template" ".streamlit\config.toml" >nul
    echo    - Streamlit config created in .streamlit/config.toml
) else (
    echo    - Warning: config.toml.template not found
)
echo.

REM Check Python installation
echo [3/5] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo    - ERROR: Python is not installed or not in PATH
    echo    - Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)
python --version
echo.

REM Create virtual environment
echo [4/5] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo    - Virtual environment created: venv/
) else (
    echo    - Virtual environment already exists
)
echo.

REM Install dependencies
echo [5/5] Installing Python dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo    - ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo    - All dependencies installed successfully
echo.

echo ========================================
echo SETUP COMPLETE!
echo ========================================
echo.
echo Next steps:
echo   1. Activate virtual environment: venv\Scripts\activate
echo   2. Run the application: streamlit run app.py
echo   3. Open browser at: http://localhost:8501
echo.
echo For help, see README.md
echo.
pause
