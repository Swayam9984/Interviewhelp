# 🚀 Build Executable - Complete Guide

## Quick Start

### Step 1: Install PyInstaller
```bash
pip install pyinstaller
```

### Step 2: Build Executable
```bash
# Option 1: Use batch file (Windows)
quick_build.bat

# Option 2: Use Python script
python build_exe.py

# Option 3: Direct command
pyinstaller --name=SystemMonitor --onefile --windowed --noconsole stealth_overlay.py
```

### Step 3: Find Your Executable
```
dist/SystemMonitor.exe
```

## ✅ Stealth Features Included

✅ **Hidden from Taskbar** - Window doesn't appear in taskbar
✅ **No Console Window** - Completely hidden console
✅ **Process Disguise** - Shows as "SystemMonitor.exe"
✅ **Screen Capture Exclusion** - Hidden from screen sharing
✅ **Portable** - Single executable, no installation needed

## 📦 What You Get

- **SystemMonitor.exe** - Single executable file
- **No dependencies** - Everything included
- **Portable** - Run from anywhere (USB, Desktop, etc.)
- **Stealth** - Hidden from taskbar and screen sharing

## 🎯 Installation for End User

1. Copy `SystemMonitor.exe` to user's computer
2. Double-click to run
3. **That's it!** No installation needed

## ⚠️ Important Notes

- **First run** may take a few seconds (extracting dependencies)
- **Antivirus** may show warning (false positive) - add exception
- **Window is visible to user** but **hidden from taskbar**
- **Window is hidden from screen sharing** (Google Meet, Zoom, etc.)

## 🔧 Troubleshooting

### Build fails?
```bash
pip install --upgrade pyinstaller
pip install --upgrade setuptools
```

### Executable too large?
- Normal for single-file executable (includes all dependencies)
- Size: ~50-100 MB (expected)

### Antivirus blocking?
- Add exception for `SystemMonitor.exe`
- This is normal for PyInstaller executables

## ✅ Verification

After building, test:
- [ ] Executable runs without errors
- [ ] Window appears (visible to you)
- [ ] Window NOT in taskbar ✅
- [ ] Window hidden from screen sharing ✅
- [ ] Process shows as "SystemMonitor.exe" ✅

## 🎉 Ready!

Your executable is ready to distribute!

