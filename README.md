# Cluely - Stealth AI Screen Assistant

**Cluely** एक powerful desktop application है जो screen capture, OCR, computer vision, और AI analysis को combine करता है। यह application stealth mode में काम करता है और presentations के लिए perfect है।

## 🎯 Features (विशेषताएं)

### 1. **Stealth Mode (गुप्त मोड)**
- Window taskbar में दिखाई नहीं देता
- Screen sharing के दौरान invisible रहता है
- Keyboard shortcuts से control करें

### 2. **Screen Capture & Analysis**
- Real-time screen capture
- OCR (Optical Character Recognition) - screen से text extract करता है
- Computer Vision - images analyze करता है
- AI-powered analysis - Groq/OpenAI API के साथ

### 3. **Ollama Integration**
- Local AI models के साथ chat
- No internet required (Ollama के साथ)
- Multiple models support

### 4. **Modern UI**
- React + TypeScript frontend
- Electron desktop app
- Beautiful gradient interface

## 📋 Prerequisites (आवश्यकताएं)

### Frontend (Electron App)
- **Node.js** (v18 या higher)
- **npm** या **yarn**

### Backend (Python Scripts)
- **Python 3.8+**
- Required packages (see `requirements.txt`)

### Optional (AI Features के लिए)
- **Ollama** - Local AI models के लिए
  - Download: https://ollama.ai
  - Default URL: http://localhost:11434
- **Groq API Key** या **OpenAI API Key** - Cloud AI के लिए

## 🚀 Installation (स्थापना)

### Step 1: Clone Repository
```bash
git clone https://github.com/Swayam9984/Interviewhelp.git
cd Interviewhelp
```

### Step 2: Frontend Setup (Electron App)
```bash
# Dependencies install करें
npm install

# Build करें
npm run build
```

### Step 3: Backend Setup (Python Scripts)
```bash
# Python dependencies install करें
pip install -r requirements.txt

# Optional: OCR के लिए Tesseract install करें
# Windows: https://github.com/UB-Mannheim/tesseract/wiki
# Linux: sudo apt-get install tesseract-ocr
# Mac: brew install tesseract
```

### Step 4: Environment Variables
`.env` file बनाएं (project root में):
```env
# AI API Keys (optional - fallback mode भी काम करता है)
GROQ_API_KEY=gsk_your_key_here
# या
OPENAI_API_KEY=sk-your_key_here

# API Provider (groq या openai)
API_PROVIDER=groq

# Screen Capture Settings
CAPTURE_INTERVAL=2.0
ENABLE_VISION=true
ENABLE_OCR=true
```

## 💻 How It Works (कैसे काम करता है)

### Architecture (आर्किटेक्चर)

```
┌─────────────────────────────────────────┐
│         Electron Frontend              │
│  (React + TypeScript + Ollama Chat)    │
└─────────────────────────────────────────┘
                    │
                    │ IPC Communication
                    │
┌─────────────────────────────────────────┐
│      Python Backend Services            │
│  ┌──────────────────────────────────┐   │
│  │  Screen Capture (mss/pyautogui) │   │
│  └──────────────────────────────────┘   │
│  ┌──────────────────────────────────┐   │
│  │  OCR Processing (pytesseract)    │   │
│  └──────────────────────────────────┘   │
│  ┌──────────────────────────────────┐   │
│  │  Vision Analysis (OpenCV)        │   │
│  └──────────────────────────────────┘   │
│  ┌──────────────────────────────────┐   │
│  │  AI Reasoning (Groq/OpenAI)      │   │
│  └──────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

### Workflow (कार्य प्रवाह)

1. **Screen Capture**
   - Background में continuously screen capture होता है
   - Interval: Default 2 seconds (configurable)
   - Methods: `mss` (fast) या `pyautogui` (fallback)

2. **Image Processing**
   - **OCR**: Text extract करता है screen से
   - **Vision Analysis**: 
     - Text regions detect करता है
     - Faces detect करता है (optional)
     - Brightness/Contrast analyze करता है
     - Dominant colors extract करता है

3. **AI Analysis**
   - Extracted text और vision data को AI को भेजता है
   - AI screen content को analyze करता है
   - Questions/problems identify करता है
   - Helpful answers/solutions provide करता है

4. **Response Display**
   - Results को queue में store करता है
   - Frontend में display होता है (optional)

### Key Components (मुख्य घटक)

#### 1. `silent_screen_ai.py`
Main Python script जो background में run होता है:
- `ScreenCapture`: Screen capture handle करता है
- `VisionAnalyzer`: Computer vision analysis
- `OCRProcessor`: Text extraction
- `AIReasoning`: AI API calls
- `SilentScreenAI`: Main orchestrator

#### 2. `stealth_overlay.py`
Stealth overlay window (Tkinter):
- Screen capture से excluded
- Keyboard shortcuts support
- AI responses display

#### 3. `electron/main.ts`
Electron main process:
- Window management
- Stealth mode (skipTaskbar)
- Keyboard shortcuts
- Ollama integration

#### 4. `src/App.tsx`
React frontend:
- Ollama chat interface
- Model selection
- Connection status

## 🎮 Usage (उपयोग)

### Running Electron App
```bash
# Development mode
npm run dev

# Production build
npm run build
npm run build:electron
```

### Running Python Backend
```bash
# Silent Screen AI
python silent_screen_ai.py

# Stealth Overlay
python stealth_overlay.py
```

### Keyboard Shortcuts

#### Electron App
- **Ctrl+Shift+H** (Cmd+Shift+H on Mac): Hide window
- **Ctrl+Shift+S** (Cmd+Shift+S on Mac): Show window
- **Ctrl+Shift+T** (Cmd+Shift+T on Mac): Toggle taskbar visibility

#### Stealth Overlay
- **Ctrl+Shift+Q**: Activate overlay
- **Cursor Gesture**: Top-left corner circle

## 🔧 Configuration (कॉन्फ़िगरेशन)

### `config.json`
```json
{
  "capture_interval": 2.0,
  "ocr_confidence": 0.5,
  "api_provider": "groq",
  "enable_vision": true,
  "enable_ocr": true
}
```

### Environment Variables
- `GROQ_API_KEY`: Groq API key
- `OPENAI_API_KEY`: OpenAI API key
- `API_PROVIDER`: "groq" या "openai"
- `CAPTURE_INTERVAL`: Seconds between captures
- `ENABLE_VISION`: Enable computer vision
- `ENABLE_OCR`: Enable OCR

## 📦 Project Structure (प्रोजेक्ट संरचना)

```
cluely/
├── electron/              # Electron main process
│   ├── main.ts           # Main Electron file
│   └── preload.ts        # Preload script
├── src/                  # React frontend
│   ├── App.tsx           # Main React component
│   ├── components/       # React components
│   └── index.css         # Styles
├── silent_screen_ai.py   # Main Python backend
├── stealth_overlay.py    # Stealth overlay window
├── requirements.txt      # Python dependencies
├── package.json          # Node.js dependencies
├── config.json           # Configuration file
└── README.md             # This file
```

## 🛠️ Technologies Used (प्रयुक्त तकनीकें)

### Frontend
- **React** - UI framework
- **TypeScript** - Type safety
- **Electron** - Desktop app framework
- **Vite** - Build tool

### Backend
- **Python 3.8+** - Main language
- **OpenCV** - Computer vision
- **pytesseract** - OCR
- **mss/pyautogui** - Screen capture
- **requests** - API calls
- **Tkinter** - Overlay window

### AI Integration
- **Ollama** - Local AI models
- **Groq API** - Fast cloud AI
- **OpenAI API** - Alternative cloud AI

## 🐛 Troubleshooting (समस्या निवारण)

### Ollama Not Connecting
- Check if Ollama is running: `ollama serve`
- Verify URL: http://localhost:11434
- Try "Retry Connection" button

### API Key Issues
- Check `.env` file exists
- Verify key format (Groq: `gsk_...`, OpenAI: `sk-...`)
- Check for whitespace/newlines in key
- System will run in fallback mode without API key

### OCR Not Working
- Install Tesseract OCR
- Windows: https://github.com/UB-Mannheim/tesseract/wiki
- Linux: `sudo apt-get install tesseract-ocr`
- Mac: `brew install tesseract`

### Screen Capture Issues
- Install `mss` for better performance: `pip install mss`
- Fallback to `pyautogui` if `mss` fails

### Window Not Showing
- Press **Ctrl+Shift+S** to show
- Check if window is minimized
- Restart application

## 📝 API Setup Guide

### Groq API (Recommended - Fast & Free)
1. Visit: https://console.groq.com
2. Sign up / Login
3. Create API key
4. Add to `.env`: `GROQ_API_KEY=gsk_your_key_here`

### OpenAI API
1. Visit: https://platform.openai.com
2. Create account
3. Generate API key
4. Add to `.env`: `OPENAI_API_KEY=sk-your_key_here`

### Ollama (Local - No API Key Needed)
1. Download: https://ollama.ai
2. Install and run
3. Pull a model: `ollama pull llama2`
4. App will auto-detect

## 🔒 Security Notes (सुरक्षा नोट्स)

- **Never commit `.env` file** - Contains sensitive API keys
- Use `.gitignore` to exclude sensitive files
- API keys are loaded from environment variables only
- No hardcoded credentials in code

## 📄 License

MIT License - Free to use and modify

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📧 Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation files

## 🎉 Features in Detail

### Stealth Mode
- Window doesn't appear in taskbar
- Perfect for screen sharing/presentations
- Can be toggled with keyboard shortcuts

### Screen Analysis
- **Text Extraction**: OCR extracts all visible text
- **Visual Analysis**: Detects text regions, faces, colors
- **AI Understanding**: AI analyzes content and provides insights

### Real-time Processing
- Continuous background monitoring
- Queue-based processing
- Non-blocking operations

### Fallback Mode
- Works without API keys
- Basic OCR and vision analysis
- No AI responses (but still functional)

---

**Made with ❤️ for seamless AI assistance**
