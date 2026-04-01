# 🧪 Testing Freedom with Example Video

## Overview

This guide walks you through testing the Freedom tool with the provided sample video. No live camera needed!

---

## Prerequisites

Before testing, you need:

1. ✅ Python 3.8+
2. ✅ Dependencies installed (`pip install -r requirements.txt`)
3. ✅ Tesseract OCR installed (see QUICKSTART.md)
4. ✅ Gemini API key (get from https://aistudio.google.com/app/apikey)
5. ✅ .env file with GEMINI_API_KEY set

---

## Testing Steps

### Step 1: Quick Dependency Check

Run the minimal test to verify everything is installed:

```bash
python minimal_test.py
```

**Expected output:**
```
✓ Checking imports... ✓ OpenCV, NumPy, Pillow available
✓ Checking configuration... ✓ Configuration loaded
✓ Checking example video... ✓ Video found
✓ Checking Gemini API... ✓ Gemini API configured
✓ All checks passed! Ready to test.
```

If you see errors, see **Troubleshooting** section below.

---

### Step 2: Configure Environment (If Not Done)

If you haven't configured yet, run:

```bash
python setup.py
```

This will guide you through:
- Setting GEMINI_API_KEY
- Configuring camera index
- Setting frame interval
- Choosing log level

Or manually:
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

---

### Step 3: Test Setup Script

Verify all dependencies are installed:

```bash
python test_setup.py
```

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
✓ Camera (index 0) is available  [or: not available if no camera]
✓ Tesseract OCR is installed
✓ All checks passed!
```

---

### Step 4: Test with Example Video

Now run the analysis with the sample video:

```bash
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

**What happens:**
1. Opens the video file
2. Reads video properties (FPS, frame count)
3. Processes frames according to FRAME_INTERVAL
4. When new question detected → Sends to Gemini
5. Outputs predicted answer (A-E)
6. Caches result to prevent duplicate analysis

**Expected output:**
```
Analyzing video: examples/Screen Recording 2026-02-09 081541.mp4
Video FPS: 30.0, Frame skip: 60
Frame 1: New question detected!
Question: What is 2 + 2? A) 3 B) 4 C) 5 D) 6 E) 7
Analyzing with Gemini...
Gemini Answer: B
============================================================
```

**What to check:**
- ✓ Video opens successfully
- ✓ Frames are being processed
- ✓ Questions are detected via OCR
- ✓ Gemini returns valid answers (A-E)
- ✓ No errors in console

---

### Step 5: Understanding the Output

When a question is detected:

```
Frame N: New question detected!
Question: [Text extracted from screen]
Analyzing with Gemini...
Gemini Answer: [A/B/C/D/E]
============================================================
```

**Key fields:**
- **Frame N** - Which frame triggered the detection
- **Question** - Text extracted from screen via OCR
- **Gemini Answer** - Predicted answer (A-E)

---

## Testing Scenarios

### Scenario 1: Quick Validation (2 minutes)
```bash
python minimal_test.py
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Confirms basic functionality works.

### Scenario 2: Detailed Testing (5 minutes)
```bash
python test_setup.py                    # Full verification
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"  # Analyze
```
Checks all components individually then does full analysis.

### Scenario 3: Debug Mode (10 minutes)
```bash
LOG_LEVEL=DEBUG python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```
Provides detailed output for troubleshooting.

---

## Interpreting Results

### Success Indicators
✅ Video loads without error  
✅ Frames are being processed  
✅ Questions are detected (non-zero OCR results)  
✅ Gemini returns answers  
✅ Console shows formatted output  
✅ No unhandled exceptions  

### Common Results
- **Multiple questions detected** - Good! Video has multiple test questions
- **Same question multiple times** - Expected! Caching prevents re-analysis
- **No questions detected** - Check OCR, may need better lighting in video
- **API errors** - Check GEMINI_API_KEY is valid
- **Slow processing** - Normal for large videos, adjust FRAME_INTERVAL

---

## Customizing the Test

### Test with Different Frame Intervals
```bash
# Analyze every frame (slower but more thorough)
FRAME_INTERVAL=0.1 python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"

# Skip more frames (faster)
FRAME_INTERVAL=5 python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

### Test with Different Image Quality
```bash
# Lower quality = faster processing
IMAGE_QUALITY=50 python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"

# Higher quality = better accuracy
IMAGE_QUALITY=95 python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

### Enable Debug Logging
```bash
LOG_LEVEL=DEBUG python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

---

## Troubleshooting

### "Video file not found"
**Problem:** Video path is incorrect  
**Solution:** 
- Check file exists: `ls examples/`
- Use correct relative path
- Ensure you're in Freedom directory

### "Failed to open video"
**Problem:** OpenCV can't read the video format  
**Solution:**
- Check video is not corrupted
- Verify OpenCV is installed: `python -c "import cv2; print(cv2.__version__)"`
- Try converting to MP4 format

### "No questions detected"
**Problem:** OCR isn't extracting text  
**Solution:**
- Text in video may be too small or blurry
- Check Tesseract is installed: `tesseract --version`
- Try with `LOG_LEVEL=DEBUG` to see OCR output
- Increase `IMAGE_QUALITY` setting

### "GEMINI_API_KEY not set"
**Problem:** Missing environment variable  
**Solution:**
- Run `python setup.py` to configure
- Or manually edit .env file
- Verify: `grep GEMINI_API_KEY .env`

### "API error: Invalid key"
**Problem:** GEMINI_API_KEY is wrong  
**Solution:**
- Get new key from https://aistudio.google.com/app/apikey
- Paste full key into .env file
- Remove any quotes or spaces

### "No module named 'google.generativeai'"
**Problem:** Gemini SDK not installed  
**Solution:**
- Run: `pip install google-generativeai==0.3.0`
- Or: `pip install -r requirements.txt`

### "tesseract is not installed"
**Problem:** Tesseract OCR not installed  
**Solution:**
- Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
- macOS: `brew install tesseract`
- Linux: `sudo apt-get install tesseract-ocr`

---

## What to Expect

### Processing Speed
- **Small video (< 1 minute):** ~2-5 minutes total processing time
- **Medium video (1-5 minutes):** ~5-15 minutes
- **Large video (> 5 minutes):** Proportional to size + number of unique questions

### API Calls
- Only new questions generate API calls
- Cached questions are instant
- Typical video: 5-20 questions = 5-20 API calls

### Output
- Console shows each new question detected
- Each shows OCR text extracted + Gemini answer
- Total summary shows frames processed + questions analyzed

---

## Next Steps After Testing

### If Testing Succeeds ✅
1. You're ready to use with live webcam: `python main.py`
2. Position camera on test screen
3. Watch console for detected questions and answers

### If Testing Fails ❌
1. Check troubleshooting section above
2. Run `python test_setup.py` for detailed diagnostics
3. Enable `LOG_LEVEL=DEBUG` for detailed output
4. Review error messages carefully

---

## Detailed Test Output Example

Here's what a complete test session looks like:

```bash
$ python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"

2026-02-28 17:30:15,123 - __main__ - INFO - Analyzing video: examples/Screen Recording 2026-02-09 081541.mp4
2026-02-28 17:30:15,124 - __main__ - INFO - Video FPS: 30.0, Frame skip: 60

2026-02-28 17:30:18,456 - __main__ - INFO - 
============================================================
2026-02-28 17:30:18,457 - __main__ - INFO - Frame 1: New question detected!
2026-02-28 17:30:18,458 - __main__ - INFO - Question: What is the capital of France? A) London B) Paris C) Berlin
2026-02-28 17:30:18,459 - __main__ - INFO - Analyzing with Gemini...
2026-02-28 17:30:22,789 - __main__ - INFO - Gemini Answer: B
2026-02-28 17:30:22,790 - __main__ - INFO - ============================================================

[... more questions ...]

2026-02-28 17:30:45,321 - __main__ - INFO - 
Analysis complete!
2026-02-28 17:30:45,322 - __main__ - INFO - Frames processed: 150
2026-02-28 17:30:45,323 - __main__ - INFO - Questions analyzed: 5
```

---

## Summary

Testing Freedom with the example video is simple:

1. **Prepare:** `python minimal_test.py`
2. **Configure:** `python setup.py`
3. **Test:** `python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"`
4. **Deploy:** `python main.py` for live webcam

The example video allows safe testing without needing a live camera, perfect for:
- ✅ Verifying installation
- ✅ Confirming API works
- ✅ Testing OCR accuracy
- ✅ Validating answer extraction
- ✅ Checking performance
- ✅ Understanding the workflow

Good luck with testing! 🚀
