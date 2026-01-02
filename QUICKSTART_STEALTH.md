# Quick Start - Stealth Overlay

## Step 1: Install Python Dependencies

```bash
cd cluely
pip install -r requirements.txt
```

**Note**: You may need to run as Administrator for global hotkeys to work properly.

## Step 2: Get an API Key

Choose one provider:

- **OpenAI**: https://platform.openai.com/api-keys
- **Groq** (Recommended - Fast & Free): https://console.groq.com/keys
- **Gemini**: https://makersuite.google.com/app/apikey

## Step 3: Run the Application

### Option A: Double-click launcher
```
run_stealth.bat
```

### Option B: Command line
```bash
python stealth_overlay.py
```

**Important**: Run as Administrator for best results (right-click → Run as Administrator)

## Step 4: Configure API Key

1. Press **Ctrl+Shift+Q** to open the overlay
2. Click **⚙ Settings**
3. Enter your API key
4. Select your API provider
5. Click **Save**

## Step 5: Use the App

### Activate Overlay:
- Press **Ctrl+Shift+Q** anywhere, OR
- Move cursor to top-left corner and draw a circle

### Use:
- Type your question
- Press Enter or click Send
- Get AI response instantly

### Hide:
- Press **Esc** or click Hide button

### Emergency Exit:
- Hold **Ctrl+Shift+K** for 5 seconds

## Troubleshooting

### "Hotkey not working"
- Run as Administrator
- Close other apps using Ctrl+Shift+Q

### "Cursor gesture not working"
- Draw circle slowly in top-left corner
- Make sure it's a complete circle

### "API Error"
- Check your API key
- Verify you have credits/quota
- Try different provider

## Tips

- The overlay won't appear in screen shares (Windows 10+)
- Window doesn't show in taskbar
- Process appears as "System Monitor"
- All data stored locally in `~/.stealth_config.json`

