# Build Instructions - Stealth Executable

## 🎯 Requirements

1. **Python 3.8+** installed
2. **All dependencies** installed
3. **PyInstaller** for building executable

## 📦 Step 1: Install Dependencies

```bash
pip install -r requirements_build.txt
pip install pyinstaller
```

## 🔨 Step 2: Build Executable

### Option A: Using build script (Recommended)
```bash
python build_exe.py
```

### Option B: Using PyInstaller directly
```bash
pyinstaller stealth_overlay.spec
```

### Option C: Quick build command
```bash
pyinstaller --name=SystemMonitor --onefile --windowed --noconsole stealth_overlay.py
```

## 📁 Output Location

After building, executable will be in:
```
dist/SystemMonitor.exe
```

## 🚀 Step 3: Test the Executable

1. Run `dist/SystemMonitor.exe`
2. Window should appear (visible to you)
3. Check Task Manager - should show as "SystemMonitor.exe"
4. Check Taskbar - window should NOT appear in taskbar ✅
5. Test screen sharing - window should be hidden ✅

## 🛡️ Stealth Features Included

✅ **Hidden from Taskbar** - WS_EX_TOOLWINDOW flag
✅ **No Console Window** - windowed mode
✅ **Process Name Disguise** - Shows as "SystemMonitor"
✅ **Screen Capture Exclusion** - Hidden from screen sharing
✅ **Single Executable** - No dependencies needed
✅ **No Icon** - More stealth

## 📝 Installation for User

1. Copy `SystemMonitor.exe` to user's computer
2. Double-click to run
3. No installation needed - portable executable
4. Window will appear (visible to user)
5. Window hidden from taskbar
6. Window hidden from screen sharing

## ⚠️ Important Notes

- Executable is **portable** - no installation needed
- First run may take a moment (extracting dependencies)
- Antivirus might flag it (false positive) - add exception if needed
- Window is **visible to user** but **hidden from taskbar and screen sharing**

## 🔧 Troubleshooting

### Build fails?
```bash
pip install --upgrade pyinstaller
pip install --upgrade setuptools
```

### Executable too large?
- Already optimized with exclusions
- Single file is normal (includes all dependencies)

### Antivirus blocking?
- Add exception for SystemMonitor.exe
- This is normal for PyInstaller executables

## ✅ Verification Checklist

After building, verify:
- [ ] Executable exists: `dist/SystemMonitor.exe`
- [ ] Size is reasonable (~50-100 MB)
- [ ] Runs without errors
- [ ] Window appears (visible to user)
- [ ] Window NOT in taskbar ✅
- [ ] Window hidden from screen sharing ✅
- [ ] Process shows as "SystemMonitor.exe" ✅

