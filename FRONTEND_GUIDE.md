# Frontend Guide - Cluely Interview Help AI

## ✅ Frontend Ab Automatically Show Hoga!

Jab aap app start karenge, **window automatically screen par dikhai dega** - bilkul "Cluely Interview Help AI" jaisa!

## 🎨 New UI Features

### 1. **Bigger Window**
- Size: 900x700 pixels (pehle 600x400 thi)
- Center mein position
- Better visibility

### 2. **Professional Header**
- **Title**: "🎯 Cluely Interview Help AI"
- **Subtitle**: "Your AI Assistant for Interviews & Questions"
- Blue accent color (#4a9eff)

### 3. **Better Input Section**
- Bigger input field
- Clear labels: "💬 Ask Your Question:"
- Better styling with borders

### 4. **Enhanced Response Area**
- Bigger text area
- Better padding and spacing
- Easy to read

### 5. **Prominent Buttons**
- **🚀 Send Question** - Big blue button
- **👁️ Hide (Esc)** - Hide button
- **⚙️ Settings** - Settings button
- All buttons bigger and more clickable

### 6. **Welcome Message**
- First time window open hote hi welcome message dikhai dega
- Helpful tips and instructions
- User-friendly introduction

### 7. **Status Bar**
- Real-time status updates
- Color-coded messages
- Helpful information

## 🚀 How to Use

### Step 1: Start the App
```bash
python stealth_overlay.py
```

### Step 2: Window Automatically Appears
- Window **0.3 seconds** mein automatically show hoga
- Center of screen par dikhai dega
- Welcome message dikhai dega

### Step 3: Ask Questions
1. Type your question in the input field
2. Press **Enter** or click **🚀 Send Question**
3. Get AI response instantly

### Step 4: Use Screen Context
- Checkbox: "📸 Include screen context"
- AI aapki screen dekh sakta hai
- More accurate answers

## 🎯 Features

### Interview Help
- Interview questions ke answers
- Technical explanations
- Code review
- General questions

### Screen Vision
- AI aapki screen dekh sakta hai
- Context-aware responses
- Better accuracy

### Stealth Mode
- Window screen sharing se hidden
- Google Meet/Zoom/Teams mein nahi dikhai dega
- Aapko dikhai dega, dusro ko nahi

## 💡 Tips

1. **Window Size**: Ab 900x700 hai - comfortable size
2. **Auto-Show**: Window automatically show hoga - Ctrl+Shift+Q ki zarurat nahi
3. **Welcome Message**: First time helpful tips dikhai denge
4. **Screen Context**: Enable karke better answers paayein

## 🔧 Customization

### Window Size Change Karein
`stealth_overlay.py` mein line 200-201:
```python
width = 900   # Change karein
height = 700  # Change karein
```

### Auto-Show Disable Karein
Line 231:
```python
AUTO_SHOW_ON_STARTUP = False  # True se False karein
```

### Colors Change Karein
- Header: `bg='#2a2a2a'`, `fg='#4a9eff'`
- Buttons: `bg='#4a9eff'` (blue)
- Background: `bg='#1a1a1a'` (dark)

## 📱 UI Layout

```
┌─────────────────────────────────────┐
│  🎯 Cluely Interview Help AI        │
│  Your AI Assistant for Interviews   │
├─────────────────────────────────────┤
│  💬 Ask Your Question:              │
│  [Input Field - Bigger]              │
│  ☑ Include screen context            │
├─────────────────────────────────────┤
│  📝 AI Response:                     │
│  [Response Area - Bigger]            │
│  [Welcome message on first open]     │
├─────────────────────────────────────┤
│  [🚀 Send] [👁️ Hide] [⚙️ Settings] │
├─────────────────────────────────────┤
│  ✅ Ready | Status messages          │
└─────────────────────────────────────┘
```

## ✅ Summary

**Pehle:**
- Window hidden tha
- Ctrl+Shift+Q press karna padta tha
- Small window (600x400)

**Ab:**
- ✅ Window automatically show hoga
- ✅ Bigger window (900x700)
- ✅ Professional UI
- ✅ Welcome message
- ✅ Better buttons and styling
- ✅ "Cluely Interview Help AI" branding

**Ab bas app start karein aur use karein!** 🎉

