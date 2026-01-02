"""
Stealth AI Overlay - MINIMAL VERSION (Very Small Size)
Removed: easyocr, paddleocr, OpenCV (huge libraries)
Kept: Only essential libraries for core functionality
"""
import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import time
import json
import os
import sys
import ctypes
from ctypes import wintypes
import pyautogui
import keyboard
import requests
from datetime import datetime
import base64
from io import BytesIO
try:
    from PIL import Image, ImageGrab, ImageEnhance, ImageFilter
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    Image = None
    ImageGrab = None

# Try lightweight OCR only (pytesseract - no heavy ML models)
try:
    import pytesseract
    HAS_TESSERACT = True
except ImportError:
    HAS_TESSERACT = False
    pytesseract = None

# Try mss for silent screen capture
try:
    import mss
    HAS_MSS = True
except ImportError:
    HAS_MSS = False
    mss = None

# Windows API constants for stealth window
WS_EX_LAYERED = 0x80000
WS_EX_TRANSPARENT = 0x20
WS_EX_TOOLWINDOW = 0x80
WS_EX_TOPMOST = 0x8
WS_EX_NOACTIVATE = 0x8000000
WS_EX_NOPARENTNOTIFY = 0x4
WS_EX_APPWINDOW = 0x40000
GWL_EXSTYLE = -20
GWL_STYLE = -16
WS_SYSMENU = 0x80000
WM_CLOSE = 0x0010
WM_QUIT = 0x0012
SW_HIDE = 0
SW_SHOWNORMAL = 1
DWMWA_EXCLUDED_FROM_CAPTURE = 12
DWMWA_CLOAK = 13
DWMWA_USE_IMMERSIVE_DARK_MODE = 20
GCL_HICON = -14
GCL_HICONSM = -34

# Load API key from .env
API_KEY = ''
try:
    from dotenv import load_dotenv
    load_dotenv()
    api_key_from_env = os.getenv('GROQ_API_KEY', '')
    if api_key_from_env:
        API_KEY = api_key_from_env.strip().replace('\n', '').replace('\r', '').replace(' ', '')
except Exception as e:
    API_KEY = ''

class StealthOverlay:
    """Minimal stealth overlay - very small size"""
    
    def __init__(self):
        self.root = None
        self.is_visible = False
        self.kill_switch_active = False
        self.api_key = API_KEY
        self.api_provider = "groq"
        self.config_file = "config.json"
        self._load_config()
        self._create_window()
        self._setup_hotkeys()
        self._start_stealth_watchdog()
        
    def _load_config(self):
        """Load configuration from file and .env"""
        # First try .env file
        try:
            from dotenv import load_dotenv
            load_dotenv()
            env_key = os.getenv('GROQ_API_KEY', '').strip()
            if env_key:
                self.api_key = env_key.replace('\n', '').replace('\r', '').replace(' ', '')
        except:
            pass
        
        # Then try config.json
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    saved_key = config.get('api_key', '').strip()
                    if saved_key:
                        self.api_key = saved_key.replace('\n', '').replace('\r', '').replace(' ', '')
                    self.api_provider = config.get('api_provider', self.api_provider)
        except:
            pass
        
        # Use global API_KEY as fallback
        if not self.api_key and API_KEY:
            self.api_key = API_KEY
    
    def _create_window(self):
        """Create the stealth overlay window"""
        self.root = tk.Tk()
        self.root.title("System Monitor")  # Disguised name
        
        width = 950
        height = 750
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.attributes('-alpha', 0.98)  # Slightly more opaque for better visibility
        self.root.configure(bg='#1a1a1a')
        self.root.attributes('-topmost', True)
        self.root.protocol("WM_DELETE_WINDOW", self._prevent_close)
        
        # Ensure normal arrow cursor everywhere - no I-beam cursor
        self.root.config(cursor="arrow")  # Always arrow cursor
        
        # Hide from taskbar
        if sys.platform == 'win32':
            try:
                self.root.update_idletasks()
                hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
                if hwnd:
                    GWL_EXSTYLE = -20
                    WS_EX_TOOLWINDOW = 0x00000080
                    ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                    ex_style |= WS_EX_TOOLWINDOW
                    ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)
            except:
                pass
        
        self._create_ui()
        self._block_close_shortcuts()
        
        # Show window
        self.root.deiconify()
        self.root.update_idletasks()
        self.root.update()
        self.root.lift()
        self.root.focus_force()
        self.is_visible = True
        
        # Apply stealth after window is shown
        if sys.platform == 'win32':
            self.root.after(100, self._apply_stealth_styles)
    
    def _apply_stealth_styles(self):
        """Apply maximum stealth - hide from screen capture and tools, but keep cursor normal"""
        try:
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            if not hwnd:
                return
            
            # Get current extended style
            ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            
            # Hide from taskbar (keep this for stealth)
            ex_style |= WS_EX_TOOLWINDOW
            
            # CRITICAL: Remove WS_EX_TRANSPARENT and WS_EX_NOACTIVATE
            # These flags cause cursor freeze and shape changes
            ex_style &= ~WS_EX_TRANSPARENT  # Remove transparent flag (allows normal cursor)
            ex_style &= ~WS_EX_NOACTIVATE    # Remove no-activate flag (allows normal interaction)
            
            # Set the updated style
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)
            
            # Hide from screen capture (but keep window interactive)
            dwm = ctypes.windll.dwmapi
            user32 = ctypes.windll.user32
            
            # Method 1: Exclude from capture
            value = ctypes.c_int(1)
            try:
                dwm.DwmSetWindowAttribute(hwnd, DWMWA_EXCLUDED_FROM_CAPTURE, ctypes.byref(value), ctypes.sizeof(value))
            except:
                pass
            
            # Method 2: SetWindowDisplayAffinity
            try:
                WDA_EXCLUDED_FROM_CAPTURE = 0x11
                user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDED_FROM_CAPTURE)
            except:
                pass
            
            # Disguise process name
            try:
                kernel32 = ctypes.windll.kernel32
                kernel32.SetConsoleTitleW("SystemMonitor")
            except:
                pass
            
            # Ensure window is fully interactive (no cursor blocking)
            try:
                # Enable window to receive mouse and keyboard input
                user32.EnableWindow(hwnd, True)
            except:
                pass
                
        except:
            pass
    
    def _start_stealth_watchdog(self):
        """Continuously reapply stealth styles"""
        def watchdog():
            while not self.kill_switch_active:
                time.sleep(2)
                if self.root and self.is_visible:
                    try:
                        self._apply_stealth_styles()
                    except:
                        pass
        
        threading.Thread(target=watchdog, daemon=True).start()
    
    def _create_ui(self):
        """Create UI elements"""
        # Header frame (fixed at top)
        header_frame = tk.Frame(self.root, bg='#1a1a1a', height=120)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)  # Keep fixed height
        
        # Top row: Title, Checkbox, and Quit button
        top_row = tk.Frame(header_frame, bg='#1a1a1a')
        top_row.pack(fill=tk.X, padx=10, pady=5)
        
        title_label = tk.Label(
            top_row,
            text="🤖 AI Assistant",
            font=('Arial', 18, 'bold'),
            bg='#1a1a1a',
            fg='#00ff00'
        )
        title_label.pack(side=tk.LEFT)
        
        # Auto-analyze checkbox in header (top right)
        self.auto_analyze_var = tk.BooleanVar(value=False)
        auto_analyze_checkbox = tk.Checkbutton(
            top_row,
            text="📸 Auto Screen Analyze",
            variable=self.auto_analyze_var,
            font=('Arial', 10),
            bg='#1a1a1a',
            fg='#00ff00',
            selectcolor='#0a0a0a',
            activebackground='#1a1a1a',
            activeforeground='#00ff00',
            cursor='hand2'
        )
        auto_analyze_checkbox.pack(side=tk.RIGHT, padx=(0, 10))
        
        # Quit button in header (top right)
        quit_btn = tk.Button(
            top_row,
            text="❌ Quit",
            command=self._quit_app,
            bg='#cc0000',
            fg='#ffffff',
            font=('Arial', 11, 'bold'),
            padx=25,
            pady=6,
            relief=tk.FLAT,
            cursor='hand2',
            activebackground='#ff3333'
        )
        quit_btn.pack(side=tk.RIGHT)
        
        # API Key input section (in header)
        api_frame = tk.Frame(header_frame, bg='#1a1a1a')
        api_frame.pack(fill=tk.X, padx=10, pady=3)
        
        api_label = tk.Label(
            api_frame,
            text="API Key:",
            font=('Arial', 9),
            bg='#1a1a1a',
            fg='#cccccc'
        )
        api_label.pack(side=tk.LEFT, padx=(0, 5))
        
        self.api_key_field = tk.Entry(
            api_frame,
            font=('Arial', 9),
            bg='#0a0a0a',
            fg='#ffffff',
            insertbackground='#ffffff',
            show='*',
            width=35,
            cursor='arrow'  # Normal arrow cursor (not I-beam)
        )
        self.api_key_field.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # Set current API key if available
        if self.api_key:
            self.api_key_field.insert(0, self.api_key)
        
        save_api_btn = tk.Button(
            api_frame,
            text="💾 Save",
            command=self._save_api_key,
            bg='#006600',
            fg='#ffffff',
            font=('Arial', 8),
            padx=12,
            pady=4,
            relief=tk.FLAT,
            cursor='hand2'
        )
        save_api_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.api_status_label = tk.Label(
            api_frame,
            text="✓" if self.api_key else "⚠️",
            font=('Arial', 9, 'bold'),
            bg='#1a1a1a',
            fg='#00ff00' if self.api_key else '#ff9900'
        )
        self.api_status_label.pack(side=tk.LEFT)
        
        # Chat area (takes remaining space)
        chat_frame = tk.Frame(self.root, bg='#1a1a1a')
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            width=80,
            height=25,
            bg='#0a0a0a',
            fg='#00ff00',
            font=('Consolas', 11),
            insertbackground='#00ff00',
            selectbackground='#333333',
            cursor='arrow'  # Normal arrow cursor (not I-beam)
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        self.chat_display.config(state=tk.DISABLED)
        
        # Input area (fixed at bottom)
        input_frame = tk.Frame(self.root, bg='#1a1a1a', height=60)
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        input_frame.pack_propagate(False)  # Keep fixed height
        
        # Input field and Send button in same row (always visible)
        self.input_field = tk.Entry(
            input_frame,
            font=('Arial', 12),
            bg='#0a0a0a',
            fg='#ffffff',
            insertbackground='#ffffff',
            cursor='arrow'  # Normal arrow cursor (not I-beam)
        )
        self.input_field.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10), pady=5)
        self.input_field.bind('<Return>', self._on_send)
        
        # Send button (fixed, always visible)
        send_btn = tk.Button(
            input_frame,
            text="📤 Send",
            command=self._on_send_click,
            bg='#0066cc',
            fg='#ffffff',
            font=('Arial', 12, 'bold'),
            padx=30,
            pady=8,
            relief=tk.FLAT,
            cursor='hand2',
            activebackground='#0088ff'
        )
        send_btn.pack(side=tk.LEFT, pady=5)
        
        # Info label (fixed at very bottom)
        info_label = tk.Label(
            self.root,
            text="Ctrl+\\ to hide/show | Ctrl+Shift+Q to toggle | Ctrl+Shift+K (5s) to quit",
            font=('Arial', 8),
            bg='#1a1a1a',
            fg='#666666'
        )
        info_label.pack(pady=2)
    
    def _save_api_key(self):
        """Save API key from UI"""
        new_key = self.api_key_field.get().strip()
        if not new_key:
            self._add_message("Error", "API key cannot be empty!")
            return
        
        # Clean the key
        new_key = new_key.replace('\n', '').replace('\r', '').replace(' ', '')
        
        # Save to config
        try:
            config = {
                'api_key': new_key,
                'api_provider': self.api_provider
            }
            with open(self.config_file, 'w') as f:
                json.dump(config, f)
            
            # Update current key
            self.api_key = new_key
            
            # Update status
            self.api_status_label.config(text="✓", fg='#00ff00')
            
            # Also save to .env
            try:
                env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
                with open(env_path, 'w') as f:
                    f.write(f"GROQ_API_KEY={new_key}\n")
            except:
                pass
            
            self._add_message("System", f"✅ API key saved successfully!")
        except Exception as e:
            self._add_message("Error", f"Failed to save API key: {str(e)}")
    
    def _on_send(self, event=None):
        """Handle send button"""
        self._on_send_click()
    
    def _on_send_click(self):
        """Send message"""
        query = self.input_field.get().strip()
        if not query:
            return
        
        self.input_field.delete(0, tk.END)
        self._add_message("You", query)
        
        # Check for auto-analyze mode (checkbox)
        auto_analyze = self.auto_analyze_var.get()
        
        # Check for manual screen-aware mode
        screen_aware = "[CTRL+ENTER]" in query.upper() or auto_analyze
        
        # Process in background
        threading.Thread(
            target=self._process_query,
            args=(query, screen_aware),
            daemon=True
        ).start()
    
    def _process_query(self, query, screen_aware):
        """Process query with AI"""
        try:
            screen_image = None
            if screen_aware:
                screen_image = self._capture_screen()
            
            response = self._call_groq(query, screen_image, screen_aware)
            self._add_message("AI", response)
        except Exception as e:
            self._add_message("Error", f"Error: {str(e)}")
    
    def _capture_screen(self):
        """Capture screen silently"""
        try:
            # Method 1: mss (silent, fast)
            if HAS_MSS:
                with mss.mss() as sct:
                    monitor = sct.monitors[1]  # Primary monitor
                    sct_img = sct.grab(monitor)
                    img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                    return img
            
            # Method 2: PIL ImageGrab
            if HAS_PIL and ImageGrab:
                return ImageGrab.grab()
            
            # Method 3: pyautogui (fallback)
            screenshot = pyautogui.screenshot()
            if HAS_PIL:
                return screenshot
            return None
            
        except Exception as e:
            print(f"Screen capture error: {e}")
            return None
    
    def _extract_text_from_screen(self, image):
        """Extract text using lightweight OCR only"""
        if not image:
            return "Screen captured but text extraction failed."
        
        # Try pytesseract (lightweight, no ML models)
        if HAS_TESSERACT and pytesseract:
            try:
                # Basic PIL preprocessing (no OpenCV)
                # Convert to grayscale
                if image.mode != 'L':
                    gray = image.convert('L')
                else:
                    gray = image
                
                # Enhance contrast
                enhancer = ImageEnhance.Contrast(gray)
                enhanced = enhancer.enhance(1.5)
                
                # Apply sharpening
                sharpened = enhanced.filter(ImageFilter.SHARPEN)
                
                # OCR with pytesseract
                custom_config = r'--oem 3 --psm 6'
                text = pytesseract.image_to_string(sharpened, lang='eng', config=custom_config)
                
                if text and len(text.strip()) > 5:
                    cleaned = self._clean_text(text)
                    return f"SCREEN CONTENT:\n{cleaned}"
            except Exception as e:
                print(f"OCR error: {e}")
        
        # Fallback
        return "Screen captured. Visual content available."
    
    def _clean_text(self, text):
        """Clean extracted text"""
        if not text:
            return ""
        lines = [line.strip() for line in text.split('\n') if line.strip() and len(line.strip()) > 2]
        return '\n'.join(lines[:100])  # Limit to 100 lines
    
    def _call_groq(self, query, screen_image=None, screen_aware=False):
        """Call Groq API with powerful prompt for all question types"""
        # Check if API key is set
        if not self.api_key:
            return "⚠️ API key not configured. Please enter your Groq API key in the field above and click '💾 Save'."
        
        # Clean API key
        clean_key = self.api_key.strip().replace('\n', '').replace('\r', '').replace(' ', '')
        if not clean_key:
            return "⚠️ API key is empty. Please enter your Groq API key in the field above and click '💾 Save'."
        
        try:
            # Clean query
            clean_query = query.replace("[CTRL+ENTER]", "").strip()
            
            # POWERFUL SYSTEM PROMPT for all question types
            system_prompt = """You are a world-class expert AI assistant specializing in:
1. **Aptitude & Quantitative Reasoning**: Solve complex mathematical problems, puzzles, number series, percentages, ratios, time-speed-distance, profit-loss, etc. Show step-by-step solutions.
2. **Verbal Ability & English**: Grammar, vocabulary, reading comprehension, sentence correction, synonyms/antonyms, idioms, analogies, etc.
3. **Data Structures & Algorithms (DSA)**: Solve coding problems with optimal time/space complexity. Provide clean, bug-free code with explanations. Handle edge cases.
4. **Coding & Programming**: Write production-quality code in any language. Debug, optimize, and explain code logic clearly.
5. **General Knowledge & Quizzes**: Answer questions across all domains accurately.

**Your Approach:**
- For Aptitude: Show clear calculations, formulas, and step-by-step reasoning
- For Verbal/English: Explain grammar rules, provide examples, suggest improvements
- For DSA/Coding: Provide optimal solutions with time/space complexity analysis, edge case handling, and clean code
- For Quizzes: Give accurate, concise answers with explanations when needed
- Always be precise, clear, and technically accurate
- Think like a senior engineer in FAANG-level interviews

Answer the user's question with the highest quality, regardless of difficulty level."""
            
            # Build messages
            if screen_aware and screen_image:
                screen_text = self._extract_text_from_screen(screen_image)
                user_msg = f"""SCREEN CONTENT CAPTURED:
{screen_text}

USER QUESTION: {clean_query}

Please analyze the screen content and answer the question. If the question is visible on screen, use that information. Provide a comprehensive, accurate answer."""
                messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_msg}
                ]
            else:
                messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": clean_query}
                ]
            
            # API call
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {clean_key}",
                "Content-Type": "application/json"
            }
            data = {
                "model": "llama-3.3-70b-versatile",
                "messages": messages,
                "temperature": 0.3,  # Lower temperature for more accurate answers
                "max_tokens": 4000  # Increased for detailed explanations
            }
            
            response = requests.post(url, json=data, headers=headers, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                return f"API Error: {response.status_code} - {response.text}"
                
        except Exception as e:
            return f"Error: {str(e)}"
    
    def _add_message(self, sender, message):
        """Add message to chat"""
        self.chat_display.config(state=tk.NORMAL)
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] {sender}: {message}\n\n")
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)
    
    def _setup_hotkeys(self):
        """Setup global hotkeys"""
        try:
            keyboard.add_hotkey('ctrl+shift+q', self._toggle_window)
            keyboard.add_hotkey('ctrl+shift+k', self._emergency_quit, args=(5,))
            keyboard.add_hotkey('ctrl+\\', self._toggle_window)  # Ctrl+\ to hide/show
        except:
            pass
    
    def _toggle_window(self):
        """Toggle window visibility"""
        if not self.root:
            return
        
        if self.is_visible:
            self.root.withdraw()
            self.is_visible = False
        else:
            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()
            self.is_visible = True
            self._apply_stealth_styles()
    
    def _emergency_quit(self, hold_time=5):
        """Emergency quit (hold for 5 seconds)"""
        start_time = time.time()
        while time.time() - start_time < hold_time:
            if not keyboard.is_pressed('ctrl+shift+k'):
                return
            time.sleep(0.1)
        self._quit_app()
    
    def _prevent_close(self):
        """Prevent window from closing"""
        pass
    
    def _block_close_shortcuts(self):
        """Block Alt+F4 and other close shortcuts"""
        try:
            self.root.bind('<Alt-F4>', lambda e: None)
        except:
            pass
    
    def _quit_app(self):
        """Quit application"""
        self.kill_switch_active = True
        if self.root:
            try:
                self.root.quit()
            except:
                pass
            try:
                self.root.destroy()
            except:
                pass
        os._exit(0)
    
    def run(self):
        """Run the application"""
        try:
            self.root.mainloop()
        except:
            pass

if __name__ == "__main__":
    app = StealthOverlay()
    app.run()

