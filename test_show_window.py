"""
Quick test script to show the overlay window immediately
This helps verify the window appears correctly
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import and modify the stealth overlay
from stealth_overlay import StealthOverlay

class TestStealthOverlay(StealthOverlay):
    """Test version that shows window immediately"""
    def _create_window(self):
        """Create window and show it immediately"""
        super()._create_window()
        # Override: Show window immediately for testing
        print("\n" + "="*60)
        print("🧪 TEST MODE: Window will show immediately")
        print("="*60 + "\n")
        self.root.after(500, self._show)  # Show after 0.5 seconds

if __name__ == "__main__":
    print("="*60)
    print("🧪 Testing Stealth Overlay - Window Visibility")
    print("="*60)
    print("\nThis test will show the window immediately.")
    print("You should see the overlay window appear in 0.5 seconds.\n")
    
    try:
        app = TestStealthOverlay()
        print("✓ Application initialized")
        print("⏳ Window should appear now...\n")
        app.run()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")

