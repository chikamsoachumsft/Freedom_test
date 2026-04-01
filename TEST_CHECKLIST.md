# ✅ Testing Checklist - Step by Step

## Quick Reference

You have **3 ways to test**, from quickest to most thorough:

### Option 1: FASTEST (30 seconds)
```bash
python minimal_test.py
```
Checks: Dependencies, config, video file, API  
**Time:** 30 seconds  
**Best for:** Quick validation

---

### Option 2: STANDARD (5 minutes)
```bash
python setup.py                        # 1 min - Configure
python test_setup.py                   # 2 min - Verify all components
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"  # 2 min - Test analysis
```
Checks: Everything + actual analysis  
**Time:** 5 minutes  
**Best for:** Complete validation

---

### Option 3: DETAILED (15 minutes)
```bash
python setup.py                        # Configure
python test_setup.py                   # Verify
LOG_LEVEL=DEBUG python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"  # Debug output
```
Checks: Everything with detailed debugging  
**Time:** 15 minutes  
**Best for:** Troubleshooting or detailed understanding

---

## Step-by-Step Testing

### ✅ Step 1: Quick Validation (Pick ONE)

#### Option A: Ultra-Quick (30 seconds)
```bash
python minimal_test.py
```

#### Option B: Full Check (2 minutes)
```bash
python test_setup.py
```

**Expected Output:**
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

**If any ✗:** Install missing dependencies: `pip install -r requirements.txt`

---

### ✅ Step 2: Configure (If Not Done)

```bash
python setup.py
```

Follow prompts to enter:
- ✅ Gemini API key (required)
- Camera index (default: 0)
- Frame interval (default: 2 seconds)
- Image quality (default: 85)
- Log level (default: INFO)

**Or manually:**
```bash
cp .env.example .env
# Edit .env and paste your GEMINI_API_KEY
```

Verify it worked:
```bash
grep GEMINI_API_KEY .env
# Should output: GEMINI_API_KEY=your_key_here
```

---

### ✅ Step 3: Test with Video

Run the analysis:

```bash
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

**What to expect:**
- Video opens and shows FPS
- Processes frames (may take 1-5 minutes)
- Detects questions from the video
- Sends to Gemini API
- Shows predicted answers (A-E)
- Shows completion summary

**Example output:**
```
Analyzing video: examples/Screen Recording 2026-02-09 081541.mp4
Video FPS: 30.0, Frame skip: 60

Frame 1: New question detected!
Question: What is the capital of France?...
Analyzing with Gemini...
Gemini Answer: B

Analysis complete!
Frames processed: 150
Questions analyzed: 5
```

---

### ✅ Step 4: Interpret Results

#### ✓ Success Indicators
- Video opens without error
- "New question detected" messages appear
- "Gemini Answer: A/B/C/D/E" shown for each question
- No errors in output
- Summary shows frames processed > 0

#### ⚠️ Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| "Video not found" | Check file path, ensure in Freedom directory |
| "GEMINI_API_KEY not set" | Run `python setup.py` to configure |
| "No questions detected" | Check Tesseract installed, may need better text in video |
| "API errors" | Verify API key is valid, check internet |
| "tesseract not installed" | Run: `brew install tesseract` (macOS) or see QUICKSTART.md |
| Very slow processing | Normal - reduce FRAME_INTERVAL for faster testing |

---

## Test Modes

### Normal Mode (Default)
```bash
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Standard analysis with info-level logging.

### Debug Mode
```bash
LOG_LEVEL=DEBUG python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Detailed logging for troubleshooting.

### Fast Testing
```bash
FRAME_INTERVAL=5 python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Skip more frames for quick testing.

### Quality Testing
```bash
IMAGE_QUALITY=95 python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Higher quality for better accuracy (slower).

---

## Expected Behavior

### Processing Speed
- **Quick validation:** 30 seconds
- **Full setup:** 5 minutes
- **Video analysis:** 2-15 minutes (depends on video length)

### Output Frequency
- **One output line per question detected**
- Cached questions show instantly
- New questions take 2-5 seconds per API call

### Video Analysis Flow
1. Opens video file
2. Reads FPS and frame count
3. Skips frames based on FRAME_INTERVAL
4. For each frame: Extract text via OCR
5. If new question: Send to Gemini
6. Display answer and cache it
7. Show summary at end

---

## Before You Start

Checklist:

- [ ] You have Gemini API key
- [ ] Python 3.8+ is installed
- [ ] You ran: `pip install -r requirements.txt`
- [ ] Tesseract OCR is installed (see QUICKSTART.md)
- [ ] You're in the Freedom folder
- [ ] Sample video exists in examples/

If all checked, you're ready to test!

---

## Command Quick Reference

```bash
# Quick validation
python minimal_test.py

# Full verification
python test_setup.py

# Interactive setup
python setup.py

# Test with video
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"

# Debug mode
LOG_LEVEL=DEBUG python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"

# Live webcam (after video testing succeeds)
python main.py
```

---

## Success Criteria

Your testing is successful when:

✅ `python minimal_test.py` passes all checks  
✅ `python test_setup.py` passes all checks  
✅ Video analysis runs without errors  
✅ Questions are detected from the video  
✅ Gemini returns valid answers (A-E)  
✅ Console shows formatted output  
✅ Summary shows frames processed > 0  
✅ Summary shows questions analyzed > 0  

---

## Next Steps

### If Testing Passes ✅
- You're ready for live webcam: `python main.py`
- Position camera on test screen
- Watch console for answers

### If Testing Fails ❌
1. Run: `python test_setup.py` for diagnostics
2. Enable: `LOG_LEVEL=DEBUG` for details
3. See: TEST_WITH_VIDEO.md troubleshooting section
4. Check: QUICKSTART.md for installation help

---

## Getting Help

**If something doesn't work:**

1. Read the error message carefully
2. Check that all dependencies installed: `python test_setup.py`
3. Verify configuration: `python setup.py`
4. Enable debug output: `LOG_LEVEL=DEBUG python minimal_test.py`
5. See detailed guide: `TEST_WITH_VIDEO.md`

---

## You're All Set! 🚀

Ready to test? Pick your option:

**Quickest (30 sec):**
```bash
python minimal_test.py
```

**Standard (5 min):**
```bash
python setup.py && python test_setup.py && python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

**Most Thorough (15 min):**
```bash
python setup.py && python test_setup.py && LOG_LEVEL=DEBUG python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

Let's test it! 🧪
