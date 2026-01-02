"""
Quick script to set Groq API key
Run this: python set_groq_key.py
"""
import json
import os

# Your Groq API Key - Replace with your actual key
GROQ_API_KEY = "gsk_YOUR_API_KEY_HERE"

# Config file location
config_file = os.path.join(os.path.expanduser("~"), ".stealth_config.json")

# Create config
config = {
    "api_key": GROQ_API_KEY,
    "api_provider": "groq"
}

# Save config
try:
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)
    
    print("=" * 60)
    print("✅ Groq API Key Successfully Configured!")
    print("=" * 60)
    print(f"\nConfig saved to: {config_file}")
    print(f"API Provider: Groq")
    print(f"API Key: {GROQ_API_KEY[:20]}... (masked)")
    print("\n🎯 Next Steps:")
    print("1. Start the app: python stealth_overlay.py")
    print("2. API key already configured!")
    print("3. Start asking questions!")
    print("\n" + "=" * 60)
except Exception as e:
    print(f"❌ Error saving config: {e}")
    print("\nManual setup:")
    print(f"1. Create file: {config_file}")
    print(f"2. Add content:")
    print(json.dumps(config, indent=2))

