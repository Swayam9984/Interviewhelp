# Quick Test - Window Visibility

## Problem: Window nahi dikh raha?

Agar window `Ctrl+Shift+Q` press karne ke baad bhi nahi dikh raha, yeh test karein:

## Test 1: Immediate Window Show

```bash
python test_show_window.py
```

Yeh script window ko immediately show karega (0.5 seconds mein).

**Agar yeh kaam karta hai:**
- Window properly create ho raha hai
- Problem hotkey detection mein hai
- Solution: Run as Administrator

**Agar yeh bhi nahi dikh raha:**
- Python/Tkinter issue ho sakta hai
- Dependencies check karein

## Test 2: Manual Show

`stealth_overlay.py` file mein line 231 ke paas:

```python
AUTO_SHOW_ON_STARTUP = False  # Change to True to show window immediately
```

Isse `True` kar dein:

```python
AUTO_SHOW_ON_STARTUP = True  # Window will show automatically
```

Phir app run karein - window automatically show hoga.

## Test 3: Check Hotkey

1. App run karein
2. Console mein dekhein: "✓ Hotkey registered: Ctrl+Shift+Q"
3. Agar yeh message nahi dikh raha:
   - Run as Administrator
   - Ya phir cursor gesture try karein (top-left corner circle)

## Common Issues

### Window dikh raha hai but click nahi ho raha
- ✅ Fixed! Ab window interactive hai
- Window ab properly clickable hai

### Window bahut chhota ya cut-off
- Window size adjust karein line 200-201 par:
  ```python
  width = 800   # Increase width
  height = 600  # Increase height
  ```

### Window transparent hai (dikhai nahi de raha)
- Opacity line 210 par:
  ```python
  self.root.attributes('-alpha', 0.98)  # 0.98 = 98% visible
  ```
- Increase karein agar chahiye

## Success Indicators

✅ Console mein yeh messages dikhne chahiye:
- "✓ Initializing application..."
- "✓ Application initialized successfully!"
- "✓ Hotkey registered: Ctrl+Shift+Q"
- "✓ Cursor gesture detection started"

✅ `Ctrl+Shift+Q` press karne par:
- Window immediately appear hona chahiye
- Window center mein hona chahiye
- Window clickable hona chahiye
- Input field focus hona chahiye

## Still Not Working?

1. **Check Python version:**
   ```bash
   python --version
   ```
   Should be 3.8+

2. **Reinstall dependencies:**
   ```bash
   pip uninstall pyautogui keyboard requests Pillow -y
   pip install -r requirements.txt
   ```

3. **Run as Administrator:**
   - Right-click `run_stealth.bat`
   - "Run as Administrator"

4. **Check for errors:**
   - Console output dekhein
   - Koi error message hai?

