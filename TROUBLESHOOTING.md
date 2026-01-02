# Troubleshooting Guide

## App Not Opening / Not Showing

### Issue: App runs but nothing appears

**This is NORMAL!** The app runs in the background and doesn't show a window until you activate it.

**Solution:**
1. The app is running (check Task Manager for "python.exe" or "System Monitor")
2. Press **`Ctrl+Shift+Q`** to open the overlay
3. If that doesn't work, try drawing a circle in the **top-left corner** of your screen

### Issue: "Python not found" or "pip not found"

**Solution:**
1. Install Python from https://www.python.org/downloads/
2. **IMPORTANT**: Check "Add Python to PATH" during installation
3. Restart your computer after installation
4. Verify: Open PowerShell and type `python --version`

### Issue: Dependency conflicts (urllib3, requests, etc.)

**Solution:**
```bash
# Uninstall conflicting packages
pip uninstall urllib3 requests -y

# Install our requirements
pip install -r requirements.txt
```

If you have other packages that conflict (like selenium, label-studio):
- The app will work with urllib3 1.26.x (compatible with label-studio)
- Selenium might need a separate environment if you use it

### Issue: "Module not found" errors

**Solution:**
```bash
# Make sure you're in the cluely folder
cd C:\Users\toss3\Desktop\cluely\cluely

# Install all dependencies
pip install -r requirements.txt
```

### Issue: Hotkey (Ctrl+Shift+Q) not working

**Solutions:**
1. **Run as Administrator** (most common fix)
   - Right-click `run_stealth.bat` → "Run as Administrator"
   
2. Check if another app is using the same hotkey
   - Close other applications
   - Restart the stealth overlay

3. Try the cursor gesture instead:
   - Move cursor to top-left corner
   - Draw a clockwise circle slowly

### Issue: "App is already running"

**Solution:**
- The app detected another instance
- Either:
  - Use the existing instance (press Ctrl+Shift+Q)
  - Or close the existing instance from Task Manager

### Issue: API errors

**Solutions:**
1. Check your API key is correct in Settings
2. Verify you have API credits/quota
3. Check your internet connection
4. Try a different API provider

### Issue: Screen capture not working

**Solutions:**
1. Make sure Pillow is installed:
   ```bash
   pip install Pillow
   ```

2. Check the checkbox "Include screen context" is enabled

3. Some screen protection software might block capture

## Common Error Messages

### "ImportError: No module named 'keyboard'"
```bash
pip install keyboard
```

### "ImportError: No module named 'PIL'"
```bash
pip install Pillow
```

### "PermissionError" or "Access Denied"
- Run as Administrator
- Check Windows User Account Control (UAC) settings

### "urllib3 version conflict"
The app works with urllib3 1.26.x. If you have selenium installed:
- Use a virtual environment for this app
- Or uninstall selenium temporarily

## Step-by-Step Fresh Install

If nothing works, try a fresh install:

1. **Uninstall old packages:**
   ```bash
   pip uninstall pyautogui keyboard requests urllib3 Pillow -y
   ```

2. **Install fresh:**
   ```bash
   cd C:\Users\toss3\Desktop\cluely\cluely
   pip install -r requirements.txt
   ```

3. **Run as Administrator:**
   - Right-click `run_stealth.bat`
   - Select "Run as Administrator"

4. **Test:**
   - Wait for "Application initialized successfully!" message
   - Press `Ctrl+Shift+Q`
   - Overlay should appear

## Still Not Working?

1. **Check Python version:**
   ```bash
   python --version
   ```
   Should be Python 3.8 or higher

2. **Check if app is running:**
   - Open Task Manager (Ctrl+Shift+Esc)
   - Look for "python.exe" or "System Monitor"
   - If it's running, press Ctrl+Shift+Q

3. **Check console output:**
   - Run from command line: `python stealth_overlay.py`
   - Look for error messages
   - Share the error message for help

4. **Try virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python stealth_overlay.py
   ```

## Getting Help

If you're still stuck:
1. Note the exact error message
2. Check which step fails
3. Share:
   - Python version
   - Error message
   - What you've tried

