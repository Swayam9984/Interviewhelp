# Quick Start Guide

## Step 1: Install Dependencies

```bash
cd cluely
npm install
```

## Step 2: Make Sure Ollama is Running

1. Install Ollama from https://ollama.ai if you haven't already
2. Start Ollama service:
   ```bash
   ollama serve
   ```
3. Pull a model (optional, if you don't have one):
   ```bash
   ollama pull llama2
   ```

## Step 3: Build and Run

### Development Mode:
```bash
npm run dev
```

This will:
- Start the React dev server
- Compile Electron TypeScript files
- Launch the Electron app

### First Time Setup:
If you get errors, try building first:
```bash
npm run build
npm run dev:electron
```

## Step 4: Use the App

- The window will open but **won't appear in the taskbar**
- Chat with your Ollama models
- Use keyboard shortcuts:
  - **Ctrl+Shift+H**: Hide window
  - **Ctrl+Shift+S**: Show window
  - **Ctrl+Shift+T**: Toggle taskbar visibility

## Troubleshooting

### "Ollama Not Detected"
- Make sure Ollama is running: `ollama serve`
- Check if it's accessible at http://localhost:11434
- Click "Retry Connection" in the app

### Window Not Showing
- Press **Ctrl+Shift+S** to show
- Check if minimized

### Build Errors
- Make sure all dependencies are installed: `npm install`
- Try deleting `node_modules` and reinstalling

