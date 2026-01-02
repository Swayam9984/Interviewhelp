# Screen Vision Guide - AI Can See Your Screen

## 🎯 New Features

### 1. **Screen Capture & Vision API**
- ✅ AI can now **see your screen** when you ask questions
- ✅ Automatically captures screen context before sending queries
- ✅ Uses Vision APIs for accurate, context-aware responses

### 2. **Supported Vision APIs**
- **OpenAI**: GPT-4o-mini / GPT-4o (Vision supported)
- **Gemini**: Gemini 1.5 Flash (Vision supported)
- **Groq**: Text-only (Vision coming soon)

### 3. **Enhanced Accuracy**
- ✅ Better prompts for more accurate answers
- ✅ Context-aware responses based on screen content
- ✅ Detailed analysis of on-screen information

## 📸 How It Works

### Step 1: Enable Screen Context
1. Open the overlay (`Ctrl+Shift+Q`)
2. Check the box: **"📸 Include screen context (AI can see your screen)"**
3. This is enabled by default

### Step 2: Ask Questions
1. Type your question
2. The app will:
   - Capture your current screen
   - Send both your question AND the screen image to AI
   - Get accurate, context-aware answers

### Step 3: Get Accurate Answers
- AI analyzes what's on your screen
- Provides answers based on actual screen content
- More accurate than text-only queries

## 🔧 Setup

### Install Pillow (Required for Screen Capture)
```bash
pip install -r requirements.txt
```

This installs:
- `Pillow>=10.0.0` - For screen capture

### API Keys for Vision

#### OpenAI (Recommended for Vision)
1. Get API key: https://platform.openai.com/api-keys
2. Supports GPT-4o-mini (cheaper) or GPT-4o (better vision)
3. Vision API automatically used when screen context is enabled

#### Gemini (Great Vision Support)
1. Get API key: https://makersuite.google.com/app/apikey
2. Uses Gemini 1.5 Flash (fast and accurate vision)
3. Free tier available

#### Groq (Fast but No Vision Yet)
1. Get API key: https://console.groq.com/keys
2. Very fast responses
3. Vision support coming soon

## 💡 Usage Examples

### Example 1: Code Review
**Question**: "What errors do you see in this code?"
- AI sees your code editor
- Identifies syntax errors, logic issues
- Provides specific line numbers and fixes

### Example 2: Document Analysis
**Question**: "Summarize this document"
- AI sees the document on your screen
- Provides accurate summary
- Can answer questions about specific parts

### Example 3: UI/Design Feedback
**Question**: "How can I improve this design?"
- AI sees your design/UI
- Provides specific, actionable feedback
- Suggests improvements

### Example 4: Data Analysis
**Question**: "What trends do you see in this data?"
- AI sees your charts/tables
- Analyzes patterns
- Provides insights

## ⚙️ Settings

### Enable/Disable Screen Context
- **Checkbox**: Toggle screen capture on/off
- When disabled: Text-only queries (faster, cheaper)
- When enabled: Vision API with screen context (more accurate)

### Choose Best Provider
- **For Vision**: OpenAI or Gemini (both excellent)
- **For Speed**: Groq (but no vision yet)
- **For Cost**: Gemini (free tier) or GPT-4o-mini

## 🎯 Tips for Best Results

1. **Clear Screen**: Make sure relevant content is visible
2. **Specific Questions**: Ask specific questions for better answers
3. **Zoom In**: If analyzing small text, zoom in first
4. **Full Screen**: Capture full screen for context
5. **Multiple Queries**: Ask follow-up questions for deeper analysis

## 🔒 Privacy & Security

- ✅ Screen capture is **temporary** (only during query)
- ✅ Images are **not stored** locally
- ✅ Only sent to API for processing
- ✅ Overlay hides itself during capture
- ✅ No persistent screen recording

## ⚠️ Important Notes

### Screen Capture Behavior
- Overlay **temporarily hides** during screen capture
- This ensures clean screenshots
- Overlay reappears automatically

### API Costs
- Vision APIs may cost more than text-only
- GPT-4o-mini: ~$0.15 per 1M tokens
- Gemini 1.5 Flash: Free tier available
- Screen images are automatically resized to save costs

### Performance
- Screen capture: ~0.1-0.2 seconds
- Vision API response: 2-5 seconds (depending on provider)
- Total: Usually under 5 seconds

## 🐛 Troubleshooting

### "Could not capture screen"
- Install Pillow: `pip install Pillow`
- Check if screen is accessible
- Try disabling and re-enabling screen context

### "Vision API not working"
- Check API key is valid
- Verify provider supports vision (OpenAI/Gemini)
- Check API credits/quota

### "Answers not accurate"
- Make sure screen context checkbox is enabled
- Ensure relevant content is visible on screen
- Try zooming in on important areas
- Ask more specific questions

## 🚀 Best Practices

1. **Use Vision for Visual Content**: Code, images, charts, documents
2. **Use Text-Only for General Questions**: Faster and cheaper
3. **Combine Both**: Ask text questions, then follow up with screen context
4. **Optimize Screenshots**: Close unnecessary windows before querying

