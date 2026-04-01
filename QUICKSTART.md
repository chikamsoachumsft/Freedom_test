# Freedom - Quick Start Guide

Get up and running with Freedom in 5 minutes!

## 1. Installation

```bash
# Install Python dependencies
pip install -r requirements.txt
```

### Install Tesseract OCR

This is **required** for text detection. Choose your OS:

**Windows:**
- Download installer: https://github.com/UB-Mannheim/tesseract/wiki
- Run the installer (keep default path: `C:\Program Files\Tesseract-OCR`)
- If installed elsewhere, update pytesseract path in main.py

**macOS:**
```bash
brew install tesseract
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install tesseract-ocr
```

## 2. Configuration

### Quick Setup (Interactive)
```bash
python setup.py
```

This will guide you through configuration interactively.

### Manual Setup
```bash
# Copy template
cp .env.example .env

# Edit .env with your settings
# Required: Add your Gemini API key
# Get it from: https://aistudio.google.com/app/apikey
```

Example `.env`:
```
GEMINI_API_KEY=your_key_here
CAMERA_INDEX=0
FRAME_INTERVAL=2
IMAGE_QUALITY=85
LOG_LEVEL=INFO
DEBUG=False
```

## 3. Verify Installation

```bash
python test_setup.py
```

This checks:
- ✓ All Python packages installed
- ✓ .env file configured
- ✓ Camera accessible
- ✓ Tesseract OCR working

## 4. Run

### Option A: Live Webcam Analysis
```bash
python main.py
```

Position your webcam to capture the test screen, and Freedom will:
1. Continuously capture frames
2. Detect questions via OCR
3. Send new questions to Gemini
4. Output predicted answers (A-E)

Press `Ctrl+C` to stop.

### Option B: Analyze Sample Video
```bash
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

Great for testing without a live camera!

### Option C: Custom Camera Settings
```bash
# Use different camera
CAMERA_INDEX=1 python main.py

# Analyze frames more frequently
FRAME_INTERVAL=1 python main.py

# Enable debug logging
LOG_LEVEL=DEBUG python main.py
```

## 5. Understand the Output

When Freedom detects a new question:

```
============================================================
New question detected!
Question text: What is the capital of France? A) London B) Paris C) Berlin D) Madrid E) Amsterdam
Analyzing with Gemini...
Gemini Answer: B
============================================================
```

The output shows:
- **Question text**: Text extracted from screen via OCR
- **Gemini Answer**: Predicted answer (A, B, C, D, or E)
- Results are cached to avoid re-analyzing identical questions

## Troubleshooting

### "Camera not found"
- Check camera index: Try `CAMERA_INDEX=1` or `CAMERA_INDEX=2`
- Ensure no other application is using the camera
- Check device permissions

### "Tesseract not found"
- Verify installation with: `tesseract --version`
- Update pytesseract path in main.py if installed to custom location
- On Windows: Use default installer path or update config

### "GEMINI_API_KEY not set"
- Check .env file has correct key
- Don't share your key in version control
- Generate new key if needed: https://aistudio.google.com/app/apikey

### Poor question detection
- Ensure good lighting on test screen
- Clean camera lens
- Adjust `OCR_CONFIDENCE_THRESHOLD` in .env (lower = more sensitive)
- Check `LOG_LEVEL=DEBUG` for detailed output

### API rate limits
- Gemini API has usage limits
- Check quotas at: https://console.cloud.google.com/
- Application caches results automatically to minimize calls

## Key Features

✨ **Smart Features:**
- Detects only NEW questions (avoids duplicate analysis)
- Caches results (cost-efficient)
- Continuous webcam streaming
- Intelligent OCR-based question detection
- Real-time Gemini vision analysis
- Comprehensive logging and debugging

⚙️ **Configurable:**
- Camera selection
- Frame analysis interval
- Image quality
- Logging level
- OCR confidence threshold

📊 **Production-Ready:**
- Error handling and recovery
- API retry logic with backoff
- Graceful degradation
- Detailed logging

## Next Steps

1. ✓ Install dependencies
2. ✓ Configure .env
3. ✓ Verify setup
4. ✓ Run with sample video
5. ✓ Try live webcam
6. ✓ Optimize for your setup

## Need Help?

- Check README.md for comprehensive documentation
- Review logs: Set `LOG_LEVEL=DEBUG` for detailed output
- Test with sample video first before using live camera
- Check Gemini API status: https://aistudio.google.com/

## Cost Considerations

Freedom uses Google Gemini API which may incur costs:
- Check pricing: https://cloud.google.com/generative-ai/pricing
- Caching enabled by default to minimize calls
- Monitor usage in Google Cloud Console
- Test with sample video to understand usage patterns

---

**Happy analyzing! 🚀**
