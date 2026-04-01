# 🧪 Testing Freedom - Complete Guide

## What You Can Test

You can test Freedom **WITHOUT a live camera** using the included sample video:

```
examples/Screen Recording 2026-02-09 081541.mp4
```

This is perfect for validating everything works before using with a live webcam.

---

## 3 Testing Options (Choose One)

### Option 1: FASTEST ⚡ (30 seconds)
Best for: Quick validation that everything is installed

```bash
python minimal_test.py
```

**What it checks:**
- ✅ All Python packages installed
- ✅ .env file exists
- ✅ GEMINI_API_KEY is set
- ✅ Sample video file exists
- ✅ Gemini API is accessible

**Expected output:**
```
[1/4] Checking imports... ✓ OpenCV, NumPy, Pillow available
[2/4] Checking configuration... ✓ Configuration loaded
[3/4] Checking example video... ✓ Video found (150 frames, 30 FPS)
[4/4] Checking Gemini API... ✓ Gemini API configured
✓ All checks passed! Ready to test.
```

---

### Option 2: STANDARD ✅ (5 minutes)
Best for: Complete validation with actual analysis

```bash
# 1. Configure (1 minute)
python setup.py

# 2. Verify (2 minutes)
python test_setup.py

# 3. Analyze video (2 minutes)
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

**What you'll see:**
1. Setup wizard guides you through configuration
2. Test script verifies all components
3. Video analysis shows detected questions and answers

---

### Option 3: DETAILED 🔍 (15 minutes)
Best for: Understanding the system and debugging

```bash
python setup.py
python test_setup.py
LOG_LEVEL=DEBUG python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

Debug mode shows detailed logging of every step.

---

## Recommended Testing Flow

```
1. Install dependencies
     ↓
2. Run minimal_test.py (30 sec)
     ↓
3. Run setup.py (1 min) - if needed
     ↓
4. Run test_setup.py (2 min)
     ↓
5. Run analyze_video.py with example (2-5 min)
     ↓
6. Review results
     ↓
7. Try live webcam if successful: python main.py
```

**Total time:** 10-15 minutes

---

## Testing Instructions

### Prerequisites

Before testing, ensure:

```bash
# 1. Install Python packages
pip install -r requirements.txt

# 2. Install Tesseract (system package)
# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
# macOS: brew install tesseract
# Linux: sudo apt-get install tesseract-ocr

# 3. Get Gemini API key
# Go to: https://aistudio.google.com/app/apikey
# Copy your API key
```

---

### Test 1: Quick Validation

```bash
python minimal_test.py
```

This takes 30 seconds and verifies:
- ✓ Dependencies installed
- ✓ Configuration ready
- ✓ Video file accessible
- ✓ API accessible

**If you see any ✗:** Install missing dependencies first

**Success:** "All checks passed! Ready to test."

---

### Test 2: Full System Check

```bash
python test_setup.py
```

This takes 2 minutes and checks:
- ✓ Python packages
- ✓ .env configuration
- ✓ GEMINI_API_KEY value
- ✓ Camera availability
- ✓ Tesseract OCR

**Expected output:**
```
✓ OpenCV
✓ Pillow
✓ NumPy
✓ Google Generative AI
✓ pytesseract
✓ python-dotenv
✓ .env file found
✓ GEMINI_API_KEY configured
✓ Tesseract OCR is installed
✓ All checks passed!
```

---

### Test 3: Analyze Example Video

```bash
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

This is the real test! It:
1. Opens the video file
2. Reads frames continuously
3. Detects questions via OCR
4. Sends to Gemini API
5. Displays predicted answers
6. Shows summary

**Expected output:**
```
Analyzing video: examples/Screen Recording 2026-02-09 081541.mp4
Video FPS: 30.0, Frame skip: 60

Frame 1: New question detected!
Question: [Text extracted from video]
Analyzing with Gemini...
Gemini Answer: B
============================================================

[... more questions ...]

Analysis complete!
Frames processed: 150
Questions analyzed: 5
```

**What to look for:**
- ✓ Video opens successfully
- ✓ "New question detected" messages appear
- ✓ Questions are readable (OCR working)
- ✓ Answers are valid (A/B/C/D/E)
- ✓ No errors in console
- ✓ Summary shows > 0 questions analyzed

---

## Understanding Results

### Success ✅

All tests pass when:
```
✓ minimal_test.py shows all checks pass
✓ test_setup.py shows all components ready
✓ analyze_video.py detects questions and shows answers
✓ No error messages in console
```

**Next step:** Try live webcam with `python main.py`

### Issues ❌

If you see errors:

```
❌ "Module not found" or "ImportError"
   Solution: pip install -r requirements.txt

❌ "GEMINI_API_KEY not set"
   Solution: python setup.py (and add API key)

❌ "Video not found"
   Solution: Check file path and current directory

❌ "tesseract is not installed"
   Solution: Install Tesseract (see QUICKSTART.md)

❌ "No questions detected"
   Solution: Check video quality, may need better OCR setup

❌ "API errors"
   Solution: Verify API key is correct
```

See **TEST_WITH_VIDEO.md** for detailed troubleshooting.

---

## Customizing Tests

### Faster Processing
```bash
FRAME_INTERVAL=5 python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Skips more frames (faster but may miss questions).

### Slower But More Thorough
```bash
FRAME_INTERVAL=0.5 python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Analyzes more frames (slower but catches all questions).

### Better OCR Quality
```bash
IMAGE_QUALITY=95 python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Higher quality frames (slower but better accuracy).

### Debug Output
```bash
LOG_LEVEL=DEBUG python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Shows detailed logs (helpful for troubleshooting).

---

## Testing Timeline

| Step | Time | Command |
|------|------|---------|
| 1. Quick check | 30 sec | `python minimal_test.py` |
| 2. Full verify | 2 min | `python test_setup.py` |
| 3. Configure | 1 min | `python setup.py` |
| 4. Analyze video | 2-5 min | `python analyze_video.py "examples/..."` |
| **Total** | **5-10 min** | All commands combined |

---

## Test Files Location

```
Freedom/
├── minimal_test.py           ← Quick validation (30 sec)
├── test_setup.py             ← Full verification (2 min)
├── analyze_video.py          ← Video analysis utility
├── examples/
│   └── Screen Recording 2026-02-09 081541.mp4  ← Test video
├── TEST_CHECKLIST.md         ← Quick reference
├── TEST_WITH_VIDEO.md        ← Detailed testing guide
└── [other files...]
```

---

## What Gets Tested

### Functionality Tests
- ✅ Video file reading
- ✅ Frame extraction
- ✅ Frame resizing
- ✅ OCR text detection
- ✅ Question caching
- ✅ Gemini API communication
- ✅ Answer parsing
- ✅ Console output

### Configuration Tests
- ✅ Environment variables loaded
- ✅ API key accessible
- ✅ Frame interval applied
- ✅ Image quality settings
- ✅ Logging configured

### System Tests
- ✅ Dependencies installed
- ✅ File paths valid
- ✅ Video accessibility
- ✅ API accessibility
- ✅ Error handling

---

## Common Test Scenarios

### Scenario 1: "Just Give Me Quick Validation"
```bash
python minimal_test.py
```
Takes 30 seconds, confirms basic setup.

### Scenario 2: "I Want Complete Validation"
```bash
python test_setup.py && python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Takes 5 minutes, full system check + real analysis.

### Scenario 3: "Something's Not Working"
```bash
LOG_LEVEL=DEBUG python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Detailed logs for debugging.

### Scenario 4: "I'm New To This"
```bash
python setup.py                    # Configure
python test_setup.py               # Verify
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Step-by-step walkthrough.

---

## Expected Test Results

### Example Success Output

```
$ python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"

2026-02-28 17:30:15 - __main__ - INFO - Analyzing video...
2026-02-28 17:30:15 - __main__ - INFO - Video FPS: 30.0, Frame skip: 60

2026-02-28 17:30:18 - __main__ - INFO - Frame 1: New question detected!
2026-02-28 17:30:18 - __main__ - INFO - Question: What is 2+2? A)1 B)2 C)3 D)4 E)5
2026-02-28 17:30:18 - __main__ - INFO - Analyzing with Gemini...
2026-02-28 17:30:22 - __main__ - INFO - Gemini Answer: D

2026-02-28 17:30:45 - __main__ - INFO - Analysis complete!
2026-02-28 17:30:45 - __main__ - INFO - Frames processed: 150
2026-02-28 17:30:45 - __main__ - INFO - Questions analyzed: 5
```

This is SUCCESS! ✅

---

## After Successful Testing

Once video testing succeeds:

1. **Try live webcam:**
   ```bash
   python main.py
   ```

2. **Position camera** on your test screen

3. **Watch console** for detected questions and answers

4. **Ctrl+C** to stop

---

## Need Help?

**Quick reference:** See `TEST_CHECKLIST.md`  
**Detailed guide:** See `TEST_WITH_VIDEO.md`  
**Setup help:** See `QUICKSTART.md`  
**Full docs:** See `README.md`  

---

## Summary

Testing Freedom is simple:

1. **30 seconds:** `python minimal_test.py`
2. **2 minutes:** `python test_setup.py`
3. **2-5 minutes:** `python analyze_video.py "examples/..."`
4. **Total:** ~5-10 minutes for complete validation

✅ Everything works? Try live: `python main.py`  
❌ Something failed? Check troubleshooting in `TEST_WITH_VIDEO.md`

Ready to test? Start with: `python minimal_test.py`

🧪 Let's test it! 🚀
