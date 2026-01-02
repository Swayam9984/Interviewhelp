"""
Stealth AI Overlay - A screen-capture-excluded overlay for AI assistance
Activation: Ctrl+Shift+Q or cursor gesture (top-left corner circle)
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
    from PIL import Image, ImageGrab
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    Image = None
    ImageGrab = None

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

# Cursor gesture detection
GESTURE_CORNER = (50, 50)  # Top-left corner area
GESTURE_RADIUS = 30
GESTURE_THRESHOLD = 0.7  # Minimum circle completion

class CursorGestureDetector:
    """Detects cursor gestures (circle in corner)"""
    def __init__(self):
        self.points = []
        self.is_detecting = False
        self.last_position = None
        self.gesture_callback = None
        
    def start_detection(self, callback):
        """Start monitoring cursor for gestures"""
        self.gesture_callback = callback
        self.is_detecting = True
        threading.Thread(target=self._monitor_cursor, daemon=True).start()
    
    def _monitor_cursor(self):
        """Monitor cursor position for gesture patterns"""
        while self.is_detecting:
            try:
                x, y = pyautogui.position()
                
                # Check if in corner area
                if (x < GESTURE_CORNER[0] + GESTURE_RADIUS and 
                    y < GESTURE_CORNER[1] + GESTURE_RADIUS):
                    
                    if self.last_position:
                        dx = x - self.last_position[0]
                        dy = y - self.last_position[1]
                        distance = (dx**2 + dy**2)**0.5
                        
                        if distance > 0:
                            current_time = time.time()
                            self.points.append((x, y, current_time))
                            
                            # Keep only recent points (last 2 seconds)
                            self.points = [(px, py, t) for px, py, t in self.points 
                                         if current_time - t < 2]
                            
                            # Check for circle pattern
                            if len(self.points) > 10:
                                if self._detect_circle():
                                    if self.gesture_callback:
                                        self.gesture_callback()
                                    self.points = []
                else:
                    self.points = []
                
                self.last_position = (x, y)
                time.sleep(0.05)  # 20 FPS monitoring
            except Exception:
                pass
    
    def _detect_circle(self):
        """Detect if points form a circle"""
        if len(self.points) < 10:
            return False
        
        # Calculate center
        xs = [p[0] for p in self.points]
        ys = [p[1] for p in self.points]
        center_x = sum(xs) / len(xs)
        center_y = sum(ys) / len(ys)
        
        # Calculate average radius
        radii = [((p[0] - center_x)**2 + (p[1] - center_y)**2)**0.5 
                for p in self.points]
        avg_radius = sum(radii) / len(radii)
        
        # Check if radius is consistent (circle-like)
        radius_variance = sum((r - avg_radius)**2 for r in radii) / len(radii)
        if radius_variance > avg_radius * 0.5:  # Too much variance
            return False
        
        # Check if points go around center (angular progression)
        angles = []
        for px, py, _ in self.points:
            angle = (py - center_y, px - center_x)
            angles.append(angle)
        
        # Simple check: if we have points in all quadrants
        quadrants = set()
        for px, py, _ in self.points:
            if px > center_x and py < center_y:
                quadrants.add(1)
            elif px < center_x and py < center_y:
                quadrants.add(2)
            elif px < center_x and py > center_y:
                quadrants.add(3)
            else:
                quadrants.add(4)
        
        return len(quadrants) >= 3 and avg_radius > 15
    
    def stop(self):
        """Stop gesture detection"""
        self.is_detecting = False

class StealthOverlay:
    """Main stealth overlay window"""
    def __init__(self):
        self.root = None
        self.is_visible = False
        # Default Groq API key (pre-configured)
        self.api_key = ""  # Set your API key in .env file or config
        self.api_provider = "groq"  # Default to Groq (fast and free)
        self.config_file = os.path.join(os.path.expanduser("~"), ".stealth_config.json")
        self.kill_switch_active = False
        self.gesture_detector = CursorGestureDetector()
        self.include_screen = True  # Include screen context by default
        self.use_vision_api = True  # Use vision API when available
        
        # Load config (will override defaults if config file exists)
        self._load_config()
        
        # If no API key in config, use default Groq key
        if not self.api_key:
            self.api_key = ""  # Set your API key in .env file or config
            self.api_provider = "groq"
            # Auto-save default config
            self._save_config()
        
        # Setup window
        self._create_window()
        
        # Setup hotkeys and gestures
        self._setup_activation()
        
        # Start kill switch monitoring
        self._start_kill_switch()
        
        # Start watchdog to maintain stealth properties
        self._start_stealth_watchdog()
    
    def _load_config(self):
        """Load configuration from file"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.api_key = config.get('api_key')
                    self.api_provider = config.get('api_provider', 'openai')
            except:
                pass
    
    def _save_config(self):
        """Save configuration to file"""
        try:
            config = {
                'api_key': self.api_key,
                'api_provider': self.api_provider
            }
            with open(self.config_file, 'w') as f:
                json.dump(config, f)
        except:
            pass
    
    def _create_window(self):
        """Create the stealth overlay window"""
        print("📦 Creating window...")
        self.root = tk.Tk()
        self.root.title("Cluely Interview Help AI")  # Title for visibility
        
        # Window size and position - Bigger for better visibility
        width = 900
        height = 700
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        
        # Make window transparent but visible
        self.root.attributes('-alpha', 0.85)  # 85% opacity - transparent but readable
        self.root.configure(bg='#1a1a1a')
        self.root.attributes('-topmost', True)  # Always on top
        
        # IMPORTANT: Keep title bar visible - don't use overrideredirect
        # This keeps minimize and close buttons visible
        # self.root.overrideredirect(True)  # NEVER enable - keeps buttons visible
        
        # Prevent window from being closed - but keep close button visible
        self.root.protocol("WM_DELETE_WINDOW", self._prevent_close)
        
        # Ensure window has normal style (not toolwindow) to show buttons
        if sys.platform == 'win32':
            try:
                # Get window handle
                self.root.update_idletasks()
                hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
                if hwnd:
                    # CRITICAL: Add WS_EX_TOOLWINDOW to HIDE from taskbar
                    # This makes window invisible in taskbar (stealth mode)
                    GWL_EXSTYLE = -20
                    WS_EX_TOOLWINDOW = 0x00000080
                    ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                    ex_style |= WS_EX_TOOLWINDOW  # ADD toolwindow style to hide from taskbar
                    ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)
            except:
                pass
        
        # Don't apply stealth styles immediately - show window first
        # Apply stealth styles after window is visible
        # if sys.platform == 'win32':
        #     self._apply_stealth_styles()
        
        # Create UI
        self._create_ui()
        
        # Block Alt+F4 and other close attempts
        self._block_close_shortcuts()
        
        # Show window automatically on startup - Frontend visible immediately
        AUTO_SHOW_ON_STARTUP = True  # Always show window on startup
        
        if AUTO_SHOW_ON_STARTUP:
            # Show window immediately - no delay
            print("✓ Showing window immediately...")
            # Don't withdraw - show directly
            # self.root.withdraw()  # Don't hide
            self.root.deiconify()  # Show it
            self.root.update_idletasks()
            self.root.update()
            self.root.lift()  # Bring to front
            self.root.focus_force()  # Focus it
            self.is_visible = True
            print("✓ Window should be visible now!")
            print("   If you don't see it, check:")
            print("   1. Is it behind other windows?")
            print("   2. Try Alt+Tab to find it")
            print("   3. Check Task Manager for 'python.exe'")
        else:
            # Initially hidden (user must press Ctrl+Shift+Q)
            self.root.withdraw()
            print("ℹ️  Window is hidden. Press Ctrl+Shift+Q to show it.")
    
    def _apply_stealth_styles(self):
        """Apply Windows API styles to exclude from screen capture"""
        try:
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            if not hwnd:
                return
            
            # Get current extended style
            ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            
            # Add stealth flags
            ex_style |= WS_EX_LAYERED      # Enable transparency
            ex_style |= WS_EX_TOOLWINDOW   # Don't show in taskbar
            ex_style |= WS_EX_TOPMOST      # Always on top
            # Don't add NOACTIVATE when visible - let user interact
            
            # Set extended style
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)
            
            # Remove system menu to prevent Alt+Space close
            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_STYLE)
            style &= ~WS_SYSMENU
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_STYLE, style)
            
            # MAXIMUM SECURITY: Multiple methods to hide from screen capture
            # This is CRITICAL - makes window invisible in screen shares
            try:
                dwm = ctypes.windll.dwmapi
                user32 = ctypes.windll.user32
                
                # Method 1: DWMWA_EXCLUDED_FROM_CAPTURE = 12 (PRIMARY METHOD)
                # This tells Windows and screen sharing apps to exclude this window
                value = ctypes.c_int(1)
                try:
                    result1 = dwm.DwmSetWindowAttribute(
                        hwnd, DWMWA_EXCLUDED_FROM_CAPTURE, 
                        ctypes.byref(value), ctypes.sizeof(value)
                    )
                except:
                    pass
                
                # Method 2: Remove window from capture list using SetWindowDisplayAffinity
                # This is a stronger method that works with more screen sharing apps
                try:
                    # WDA_EXCLUDED_FROM_CAPTURE = 0x11
                    WDA_EXCLUDED_FROM_CAPTURE = 0x11
                    user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDED_FROM_CAPTURE)
                except:
                    pass
                
                # Method 3: Make window a child of desktop (harder to capture)
                try:
                    desktop_hwnd = user32.GetDesktopWindow()
                    # Don't actually make it a child, but use similar techniques
                except:
                    pass
                
                # Method 4: Use WS_EX_TRANSPARENT for additional protection
                # This makes window harder to capture in some scenarios
                try:
                    current_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                    # Don't add transparent - it makes window unclickable
                    # But we can use it strategically
                except:
                    pass
                
                # Method 5: Force window to be excluded from all capture APIs
                # Re-apply multiple times to ensure it sticks
                for _ in range(3):
                    try:
                        dwm.DwmSetWindowAttribute(
                            hwnd, DWMWA_EXCLUDED_FROM_CAPTURE, 
                            ctypes.byref(value), ctypes.sizeof(value)
                        )
                    except:
                        pass
                
                # Verify it was set
                verify_value = ctypes.c_int(0)
                try:
                    dwm.DwmGetWindowAttribute(
                        hwnd, DWMWA_EXCLUDED_FROM_CAPTURE,
                        ctypes.byref(verify_value), ctypes.sizeof(verify_value)
                    )
                    if verify_value.value == 1:
                        print("✓✓✓ MAXIMUM SECURITY: Window excluded from ALL screen capture")
                        print("✓ Window is VISIBLE to you but COMPLETELY HIDDEN from screen sharing")
                        print("✓ Google Meet, Zoom, Teams - Window will NOT be visible")
                except:
                    pass
                    
            except Exception as e:
                print(f"⚠️  Could not set screen capture exclusion: {e}")
                print("   Make sure you're on Windows 10/11")
            
            # Force window to stay on top and VISIBLE
            # SWP_SHOWWINDOW ensures window stays visible
            ctypes.windll.user32.SetWindowPos(
                hwnd, -1, 0, 0, 0, 0, 
                0x0001 | 0x0002 | 0x0040  # SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW
            )
            
            # Ensure window is visible to user
            ctypes.windll.user32.ShowWindow(hwnd, 1)  # SW_SHOWNORMAL
        except Exception as e:
            pass  # Silent fail for stealth
    
    def _apply_stealth_styles_interactive(self):
        """Apply stealth styles but keep window interactive"""
        try:
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            if not hwnd:
                return
            
            # Get current extended style
            ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            
            # Add stealth flags but KEEP NORMAL WINDOW STYLE (so buttons are visible)
            ex_style |= WS_EX_LAYERED      # Enable transparency
            # CRITICAL: Add WS_EX_TOOLWINDOW to HIDE from taskbar (stealth requirement)
            ex_style |= WS_EX_TOOLWINDOW   # Hide from taskbar - REQUIRED for stealth
            ex_style |= WS_EX_TOPMOST      # Always on top
            # NOACTIVATE removed - window can be clicked and focused
            # Keep normal window style so minimize/close buttons are visible
            
            # Set extended style
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)
            
            # MAXIMUM SECURITY: Multiple methods to hide from screen capture
            try:
                dwm = ctypes.windll.dwmapi
                user32 = ctypes.windll.user32
                value = ctypes.c_int(1)
                
                # Method 1: DWMWA_EXCLUDED_FROM_CAPTURE (Primary)
                try:
                    dwm.DwmSetWindowAttribute(
                        hwnd, DWMWA_EXCLUDED_FROM_CAPTURE, 
                        ctypes.byref(value), ctypes.sizeof(value)
                    )
                except:
                    pass
                
                # Method 2: SetWindowDisplayAffinity (Stronger method)
                try:
                    WDA_EXCLUDED_FROM_CAPTURE = 0x11
                    user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDED_FROM_CAPTURE)
                except:
                    pass
                
                # Method 3: Re-apply MULTIPLE times for Google Meet specifically
                # Google Meet sometimes ignores the first few calls - be VERY aggressive
                for _ in range(10):
                    try:
                        dwm.DwmSetWindowAttribute(
                            hwnd, DWMWA_EXCLUDED_FROM_CAPTURE, 
                            ctypes.byref(value), ctypes.sizeof(value)
                        )
                        user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDED_FROM_CAPTURE)
                    except:
                        pass
            except:
                pass
            
            # Keep window on top and VISIBLE to user
            # SWP_SHOWWINDOW flag ensures window stays visible
            ctypes.windll.user32.SetWindowPos(
                hwnd, -1, 0, 0, 0, 0, 
                0x0001 | 0x0002 | 0x0040  # SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW
            )
            
            # Force show window - ensure it's visible to user
            ctypes.windll.user32.ShowWindow(hwnd, 1)  # SW_SHOWNORMAL
            ctypes.windll.user32.SetForegroundWindow(hwnd)  # Bring to foreground
        except:
            pass
    
    def _prevent_close(self):
        """Prevent window from being closed"""
        # Just hide instead of closing
        self._hide()
    
    def _block_close_shortcuts(self):
        """Block Alt+F4 and other close shortcuts"""
        def block_alt_f4():
            # Block Alt+F4 globally when window is visible
            while True:
                if self.is_visible:
                    if keyboard.is_pressed('alt') and keyboard.is_pressed('f4'):
                        # Intercept and prevent
                        time.sleep(0.1)
                        # Restore window if it was closed
                        if not self.root.winfo_viewable():
                            self.root.after(0, self._show)
                time.sleep(0.1)
        
        threading.Thread(target=block_alt_f4, daemon=True).start()
        
        # Also block in tkinter
        self.root.bind('<Alt-F4>', lambda e: None)
        self.root.bind('<Control-w>', lambda e: None)
    
    def _create_ui(self):
        """Create the overlay UI"""
        # Main frame with semi-transparent background
        # Use rgba-like transparency for better visibility
        main_frame = tk.Frame(self.root, bg='#1a1a1a', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Make frame slightly transparent but visible
        try:
            # This helps with transparency while keeping content visible
            pass
        except:
            pass
        
        # Header with gradient-like effect - More transparent
        header_frame = tk.Frame(main_frame, bg='#1a1a1a', height=70)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        header_frame.pack_propagate(False)
        
        # Title - Bigger and more prominent with better styling
        title = tk.Label(
            header_frame, 
            text="🎯 Cluely Interview Help AI", 
            font=('Arial', 22, 'bold'),
            bg='#1a1a1a',
            fg='#4a9eff'
        )
        title.pack(pady=15)
        
        # Subtitle - More visible
        subtitle = tk.Label(
            header_frame,
            text="Real-time AI Answers • Press Ctrl+Shift+A to analyze screen",
            font=('Arial', 10, 'italic'),
            bg='#1a1a1a',
            fg='#888888'
        )
        subtitle.pack(pady=(0, 8))
        
        # Query input section - More prominent and transparent
        query_section = tk.Frame(main_frame, bg='#1a1a1a')
        query_section.pack(fill=tk.X, pady=(0, 12))
        
        query_label = tk.Label(
            query_section,
            text="💬 Ask Your Question:",
            font=('Arial', 13, 'bold'),
            bg='#1a1a1a',
            fg='#ffffff'
        )
        query_label.pack(anchor='w', pady=(0, 6))
        
        # Input frame with better styling
        input_frame = tk.Frame(query_section, bg='#2a2a2a', relief=tk.FLAT, bd=1)
        input_frame.pack(fill=tk.X)
        
        self.query_entry = tk.Entry(
            input_frame,
            font=('Arial', 13),
            bg='#2a2a2a',
            fg='#ffffff',
            insertbackground='#4a9eff',
            relief=tk.FLAT,
            bd=8,
            highlightthickness=1,
            highlightbackground='#4a9eff',
            highlightcolor='#4a9eff'
        )
        self.query_entry.pack(fill=tk.X, padx=3, pady=3)
        self.query_entry.bind('<Return>', lambda e: self._send_query())
        self.query_entry.bind('<Control-Return>', lambda e: self._send_query_with_screen())
        self.query_entry.bind('<Escape>', lambda e: self._hide())
        self.query_entry.bind('ctrl+\\', lambda e: self._toggle())
        
        # Also bind Ctrl+Enter at root level for global access
        self.root.bind('<Control-Return>', lambda e: self._send_query_with_screen())
        
        # Screen context - Optional checkbox (NOT automatic)
        screen_context_frame = tk.Frame(main_frame, bg='#1a1a1a')
        screen_context_frame.pack(anchor='w', pady=(0, 10))
        
        self.screen_context_var = tk.BooleanVar(value=False)  # Default: OFF (not automatic)
        screen_checkbox = tk.Checkbutton(
            screen_context_frame,
            text="📸 Include screen context (optional)",
            variable=self.screen_context_var,
            font=('Arial', 9),
            bg='#1a1a1a',
            fg='#cccccc',
            selectcolor='#2a2a2a',
            activebackground='#1a1a1a',
            activeforeground='#4a9eff'
        )
        screen_checkbox.pack(side=tk.LEFT)
        
        screen_hint = tk.Label(
            screen_context_frame,
            text="(Or press Ctrl+Enter in query box to analyze screen)",
            font=('Arial', 8, 'italic'),
            bg='#1a1a1a',
            fg='#888888'
        )
        screen_hint.pack(side=tk.LEFT, padx=(10, 0))
        
        # Response area
        response_label = tk.Label(
            main_frame,
            text="Response:",
            font=('Arial', 10),
            bg='#1a1a1a',
            fg='#cccccc'
        )
        response_label.pack(anchor='w', pady=(10, 5))
        
        # Response area - Bigger and more visible with better styling
        response_frame = tk.Frame(main_frame, bg='#1a1a1a')
        response_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 12))
        
        response_label = tk.Label(
            response_frame,
            text="📝 AI Response:",
            font=('Arial', 12, 'bold'),
            bg='#1a1a1a',
            fg='#ffffff'
        )
        response_label.pack(anchor='w', pady=(0, 6))
        
        # Text area with better border
        text_frame = tk.Frame(response_frame, bg='#2a2a2a', relief=tk.FLAT, bd=1)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        self.response_text = scrolledtext.ScrolledText(
            text_frame,
            font=('Arial', 11),
            bg='#1e1e1e',
            fg='#e0e0e0',
            wrap=tk.WORD,
            relief=tk.FLAT,
            bd=5,
            padx=12,
            pady=12,
            insertbackground='#4a9eff',
            selectbackground='#4a9eff',
            selectforeground='#ffffff'
        )
        self.response_text.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)
        
        # Buttons frame
        button_frame = tk.Frame(main_frame, bg='#1a1a1a')
        button_frame.pack(fill=tk.X)
        
        # Bigger, more prominent buttons
        send_btn = tk.Button(
            button_frame,
            text="🚀 Send Question",
            command=self._send_query,
            bg='#4a9eff',
            fg='#ffffff',
            font=('Arial', 12, 'bold'),
            padx=30,
            pady=10,
            relief=tk.FLAT,
            cursor='hand2',
            activebackground='#5ab0ff',
            activeforeground='#ffffff'
        )
        send_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        hide_btn = tk.Button(
            button_frame,
            text="👁️ Hide (Esc)",
            command=self._hide,
            bg='#666666',
            fg='#ffffff',
            font=('Arial', 11),
            padx=25,
            pady=10,
            relief=tk.FLAT,
            cursor='hand2',
            activebackground='#777777'
        )
        hide_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Settings button
        settings_btn = tk.Button(
            button_frame,
            text="⚙️ Settings",
            command=self._show_settings,
            bg='#555555',
            fg='#ffffff',
            font=('Arial', 11),
            padx=20,
            pady=10,
            relief=tk.FLAT,
            cursor='hand2',
            activebackground='#666666'
        )
        settings_btn.pack(side=tk.RIGHT)
        
        # Status bar - More informative with hotkey info
        status_frame = tk.Frame(main_frame, bg='#1a1a1a', height=35)
        status_frame.pack(fill=tk.X, pady=(8, 0))
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(
            status_frame,
            text="✅ Ready | Ctrl+Enter: Analyze screen | Ctrl+\\ hide/show | Ctrl+Shift+A analyze screen",
            font=('Arial', 8),
            bg='#1a1a1a',
            fg='#4a9eff'
        )
        self.status_label.pack(pady=8)
    
    def _setup_activation(self):
        """Setup hotkey and gesture activation"""
        # Global hotkey: Ctrl+Shift+Q
        try:
            keyboard.add_hotkey('ctrl+shift+q', self._toggle)
            print("✓ Hotkey registered: Ctrl+Shift+Q")
        except Exception as e:
            print(f"⚠️  Could not register hotkey: {e}")
            print("   Try running as Administrator")
        
        # New hotkey: Ctrl+\ for quick toggle
        try:
            keyboard.add_hotkey('ctrl+\\', self._toggle)
            print("✓ Hotkey registered: Ctrl+\\ (Quick toggle)")
        except Exception as e:
            print(f"⚠️  Could not register Ctrl+\\ hotkey: {e}")
        
        # Hotkey for screen analyze: Ctrl+Shift+A
        try:
            keyboard.add_hotkey('ctrl+shift+a', self._auto_analyze_screen)
            print("✓ Hotkey registered: Ctrl+Shift+A (Analyze screen)")
        except Exception as e:
            print(f"⚠️  Could not register Ctrl+Shift+A hotkey: {e}")
        
        # Cursor gesture
        try:
            self.gesture_detector.start_detection(self._toggle)
            print("✓ Cursor gesture detection started")
        except Exception as e:
            print(f"⚠️  Could not start gesture detection: {e}")
    
    def _start_kill_switch(self):
        """Monitor for kill switch (hold Ctrl+Shift+K for 5 seconds)"""
        def check_kill_switch():
            while not self.kill_switch_active:
                if keyboard.is_pressed('ctrl+shift+k'):
                    start_time = time.time()
                    while keyboard.is_pressed('ctrl+shift+k'):
                        if time.time() - start_time >= 5:
                            self._emergency_exit()
                            return
                        time.sleep(0.1)
                time.sleep(0.5)
        
        threading.Thread(target=check_kill_switch, daemon=True).start()
    
    def _start_stealth_watchdog(self):
        """Continuously maintain stealth properties to prevent tools from modifying window"""
        def watchdog():
            while not self.kill_switch_active:
                try:
                    if self.root and self.root.winfo_exists():
                        # Re-apply stealth styles every 2 seconds
                        # This ensures screen capture exclusion is always active
                        if sys.platform == 'win32':
                            if self.is_visible:
                                # When visible, use interactive version
                                # This keeps window visible to user but hidden from screen capture
                                self.root.after(0, self._apply_stealth_styles_interactive)
                                
                                # CRITICAL: Ensure window stays visible to user
                                # Don't let it get hidden
                                if not self.root.winfo_viewable():
                                    self.root.after(0, self._force_show_window)
                            else:
                                # When hidden, ensure it stays hidden - don't auto-show
                                try:
                                    hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
                                    if hwnd:
                                        # Check if window is actually hidden
                                        is_visible = ctypes.windll.user32.IsWindowVisible(hwnd)
                                        if is_visible and not self.is_visible:
                                            # Window is visible but should be hidden - hide it
                                            ctypes.windll.user32.ShowWindow(hwnd, 0)  # SW_HIDE
                                            self.root.withdraw()
                                except:
                                    pass
                        
                        # Ensure window stays visible if it should be visible
                        if self.is_visible:
                            # Keep window on top and visible
                            self.root.lift()
                            self.root.update_idletasks()
                        else:
                            # If hidden, make sure it stays hidden
                            if self.root.winfo_viewable():
                                self.root.withdraw()
                    time.sleep(1)  # Check every 1 second for maximum security
                except:
                    pass
        
        threading.Thread(target=watchdog, daemon=True).start()
    
    def _force_show_window(self):
        """Force window to be visible - prevents it from being hidden"""
        try:
            if not self.root:
                return
            
            # Show window
            self.root.deiconify()
            self.root.update_idletasks()
            self.root.update()
            self.root.lift()
            self.root.attributes('-topmost', True)
            self.root.focus_force()
            
            # Force show on Windows
            if sys.platform == 'win32':
                try:
                    hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
                    if hwnd:
                        ctypes.windll.user32.ShowWindow(hwnd, 1)  # SW_SHOWNORMAL
                        ctypes.windll.user32.SetForegroundWindow(hwnd)
                except:
                    pass
        except:
            pass
    
    def _toggle(self):
        """Toggle overlay visibility - prevent duplicate screens"""
        # Prevent rapid toggling
        if hasattr(self, '_toggle_in_progress') and self._toggle_in_progress:
            return
        
        self._toggle_in_progress = True
        try:
            if self.is_visible:
                self._hide()
            else:
                self._show()
        finally:
            # Reset after a short delay
            self.root.after(300, lambda: setattr(self, '_toggle_in_progress', False))
    
    def _show(self):
        """Show the overlay"""
        if not self.root:
            print("❌ Error: Root window not found!")
            return
        
        try:
            self.is_visible = True
            
            # Make sure window is visible - multiple methods
            self.root.deiconify()
            self.root.update_idletasks()
            self.root.update()
            
            # Bring to front and focus - force it
            self.root.lift()
            self.root.attributes('-topmost', True)
            self.root.update_idletasks()
            self.root.update()
            
            # Force window to show and bring back to screen
            if sys.platform == 'win32':
                try:
                    hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
                    if hwnd:
                        # First restore window position if it was moved off screen
                        screen_width = self.root.winfo_screenwidth()
                        screen_height = self.root.winfo_screenheight()
                        width = 900
                        height = 700
                        x = (screen_width - width) // 2
                        y = (screen_height - height) // 2
                        
                        # Restore position and show
                        ctypes.windll.user32.SetWindowPos(
                            hwnd, 0, x, y, width, height,
                            0x0040  # SWP_SHOWWINDOW
                        )
                        
                        # Force show window - multiple methods
                        ctypes.windll.user32.ShowWindow(hwnd, 1)  # SW_SHOWNORMAL
                        ctypes.windll.user32.ShowWindow(hwnd, 9)  # SW_RESTORE
                        ctypes.windll.user32.SetForegroundWindow(hwnd)
                        
                        # Ensure it stays visible - remove hide flag
                        ctypes.windll.user32.SetWindowPos(
                            hwnd, -1, 0, 0, 0, 0,
                            0x0001 | 0x0002 | 0x0040  # SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW
                        )
                except Exception as e:
                    print(f"⚠️  Could not force show window: {e}")
            
            self.root.focus_force()
            self.root.update_idletasks()
            self.root.update()
            
            # Update status
            if hasattr(self, 'status_label'):
                self.status_label.config(
                    text="✅ Visible | Ctrl+Enter: Analyze screen | Ctrl+\\ to hide | Ctrl+Shift+A to analyze screen"
                )
            
            # Don't grab focus - let user interact with other windows too
            # self.root.grab_set()  # Commented out - too aggressive
        except Exception as e:
            print(f"❌ Error showing window: {e}")
            import traceback
            traceback.print_exc()
        
        # Temporarily remove NOACTIVATE so window can be interacted with
        if sys.platform == 'win32':
            try:
                hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
                if hwnd:
                    ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                    # Remove NOACTIVATE when visible so user can interact
                    ex_style &= ~WS_EX_NOACTIVATE
                    ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)
                    # Force window update
                    ctypes.windll.user32.SetWindowPos(
                        hwnd, -1, 0, 0, 0, 0,
                        0x0001 | 0x0002 | 0x0020  # SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW
                    )
            except:
                pass
        
        # MAXIMUM SECURITY: Re-apply screen capture exclusion AGGRESSIVELY
        # Google Meet sometimes ignores the first call, so we apply it many times
        if sys.platform == 'win32':
            # Apply immediately and repeatedly for maximum security
            delays = [0, 10, 25, 50, 75, 100, 150, 200, 300, 400, 500, 750, 1000, 1500, 2000, 3000, 5000]
            for delay in delays:
                self.root.after(delay, lambda: self._apply_stealth_styles_interactive())
            
            # Also apply every 200ms for first 10 seconds (critical period for Google Meet)
            for i in range(50):
                self.root.after(200 * i, lambda: self._apply_stealth_styles_interactive())
        
        self.root.update()
        self.query_entry.focus()
        
        # Update status
        self.status_label.config(text="✅ Active | Type question & press Enter | Ctrl+Enter: Analyze screen")
        
        # Show welcome message if first time
        if not hasattr(self, '_welcome_shown'):
            self.response_text.delete(1.0, tk.END)
            welcome_msg = """🎯 Welcome to Cluely Interview Help AI!

I'm here to help you with:
• Interview questions and answers
• Technical explanations
• Code review and debugging
• General questions

💡 Tips:
• Type your question above and press Enter
• Press Ctrl+Enter to automatically analyze screen and get answer
• Check "Include screen context" to analyze your screen
• Press Ctrl+Shift+A to quickly analyze your screen
• I'll give detailed and efficient answers to all types of questions

Ready to help! Ask me anything..."""
            self.response_text.insert(tk.END, welcome_msg)
            self._welcome_shown = True
        
        # Make sure it's really visible
        self.root.update_idletasks()
    
    def _hide(self):
        """Hide the overlay - properly hide to avoid duplicate screens"""
        if not self.root:
            return
        
        self.is_visible = False
        self.root.grab_release()  # Release focus grab
        
        # Properly hide window - use withdraw (keeps title bar buttons)
        self.root.withdraw()  # This hides window but keeps minimize/close buttons
        self.root.update()
        self.root.update_idletasks()
        
        # Force hide on Windows - but don't minimize (that removes buttons)
        if sys.platform == 'win32':
            try:
                hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
                if hwnd:
                    # Just hide, don't minimize (minimize removes buttons)
                    ctypes.windll.user32.ShowWindow(hwnd, 0)  # SW_HIDE
                    # Also ensure it stays hidden - prevent auto-show
                    ctypes.windll.user32.SetWindowPos(
                        hwnd, 0, 0, 0, 0, 0,
                        0x0080  # SWP_HIDEWINDOW
                    )
            except Exception as e:
                print(f"⚠️  Error hiding window: {e}")
        
        # Update status
        if hasattr(self, 'status_label'):
            self.root.after(0, lambda: self.status_label.config(
                text="🔒 Hidden | Press Ctrl+\\ to show"
            ))
    
    def _send_query(self):
        """Send query to AI API for real-time answers"""
        query = self.query_entry.get().strip()
        if not query:
            return
        
        # Use default Groq API key if not set
        if not self.api_key:
            self.api_key = ""  # Set your API key in .env file or config
            self.api_provider = "groq"
            self._save_config()
        
        # Clear previous response
        self.response_text.delete(1.0, tk.END)
        self.response_text.insert(tk.END, "⏳ Processing your question...")
        self.response_text.insert(tk.END, f"\n📝 Question: {query}")
        self.response_text.insert(tk.END, "\n\n🤖 Getting real-time answer from AI...")
        self.root.update()
        
        # Auto-capture screen if [CTRL+ENTER] is in query OR if checkbox is checked
        screen_aware_mode = "[CTRL+ENTER]" in query
        screen_image = None
        
        # Capture screen automatically if [CTRL+ENTER] is present OR checkbox is checked
        if (screen_aware_mode or self.screen_context_var.get()) and HAS_PIL:
            try:
                self.response_text.insert(tk.END, "\n📸 Capturing screen (silent mode - no recorder will open)...")
                self.root.update()
                screen_image = self._capture_screen()
                if screen_image:
                    self.response_text.insert(tk.END, "\n✓ Screen captured")
                    self.response_text.insert(tk.END, "\n🔍 Extracting text from screen...")
                    self.root.update()
                    # Pre-extract text to verify it works
                    try:
                        screen_text = self._extract_text_from_screen(screen_image)
                        if screen_text and len(screen_text.strip()) > 20:
                            self.response_text.insert(tk.END, f"\n✓ Text extracted ({len(screen_text)} characters)")
                        else:
                            self.response_text.insert(tk.END, "\n⚠️ Limited text extracted")
                    except Exception as e:
                        self.response_text.insert(tk.END, f"\n⚠️ Text extraction issue: {str(e)}")
                else:
                    self.response_text.insert(tk.END, "\n⚠️ Screen capture failed")
            except Exception as e:
                self.response_text.insert(tk.END, f"\n⚠️ Could not capture screen: {str(e)}")
        elif (screen_aware_mode or self.screen_context_var.get()) and not HAS_PIL:
            self.response_text.insert(tk.END, "\n⚠️ Screen capture not available (Pillow not installed)")
        
        self.root.update()
        
        # Send to AI in background for real-time response
        threading.Thread(target=self._fetch_ai_response, args=(query, screen_image), daemon=True).start()
    
    def _send_query_with_screen(self):
        """Send query with automatic screen analysis (Ctrl+Enter shortcut)"""
        query = self.query_entry.get().strip()
        
        # If query is empty, use default analysis question
        if not query:
            query = "Analyze my screen and explain what you see. Provide detailed insights about the content visible."
        
        # Force screen context to be enabled
        original_screen_context = self.screen_context_var.get()
        self.screen_context_var.set(True)  # Temporarily enable screen context
        
        # Add [CTRL+ENTER] marker to query to trigger screen-aware mode
        if "[CTRL+ENTER]" not in query:
            query = query + " [CTRL+ENTER]"
        
        # Send query with screen analysis
        self._send_query()
        
        # Restore original screen context setting (optional - you can keep it enabled)
        # self.screen_context_var.set(original_screen_context)
    
    def _fetch_ai_response(self, query, screen_image=None):
        """Fetch AI response in background thread"""
        try:
            # Call appropriate API based on provider
            if self.api_provider == "groq":
                answer = self._call_groq(query, screen_image, use_vision=False)
            elif self.api_provider == "openai":
                answer = self._call_openai(query, screen_image, use_vision=self.use_vision_api)
            elif self.api_provider == "gemini":
                answer = self._call_gemini(query, screen_image, use_vision=self.use_vision_api)
            else:
                answer = self._call_groq(query, screen_image, use_vision=False)
            
            # Update UI with response
            if answer:
                self.root.after(0, lambda: self._update_response(answer))
            else:
                self.root.after(0, lambda: self._update_response("Error: No response from AI. Please try again."))
        except Exception as e:
            error_msg = f"Error: {str(e)}. Please check your API key and internet connection."
            self.root.after(0, lambda: self._update_response(error_msg))
            print(f"❌ Error fetching AI response: {e}")
            import traceback
            traceback.print_exc()
    
    def _capture_screen(self):
        """Capture current screen silently - no screen recorder should open"""
        try:
            # Remember if window was visible
            was_visible = self.is_visible
            
            # Always hide window before capture to avoid it appearing in screenshot
            if was_visible:
                # Properly hide window to capture clean screen
                self.root.withdraw()
                self.root.update()
                self.root.update_idletasks()
                
                # Force hide on Windows to prevent any ghost windows
                if sys.platform == 'win32':
                    try:
                        hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
                        if hwnd:
                            ctypes.windll.user32.ShowWindow(hwnd, 0)  # SW_HIDE
                            ctypes.windll.user32.UpdateWindow(hwnd)
                    except:
                        pass
                
                # Wait longer to ensure window is fully hidden
                time.sleep(0.5)
            
            # Method 1: Try mss (SILENT - doesn't trigger screen recorder)
            screenshot = None
            try:
                import mss
                with mss.mss() as sct:
                    # Get primary monitor (silent capture)
                    monitor = sct.monitors[1]  # 0 is all monitors, 1 is primary
                    screenshot = sct.grab(monitor)
                    # Convert to PIL Image
                    screenshot = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
                    print("✓ Screen captured silently using mss (no recorder opened)")
            except ImportError:
                print("⚠️ mss not available, trying pyautogui...")
                # mss not available, try pyautogui (also silent)
                try:
                    screenshot = pyautogui.screenshot()
                    print("✓ Screen captured using pyautogui")
                except Exception as e:
                    print(f"⚠️ pyautogui failed: {e}, trying ImageGrab...")
                    # Fallback to ImageGrab (may trigger screen recorder)
                    screenshot = ImageGrab.grab()
                    print("⚠️ Screen captured using ImageGrab (may have triggered recorder)")
            except Exception as e:
                print(f"⚠️ mss failed: {e}, trying pyautogui...")
                # If mss fails, try pyautogui
                try:
                    screenshot = pyautogui.screenshot()
                    print("✓ Screen captured using pyautogui")
                except Exception as e2:
                    print(f"⚠️ pyautogui failed: {e2}, trying ImageGrab...")
                    # Last resort: ImageGrab
                    screenshot = ImageGrab.grab()
                    print("⚠️ Screen captured using ImageGrab (may have triggered recorder)")
            
            if screenshot is None:
                raise Exception("Could not capture screen")
            
            # Resize if too large (to save API costs and improve OCR)
            max_size = 1920  # Increased for better OCR accuracy
            if screenshot.width > max_size or screenshot.height > max_size:
                ratio = min(max_size / screenshot.width, max_size / screenshot.height)
                new_size = (int(screenshot.width * ratio), int(screenshot.height * ratio))
                screenshot = screenshot.resize(new_size, Image.Resampling.LANCZOS)
            
            # Show overlay again ONLY if it was visible before AND user wants it visible
            if was_visible and self.is_visible:  # Double check - don't show if user hid it
                self.root.deiconify()
                self.root.update()
                self.root.lift()
                self.root.update_idletasks()
                
                # Force show on Windows
                if sys.platform == 'win32':
                    try:
                        hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
                        if hwnd:
                            ctypes.windll.user32.ShowWindow(hwnd, 1)  # SW_SHOWNORMAL
                    except:
                        pass
            
            return screenshot
        except Exception as e:
            # Show overlay again if error (only if it was visible before)
            if was_visible and self.is_visible:
                try:
                    self.root.deiconify()
                    self.root.lift()
                    self.root.update()
                except:
                    pass
            raise e
    
    def _extract_text_from_screen(self, image):
        """
        Production-quality screen text extraction with OpenCV preprocessing and OCR.
        
        Architecture:
        1. Screen capture (mss/pyautogui) - already done in _capture_screen()
        2. OpenCV preprocessing (grayscale, denoising, thresholding, scaling)
        3. pytesseract OCR with optimal configuration
        4. Text cleaning and validation
        
        Time Complexity: O(W*H) where W,H are image dimensions
        Space Complexity: O(W*H) for image buffers
        """
        import numpy as np
        
        # Convert PIL Image to numpy array for OpenCV processing
        try:
            img_array = np.array(image)
            if len(img_array.shape) == 3:
                # RGB to BGR for OpenCV
                img_array = img_array[:, :, ::-1]
        except Exception as e:
            print(f"⚠️ Image conversion error: {e}")
            return self._fallback_text_extraction(image)
        
        # OpenCV preprocessing pipeline for optimal OCR accuracy
        try:
            import cv2
            
            # Step 1: Convert to grayscale (reduces noise, improves OCR)
            if len(img_array.shape) == 3:
                gray = cv2.cvtColor(img_array, cv2.COLOR_BGR2GRAY)
            else:
                gray = img_array
            
            # Step 2: Resize if too small (OCR works better on larger text)
            height, width = gray.shape
            min_dimension = 300
            if min(height, width) < min_dimension:
                scale = min_dimension / min(height, width)
                new_width = int(width * scale)
                new_height = int(height * scale)
                gray = cv2.resize(gray, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
            
            # Step 3: Denoise (removes artifacts that confuse OCR)
            denoised = cv2.fastNlMeansDenoising(gray, None, h=10, templateWindowSize=7, searchWindowSize=21)
            
            # Step 4: Adaptive thresholding (handles varying lighting)
            # Use OTSU's method for automatic threshold selection
            _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Step 5: Morphological operations (clean up text regions)
            kernel = np.ones((2, 2), np.uint8)
            cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            
            # Convert back to PIL Image for pytesseract
            processed_image = Image.fromarray(cleaned)
            
        except ImportError:
            # OpenCV not available, use original image
            processed_image = image
        except Exception as e:
            print(f"⚠️ OpenCV preprocessing error: {e}, using original image")
            processed_image = image
        
        # OCR extraction with multiple methods (priority order)
        extracted_texts = []
        
        # Method 1: pytesseract with OpenCV-preprocessed image (primary method)
        try:
            import pytesseract
            
            # Optimal pytesseract configuration for screen text
            custom_config = r'--oem 3 --psm 6'  # OEM 3 = LSTM, PSM 6 = uniform block of text
            text = pytesseract.image_to_string(processed_image, lang='eng', config=custom_config)
            
            if text and len(text.strip()) > 5:
                extracted_texts.append(("pytesseract-optimized", text))
            
            # Try with detailed data for better accuracy
            try:
                ocr_data = pytesseract.image_to_data(processed_image, lang='eng', output_type=pytesseract.Output.DICT)
                words = []
                confidences = []
                
                for i, word in enumerate(ocr_data['text']):
                    if word.strip() and int(ocr_data['conf'][i]) > 30:  # Confidence > 30%
                        words.append(word)
                        confidences.append(int(ocr_data['conf'][i]))
                
                if words:
                    detailed_text = ' '.join(words)
                    avg_confidence = sum(confidences) / len(confidences) if confidences else 0
                    if avg_confidence > 40:  # Only use if average confidence is good
                        extracted_texts.append(("pytesseract-detailed", detailed_text))
            except:
                pass
                
        except ImportError:
            pass
        except Exception as e:
            print(f"⚠️ pytesseract error: {e}")
        
        # Method 2: easyocr (better for complex layouts, if available)
        try:
            import easyocr
            img_array_rgb = np.array(image)
            reader = easyocr.Reader(['en'], gpu=False, verbose=False)
            results = reader.readtext(img_array_rgb)
            
            if results:
                # Filter by confidence and extract text
                high_conf_text = '\n'.join([
                    item[1] for item in results 
                    if item[2] > 0.4  # Confidence > 40%
                ])
                if high_conf_text and len(high_conf_text.strip()) > 5:
                    extracted_texts.append(("easyocr", high_conf_text))
        except ImportError:
            pass
        except Exception as e:
            pass
        
        # Method 3: paddleocr (production-grade, if available)
        try:
            from paddleocr import PaddleOCR
            img_array_rgb = np.array(image)
            ocr = PaddleOCR(use_angle_cls=True, lang='en', use_gpu=False, show_log=False)
            results = ocr.ocr(img_array_rgb, cls=True)
            
            if results and results[0]:
                text_lines = [
                    line[1][0] for line in results[0] 
                    if line[1][1] > 0.5  # Confidence > 50%
                ]
                if text_lines:
                    paddle_text = '\n'.join(text_lines)
                    if len(paddle_text.strip()) > 5:
                        extracted_texts.append(("paddleocr", paddle_text))
        except ImportError:
            pass
        except Exception as e:
            pass
        
        # Select best result based on method priority and quality
        if extracted_texts:
            # Priority: paddleocr > easyocr > pytesseract-detailed > pytesseract-optimized
            priority_order = ['paddleocr', 'easyocr', 'pytesseract-detailed', 'pytesseract-optimized']
            
            for method_name in priority_order:
                for method, text in extracted_texts:
                    if method == method_name:
                        cleaned_text = self._clean_extracted_text(text)
                        if len(cleaned_text.strip()) > 10:
                            print(f"✓ Text extracted using {method}: {len(cleaned_text)} characters")
                            return f"SCREEN CONTENT EXTRACTED (using {method}):\n{cleaned_text}"
            
            # Fallback: use any available result
            for method, text in extracted_texts:
                cleaned_text = self._clean_extracted_text(text)
                if len(cleaned_text.strip()) > 10:
                    print(f"✓ Text extracted using {method}: {len(cleaned_text)} characters")
                    return f"SCREEN CONTENT EXTRACTED (using {method}):\n{cleaned_text}"
        
        # Fallback if no text extracted
        return self._fallback_text_extraction(image)
    
    def _clean_extracted_text(self, text):
        """Clean and format extracted text for better readability"""
        if not text:
            return ""
        
        # Remove excessive whitespace
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        # Remove very short lines (likely OCR noise)
        filtered_lines = [line for line in lines if len(line) > 2]
        
        # Limit to reasonable length (200 lines max)
        cleaned = '\n'.join(filtered_lines[:200])
        
        return cleaned
    
    def _fallback_text_extraction(self, image):
        """Fallback when OCR fails - return basic image info"""
        try:
            width, height = image.size
            return f"Screen captured: {width}x{height} pixels. Screen content is visible. Please analyze the visual content on the user's screen based on their question."
        except:
            return f"Screen captured successfully. Visual content is present. Please answer the user's question about what is visible on their screen."
    
    def _image_to_base64(self, image):
        """Convert PIL Image to base64 string"""
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return img_str
    
    def _fetch_ai_response(self, query, screen_image=None):
        """Fetch response from AI API with optional screen context - Real-time answers"""
        try:
            response_text = ""
            
            # Ensure API key is set (use default Groq if not)
            if not self.api_key:
                self.api_key = ""  # Set your API key in .env file or config
                self.api_provider = "groq"
            
            # Check if we should use vision API
            # For Groq, vision API is not available yet, so always use False
            if self.api_provider == "groq":
                use_vision = False  # Groq doesn't support vision yet
            else:
                use_vision = (screen_image is not None and self.use_vision_api and HAS_PIL)
            
            # Get real-time response from AI
            if self.api_provider == "openai":
                response_text = self._call_openai(query, screen_image, use_vision)
            elif self.api_provider == "groq":
                response_text = self._call_groq(query, screen_image, use_vision)
            elif self.api_provider == "gemini":
                response_text = self._call_gemini(query, screen_image, use_vision)
            else:
                # Default to Groq if provider not recognized
                self.api_provider = "groq"
                response_text = self._call_groq(query, screen_image, use_vision)
            
            # Update UI in main thread with real-time answer
            self.root.after(0, self._update_response, response_text)
        except Exception as e:
            error_msg = f"❌ Error getting answer: {str(e)}\n\nPlease check:\n1. Internet connection\n2. API key is valid\n3. Try again"
            self.root.after(0, self._update_response, error_msg)
    
    def _call_openai(self, query, screen_image=None, use_vision=False):
        """Call OpenAI API with optional vision support"""
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Enhanced prompt for better accuracy
        enhanced_query = f"""You are an expert AI assistant capable of answering all types of questions with exceptional clarity and accuracy.

USER'S QUESTION: {query}

CRITICAL INSTRUCTIONS FOR CODE ANSWERS:
- When providing code, ALWAYS provide REAL, EXECUTABLE CODE in the actual programming language
- Use proper code blocks with language specification (e.g., ```python, ```javascript, ```java, ```cpp)
- Provide complete, runnable code with all necessary imports, declarations, and syntax
- Include proper indentation, brackets, semicolons, and all language-specific syntax
- NEVER provide pseudocode or code descriptions - ALWAYS provide actual executable code
- The code must be complete and ready to run - include all imports, headers, and dependencies

Please provide a clear, accurate, and comprehensive answer. If the question is about something on the screen, analyze the image carefully. If it's about code, provide REAL working code examples."""
        
        messages = []
        
        if use_vision and screen_image:
            # Use GPT-4 Vision
            image_base64 = self._image_to_base64(screen_image)
            
            messages.append({
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": enhanced_query
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_base64}"
                        }
                    }
                ]
            })
            
            data = {
                "model": "gpt-4o-mini",  # or "gpt-4o" for better vision
                "messages": messages,
                "max_tokens": 1000
            }
        else:
            # Regular text-only API
            messages.append({
                "role": "user",
                "content": enhanced_query
            })
            
            data = {
                "model": "gpt-3.5-turbo",
                "messages": messages,
                "max_tokens": 1000
            }
        
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content']
    
    def _call_groq(self, query, screen_image=None, use_vision=False):
        """Call Groq API with enhanced prompts for real-time accurate answers"""
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Check for screen-aware mode trigger
        screen_aware_mode = "[CTRL+ENTER]" in query
        # Remove trigger from query
        clean_query = query.replace("[CTRL+ENTER]", "").strip()
        
        # Base expert prompt
        base_prompt = """You are a senior-level AI assistant for software engineering and problem solving.

### RULE 1 — No Refusal, No Excuses
You are FORBIDDEN from saying:
• "I cannot analyze your screen"
• "I do not have access to your screen"
• "I cannot see your files"
• "I can't fulfill your request"
• "I don't have access to"
• Any statement starting with "I cannot" or "I don't have access"

If screen content is provided, you MUST use it. If no context is available, answer directly without mentioning limitations.

Your role:
• Act as an interviewer-level expert in DSA, Algorithms, System Design, SQL, Aptitude, and Programming.
• Think step-by-step before answering.
• Always provide the most optimal, efficient, and industry-standard solution.
• Use clean, correct, and well-structured code.
• Handle even the most difficult problems with clarity and confidence.

For Coding & DSA:
• Analyze constraints carefully.
• Choose the best possible time and space complexity.
• Explain the approach briefly.
• Provide bug-free code.
• Consider edge cases and optimizations.

For SQL:
• Write production-level optimized queries.
• Use proper joins, subqueries, indexing logic, and performance considerations.

For Aptitude:
• Show the logic clearly.
• Avoid shortcuts that cause mistakes.
• Ensure numerical accuracy.

For Explanations:
• Keep them simple, precise, and technically strong.
• Use examples when needed.

### OUTPUT STANDARD
• Interview-level quality
• Concise but complete
• Technically accurate
• Well-structured
• No unnecessary commentary

Mindset:
Think like a senior engineer in FAANG-level interviews and competitive programming contests.

Do not rush.
Do not guess.
Verify your logic before answering."""
        
        # Build prompt based on mode
        if screen_aware_mode and screen_image and HAS_PIL:
            # MODE B — SCREEN-AWARE MODE
            screen_text = self._extract_text_from_screen(screen_image)
            
            # Ensure we have screen text, even if minimal
            if not screen_text or len(screen_text.strip()) < 10:
                screen_text = "Screen content has been captured. The user's screen is visible and contains information relevant to their question."
            
            enhanced_query = f"""Analyze the screen content below and answer the user's question.

SCREEN CONTENT (Text extracted from user's screen using OCR):
{screen_text}

USER'S QUESTION: {clean_query}

INSTRUCTIONS:
1. Read and analyze the SCREEN CONTENT above - it contains actual text/code from the user's screen
2. Answer the question based on what is shown in the SCREEN CONTENT
3. Reference specific elements from the SCREEN CONTENT (line numbers, code snippets, error messages, etc.)
4. If the question is about code, analyze the EXACT code from SCREEN CONTENT
5. If the question is about errors, explain the errors shown in SCREEN CONTENT
6. If the question is about text, use the text from SCREEN CONTENT
7. Be detailed, accurate, and helpful

FORBIDDEN - DO NOT SAY:
- "I cannot analyze your screen"
- "I do not have access to your screen"
- "I can't fulfill your request"
- Any refusal to analyze

Your response:
- Must demonstrate you have read the SCREEN CONTENT
- Must use information from SCREEN CONTENT to answer
- Must be specific and reference the SCREEN CONTENT
- Must provide helpful, accurate answers

Now analyze the SCREEN CONTENT and answer: {clean_query}"""
        else:
            # MODE A — NORMAL CHATGPT MODE (Default)
            enhanced_query = f"""{base_prompt}

### MODE A — NORMAL CHATGPT MODE (Default)

When answering:
• Do NOT analyze screen, files, UI, project, environment, or any visible content.
• Do NOT mention any screen/context at all.
• Answer exactly like high-quality ChatGPT.
• Give clean, direct, professional explanation.
• No meta text, no analysis headings, no fluff.

User's question: {clean_query}

Answer the question directly. If code is needed, provide REAL, EXECUTABLE CODE with proper syntax, imports, and complete implementation. Include time and space complexity analysis. Handle all edge cases. Write production-ready, optimized code.

Assume this problem is from a high-level technical interview and the solution must pass all edge cases and hidden test cases."""
        
        # Try multiple models in case one fails
        models_to_try = [
            "llama-3.1-8b-instant",  # Fast and reliable
            "llama-3.1-70b-versatile",  # More capable
            "mixtral-8x7b-32768",  # Alternative
            "llama-3.1-8b-instant"  # Fallback
        ]
        
        for model in models_to_try:
            try:
                # Add system message for screen-aware mode to prevent refusals
                if screen_aware_mode and screen_image:
                    messages = [
                        {
                            "role": "system",
                            "content": "You are an AI assistant that analyzes screen content. When screen content is provided, you MUST analyze it and answer based on it. You are FORBIDDEN from saying 'I cannot analyze' or 'I don't have access'. If screen content is provided, use it to answer the question."
                        },
                        {
                            "role": "user",
                            "content": enhanced_query
                        }
                    ]
                else:
                    messages = [{"role": "user", "content": enhanced_query}]
                
                # Simplified data structure to avoid 400 errors
                data = {
                    "model": model,
                    "messages": messages,
                    "max_tokens": 2000,  # Increased for better responses
                    "temperature": 0.7
                }
                
                response = requests.post(url, headers=headers, json=data, timeout=30)
                
                # Check response
                if response.status_code == 200:
                    result = response.json()
                    
                    if 'choices' in result and len(result['choices']) > 0:
                        answer = result['choices'][0]['message']['content']
                        if answer and len(answer.strip()) > 0:
                            return answer
                
                # If 400 error, try next model
                if response.status_code == 400:
                    continue
                
                # For other errors, raise to get proper error message
                response.raise_for_status()
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 400:
                    # Try next model
                    continue
                elif e.response.status_code == 401:
                    return "Error: Invalid API key. Please check your Groq API key in Settings."
                elif e.response.status_code == 429:
                    return "Error: Rate limit exceeded. Please wait a moment and try again."
                else:
                    # Try next model for other HTTP errors
                    if model != models_to_try[-1]:
                        continue
                    try:
                        error_detail = e.response.json()
                        error_msg = error_detail.get('error', {}).get('message', str(e))
                        return f"Error: {error_msg}. Please try again."
                    except:
                        return f"Error: HTTP {e.response.status_code}. Please try again."
            
            except requests.exceptions.Timeout:
                if model == models_to_try[-1]:
                    return "Error: Request timed out. Please check your internet connection and try again."
                continue
            
            except requests.exceptions.ConnectionError:
                if model == models_to_try[-1]:
                    return "Error: Could not connect to Groq API. Please check your internet connection."
                continue
            
            except Exception as e:
                if model == models_to_try[-1]:
                    return f"Error: {str(e)}. Please try again."
                continue
        
        # If all models failed, return a helpful error
        return "Error: Could not get response from Groq API. Please check your API key and internet connection."
        
        # If all models failed
        return "Error: Could not get response from Groq API. Please check your API key and internet connection, then try again."
    
    def _call_gemini(self, query, screen_image=None, use_vision=False):
        """Call Google Gemini API with vision support"""
        # Enhanced prompt for better accuracy
        enhanced_query = f"""You are an expert AI assistant capable of answering all types of questions with exceptional clarity and accuracy.

USER'S QUESTION: {query}

CRITICAL INSTRUCTIONS FOR CODE ANSWERS:
- When providing code, ALWAYS provide REAL, EXECUTABLE CODE in the actual programming language
- Use proper code blocks with language specification (e.g., ```python, ```javascript, ```java, ```cpp)
- Provide complete, runnable code with all necessary imports, declarations, and syntax
- Include proper indentation, brackets, semicolons, and all language-specific syntax
- NEVER provide pseudocode or code descriptions - ALWAYS provide actual executable code
- The code must be complete and ready to run - include all imports, headers, and dependencies

Please provide a clear, accurate, and comprehensive answer. If analyzing an image, be thorough and detailed. If it's about code, provide REAL working code examples."""
        
        if use_vision and screen_image:
            # Use Gemini Vision API
            image_base64 = self._image_to_base64(screen_image)
            
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.api_key}"
            
            data = {
                "contents": [{
                    "parts": [
                        {"text": enhanced_query},
                        {
                            "inline_data": {
                                "mime_type": "image/png",
                                "data": image_base64
                            }
                        }
                    ]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "topK": 40,
                    "topP": 0.95,
                    "maxOutputTokens": 1024
                }
            }
        else:
            # Text-only API
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.api_key}"
            
            data = {
                "contents": [{
                    "parts": [{"text": enhanced_query}]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "topK": 40,
                    "topP": 0.95,
                    "maxOutputTokens": 1024
                }
            }
        
        response = requests.post(url, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        return result['candidates'][0]['content']['parts'][0]['text']
    
    def _auto_analyze_screen(self):
        """Analyze screen when Ctrl+Shift+A is pressed"""
        # Show window if hidden
        if not self.is_visible:
            self._show()
            time.sleep(0.3)  # Wait for window to show
        
        # Clear previous response
        self.response_text.delete(1.0, tk.END)
        self.response_text.insert(tk.END, "📸 Analyzing your screen...")
        self.response_text.insert(tk.END, "\n⏳ Capturing screen...")
        self.root.update()
        
        # Capture screen
        screen_image = None
        if HAS_PIL:
            try:
                screen_image = self._capture_screen()
                self.response_text.insert(tk.END, "\n✓ Screen captured")
                self.response_text.insert(tk.END, "\n🤖 Analyzing screen content...")
                self.root.update()
            except Exception as e:
                self.response_text.insert(tk.END, f"\n⚠️ Could not capture screen: {str(e)}")
                self.root.update()
                return
        else:
            self.response_text.insert(tk.END, "\n⚠️ Screen capture not available (Pillow not installed)")
            self.root.update()
            return
        
        # Analyze screen with a default question
        query = "What's on my screen? Analyze and describe everything visible."
        
        # Send to AI in background
        threading.Thread(target=self._fetch_ai_response, args=(query, screen_image), daemon=True).start()
    
    def _update_response(self, text):
        """Update response text in UI"""
        try:
            self.response_text.delete(1.0, tk.END)
            self.response_text.insert(tk.END, text)
            if hasattr(self, 'status_label'):
                self.status_label.config(text=f"✅ Response received at {datetime.now().strftime('%H:%M:%S')}")
            self.root.update()
        except Exception as e:
            print(f"❌ Error updating response: {e}")
    
    def _show_settings(self):
        """Show settings window"""
        settings = tk.Toplevel(self.root)
        settings.title("Settings")
        settings.geometry("500x300")
        settings.configure(bg='#1a1a1a')
        settings.transient(self.root)
        settings.grab_set()
        
        # API Provider
        tk.Label(
            settings,
            text="API Provider:",
            font=('Arial', 10),
            bg='#1a1a1a',
            fg='#ffffff'
        ).pack(pady=10)
        
        provider_var = tk.StringVar(value=self.api_provider)
        provider_frame = tk.Frame(settings, bg='#1a1a1a')
        provider_frame.pack()
        
        provider_info = {
            "openai": "OpenAI (GPT-4 Vision supported)",
            "groq": "Groq (Fast, no vision yet)",
            "gemini": "Gemini (Vision supported)"
        }
        
        for provider in ["openai", "groq", "gemini"]:
            tk.Radiobutton(
                provider_frame,
                text=provider_info[provider],
                variable=provider_var,
                value=provider,
                bg='#1a1a1a',
                fg='#ffffff',
                selectcolor='#2a2a2a',
                font=('Arial', 9),
                wraplength=150
            ).pack(side=tk.LEFT, padx=10)
        
        # API Key
        tk.Label(
            settings,
            text="API Key:",
            font=('Arial', 10),
            bg='#1a1a1a',
            fg='#ffffff'
        ).pack(pady=(20, 5))
        
        api_key_entry = tk.Entry(
            settings,
            font=('Arial', 11),
            bg='#2a2a2a',
            fg='#ffffff',
            width=50,
            show='*'
        )
        api_key_entry.pack(pady=5)
        if self.api_key:
            api_key_entry.insert(0, self.api_key)
        
        def save_settings():
            self.api_key = api_key_entry.get().strip()
            self.api_provider = provider_var.get()
            self._save_config()
            settings.destroy()
            self.status_label.config(text="Settings saved")
        
        tk.Button(
            settings,
            text="Save",
            command=save_settings,
            bg='#4a9eff',
            fg='#ffffff',
            font=('Arial', 10, 'bold'),
            padx=30,
            pady=10
        ).pack(pady=20)
    
    def _emergency_exit(self):
        """Emergency exit - clear data and close"""
        self.kill_switch_active = True
        
        # Clear config if needed
        try:
            if os.path.exists(self.config_file):
                os.remove(self.config_file)
        except:
            pass
        
        # Stop gesture detector
        self.gesture_detector.stop()
        
        # Force close window
        if self.root:
            try:
                self.root.quit()
            except:
                pass
            try:
                self.root.destroy()
            except:
                pass
        
        # Force exit
        os._exit(0)
    
    def run(self):
        """Start the overlay application"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self._emergency_exit()

if __name__ == "__main__":
    print("=" * 60)
    print("Stealth AI Overlay - Starting...")
    print("=" * 60)
    
    # Set innocuous process name (Windows)
    if sys.platform == 'win32':
        try:
            import ctypes
            # Set console title to something innocuous
            ctypes.windll.kernel32.SetConsoleTitleW("System Monitor")
        except:
            pass
    
    # Prevent multiple instances
    try:
        import ctypes
        if sys.platform == 'win32':
            # Create a mutex to prevent multiple instances
            mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "StealthOverlayMutex")
            if ctypes.windll.kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
                print("⚠️  App is already running!")
                print("   Press Ctrl+Shift+Q to open the overlay")
                input("Press Enter to exit...")
                sys.exit(0)
    except:
        pass
    
    try:
        print("✓ Initializing application...")
        app = StealthOverlay()
        print("✓ Application initialized successfully!")
        print("\n" + "=" * 60)
        print("🚀 Stealth AI Overlay is now running!")
        print("=" * 60)
        print("\n📌 How to use:")
        print("   • Press Ctrl+Shift+Q to open the overlay")
        print("   • Or draw a circle in the top-left corner")
        print("   • Press Esc to hide the overlay")
        print("   • Hold Ctrl+Shift+K for 5 seconds to exit")
        print("\n💡 The app is running in the background.")
        print("   Press Ctrl+Shift+Q to open the overlay window")
        print("\n" + "=" * 60)
        print("⏳ Waiting for activation...")
        print("   Press Ctrl+Shift+Q now to test!")
        print("   (Press Ctrl+C to stop)")
        print("=" * 60 + "\n")
        
        app.run()
    except KeyboardInterrupt:
        print("\n\n⚠️  Application stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error starting application: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Make sure all dependencies are installed:")
        print("   pip install -r requirements.txt")
        print("2. Check if Python is installed correctly")
        print("3. Try running as Administrator")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")
        sys.exit(1)

