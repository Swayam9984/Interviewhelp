# Stealth AI Overlay

A Python-based stealth overlay application that provides AI assistance without appearing in screen captures or taskbars. Perfect for presentations and private assistance.

## Features

- 🚫 **Screen Capture Exclusion**: Uses Windows API to exclude window from screen sharing
- 🎯 **Cursor Gesture Activation**: Draw a circle in the top-left corner to activate
- ⌨️ **Global Hotkey**: Press `Ctrl+Shift+Q` to toggle overlay
- 🤖 **Multi-API Support**: OpenAI, Groq, and Google Gemini
- 🔒 **Secure Kill Switch**: Hold `Ctrl+Shift+K` for 5 seconds to emergency exit
- 🎨 **Transparent Overlay**: Semi-transparent window that doesn't interfere with your work
- 🛡️ **Anti-Detection**: Innocuous process names, minimal logging

## Installation

### Prerequisites

- Python 3.8 or higher
- Windows 10/11 (for full stealth features)
- Administrator privileges (recommended for global hotkeys)

### Setup

1. Install dependencies:
```bash
cd cluely
pip install -r requirements.txt
```

2. Run the application:
```bash
python stealth_overlay.py
```

**Note**: On first run, you may need to allow keyboard hooks (Windows may prompt for permission).

## Configuration

### First Time Setup

1. Run the application
2. Press `Ctrl+Shift+Q` to open the overlay
3. Click "⚙ Settings"
4. Enter your API key and select provider:
   - **OpenAI**: Get key from https://platform.openai.com/api-keys
   - **Groq**: Get key from https://console.groq.com/keys
   - **Gemini**: Get key from https://makersuite.google.com/app/apikey

### API Providers

- **OpenAI**: Uses GPT-3.5-turbo model
- **Groq**: Uses llama-3.1-8b-instant (fast inference)
- **Gemini**: Uses gemini-pro model

## Usage

### Activation Methods

1. **Global Hotkey**: Press `Ctrl+Shift+Q` anywhere on your system
2. **Cursor Gesture**: 
   - Move cursor to top-left corner (within 50x50px area)
   - Draw a clockwise circle
   - Overlay will appear

### Using the Overlay

1. Type your query in the input field
2. Press `Enter` or click "Send"
3. Response appears in the text area below
4. Press `Esc` or click "Hide" to close overlay

### Emergency Exit

Hold `Ctrl+Shift+K` for 5 seconds to:
- Immediately close the application
- Clear configuration file (optional)
- Exit without traces

## Stealth Features

### Screen Capture Exclusion

The application uses Windows-specific APIs:
- `WS_EX_TOOLWINDOW`: Hides from taskbar
- `WS_EX_LAYERED`: Enables transparency
- `DwmSetWindowAttribute`: Excludes from screen capture (Windows 10+)

### Anti-Detection

- Process name appears as "System Monitor" in task manager
- Minimal file I/O (only config file in user home)
- No network traffic patterns (uses standard HTTPS)
- No installation registry entries

## Troubleshooting

### Hotkey Not Working

- Run as Administrator (recommended)
- Check if another application is using the same hotkey
- Try restarting the application

### Cursor Gesture Not Detecting

- Make sure cursor is in top-left corner (within 50x50px)
- Draw a complete circle (not just a line)
- Try drawing slower and more deliberately

### API Errors

- Verify your API key is correct
- Check your internet connection
- Ensure you have API credits/quota
- Try a different API provider

### Window Still Appearing in Screen Share

- Make sure you're on Windows 10/11
- Run as Administrator
- Some screen sharing software may still capture (Zoom, Teams may bypass)

## Advanced Configuration

### Modify Gesture Area

Edit `stealth_overlay.py`:
```python
GESTURE_CORNER = (50, 50)  # Top-left corner area
GESTURE_RADIUS = 30        # Detection radius
```

### Change Hotkeys

Edit the `_setup_activation()` method:
```python
keyboard.add_hotkey('ctrl+shift+q', self._toggle)  # Change to your preference
```

### Adjust Opacity

Edit `_create_window()` method:
```python
self.root.attributes('-alpha', 0.95)  # 0.0 (transparent) to 1.0 (opaque)
```

## Security Notes

- API keys are stored in `~/.stealth_config.json` (encrypted storage recommended for production)
- Kill switch clears config file for security
- No data is logged or transmitted except API requests
- Application runs locally, no external servers

## Limitations

- Windows-only for full stealth features (Linux/Mac may have limited functionality)
- Some screen sharing software may still capture the window
- Cursor gesture requires precise movement
- Global hotkeys require appropriate permissions

## License

MIT License - Use responsibly and ethically.

## Disclaimer

This tool is for legitimate use cases such as:
- Private assistance during presentations
- Personal productivity enhancement
- Learning and development

Do not use for:
- Cheating on exams
- Violating terms of service
- Unauthorized access or surveillance

