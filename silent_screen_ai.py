"""
Silent Screen AI Assistant
A background system that captures screen, analyzes content, and provides intelligent responses.
"""

import time
import threading
import queue
import numpy as np
from typing import Optional, Dict, List, Tuple
import json
import requests
from datetime import datetime
import os
import sys

# ============================================================================
# ENVIRONMENT VARIABLE LOADING - ROBUST .env FILE HANDLING
# ============================================================================
# Get the directory where this script is located (not the current working directory)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def _load_env_file():
    """
    Robustly load .env file from the script's directory.
    Handles Windows edge cases (.env.txt, wrong working directory).
    """
    env_loaded = False
    env_file_path = None
    
    # Try to import python-dotenv
    try:
        from dotenv import load_dotenv
        DOTENV_AVAILABLE = True
    except ImportError:
        DOTENV_AVAILABLE = False
        print("[WARN] python-dotenv not installed. Install with: pip install python-dotenv")
        print("[WARN] Will only use system environment variables.")
        return False, None
    
    # List of possible .env file locations (in order of preference)
    possible_env_files = [
        os.path.join(SCRIPT_DIR, ".env"),           # Standard .env file
        os.path.join(SCRIPT_DIR, "env.txt"),       # Windows sometimes saves as env.txt
        os.path.join(SCRIPT_DIR, ".env.txt"),      # Windows edge case
    ]
    
    # Try to load from script directory first (most reliable)
    for env_file in possible_env_files:
        if os.path.exists(env_file):
            try:
                # Load the .env file explicitly from script directory
                result = load_dotenv(dotenv_path=env_file, override=True)
                if result:
                    env_loaded = True
                    env_file_path = env_file
                    print(f"[OK] Loaded .env file from: {env_file}")
                    break
            except Exception as e:
                print(f"[WARN] Failed to load {env_file}: {e}")
                continue
    
    # If not found in script directory, try current working directory (fallback)
    if not env_loaded:
        try:
            cwd_env = os.path.join(os.getcwd(), ".env")
            if os.path.exists(cwd_env):
                result = load_dotenv(dotenv_path=cwd_env, override=True)
                if result:
                    env_loaded = True
                    env_file_path = cwd_env
                    print(f"[OK] Loaded .env file from current directory: {cwd_env}")
        except Exception as e:
            print(f"[WARN] Failed to load .env from current directory: {e}")
    
    # Last resort: try load_dotenv() without path (searches current directory and parent directories)
    if not env_loaded:
        try:
            result = load_dotenv(override=True)
            if result:
                env_loaded = True
                print(f"[OK] Loaded .env file via auto-discovery")
        except Exception as e:
            print(f"[WARN] Auto-discovery of .env file failed: {e}")
    
    if not env_loaded:
        print(f"[WARN] No .env file found. Searched in:")
        for env_file in possible_env_files:
            print(f"  - {env_file} {'(exists)' if os.path.exists(env_file) else '(not found)'}")
        print(f"  - {os.path.join(os.getcwd(), '.env')} {'(exists)' if os.path.exists(os.path.join(os.getcwd(), '.env')) else '(not found)'}")
    
    return env_loaded, env_file_path

# Load .env file with robust error handling
ENV_LOADED, ENV_FILE_PATH = _load_env_file()

# Debug: Print working directory and script directory
print(f"[DEBUG] Script directory: {SCRIPT_DIR}")
print(f"[DEBUG] Current working directory: {os.getcwd()}")
if ENV_FILE_PATH:
    print(f"[DEBUG] .env file location: {ENV_FILE_PATH}")

# Optional imports with fallbacks
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("Warning: opencv-python not installed. Vision features disabled.")

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("Warning: Pillow not installed.")

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    print("Warning: pytesseract not installed. OCR features disabled.")

try:
    import mss
    MSS_AVAILABLE = True
except ImportError:
    MSS_AVAILABLE = False
    print("Warning: mss not installed. Will use pyautogui for screen capture.")

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False
    print("Warning: pyautogui not installed. Screen capture may not work.")

# ============================================================================
# ENVIRONMENT VARIABLE GETTER - WITH ROBUST DEBUGGING
# ============================================================================
def _get_env(key: str, default: str = "") -> str:
    """
    Get environment variable and clean it.
    Includes debug output to help diagnose loading issues.
    """
    value = os.getenv(key, default)
    
    # Clean the value (remove whitespace, newlines, etc.)
    if value:
        cleaned = value.strip().replace('\n', '').replace('\r', '').replace(' ', '')
    else:
        cleaned = default
    
    # Debug output for API keys (masked for security)
    if key in ["GROQ_API_KEY", "OPENAI_API_KEY"]:
        if cleaned and cleaned != default:
            # Show masked preview
            preview = f"{cleaned[:10]}...{cleaned[-5:]}" if len(cleaned) > 15 else "***"
            print(f"[DEBUG] Loaded {key}: length={len(cleaned)}, preview={preview}")
            
            # Validate Groq key format
            if key == "GROQ_API_KEY" and not cleaned.startswith('gsk_'):
                print(f"[WARN] {key} doesn't start with 'gsk_' - may be invalid")
                print(f"[WARN] First 10 chars: '{cleaned[:10] if len(cleaned) >= 10 else cleaned}'")
        elif cleaned == default or not cleaned:
            print(f"[WARN] {key} not found in environment. Using default/empty value.")
            print(f"[WARN] Check .env file at: {ENV_FILE_PATH or SCRIPT_DIR}")
    
    return cleaned

# ============================================================================
# CONFIGURATION - LOADED FROM .env FILE
# ============================================================================
# Load API key with explicit priority: GROQ_API_KEY > OPENAI_API_KEY
api_key = _get_env("GROQ_API_KEY", "")
if not api_key:
    api_key = _get_env("OPENAI_API_KEY", "")

# Final validation and debug output
if api_key:
    if api_key.startswith('gsk_'):
        print(f"[OK] Valid Groq API key loaded (length: {len(api_key)})")
    elif api_key.startswith('sk-'):
        print(f"[OK] OpenAI API key loaded (length: {len(api_key)})")
    else:
        print(f"[WARN] API key format unrecognized. First 10 chars: '{api_key[:10] if len(api_key) >= 10 else api_key}'")
else:
    print("[ERROR] No API key found! Set GROQ_API_KEY in .env file.")
    print(f"[ERROR] Expected .env file location: {os.path.join(SCRIPT_DIR, '.env')}")
    print("[ERROR] The system will run in fallback mode (no AI responses).")

CONFIG = {
    "capture_interval": float(_get_env("CAPTURE_INTERVAL", "2.0")),  # seconds between captures
    "ocr_confidence": 0.5,    # minimum OCR confidence
    "screen_region": None,     # None = full screen, or (x, y, width, height)
    "api_key": api_key,  # Loaded from .env file (no hardcoded fallback)
    "api_provider": _get_env("API_PROVIDER", "groq").lower(),   # groq, openai, etc.
    "max_text_length": 5000,  # max characters to analyze
    "enable_vision": _get_env("ENABLE_VISION", "true").lower() == "true",    # use computer vision
    "enable_ocr": _get_env("ENABLE_OCR", "true").lower() == "true",        # use OCR
    "silent_mode": True,       # run silently
}


class ScreenCapture:
    """Silent screen capture using mss (primary) or pyautogui (fallback)"""
    
    def __init__(self, region: Optional[Tuple[int, int, int, int]] = None):
        self.region = region
        self.mss_available = self._check_mss()
        
    def _check_mss(self) -> bool:
        """Check if mss is available"""
        try:
            import mss
            return True
        except ImportError:
            return False
    
    def capture(self) -> Optional[np.ndarray]:
        """
        Capture screen silently
        Returns: numpy array (BGR format for OpenCV)
        """
        try:
            # Method 1: mss (silent, fastest)
            if self.mss_available:
                return self._capture_mss()
            
            # Method 2: pyautogui (also silent)
            return self._capture_pyautogui()
            
        except Exception as e:
            print(f"Screen capture error: {e}")
            return None
    
    def _capture_mss(self) -> np.ndarray:
        """Capture using mss (silent, no recorder)"""
        import mss
        import cv2
        with mss.mss() as sct:
            if self.region:
                monitor = {
                    "top": self.region[1],
                    "left": self.region[0],
                    "width": self.region[2],
                    "height": self.region[3]
                }
            else:
                monitor = sct.monitors[1]  # Primary monitor
            
            screenshot = sct.grab(monitor)
            # Convert to numpy array (BGR for OpenCV)
            img = np.array(screenshot)
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            return img
    
    def _capture_pyautogui(self) -> np.ndarray:
        """Capture using pyautogui (fallback)"""
        import pyautogui
        import cv2
        if self.region:
            screenshot = pyautogui.screenshot(region=self.region)
        else:
            screenshot = pyautogui.screenshot()
        
        # Convert PIL to numpy array
        img = np.array(screenshot)
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        return img


class VisionAnalyzer:
    """Computer vision analysis using OpenCV"""
    
    def __init__(self):
        if not CV2_AVAILABLE:
            raise ImportError("opencv-python is required for vision analysis")
        self.face_cascade = None
        self._load_cascades()
    
    def _load_cascades(self):
        """Load OpenCV cascades for object detection"""
        try:
            # Try to load face cascade (optional)
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            if os.path.exists(cascade_path):
                self.face_cascade = cv2.CascadeClassifier(cascade_path)
        except:
            pass
    
    def analyze_image(self, img: np.ndarray) -> Dict:
        """
        Analyze image using computer vision
        Returns: Dictionary with analysis results
        """
        if img is None:
            return {}
        
        analysis = {
            "dimensions": (img.shape[1], img.shape[0]),
            "has_text_regions": False,
            "has_faces": False,
            "dominant_colors": [],
            "brightness": 0,
            "contrast": 0,
        }
        
        # Convert to grayscale for analysis
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Detect text regions (simple method)
        analysis["has_text_regions"] = self._detect_text_regions(gray)
        
        # Detect faces (if cascade loaded)
        if self.face_cascade:
            faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
            analysis["has_faces"] = len(faces) > 0
            analysis["face_count"] = len(faces)
        
        # Calculate brightness and contrast
        analysis["brightness"] = float(np.mean(gray))
        analysis["contrast"] = float(np.std(gray))
        
        # Extract dominant colors
        analysis["dominant_colors"] = self._extract_dominant_colors(img)
        
        return analysis
    
    def _detect_text_regions(self, gray: np.ndarray) -> bool:
        """Detect if image has text-like regions"""
        # Use edge detection to find text-like patterns
        edges = cv2.Canny(gray, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Text regions typically have many small, rectangular contours
        text_like_contours = [c for c in contours if cv2.contourArea(c) > 100]
        return len(text_like_contours) > 10
    
    def _extract_dominant_colors(self, img: np.ndarray, k: int = 5) -> List[Tuple[int, int, int]]:
        """Extract dominant colors using K-means"""
        try:
            # Resize for faster processing
            img_small = cv2.resize(img, (100, 100))
            img_reshaped = img_small.reshape(-1, 3)
            img_reshaped = np.float32(img_reshaped)
            
            # K-means clustering
            criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
            _, labels, centers = cv2.kmeans(img_reshaped, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
            
            # Convert to integers
            centers = np.uint8(centers)
            colors = [(int(c[2]), int(c[1]), int(c[0])) for c in centers]  # RGB format
            return colors
        except:
            return []


class OCRProcessor:
    """OCR text extraction using pytesseract"""
    
    def __init__(self, languages: str = 'eng'):
        if not TESSERACT_AVAILABLE:
            raise ImportError("pytesseract is required for OCR")
        self.languages = languages
        self._verify_tesseract()
    
    def _verify_tesseract(self):
        """Verify pytesseract is configured"""
        try:
            pytesseract.get_tesseract_version()
        except:
            print("Warning: Tesseract OCR not found. Install from: https://github.com/UB-Mannheim/tesseract/wiki")
    
    def extract_text(self, img: np.ndarray) -> Dict:
        """
        Extract text from image using OCR
        Returns: Dictionary with extracted text and metadata
        """
        if img is None:
            return {"text": "", "confidence": 0, "word_count": 0}
        
        try:
            # Preprocess image for better OCR
            processed_img = self._preprocess_image(img)
            
            # Extract text with confidence
            ocr_data = pytesseract.image_to_data(
                processed_img,
                lang=self.languages,
                output_type=pytesseract.Output.DICT
            )
            
            # Extract text and confidence scores
            texts = []
            confidences = []
            
            for i, text in enumerate(ocr_data['text']):
                if text.strip():
                    conf = int(ocr_data['conf'][i])
                    if conf > 0:  # Valid confidence
                        texts.append(text)
                        confidences.append(conf)
            
            full_text = ' '.join(texts)
            avg_confidence = np.mean(confidences) if confidences else 0
            
            return {
                "text": full_text[:CONFIG["max_text_length"]],
                "confidence": float(avg_confidence),
                "word_count": len(full_text.split()),
                "char_count": len(full_text),
                "lines": texts[:50]  # First 50 words
            }
            
        except Exception as e:
            print(f"OCR error: {e}")
            return {"text": "", "confidence": 0, "word_count": 0, "error": str(e)}
    
    def _preprocess_image(self, img: np.ndarray) -> np.ndarray:
        """Preprocess image for better OCR accuracy"""
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh, None, 10, 7, 21)
        
        # Scale up for better OCR (if too small)
        height, width = denoised.shape
        if height < 300 or width < 300:
            scale = max(300 / height, 300 / width)
            new_size = (int(width * scale), int(height * scale))
            denoised = cv2.resize(denoised, new_size, interpolation=cv2.INTER_CUBIC)
        
        return denoised


class AIReasoning:
    """AI reasoning layer for understanding and decision making"""
    
    def __init__(self, api_key: str, provider: str = "groq"):
        # Clean API key thoroughly (remove all whitespace/newlines)
        self.api_key = api_key.strip().replace('\n', '').replace('\r', '').replace(' ', '') if api_key else ""
        self.provider = provider
        self.api_url = self._get_api_url()
        
        # Debug: Verify key format
        if self.api_key and self.provider == 'groq':
            if not self.api_key.startswith('gsk_'):
                print(f"[WARN] Groq API key should start with 'gsk_' but starts with '{self.api_key[:4] if len(self.api_key) >= 4 else self.api_key}'")
    
    def _get_api_url(self) -> str:
        """Get API URL based on provider"""
        urls = {
            "groq": "https://api.groq.com/openai/v1/chat/completions",
            "openai": "https://api.openai.com/v1/chat/completions"
        }
        return urls.get(self.provider, urls["groq"])
    
    def analyze_and_respond(self, screen_data: Dict) -> Dict:
        """
        Analyze screen data and generate intelligent response
        Returns: Dictionary with analysis and response
        """
        if not self.api_key:
            # Fallback: Generate response without API
            return self._generate_fallback_response(screen_data)
        
        # Prepare context
        context = self._prepare_context(screen_data)
        
        # Generate prompt
        prompt = self._create_analysis_prompt(context)
        
        # Call AI API
        response = self._call_api(prompt)
        
        # If API fails, use fallback (but log the error)
        if response.startswith("API Error") or response.startswith("Error"):
            print(f"⚠️ API Error: {response[:100]}")
            print("   Using fallback mode (OCR + Vision analysis)")
            return self._generate_fallback_response(screen_data, api_error=response)
        
        return {
            "response": response,
            "timestamp": datetime.now().isoformat(),
            "context_used": {
                "has_text": bool(screen_data.get("ocr", {}).get("text")),
                "text_length": len(screen_data.get("ocr", {}).get("text", "")),
                "vision_analysis": screen_data.get("vision", {})
            }
        }
    
    def _generate_fallback_response(self, screen_data: Dict, api_error: str = None) -> Dict:
        """Generate response without API (fallback mode)"""
        ocr_data = screen_data.get("ocr", {})
        vision_data = screen_data.get("vision", {})
        
        response_parts = []
        
        # Analyze OCR text
        if ocr_data.get("text"):
            text = ocr_data["text"][:500]  # First 500 chars
            response_parts.append(f"📝 Screen Text Detected:\n{text}")
            
            # Simple analysis
            word_count = ocr_data.get("word_count", 0)
            if word_count > 0:
                response_parts.append(f"\n📊 Analysis:\n- {word_count} words detected")
                response_parts.append(f"- OCR Confidence: {ocr_data.get('confidence', 0):.1f}%")
        
        # Vision analysis
        if vision_data:
            response_parts.append(f"\n🖼️ Visual Analysis:")
            response_parts.append(f"- Screen Size: {vision_data.get('dimensions', 'Unknown')}")
            response_parts.append(f"- Brightness: {vision_data.get('brightness', 0):.1f}")
            response_parts.append(f"- Contrast: {vision_data.get('contrast', 0):.1f}")
            if vision_data.get('has_text_regions'):
                response_parts.append("- Text regions detected")
        
        if api_error:
            response_parts.append(f"\n⚠️ Note: {api_error}")
            response_parts.append("Running in fallback mode (no AI analysis)")
        
        return {
            "response": "\n".join(response_parts) if response_parts else "No content detected on screen",
            "timestamp": datetime.now().isoformat(),
            "fallback_mode": True,
            "context_used": {
                "has_text": bool(ocr_data.get("text")),
                "text_length": len(ocr_data.get("text", "")),
                "vision_analysis": vision_data
            }
        }
    
    def _prepare_context(self, screen_data: Dict) -> str:
        """Prepare context string from screen data"""
        context_parts = []
        
        # OCR text
        ocr_data = screen_data.get("ocr", {})
        if ocr_data.get("text"):
            context_parts.append(f"EXTRACTED TEXT:\n{ocr_data['text'][:2000]}")
        
        # Vision analysis
        vision_data = screen_data.get("vision", {})
        if vision_data:
            context_parts.append(f"VISUAL ANALYSIS:\n- Dimensions: {vision_data.get('dimensions')}\n- Has text regions: {vision_data.get('has_text_regions')}\n- Brightness: {vision_data.get('brightness', 0):.1f}\n- Contrast: {vision_data.get('contrast', 0):.1f}")
        
        return "\n\n".join(context_parts)
    
    def _create_analysis_prompt(self, context: str) -> str:
        """Create prompt for AI analysis"""
        return f"""You are an AI assistant analyzing a computer screen in real-time.

SCREEN CONTENT:
{context}

TASK:
1. Analyze what is visible on the screen
2. Identify any questions, problems, or tasks
3. Provide helpful answers or suggestions
4. If code is visible, analyze and explain it
5. If errors are shown, explain and suggest fixes
6. Be concise, accurate, and helpful

Respond with:
- What you see on the screen
- Any questions or problems identified
- Helpful answers or solutions
- Code analysis if applicable

Keep response concise and actionable."""
    
    def _call_api(self, prompt: str) -> str:
        """Call AI API"""
        try:
            # Clean API key thoroughly (remove all whitespace/newlines/spaces)
            clean_key = self.api_key.strip().replace('\n', '').replace('\r', '').replace(' ', '')
            
            if not clean_key:
                return "API Error: API key is empty"
            
            # Verify key format (with debugging)
            if self.provider == 'groq':
                if not clean_key:
                    return f"API Error: API key is empty (original length: {len(self.api_key) if self.api_key else 0})"
                # Only warn, don't block - try the API call anyway
                if not clean_key.startswith('gsk_'):
                    # Debug: Show what we actually have
                    key_preview = clean_key[:10] if len(clean_key) >= 10 else clean_key
                    print(f"[WARN] Key format check failed. Key preview: '{key_preview}', Length: {len(clean_key)}")
                    print(f"[WARN] Original api_key: '{self.api_key[:20] if self.api_key else 'None'}...'")
                    # Don't return error - try API call anyway (might still work)
                    # return f"API Error: Invalid Groq API key format (should start with 'gsk_', got: '{key_preview}...')"
            
            headers = {
                "Authorization": f"Bearer {clean_key}",
                "Content-Type": "application/json"
            }
            
            # Use updated Groq models (llama-3.1-70b-versatile is decommissioned)
            if self.provider == "groq":
                # Try newer models first
                models_to_try = [
                    "llama-3.3-70b-versatile",  # Latest
                    "llama-3.1-8b-instant",     # Fast fallback
                    "mixtral-8x7b-32768"        # Alternative
                ]
                model = models_to_try[0]  # Start with latest
            else:
                model = "gpt-3.5-turbo"
            
            data = {
                "model": model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 1000,
                "temperature": 0.7
            }
            
            # Try multiple models for Groq (in case one is unavailable)
            if self.provider == "groq":
                models_to_try = [
                    "llama-3.3-70b-versatile",  # Latest
                    "llama-3.1-8b-instant",     # Fast fallback
                    "mixtral-8x7b-32768"        # Alternative
                ]
                
                for model_name in models_to_try:
                    data["model"] = model_name
                    response = requests.post(self.api_url, headers=headers, json=data, timeout=30)
                    
                    if response.status_code == 200:
                        result = response.json()
                        return result['choices'][0]['message']['content']
                    elif response.status_code == 400:
                        # Model not available, try next
                        continue
                    elif response.status_code == 401:
                        # Unauthorized - API key issue
                        error_detail = response.json().get('error', {}).get('message', 'Unauthorized')
                        return f"API Error 401: Invalid API key. Please check your GROQ_API_KEY in .env file. Error: {error_detail}"
                    elif response.status_code == 429:
                        return "API Error 429: Rate limit exceeded. Please wait a moment."
                    else:
                        # Try next model
                        continue
                
                # All models failed
                try:
                    error_detail = response.json().get('error', {}).get('message', f'HTTP {response.status_code}')
                    return f"API Error: All models failed. Last error: {error_detail}"
                except:
                    return f"API Error: All models failed. Status: {response.status_code}"
            else:
                # Non-Groq providers
                response = requests.post(self.api_url, headers=headers, json=data, timeout=30)
                
                if response.status_code == 200:
                    result = response.json()
                    return result['choices'][0]['message']['content']
                elif response.status_code == 401:
                    error_detail = response.json().get('error', {}).get('message', 'Unauthorized')
                    return f"API Error 401: Invalid API key. Please check your {self.provider.upper()}_API_KEY in .env file. Error: {error_detail}"
                elif response.status_code == 429:
                    return "API Error 429: Rate limit exceeded. Please wait a moment."
                else:
                    try:
                        error_detail = response.json().get('error', {}).get('message', f'HTTP {response.status_code}')
                        return f"API Error {response.status_code}: {error_detail}"
                    except:
                        return f"API Error: {response.status_code}"
                
        except requests.exceptions.Timeout:
            return "Error: Request timed out. Check your internet connection."
        except requests.exceptions.ConnectionError:
            return "Error: Could not connect to API. Check your internet connection."
        except Exception as e:
            return f"Error: {str(e)}"


class SilentScreenAI:
    """Main system orchestrator"""
    
    def __init__(self, config: Dict = None):
        self.config = config or CONFIG
        self.running = False
        self.capture_queue = queue.Queue(maxsize=5)
        self.response_queue = queue.Queue()
        
        # Initialize components with error handling
        self.screen_capture = ScreenCapture(region=self.config.get("screen_region"))
        
        try:
            self.vision_analyzer = VisionAnalyzer() if (self.config.get("enable_vision") and CV2_AVAILABLE) else None
        except Exception as e:
            print(f"Warning: Vision analyzer not available: {e}")
            self.vision_analyzer = None
        
        try:
            self.ocr_processor = OCRProcessor() if (self.config.get("enable_ocr") and TESSERACT_AVAILABLE) else None
        except Exception as e:
            print(f"Warning: OCR processor not available: {e}")
            self.ocr_processor = None
        
        # Initialize AI reasoning with cleaned API key
        api_key_raw = self.config.get("api_key", "")
        api_key = api_key_raw.strip().replace('\n', '').replace('\r', '').replace(' ', '') if api_key_raw else ""
        
        # Debug: Verify key before passing
        if api_key:
            if not api_key.startswith('gsk_') and self.config.get("api_provider", "groq") == "groq":
                print(f"[ERROR] API key format issue in initialization!")
                print(f"[ERROR] Key starts with: '{api_key[:4] if len(api_key) >= 4 else api_key}'")
                print(f"[ERROR] Key length: {len(api_key)}")
                print(f"[ERROR] Raw config value: '{str(api_key_raw)[:30]}'")
            else:
                key_preview = f"{api_key[:10]}...{api_key[-5:]}" if len(api_key) > 15 else "***"
                print(f"[OK] AI Reasoning initialized with API key (length: {len(api_key)}, preview: {key_preview})")
        else:
            print("[WARN] AI Reasoning initialized without API key (fallback mode only)")
            print(f"[DEBUG] Config api_key value: '{api_key_raw}' (type: {type(api_key_raw)})")
        
        self.ai_reasoning = AIReasoning(
            api_key=api_key,
            provider=self.config.get("api_provider", "groq")
        )
        
        # Threads
        self.capture_thread = None
        self.process_thread = None
    
    def start(self):
        """Start the silent background system"""
        if self.running:
            return
        
        self.running = True
        print("🚀 Silent Screen AI started")
        
        # Start capture thread
        self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.capture_thread.start()
        
        # Start processing thread
        self.process_thread = threading.Thread(target=self._process_loop, daemon=True)
        self.process_thread.start()
        
        print("✓ Background threads started")
    
    def stop(self):
        """Stop the system"""
        self.running = False
        print("🛑 Silent Screen AI stopped")
    
    def _capture_loop(self):
        """Continuous screen capture loop"""
        while self.running:
            try:
                # Capture screen
                img = self.screen_capture.capture()
                
                if img is not None:
                    # Add to queue (non-blocking)
                    try:
                        self.capture_queue.put_nowait(img)
                    except queue.Full:
                        # Remove oldest if queue full
                        try:
                            self.capture_queue.get_nowait()
                            self.capture_queue.put_nowait(img)
                        except:
                            pass
                
                # Wait before next capture
                time.sleep(self.config.get("capture_interval", 2.0))
                
            except Exception as e:
                print(f"Capture error: {e}")
                time.sleep(1)
    
    def _process_loop(self):
        """Process captured screens"""
        while self.running:
            try:
                # Get image from queue
                img = self.capture_queue.get(timeout=1)
                
                # Process screen
                screen_data = self._process_screen(img)
                
                # AI reasoning
                if screen_data.get("ocr", {}).get("text") or screen_data.get("vision"):
                    response = self.ai_reasoning.analyze_and_respond(screen_data)
                    screen_data["ai_response"] = response
                    
                    # Add to response queue
                    try:
                        self.response_queue.put_nowait(screen_data)
                    except queue.Full:
                        pass
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Processing error: {e}")
    
    def _process_screen(self, img: np.ndarray) -> Dict:
        """Process single screen capture"""
        screen_data = {
            "timestamp": datetime.now().isoformat(),
            "image_shape": img.shape
        }
        
        # Vision analysis
        if self.vision_analyzer:
            screen_data["vision"] = self.vision_analyzer.analyze_image(img)
        
        # OCR extraction
        if self.ocr_processor:
            screen_data["ocr"] = self.ocr_processor.extract_text(img)
        
        return screen_data
    
    def get_latest_response(self) -> Optional[Dict]:
        """Get latest AI response (non-blocking)"""
        try:
            return self.response_queue.get_nowait()
        except queue.Empty:
            return None
    
    def get_all_responses(self) -> List[Dict]:
        """Get all pending responses"""
        responses = []
        while True:
            try:
                responses.append(self.response_queue.get_nowait())
            except queue.Empty:
                break
        return responses


# ============================================================================
# EXAMPLE USAGE AND TESTING
# ============================================================================
if __name__ == "__main__":
    # .env file is already loaded at module level above
    # Use the same _get_env function for consistency
    
    # Load API key (same logic as CONFIG, but for main block)
    api_key_raw = _get_env("GROQ_API_KEY", "")
    if not api_key_raw:
        api_key_raw = _get_env("OPENAI_API_KEY", "")
    
    # Final validation with detailed output
    print("\n" + "="*60)
    print("ENVIRONMENT VARIABLE LOADING SUMMARY")
    print("="*60)
    print(f"Script directory: {SCRIPT_DIR}")
    print(f"Working directory: {os.getcwd()}")
    print(f".env file loaded: {ENV_LOADED}")
    if ENV_FILE_PATH:
        print(f".env file path: {ENV_FILE_PATH}")
    
    if api_key_raw:
        key_preview = f"{api_key_raw[:10]}...{api_key_raw[-5:]}" if len(api_key_raw) > 15 else "***"
        print(f"API key status: LOADED")
        print(f"API key length: {len(api_key_raw)}")
        print(f"API key preview: {key_preview}")
        
        if api_key_raw.startswith('gsk_'):
            print("API key format: VALID (Groq)")
        elif api_key_raw.startswith('sk-'):
            print("API key format: VALID (OpenAI)")
        else:
            print(f"API key format: WARNING - doesn't match expected format")
            print(f"First 10 chars: '{api_key_raw[:10] if len(api_key_raw) >= 10 else api_key_raw}'")
    else:
        print("API key status: NOT FOUND")
        print(f"Expected .env file: {os.path.join(SCRIPT_DIR, '.env')}")
        print("The system will run in fallback mode (no AI responses)")
    print("="*60 + "\n")
    
    config = {
        "capture_interval": float(_get_env("CAPTURE_INTERVAL", "3.0")),  # Capture every 3 seconds
        "api_key": api_key_raw,  # From .env file (no hardcoded fallback)
        "api_provider": _get_env("API_PROVIDER", "groq").lower(),
        "enable_vision": _get_env("ENABLE_VISION", "true").lower() == "true",
        "enable_ocr": _get_env("ENABLE_OCR", "true").lower() == "true",
        "silent_mode": True,
    }
    
    # Create and start system
    ai_system = SilentScreenAI(config)
    ai_system.start()
    
    print("\n" + "="*50)
    print("Silent Screen AI is running in background...")
    print("Press Ctrl+C to stop")
    print("="*50 + "\n")
    
    try:
        # Monitor responses
        while True:
            response = ai_system.get_latest_response()
            if response:
                print(f"\n[{response['timestamp']}]")
                print("="*50)
                
                # Show OCR text
                if response.get("ocr", {}).get("text"):
                    text = response["ocr"]["text"][:200]
                    print(f"📝 Text: {text}...")
                
                # Show AI response
                if response.get("ai_response", {}).get("response"):
                    ai_resp = response["ai_response"]["response"]
                    print(f"🤖 AI: {ai_resp[:300]}...")
                
                print("="*50)
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\nStopping...")
        ai_system.stop()
        print("✓ Stopped")

