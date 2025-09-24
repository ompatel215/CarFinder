@echo off
REM Car Finder Agent Network - Windows Environment Setup
echo.
echo 🚗 Car Finder Agent Network - Environment Setup
echo ================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python first.
    pause
    exit /b 1
)

echo ✅ Python found. Running setup script...
echo.

REM Run the Python setup script
python setup_env.py

echo.
echo Setup complete! Press any key to exit.
pause >nul
