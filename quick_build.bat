@echo off
echo ========================================
echo Building Stealth Executable...
echo ========================================
echo.

REM Check if PyInstaller is installed
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

echo.
echo Building executable...
echo.

REM Build using PyInstaller
pyinstaller --name=SystemMonitor --onefile --windowed --noconsole --clean stealth_overlay.py

if errorlevel 1 (
    echo.
    echo Build failed! Check errors above.
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build Complete!
echo ========================================
echo.
echo Executable location: dist\SystemMonitor.exe
echo.
echo Stealth Features:
echo   - Hidden from taskbar
echo   - No console window
echo   - Disguised as SystemMonitor
echo   - Single executable (portable)
echo.
pause

