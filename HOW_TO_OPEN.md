# How to Open the Stealth AI Overlay App

## 🚀 Quick Start (3 Steps)

### Step 1: Install Dependencies
Open PowerShell or Command Prompt in the `cluely` folder and run:
```bash
pip install -r requirements.txt
```

### Step 2: Run the App

**Option A - Easiest (Double-click):**
1. Navigate to the `cluely` folder
2. Double-click `run_stealth.bat`
3. If it doesn't work, right-click → "Run as Administrator"

**Option B - Command Line:**
1. Open PowerShell or Command Prompt
2. Navigate to the folder:
   ```bash
   cd C:\Users\toss3\Desktop\cluely\cluely
   ```
3. Run:
   ```bash
   python stealth_overlay.py
   ```

**Option C - As Administrator (Recommended):**
1. Right-click on `run_stealth.bat`
2. Select "Run as Administrator"
3. Click "Yes" when prompted

### Step 3: Open the Overlay
Once the app is running (you won't see a window yet):
- Press **`Ctrl + Shift + Q`** to open the overlay
- OR move your cursor to the **top-left corner** and draw a circle

## 📝 First Time Setup

### 1. Configure API Key
1. Press `Ctrl+Shift+Q` to open overlay
2. Click **⚙ Settings** button
3. Enter your API key (get one from below)
4. Select API provider:
   - **OpenAI**: Best for vision/screen reading
   - **Gemini**: Free tier, great vision
   - **Groq**: Fast, but no vision yet
5. Click **Save**

### 2. Get API Key (Choose One)

**OpenAI** (Recommended for screen vision):
- Go to: https://platform.openai.com/api-keys
- Sign up/Login
- Create new API key
- Copy and paste in settings

**Gemini** (Free tier available):
- Go to: https://makersuite.google.com/app/apikey
- Sign in with Google
- Create API key
- Copy and paste in settings

**Groq** (Fast responses):
- Go to: https://console.groq.com/keys
- Sign up/Login
- Create API key
- Copy and paste in settings

## ✅ Verify It's Working

1. App is running (no visible window - that's normal!)
2. Press `Ctrl+Shift+Q`
3. Overlay window appears
4. Type a question and press Enter
5. Get AI response!

## 🎯 Quick Reference

| Action | How to Do It |
|--------|-------------|
| **Open Overlay** | Press `Ctrl+Shift+Q` |
| **Close/Hide Overlay** | Press `Esc` or click Hide |
| **Open Settings** | Click ⚙ Settings button |
| **Emergency Exit** | Hold `Ctrl+Shift+K` for 5 seconds |
| **Cursor Gesture** | Draw circle in top-left corner |

## ⚠️ Troubleshooting

### "Python not found" or "pip not found"
- Install Python from https://www.python.org/downloads/
- Make sure to check "Add Python to PATH" during installation
- Restart your computer after installation

### "Module not found" errors
- Run: `pip install -r requirements.txt`
- Make sure you're in the correct folder

### "Hotkey not working"
- Run as Administrator (right-click → Run as Administrator)
- Close other apps that might use `Ctrl+Shift+Q`
- Restart the app

### "API Error"
- Check your API key is correct
- Verify you have credits/quota
- Try a different API provider

### App runs but overlay doesn't appear
- Press `Ctrl+Shift+Q` (overlay is hidden by default)
- Check if another window is covering it
- Try the cursor gesture (circle in top-left corner)

## 💡 Tips

- **Run as Administrator** for best results (global hotkeys work better)
- The app runs in the background - no window until you press `Ctrl+Shift+Q`
- Window won't appear in taskbar (that's the stealth feature!)
- Screen context is enabled by default - AI can see your screen!

## 🆘 Still Having Issues?

1. Make sure Python is installed: `python --version`
2. Make sure all dependencies are installed: `pip install -r requirements.txt`
3. Try running as Administrator
4. Check if port 3000 is free (if using dev mode)
5. Restart your computer and try again

---

**That's it!** Once you press `Ctrl+Shift+Q`, the overlay will appear and you can start using it! 🎉

