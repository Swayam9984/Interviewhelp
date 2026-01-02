@echo off
REM Stealth AI Overlay Launcher
REM Run this as Administrator for best results

echo ========================================
echo Stealth AI Overlay Launcher
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo Checking dependencies...
python -c "import keyboard" >nul 2>&1
if errorlevel 1 (
    echo.
    echo Installing required dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to install dependencies
        echo Please run: pip install -r requirements.txt
        pause
        exit /b 1
    )
)

echo.
echo Starting application...
echo.

python stealth_overlay.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo ERROR: Application failed to start
    echo ========================================
    echo.
    echo Troubleshooting:
    echo 1. Make sure all dependencies are installed:
    echo    pip install -r requirements.txt
    echo 2. Try running as Administrator
    echo 3. Check if another instance is already running
    echo.
    pause
)

