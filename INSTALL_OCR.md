# OCR Libraries Installation Guide

## 📸 Screen Text Extraction Setup

Yeh app screen se text extract karne ke liye multiple OCR libraries use karta hai.

## 🚀 Quick Installation

### Step 1: Install Python Packages
```bash
pip install -r requirements.txt
```

Yeh automatically install karega:
- `pytesseract` - Basic OCR
- `easyocr` - Better accuracy (recommended)
- `paddleocr` - Alternative OCR option

### Step 2: Install Tesseract OCR Engine

#### Windows:
1. Download Tesseract installer:
   - https://github.com/UB-Mannheim/tesseract/wiki
   - Ya direct: https://digi.bib.uni-mannheim.de/tesseract/

2. Install Tesseract:
   - Default location: `C:\Program Files\Tesseract-OCR`
   - Installation ke baad, PATH variable mein add karein

3. Verify installation:
   ```bash
   tesseract --version
   ```

#### Linux:
```bash
sudo apt-get install tesseract-ocr
sudo apt-get install tesseract-ocr-hin  # Hindi support (optional)
```

#### macOS:
```bash
brew install tesseract
```

## ✅ Verification

App automatically try karega:
1. **pytesseract** (if Tesseract installed)
2. **easyocr** (best accuracy, no extra setup needed)
3. **paddleocr** (alternative)

Agar koi bhi library available nahi hai, app fallback method use karega.

## 💡 Usage

Jab aap `[CTRL+ENTER]` use karte hain:
- Screen automatically capture hota hai
- Text extract hota hai using best available OCR
- AI screen content ko analyze karke answer deta hai

## 🔧 Troubleshooting

### Agar OCR kaam nahi kar raha:
1. Check karein ki `pytesseract` install hai:
   ```bash
   pip list | grep pytesseract
   ```

2. Tesseract path set karein (Windows):
   ```python
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

3. EasyOCR try karein (no setup needed):
   ```bash
   pip install easyocr
   ```

### Best Results:
- **EasyOCR** recommended hai - no extra setup, good accuracy
- **PaddleOCR** bhi accha hai - better for code/text
- **pytesseract** basic hai but widely available

## 📝 Notes

- EasyOCR first time download karega models (one-time, ~100MB)
- PaddleOCR bhi models download karega first time
- Agar koi OCR library nahi hai, app still kaam karega but text extraction limited hoga

