"""
Build script to create executable with maximum stealth
"""
import os
import sys

# Check if PyInstaller is installed
try:
    import PyInstaller.__main__
except ImportError:
    print("[ERROR] PyInstaller not installed!")
    print("\nInstall it first:")
    print("   pip install pyinstaller")
    sys.exit(1)

# Build configuration for maximum stealth
build_args = [
    'stealth_overlay.py',
    '--name=SystemMonitor',  # Disguise as system monitor
    '--onefile',  # Single executable
    '--windowed',  # No console window
    '--noconsole',  # Hide console completely
    '--clean',  # Clean build
    '--noupx',  # Don't use UPX (might trigger antivirus)
    '--hidden-import=keyboard',
    '--hidden-import=pyautogui',
    '--hidden-import=PIL',
    '--hidden-import=PIL.Image',
    '--hidden-import=PIL.ImageGrab',
    '--hidden-import=requests',
    '--hidden-import=ctypes',
    '--hidden-import=json',
    '--hidden-import=threading',
    '--hidden-import=queue',
    '--hidden-import=datetime',
    '--hidden-import=base64',
    '--hidden-import=io',
    '--collect-all=keyboard',
    '--collect-all=pyautogui',
    '--collect-all=PIL',
    '--exclude-module=matplotlib',
    '--exclude-module=numpy',
    '--exclude-module=pandas',
    '--exclude-module=scipy',
    '--exclude-module=tkinter.test',
]

# Add data files if they exist
if os.path.exists('config.json.example'):
    build_args.append('--add-data=config.json.example;.')

print("=" * 60)
print("Building executable with MAXIMUM STEALTH...")
print("=" * 60)
print("Output: SystemMonitor.exe (disguised as system monitor)")
print("Features:")
print("   [OK] Hidden from taskbar")
print("   [OK] No console window")
print("   [OK] Disguised as SystemMonitor")
print("   [OK] Single executable (no dependencies)")
print("   [OK] Hidden from screen sharing")
print("=" * 60)
print()

try:
    PyInstaller.__main__.run(build_args)
    print()
    print("=" * 60)
    print("BUILD COMPLETE!")
    print("=" * 60)
    print("Executable location: dist/SystemMonitor.exe")
    print()
    print("Stealth Features Active:")
    print("   [OK] Hidden from taskbar")
    print("   [OK] No console window")
    print("   [OK] Disguised as SystemMonitor")
    print("   [OK] Single executable (no dependencies)")
    print("   [OK] Hidden from screen sharing")
    print()
    print("Ready to distribute!")
    print("=" * 60)
except Exception as e:
    print()
    print("=" * 60)
    print("BUILD FAILED!")
    print("=" * 60)
    print(f"Error: {e}")
    print()
    print("Troubleshooting:")
    print("   1. Install PyInstaller: pip install pyinstaller")
    print("   2. Upgrade PyInstaller: pip install --upgrade pyinstaller")
    print("   3. Check all dependencies are installed")
    sys.exit(1)

