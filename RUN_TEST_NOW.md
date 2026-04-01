# ⚡ QUICK START TESTING - DO THIS NOW!

## Your Situation

You want to test Freedom with the example video.

**Good news:** It's super easy! Just run these commands:

---

## THE FASTEST WAY (5 minutes)

### Copy and paste these commands in order:

```bash
# 1. Install dependencies (1 minute)
pip install -r requirements.txt

# 2. Configure (1 minute) - Follow the prompts
python setup.py

# 3. Verify (1 minute)
python test_setup.py

# 4. TEST WITH VIDEO (2-3 minutes) ← THIS IS THE REAL TEST!
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

---

## EVEN FASTER (30 seconds)

Just run this first to see if everything is installed:

```bash
python minimal_test.py
```

If this says "All checks passed" → You're ready for the full test above.

---

## What Happens When You Run It

When you run the video analysis, you'll see:

```
Analyzing video: examples/Screen Recording 2026-02-09 081541.mp4
Video FPS: 30.0, Frame skip: 60

Frame 1: New question detected!
Question: [Question text extracted from video]
Analyzing with Gemini...
Gemini Answer: B
============================================================

Analysis complete!
Frames processed: 150
Questions analyzed: 5
```

**That's SUCCESS!** ✅

---

## Before You Start

Make sure you have:

1. ✅ Your **Gemini API key** (get from https://aistudio.google.com/app/apikey)
2. ✅ **Tesseract OCR** installed (see section below)
3. ✅ **Python 3.8+** installed

---

## Install Tesseract (Required)

### Windows
1. Download: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer
3. Done!

### macOS
```bash
brew install tesseract
```

### Linux
```bash
sudo apt-get install tesseract-ocr
```

---

## If Something Goes Wrong

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "GEMINI_API_KEY not set"
```bash
python setup.py
```

### "tesseract not installed"
See "Install Tesseract" section above

### "Video not found"
Make sure you're in the `Freedom` directory

### "No questions detected"
- Video may not have clear text
- Check Tesseract is installed properly
- Try with `LOG_LEVEL=DEBUG`

---

## Full Commands

```bash
# One-liner to do everything:
pip install -r requirements.txt && python setup.py && python test_setup.py && python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"

# Or step by step (recommended):
pip install -r requirements.txt
python setup.py
python test_setup.py
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

---

## Expected Timeline

| Step | Time |
|------|------|
| Install dependencies | 1-2 min |
| Configure | 1 min |
| Verify | 1-2 min |
| Test video | 2-5 min |
| **Total** | **5-10 min** |

---

## Success Checklist

After running the video analysis, check:

- [ ] Video opens without errors
- [ ] "New question detected" appears
- [ ] Questions are readable
- [ ] Answers show (A/B/C/D/E)
- [ ] No error messages
- [ ] Summary shows > 0 questions analyzed

If all checked: **You're done!** ✅

---

## Next Steps After Success

Try with **live webcam:**

```bash
python main.py
```

- Position camera on test screen
- Watch console for answers
- Press Ctrl+C to stop

---

## Documentation

- **Quick test:** This file (HOW_TO_TEST.md)
- **Full testing guide:** TEST_WITH_VIDEO.md
- **Test checklist:** TEST_CHECKLIST.md
- **Setup help:** QUICKSTART.md
- **Full docs:** README.md

---

## TL;DR

```bash
pip install -r requirements.txt && python setup.py && python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

That's it! 🎉
