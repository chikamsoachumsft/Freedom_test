# Freedom - Real-time Webcam Test Question Analyzer

Analyze test questions from a live webcam stream and get AI-powered answers using Google Gemini API.

## Overview

Freedom is a Python application that:
- Captures live video from your webcam
- Detects test questions displayed on screen using OCR
- Analyzes questions using Google Gemini Vision API
- Outputs predicted answers (A-E) to the console
- Caches results to avoid redundant API calls

## Features

- **Real-time webcam streaming** - Continuous frame capture from your camera
- **Smart question detection** - Uses OCR to identify new/unique questions
- **Gemini Vision API integration** - Leverages Google's advanced vision model for analysis
- **Intelligent caching** - Avoids re-analyzing the same questions
- **Configurable frame intervals** - Optimize for your setup
- **Comprehensive logging** - Track analysis progress and debug issues
- **Error handling** - Graceful degradation on API failures or missing devices

## Quick Start

### Prerequisites

- Python 3.8+
- Webcam or video input device
- Google Gemini API key (get one at [Google AI Studio](https://aistudio.google.com/app/apikey))
- Tesseract OCR installed (see installation section)

### Setup

```bash
# Clone repository
git clone https://github.com/chikamsoachu1/Freedom.git
cd Freedom

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Tesseract OCR (required for text detection)
# On Windows: Download installer from https://github.com/UB-Mannheim/tesseract/wiki
# On macOS: brew install tesseract
# On Linux: sudo apt-get install tesseract-ocr

# Create .env file
cp .env.example .env

# Edit .env and add your Gemini API key
# GEMINI_API_KEY=your_key_here
```

### Running

```bash
# Start analysis
python main.py

# With debug output
DEBUG=True python main.py

# With specific camera (if you have multiple cameras)
CAMERA_INDEX=1 python main.py

# Adjust frame analysis interval (seconds)
FRAME_INTERVAL=3 python main.py
```

## Configuration

Edit your `.env` file to customize behavior:

```
GEMINI_API_KEY=your_gemini_api_key_here    # Required: Your Google API key
CAMERA_INDEX=0                              # Camera device index (0 = default)
FRAME_INTERVAL=2                            # Seconds between frame analysis
IMAGE_QUALITY=85                            # JPEG quality (0-100)
LOG_LEVEL=INFO                              # Logging level (DEBUG, INFO, WARNING)
DEBUG=False                                 # Enable debug mode
OCR_CONFIDENCE_THRESHOLD=0.3                # OCR confidence threshold
```

## How It Works

1. **Frame Capture**: Continuously captures frames from your webcam at configurable intervals
2. **Text Detection**: Extracts text from frames using Tesseract OCR
3. **Question Detection**: Identifies when a new question appears (different from previous)
4. **API Analysis**: Sends frame + question to Gemini for intelligent analysis
5. **Answer Prediction**: Gemini predicts the correct answer (A-E)
6. **Caching**: Stores results to avoid re-analyzing identical questions
7. **Console Output**: Displays question and predicted answer

## Sample Output

```
============================================================
New question detected!
Question text: What is the capital of France? A) London B) Paris C) Berlin D) Madrid E) Amsterdam
Analyzing with Gemini...
Gemini Answer: B
============================================================
```

## Project Structure

```
Freedom/
├── main.py                 # Main application entry point
├── config.py              # Configuration management
├── .env.example           # Environment variables template
├── .env                   # Environment variables (create from .env.example)
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── examples/
    └── Screen Recording 2026-02-09 081541.mp4  # Sample video
```

## Architecture

### Key Components

- **CameraCapture**: Handles webcam stream initialization and frame reading
- **FrameProcessor**: Resizes frames and converts to formats suitable for API
- **TextDetector**: Extracts text from frames using OCR, detects new questions
- **QuestionCache**: Tracks analyzed questions to prevent duplicate API calls
- **GeminiAnalyzer**: Sends frames to Gemini API and parses responses
- **WebcamAnalyzerApp**: Main orchestration logic coordinating all components

## Requirements

See `requirements.txt` for complete list:

```
opencv-python==4.8.1.78      # Video capture and processing
google-generativeai==0.3.0   # Gemini API client
pytesseract==0.3.10          # OCR text extraction
python-dotenv==1.0.0         # Environment variable management
Pillow==10.1.0               # Image processing
numpy==1.24.3                # Numerical operations
requests==2.31.0             # HTTP requests
```

## Troubleshooting

### Camera Not Found
```bash
# Check available cameras
python -c "import cv2; print(cv2.getBuildInformation())"
# Try different camera index: CAMERA_INDEX=1 python main.py
```

### Tesseract Not Found
Ensure Tesseract OCR is installed:
- Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
- macOS: `brew install tesseract`
- Linux: `sudo apt-get install tesseract-ocr`

### Gemini API Errors
1. Verify API key in `.env` file
2. Check API quotas at [Google AI Studio](https://aistudio.google.com/)
3. Ensure good internet connectivity

### Poor Question Detection
- Adjust `OCR_CONFIDENCE_THRESHOLD` in `.env` (lower = more sensitive)
- Increase `FRAME_INTERVAL` for faster detection
- Ensure good lighting on the test screen
- Clean your camera lens

## API Costs

The application uses Google's Gemini API which may incur costs:
- Check pricing at https://cloud.google.com/generative-ai/pricing
- Use caching (enabled by default) to minimize API calls
- Monitor usage in Google Cloud Console

## License

MIT

## Contributing

See CONTRIBUTING.md for guidelines.

## Support

For issues and questions:
1. Check this README
2. Review logs (set `LOG_LEVEL=DEBUG` for detailed output)
3. Check sample video in `examples/` directory

