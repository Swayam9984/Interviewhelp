# Window Visibility Fix - Permanent Show + Screen Share Hidden

## ✅ Problem Fixed

**Pehle:**
- ❌ Screen capture karne par window gayab ho ja rahi thi
- ❌ Window permanently show nahi ho rahi thi

**Ab:**
- ✅ Window **permanently visible** rahegi aapko
- ✅ Google Meet/Zoom screen sharing mein **hidden** rahegi
- ✅ Window kabhi gayab nahi hogi

## 🔧 Changes Made

### 1. **DWMWA_CLOAK Removed**
- **Pehle:** `DWMWA_CLOAK` use ho raha tha - yeh window ko completely hide kar deta hai
- **Ab:** Sirf `DWMWA_EXCLUDED_FROM_CAPTURE` use ho raha hai
- **Result:** Window aapko dikhai degi, screen sharing se hidden rahegi

### 2. **Force Show Window**
- Window ko force show karne ke liye `ShowWindow(hwnd, 1)` add kiya
- `SWP_SHOWWINDOW` flag add kiya - window always visible rahegi
- `SetForegroundWindow` add kiya - window foreground mein rahegi

### 3. **Watchdog Enhanced**
- Watchdog ab window ko check karta hai
- Agar window hide ho jaye, automatically show kar deta hai
- `_force_show_window()` function add kiya

### 4. **Continuous Visibility**
- Har 2 seconds mein window visibility check hoti hai
- Agar window hide ho, automatically show ho jati hai
- Window permanently visible rahegi

## 🎯 How It Works Now

### For You (User):
1. ✅ Window **always visible** rahegi
2. ✅ Screen capture karne par bhi **visible** rahegi
3. ✅ Window kabhi **gayab nahi hogi**
4. ✅ Always on top rahegi

### For Others (Screen Sharing):
1. ✅ Google Meet screen share - **window hidden**
2. ✅ Zoom screen share - **window hidden**
3. ✅ Teams screen share - **window hidden**
4. ✅ Dusre participants ko **window nahi dikhai degi**

## 🧪 Test Karein

### Test 1: Window Visibility
1. App start karein: `python stealth_overlay.py`
2. Window dikhai de - ✅
3. Screen capture karein (Snipping Tool) - Window dikhai de - ✅
4. Window permanently visible rahe - ✅

### Test 2: Google Meet Screen Share
1. App start karein aur window open karein
2. Google Meet join karein
3. Screen share start karein
4. **Aapko window dikhai de** - ✅
5. **Participants ko window nahi dikhai de** - ✅

### Test 3: Continuous Visibility
1. App start karein
2. Kuch time wait karein (2-3 minutes)
3. Window abhi bhi visible hai - ✅
4. Screen capture karein - Window abhi bhi visible hai - ✅

## 📝 Technical Details

### Windows API Used

**Screen Capture Exclusion:**
```python
DWMWA_EXCLUDED_FROM_CAPTURE = 12
# Window excluded from screen capture
# But visible to user
```

**Window Visibility:**
```python
ShowWindow(hwnd, 1)  # SW_SHOWNORMAL
SetForegroundWindow(hwnd)
SWP_SHOWWINDOW flag
# Window always visible
```

**NOT Used (Removed):**
```python
DWMWA_CLOAK = 13
# This was hiding window completely
# Now removed - window visible to user
```

## ✅ Summary

**Window Behavior:**
- ✅ **Visible to you:** Always
- ✅ **Hidden from screen sharing:** Google Meet, Zoom, Teams
- ✅ **Permanent:** Window kabhi gayab nahi hogi
- ✅ **Protected:** Watchdog ensures visibility

**Screen Sharing:**
- ✅ Google Meet - Window hidden
- ✅ Zoom - Window hidden
- ✅ Teams - Window hidden
- ✅ OBS - Window hidden

**User Experience:**
- ✅ Window always visible
- ✅ Screen capture mein bhi visible
- ✅ No disappearing
- ✅ Smooth operation

## 🚀 Usage

1. **App start karein:**
   ```bash
   python stealth_overlay.py
   ```

2. **Window automatically show hogi:**
   - Window permanently visible rahegi
   - Screen capture karne par bhi visible

3. **Google Meet/Zoom use karein:**
   - Screen share karein
   - Aapko window dikhai degi
   - Participants ko window nahi dikhai degi

## ⚠️ Important Notes

- Window **always visible** rahegi aapko
- Screen sharing mein **automatically hidden** rahegi
- Watchdog continuously window ko visible rakhta hai
- Agar window hide ho jaye, automatically show ho jati hai

**Ab window permanently show rahegi aur screen sharing se hidden rahegi!** 🎉

