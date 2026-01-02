# How to Add Groq API Key

## 🎯 Your Groq API Key
```
gsk_YOUR_API_KEY_HERE
```

## Method 1: Using Settings in App (Easiest) ✅

### Step 1: Start the App
```bash
python stealth_overlay.py
```

### Step 2: Open Settings
1. Window automatically show hogi
2. **⚙️ Settings** button click karein (top-right corner)

### Step 3: Enter API Key
1. **API Provider** select karein: **Groq** (radio button)
2. **API Key** field mein paste karein:
   ```
   gsk_YOUR_API_KEY_HERE
   ```
3. **Save** button click karein

### Step 4: Done! ✅
- API key save ho jayega
- Ab aap Groq use kar sakte hain

## Method 2: Direct Config File (Fast) ⚡

### Step 1: Find Config File
Config file location:
```
C:\Users\toss3\.stealth_config.json
```

### Step 2: Create/Edit Config File
File create karein ya edit karein:

```json
{
  "api_key": "gsk_YOUR_API_KEY_HERE",
  "api_provider": "groq"
}
```

### Step 3: Save File
- File save karein
- App restart karein

## Method 3: Quick Script (Automated) 🚀

Yeh script run karein:

```bash
python set_groq_key.py
```

Ya manually PowerShell mein:

```powershell
$config = @{
    api_key = "gsk_YOUR_API_KEY_HERE"
    api_provider = "groq"
} | ConvertTo-Json

$config | Out-File -FilePath "$env:USERPROFILE\.stealth_config.json" -Encoding utf8
```

## ✅ Verify It's Working

1. App start karein
2. Settings open karein
3. Check karein:
   - API Provider: **Groq** selected
   - API Key: **gsk_IPGY...** (masked)
4. Test query send karein
5. Response aana chahiye

## 🎯 Quick Steps Summary

**Easiest Way:**
1. App start karein
2. ⚙️ Settings button click
3. Groq select karein
4. API key paste karein: `gsk_YOUR_API_KEY_HERE`
5. Save click karein
6. Done! ✅

## 💡 Tips

- API key automatically save ho jayega
- Next time app start karein, API key already configured hoga
- Settings se kabhi bhi change kar sakte hain
- API key masked dikhai degi (security ke liye)

## 🔒 Security Note

- API key aapke local system par save hota hai
- Kisi ko share mat karein
- Config file: `~/.stealth_config.json`

