# Stealth Features - Complete Protection

## 🛡️ Anti-Detection Features

### 1. **Screen Capture Exclusion**
- ✅ Uses `DWMWA_EXCLUDED_FROM_CAPTURE` - Window excluded from screen sharing
- ✅ Uses `DWMWA_CLOAK` - Additional Windows stealth layer
- ✅ Window is **visible to you** but **invisible in screen shares**
- ✅ Works with Zoom, Teams, OBS, and other screen capture tools

### 2. **Taskbar & Window Management**
- ✅ `WS_EX_TOOLWINDOW` - Window doesn't appear in taskbar
- ✅ `WS_EX_NOACTIVATE` - Window doesn't activate when clicked
- ✅ No system menu (Alt+Space disabled)
- ✅ Window title is empty

### 3. **Close Protection**
- ✅ **Alt+F4 blocked** - Cannot close with Alt+F4
- ✅ **Ctrl+W blocked** - Cannot close with Ctrl+W
- ✅ **Close button disabled** - WM_DELETE_WINDOW intercepted
- ✅ Window hides instead of closing
- ✅ Watchdog thread continuously re-applies stealth properties

### 4. **Process Stealth**
- ✅ Process appears as "System Monitor" in Task Manager
- ✅ Console window hidden when running
- ✅ Mutex prevents multiple instances
- ✅ Minimal file I/O (only config file)

### 5. **Transparency & Visibility**
- ✅ Window is **92% opaque** - Visible to you, transparent enough to see through
- ✅ Always on top (`WS_EX_TOPMOST`)
- ✅ Layered window for smooth transparency
- ✅ Content remains fully readable

## 🎯 How It Works

### Screen Sharing Protection
When you share your screen:
1. The window uses Windows DWM (Desktop Window Manager) attributes
2. `DWMWA_EXCLUDED_FROM_CAPTURE` tells Windows to exclude it from capture
3. Screen sharing software (Zoom, Teams, etc.) respects this flag
4. **You see it, others don't**

### Close Protection
1. All close shortcuts are intercepted
2. Watchdog thread runs every 2 seconds
3. Re-applies all stealth properties
4. Even if a tool tries to modify window, it gets reset

### Activation
- **Hotkey**: `Ctrl+Shift+Q` (works globally)
- **Gesture**: Draw circle in top-left corner
- **Emergency Exit**: Hold `Ctrl+Shift+K` for 5 seconds

## ⚠️ Important Notes

### What Works
- ✅ Excluded from screen capture (Windows 10/11)
- ✅ Hidden from taskbar
- ✅ Protected from accidental closing
- ✅ Transparent but visible to you

### Limitations
- Some very aggressive screen capture tools might still capture
- Windows 7/8 may not support all features
- Requires Windows for full functionality
- Administrator rights recommended for global hotkeys

## 🔧 Technical Details

### Windows API Flags Used
```python
WS_EX_LAYERED      # Enable transparency
WS_EX_TOOLWINDOW   # Hide from taskbar
WS_EX_TOPMOST      # Always on top
WS_EX_NOACTIVATE   # Don't activate on click
DWMWA_EXCLUDED_FROM_CAPTURE  # Exclude from screen capture
DWMWA_CLOAK        # Additional stealth layer
```

### Protection Mechanisms
1. **Protocol Handler**: Intercepts WM_DELETE_WINDOW
2. **Keyboard Blocking**: Blocks Alt+F4, Ctrl+W
3. **Watchdog Thread**: Continuously maintains stealth properties
4. **Window Style Reset**: Re-applies styles every 2 seconds

## 🚀 Usage

1. Run the application
2. Press `Ctrl+Share+Q` to show overlay
3. Window appears on your screen
4. **When you share screen, others won't see it**
5. Press `Esc` to hide (doesn't close)

## 🔒 Security

- Only emergency kill switch can close the app
- Config file stored in user home directory
- No network traffic except API calls
- No logging or tracking

