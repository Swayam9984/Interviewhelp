# Fix Window Visibility - Step by Step

## Problem: Window nahi dikh raha

Agar window show nahi ho raha, yeh steps follow karein:

## Step 1: Test Simple Window First

Pehle simple test window run karein:

```bash
python test_visible_window.py
```

**Agar yeh window dikhai de:**
- ✅ Tkinter kaam kar raha hai
- ✅ Problem main app mein hai
- Next step par jao

**Agar yeh bhi nahi dikhai de:**
- ❌ Python/Tkinter issue
- Python reinstall karein

## Step 2: Main App Run Karein

```bash
python stealth_overlay.py
```

**Console output check karein:**
- "📦 Creating window..." dikhai de?
- "✓ Window created" dikhai de?
- "✓ Showing window immediately..." dikhai de?

## Step 3: Window Find Karein

Agar window show nahi ho raha:

1. **Alt+Tab press karein**
   - Window list mein dekhein
   - "Cluely Interview Help AI" dhundhein

2. **Task Manager check karein**
   - Ctrl+Shift+Esc
   - "python.exe" dekhein
   - Agar running hai, window create hua hai

3. **Screen corners check karein**
   - Window off-screen ho sakta hai
   - All monitors check karein

## Step 4: Force Show Window

Agar abhi bhi nahi dikhai de, code mein yeh change karein:

`stealth_overlay.py` line 240 ke paas:

```python
# Replace this:
self.root.deiconify()

# With this:
self.root.deiconify()
self.root.update_idletasks()
self.root.update()
self.root.lift()
self.root.attributes('-topmost', True)
self.root.focus_force()

# Force show on Windows
if sys.platform == 'win32':
    try:
        import ctypes
        hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
        ctypes.windll.user32.ShowWindow(hwnd, 1)  # SW_SHOWNORMAL
        ctypes.windll.user32.SetForegroundWindow(hwnd)
    except:
        pass
```

## Step 5: Remove Stealth Temporarily

Agar abhi bhi nahi dikhai de, stealth features temporarily disable karein:

Line 221-224 comment karein:
```python
# Don't apply stealth styles immediately - show window first
# Apply stealth styles after window is visible
# if sys.platform == 'win32':
#     self._apply_stealth_styles()
```

## Common Issues

### Issue 1: Window Behind Other Windows
**Solution:**
- Alt+Tab se window select karein
- Ya phir `self.root.lift()` add karein

### Issue 2: Window Off-Screen
**Solution:**
- Window position check karein
- x, y coordinates verify karein

### Issue 3: Stealth Styles Hiding Window
**Solution:**
- Stealth styles temporarily disable karein
- Window show hone ke baad enable karein

### Issue 4: Overrideredirect Hiding Window
**Solution:**
- Line 197: `self.root.overrideredirect(True)` comment karein
- Title bar dikhai dega, window visible hoga

## Quick Fix

Agar kuch bhi nahi kaam kar raha, yeh simple version try karein:

```python
# In _create_window method, replace everything with:
self.root = tk.Tk()
self.root.title("Cluely Interview Help AI")
self.root.geometry("900x700")
self.root.configure(bg='#1a1a1a')
# Don't hide it - show it directly
# self.root.withdraw()  # COMMENT THIS OUT
self._create_ui()
# Window will show automatically
```

## Still Not Working?

1. **Python version check:**
   ```bash
   python --version
   ```
   Should be 3.8+

2. **Tkinter check:**
   ```bash
   python -c "import tkinter; print('OK')"
   ```

3. **Run test window:**
   ```bash
   python test_visible_window.py
   ```

4. **Check console for errors:**
   - Koi error message hai?
   - Traceback dikhai de raha hai?

## Success Indicators

✅ Window dikhai de:
- "Cluely Interview Help AI" title bar
- Dark background (#1a1a1a)
- Input field
- Response area
- Buttons

✅ Console messages:
- "📦 Creating window..."
- "✓ Window created"
- "✓ Showing window immediately..."
- "✓ Window should be visible now!"

## Next Steps

Jab window dikhai de:
1. UI test karein
2. Input field mein type karein
3. Button click karein
4. Agar sab kaam kare, stealth features enable karein

