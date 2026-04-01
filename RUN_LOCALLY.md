# 🖥️ Running Tests on Your Local Machine

## Important: You Don't Need to Install PowerShell Here

The environment where I'm running (the Copilot CI environment) doesn't have PowerShell available. **But you don't need it here!**

You need to run the tests on **YOUR local Windows machine** where you have:
- ✅ Python installed
- ✅ The Freedom project folder
- ✅ Windows PowerShell (already installed by default on Windows)

---

## How to Run Tests on Your Windows Machine

### Step 1: Open Command Prompt or PowerShell

On your Windows machine:
- **Press:** `Win + R`
- **Type:** `powershell` or `cmd`
- **Press:** Enter

OR

- Right-click Start menu → Windows PowerShell

### Step 2: Navigate to Freedom Directory

```powershell
cd C:\Users\chika\Freedom
```

### Step 3: Run the Test

```powershell
python minimal_test.py
```

---

## Your Setup

You have:
```
C:\Users\chika\Freedom\
├── main.py
├── analyze_video.py
├── minimal_test.py
├── test_setup.py
├── setup.py
├── examples/
│   └── Screen Recording 2026-02-09 081541.mp4
└── ... other files
```

**This is on your Windows machine. You can access it directly!**

---

## Quick Commands for Your Windows Machine

### Quick Test (30 seconds)
```powershell
cd C:\Users\chika\Freedom
python minimal_test.py
```

### Full Test (5 minutes)
```powershell
cd C:\Users\chika\Freedom
python setup.py
python test_setup.py
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

### Install Dependencies
```powershell
cd C:\Users\chika\Freedom
pip install -r requirements.txt
```

### Install Tesseract (Windows)
1. Download: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer
3. Keep default installation path: `C:\Program Files\Tesseract-OCR`

---

## What PowerShell Should Already Have

On Windows 10/11, PowerShell is **already installed by default**. You should have:

- **Windows PowerShell 5.1** (built-in)
- Or **PowerShell Core 7+** (if you installed it)

Either one works for running Python!

---

## If PowerShell Won't Open

Try Command Prompt instead:

```cmd
cd C:\Users\chika\Freedom
python minimal_test.py
```

Both work the same way!

---

## Summary

📍 **You are here:** Environment that prepared all the code  
🖥️ **You need to go here:** Your Windows machine's command line  
✅ **Then run:** `python minimal_test.py`

**Everything is ready on your machine. Just open PowerShell and run the commands!**

---

## Next Steps

1. Open PowerShell on your Windows machine
2. Run: `cd C:\Users\chika\Freedom`
3. Run: `python minimal_test.py`
4. Watch the output!

---

## Troubleshooting

### "python: command not found"
- Python not installed or not in PATH
- Try: `python --version`
- If not found, install Python from python.org

### "Module not found"
- Dependencies not installed
- Run: `pip install -r requirements.txt`

### "No such file or directory"
- Check you're in right folder: `cd C:\Users\chika\Freedom`
- Check file exists: `dir`

---

**Ready? Open PowerShell on your Windows machine and run the tests!** 🚀
