@echo off
REM Quick run script for HMM Weather Predictor

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║        HMM WEATHER STATE PREDICTOR - STARTING...          ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ❌ Virtual environment not found!
    echo.
    echo Please run setup.bat first to create the environment.
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
echo [1/2] Activating virtual environment...
call venv\Scripts\activate.bat

REM Run Streamlit app
echo [2/2] Starting Streamlit application...
echo.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.
echo   🌐 Application will open at: http://localhost:8501
echo   📊 Use Ctrl+C to stop the server
echo.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.

streamlit run app.py

REM If Streamlit exits
echo.
echo Application stopped.
pause
