# Screen Share Test - Google Meet/Zoom/Teams

## ✅ Window Screen Share Se Hidden Hai

Yeh app **automatically** apne window ko screen sharing se hide kar deta hai. Jab aap Google Meet, Zoom, ya Teams mein screen share karte hain, to dusre log **window nahi dekh sakte**.

## 🧪 Kaise Test Karein

### Method 1: Google Meet Test

1. **App start karein:**
   ```bash
   python stealth_overlay.py
   ```

2. **Window open karein:**
   - Press `Ctrl+Shift+Q`
   - Window dikhai dega

3. **Google Meet join karein:**
   - Google Meet open karein
   - Screen share start karein

4. **Verify:**
   - Aapko window dikhai dega ✅
   - Dusre participants ko window **NAHI** dikhai dega ✅
   - Unhe normal screen dikhai dega (jaise window hai hi nahi)

### Method 2: Zoom Test

1. App start karein aur window open karein
2. Zoom meeting join karein
3. Screen share start karein
4. **Result:** Window aapko dikhai dega, participants ko nahi

### Method 3: Teams Test

1. App start karein aur window open karein
2. Microsoft Teams meeting join karein
3. Screen share start karein
4. **Result:** Window hidden rahega

## 🔧 Technical Details

### Windows API Methods Used

1. **DWMWA_EXCLUDED_FROM_CAPTURE (12)**
   - Windows ko batata hai ki yeh window screen capture se exclude karo
   - Google Meet, Zoom, Teams sab isse respect karte hain

2. **DWMWA_CLOAK (13)**
   - Additional stealth layer
   - Screen capture APIs ko window dikhai nahi deta

3. **WS_EX_TOOLWINDOW**
   - Taskbar mein nahi dikhai deta
   - Alt+Tab mein bhi nahi aata

### Continuous Protection

- Watchdog thread har 2 seconds mein re-apply karta hai
- Agar koi tool try kare modify karne ko, automatically reset ho jata hai
- Window show hote hi multiple times apply hota hai (50ms, 200ms, 500ms, 1000ms)

## ✅ Verification

Console mein yeh message dikhai dega:
```
✓ Window excluded from screen capture - Google Meet/Zoom won't see it
```

Agar yeh message nahi dikh raha:
- Windows 10/11 check karein (Windows 7/8 support nahi karta)
- Administrator rights check karein
- App restart karein

## ⚠️ Important Notes

### What Works ✅
- ✅ Google Meet - Window hidden
- ✅ Zoom - Window hidden
- ✅ Microsoft Teams - Window hidden
- ✅ OBS Studio - Window hidden
- ✅ Windows Screen Recording - Window hidden
- ✅ Snipping Tool - Window hidden

### Limitations ⚠️
- Windows 7/8 support nahi karta (Windows 10/11 chahiye)
- Kuch very old screen sharing software ignore kar sakte hain
- Hardware screen capture (external devices) se protect nahi karta

## 🎯 Best Practices

1. **Test pehle karein:**
   - Friend ko call karein
   - Screen share karein
   - Verify karein ki window hidden hai

2. **Window position:**
   - Window ko center mein rakhein
   - Important content ke upar na rakhein
   - Transparent hai to background dikhai dega

3. **During presentation:**
   - Window open rakh sakte hain
   - Participants ko nahi dikhai dega
   - Aap easily use kar sakte hain

## 🐛 Troubleshooting

### Problem: Window screen share mein dikhai de raha hai

**Solutions:**
1. App restart karein (as Administrator)
2. Windows 10/11 check karein
3. Console output check karein - "✓ Window excluded" message dikhna chahiye
4. Window close karke phir open karein (`Ctrl+Shift+Q`)

### Problem: Console mein error dikhai de raha hai

**Solutions:**
1. Windows version check karein: `winver` command
2. Administrator se run karein
3. Dependencies check karein: `pip install -r requirements.txt`

## 📝 Summary

**Yeh app automatically:**
- ✅ Window ko screen sharing se hide karta hai
- ✅ Google Meet, Zoom, Teams sab mein kaam karta hai
- ✅ Aapko window dikhai dega, dusro ko nahi
- ✅ Continuous protection (har 2 seconds re-apply)

**Aapko kuch nahi karna:**
- Just app start karein
- Window open karein (`Ctrl+Shift+Q`)
- Screen share karein
- **Window automatically hidden rahega!** 🎉

