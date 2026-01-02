"""
Build minimal executable - Very Small Size
Removed all heavy dependencies (easyocr, paddleocr, opencv, torch, etc.)
"""
import PyInstaller.__main__
import os
import sys

def build_minimal():
    """Build minimal executable"""
    print("=" * 60)
    print("Building MINIMAL executable (Very Small Size)...")
    print("=" * 60)
    print("Removed: easyocr, paddleocr, opencv, torch, transformers")
    print("Kept: Only essential libraries")
    print("=" * 60)
    
    # PyInstaller arguments for minimal build
    args = [
        'stealth_overlay_minimal.py',
        '--name=SystemMonitor',
        '--onefile',
        '--windowed',
        '--noconsole',
        '--clean',
        '--noupx',
        # Exclude heavy libraries
        '--exclude-module=easyocr',
        '--exclude-module=paddleocr',
        '--exclude-module=cv2',
        '--exclude-module=opencv',
        '--exclude-module=torch',
        '--exclude-module=torchvision',
        '--exclude-module=tensorflow',
        '--exclude-module=transformers',
        '--exclude-module=numpy',
        '--exclude-module=scipy',
        '--exclude-module=pandas',
        '--exclude-module=sklearn',
        # Hidden imports (only essential)
        '--hidden-import=keyboard',
        '--hidden-import=pyautogui',
        '--hidden-import=PIL',
        '--hidden-import=PIL.Image',
        '--hidden-import=PIL.ImageGrab',
        '--hidden-import=PIL.ImageEnhance',
        '--hidden-import=PIL.ImageFilter',
        '--hidden-import=requests',
        '--hidden-import=ctypes',
        '--hidden-import=json',
        '--hidden-import=threading',
        '--hidden-import=datetime',
        '--hidden-import=base64',
        '--hidden-import=io',
        '--hidden-import=mss',
        '--hidden-import=pytesseract',
        '--hidden-import=dotenv',
    ]
    
    try:
        PyInstaller.__main__.run(args)
        print("\n" + "=" * 60)
        print("BUILD COMPLETE!")
        print("=" * 60)
        print("Executable: dist/SystemMonitor.exe")
        print("\nStealth Features:")
        print("  [OK] Hidden from taskbar")
        print("  [OK] Hidden from screen sharing")
        print("  [OK] No console window")
        print("  [OK] Minimal size (no heavy ML libraries)")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ BUILD FAILED: {e}")
        sys.exit(1)

if __name__ == "__main__":
    build_minimal()

