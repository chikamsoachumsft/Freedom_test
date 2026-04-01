# Freedom - Testing & Verification Guide

This guide walks you through testing and verifying the Freedom implementation.

## Pre-Launch Verification

### Step 1: Environment Check
```bash
python test_setup.py
```

This will verify:
- ✓ All Python dependencies installed
- ✓ .env file properly configured
- ✓ GEMINI_API_KEY is set
- ✓ Camera is accessible
- ✓ Tesseract OCR is installed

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
✓ Camera (index 0) is available
✓ Tesseract OCR is installed
✓ All checks passed! Ready to run: python main.py
```

### Step 2: Configuration Verification
Check your `.env` file contains:
```
GEMINI_API_KEY=<your_key_here>
CAMERA_INDEX=0
FRAME_INTERVAL=2
IMAGE_QUALITY=85
LOG_LEVEL=INFO
DEBUG=False
```

## Testing Phases

### Phase 1: Static Testing (No Camera Required)

#### 1a. Import Verification
```bash
python -c "from config import GEMINI_API_KEY; print('✓ Config loaded')"
python -c "import google.generativeai; print('✓ Gemini SDK available')"
python -c "import cv2; print('✓ OpenCV available')"
python -c "import pytesseract; print('✓ pytesseract available')"
```

#### 1b. Configuration Loading
```bash
python -c "
from config import *
print(f'Camera Index: {CAMERA_INDEX}')
print(f'Frame Interval: {FRAME_INTERVAL}')
print(f'Image Quality: {IMAGE_QUALITY}')
print(f'Log Level: {LOG_LEVEL}')
print(f'API Key Present: {bool(GEMINI_API_KEY)}')
"
```

**Expected:** All configs loaded successfully

### Phase 2: Component Testing (With Sample Video)

#### 2a. Video Analysis Test
```bash
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

**Expected Output:**
```
Analyzing video: examples/Screen Recording 2026-02-09 081541.mp4
Video FPS: 30.0, Frame skip: 60
Frame 1: New question detected!
Question: [extracted text from video]
Analyzing with Gemini...
Gemini Answer: [A/B/C/D/E]
```

**What to Check:**
- ✓ Video loads successfully
- ✓ Frames are being captured
- ✓ OCR detects question text
- ✓ Gemini API responds with answer
- ✓ No errors in console

**Debug if failing:**
- Check file path is correct
- Verify Gemini API key is valid
- Check internet connectivity
- Enable `LOG_LEVEL=DEBUG` for detailed output

### Phase 3: Live Camera Testing

#### 3a. Basic Camera Test
```bash
python -c "
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    ret, frame = cap.read()
    if ret:
        print(f'✓ Camera working. Frame shape: {frame.shape}')
    cap.release()
else:
    print('✗ Camera not accessible')
"
```

**Expected:** Camera working message

**If failing:**
- Check if camera index is correct (try 1, 2, etc.)
- Ensure no other app is using camera
- Check device permissions

#### 3b. Live Analysis Test
```bash
python main.py
```

**Setup:**
1. Position camera to capture test screen with questions
2. Make sure there's good lighting
3. Ensure test screen shows clearly

**Expected Behavior:**
- Application starts and enters frame capture loop
- Waits for new questions to appear
- When question appears, detects it via OCR
- Sends to Gemini API
- Outputs answer (A-E) to console
- Caches the question

**User Actions:**
1. Let it run for 10-20 seconds to verify no errors
2. Hold up test question (or use sample screen)
3. Wait for question detection
4. Observe answer in console
5. Press Ctrl+C to stop

**Expected Output:**
```
Starting webcam analysis... Press Ctrl+C to stop.
============================================================
New question detected!
Question text: [question from screen]
Analyzing with Gemini...
Gemini Answer: [A/B/C/D/E]
============================================================
```

### Phase 4: Feature Testing

#### 4a. Caching Test
```bash
# Modify analyze_video.py to show cache behavior
# Or run main.py with same question twice

# Expected: Second analysis should show [CACHED]
```

#### 4b. Multiple Camera Test
```bash
CAMERA_INDEX=1 python main.py
```

**Test with:**
- Built-in camera (0)
- USB webcam (1)
- External camera (2)
- etc.

#### 4c. Debug Logging
```bash
LOG_LEVEL=DEBUG python main.py
```

**Expected:** Detailed logging of all operations

#### 4d. Configuration Variation
```bash
# Test different frame intervals
FRAME_INTERVAL=1 python main.py     # Faster analysis
FRAME_INTERVAL=5 python main.py     # Slower analysis

# Test different image quality
IMAGE_QUALITY=50 python main.py     # Lower quality (faster)
IMAGE_QUALITY=95 python main.py     # Higher quality (slower)
```

### Phase 5: Error Handling Testing

#### 5a. Missing API Key
```bash
# Temporarily remove GEMINI_API_KEY from .env
python main.py
```

**Expected:** Clear error message about missing API key

#### 5b. Invalid API Key
```bash
# Set GEMINI_API_KEY=invalid_key_12345
python main.py
```

**Expected:** API error handling, graceful failure

#### 5c. No Camera
```bash
# Disconnect camera
python main.py
```

**Expected:** Camera initialization error, application exits gracefully

#### 5d. Network Disconnection
```bash
# Disconnect internet during analysis
python main.py
```

**Expected:** API error handling, retry logic, eventual timeout

### Phase 6: Performance Testing

#### 6a. Frame Processing Speed
```bash
LOG_LEVEL=DEBUG python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4" 2>&1 | grep -i "Frame"
```

**Measure:** Frames per second, analysis time per question

#### 6b. Memory Usage
```bash
# Run with task manager open
python main.py
```

**Check:** Memory usage remains stable (should be under 500MB)

#### 6c. Cache Effectiveness
```bash
# Analyze same video twice
# Count API calls vs questions

# Expected: Fewer API calls than questions (due to caching)
```

## Comprehensive Test Checklist

### Pre-Requisites
- [ ] Python 3.8+ installed
- [ ] All dependencies installed (`pip list` shows required packages)
- [ ] Tesseract OCR installed and accessible
- [ ] .env file configured with GEMINI_API_KEY
- [ ] Internet connection working

### Verification
- [ ] `test_setup.py` passes all checks
- [ ] Config values are reasonable
- [ ] API key is valid

### Component Tests
- [ ] Video analysis works with sample
- [ ] OCR detects question text
- [ ] Gemini API responds with valid answers
- [ ] Caching works (2nd question faster)

### Live Camera Tests
- [ ] Camera initializes correctly
- [ ] Frames are captured
- [ ] Questions are detected
- [ ] Answers are output to console
- [ ] No crashes or errors

### Error Handling
- [ ] Missing API key handled gracefully
- [ ] Camera disconnection handled gracefully
- [ ] API errors logged appropriately
- [ ] Application recovers from failures

### Performance
- [ ] Application responds within 5 seconds of new question
- [ ] Memory usage is stable
- [ ] CPU usage is reasonable
- [ ] Cache hits reduce API calls

### Documentation
- [ ] README.md is comprehensive
- [ ] QUICKSTART.md provides quick setup
- [ ] Config options are documented
- [ ] Troubleshooting section is helpful

## Troubleshooting Test Failures

### Test Setup Failures
- **Issue:** `test_setup.py` shows missing dependencies
  - **Solution:** Run `pip install -r requirements.txt`

- **Issue:** Camera test fails
  - **Solution:** Try different camera index: `CAMERA_INDEX=1 python test_setup.py`

- **Issue:** Tesseract test fails
  - **Solution:** Install Tesseract (see QUICKSTART.md)

### Video Analysis Failures
- **Issue:** Video file not found
  - **Solution:** Check file path is correct and relative to current directory

- **Issue:** "No answer detected"
  - **Solution:** Verify Gemini API key is valid, check internet connection

- **Issue:** Poor text detection
  - **Solution:** Adjust `OCR_CONFIDENCE_THRESHOLD` in .env (try 0.1 or 0.5)

### Live Camera Failures
- **Issue:** Camera not initialized
  - **Solution:** 
    1. Check camera is connected
    2. Try different CAMERA_INDEX
    3. Close other camera applications
    4. Check permissions (Linux/macOS)

- **Issue:** Frames captured but no questions detected
  - **Solution:**
    1. Ensure good lighting on screen
    2. Clean camera lens
    3. Try different image quality setting
    4. Enable DEBUG logging to see OCR results

### API Failures
- **Issue:** "GEMINI_API_KEY not set"
  - **Solution:** Add key to .env file, restart application

- **Issue:** API rate limit errors
  - **Solution:** 
    1. Check quota at console.cloud.google.com
    2. Wait a bit before retrying
    3. Consider caching strategy

## Success Criteria

The implementation is working correctly when:

1. ✅ `test_setup.py` passes all checks
2. ✅ Sample video analysis completes without errors
3. ✅ Gemini API returns valid answers (A-E)
4. ✅ Live webcam captures and analyzes new questions
5. ✅ Console output shows detected questions and answers
6. ✅ Caching prevents duplicate API calls
7. ✅ No unhandled exceptions in logs
8. ✅ Application handles disconnections gracefully

## Reporting Issues

If tests fail, provide:
1. Output of `test_setup.py`
2. Output with `LOG_LEVEL=DEBUG`
3. Sample input (video or screenshot)
4. Expected vs actual output
5. System info (OS, Python version, camera details)

---

**Ready to test? Start with:**
```bash
python test_setup.py
```

**Then proceed to:**
```bash
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

**Finally, try live:**
```bash
python main.py
```
