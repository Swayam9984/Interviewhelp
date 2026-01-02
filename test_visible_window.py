"""
Simple test to show window - no stealth, just visible window
"""
import tkinter as tk
from tkinter import scrolledtext

def create_test_window():
    root = tk.Tk()
    root.title("Cluely Interview Help AI - TEST")
    root.geometry("900x700")
    root.configure(bg='#1a1a1a')
    
    # Header
    header = tk.Label(
        root,
        text="🎯 Cluely Interview Help AI",
        font=('Arial', 20, 'bold'),
        bg='#2a2a2a',
        fg='#4a9eff',
        pady=20
    )
    header.pack(fill=tk.X)
    
    # Input
    input_label = tk.Label(
        root,
        text="💬 Ask Your Question:",
        font=('Arial', 12, 'bold'),
        bg='#1a1a1a',
        fg='#ffffff'
    )
    input_label.pack(pady=10)
    
    entry = tk.Entry(
        root,
        font=('Arial', 13),
        bg='#2a2a2a',
        fg='#ffffff',
        width=60
    )
    entry.pack(pady=10, padx=20, fill=tk.X)
    
    # Response
    response_label = tk.Label(
        root,
        text="📝 AI Response:",
        font=('Arial', 12, 'bold'),
        bg='#1a1a1a',
        fg='#ffffff'
    )
    response_label.pack(pady=10)
    
    text_area = scrolledtext.ScrolledText(
        root,
        font=('Arial', 12),
        bg='#2a2a2a',
        fg='#ffffff',
        height=15,
        wrap=tk.WORD
    )
    text_area.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
    
    text_area.insert(tk.END, """🎯 Welcome to Cluely Interview Help AI!

This is a TEST window to verify visibility.

If you can see this window, the UI is working!
Now try the main app: python stealth_overlay.py""")
    
    # Button
    def send_query():
        query = entry.get()
        text_area.insert(tk.END, f"\n\nYou asked: {query}\n")
        text_area.insert(tk.END, "Response: This is a test window. Use the main app for AI responses.")
    
    btn = tk.Button(
        root,
        text="🚀 Send Question",
        command=send_query,
        bg='#4a9eff',
        fg='#ffffff',
        font=('Arial', 12, 'bold'),
        pady=10
    )
    btn.pack(pady=10)
    
    root.mainloop()

if __name__ == "__main__":
    print("="*60)
    print("TEST WINDOW - Should be visible immediately")
    print("="*60)
    create_test_window()

