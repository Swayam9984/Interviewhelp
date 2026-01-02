@echo off
echo ========================================
echo Building MINIMAL Version (Small Size)
echo ========================================
echo.
echo Installing minimal requirements...
pip install -r requirements_minimal.txt
echo.
echo Building executable...
python build_minimal.py
echo.
echo Done! Check dist\SystemMonitor.exe
pause

