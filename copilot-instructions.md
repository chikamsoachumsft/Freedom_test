# Copilot Instructions for Freedom

## Project Overview
Freedom is a Python application that analyzes camera streams in real-time, captures frames, and sends them to the OpenAI GPT API for analysis and responses.

## Project Structure
```
Freedom/
├── src/
│   ├── camera/          # Camera stream capture logic
│   ├── gpt/             # GPT API integration
│   ├── processors/      # Image processing
│   └── main.py          # Entry point
├── tests/               # Unit tests
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variables template
└── config.py            # Configuration settings
```

## Build & Test Commands

### Setup
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running
```bash
# Run main application
python src/main.py

# Run with specific camera source
python src/main.py --camera 0

# Run in debug mode
python src/main.py --debug
```

### Testing
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_camera.py

# Run with coverage
pytest --cov=src tests/
```

### Code Quality
```bash
# Format code
black src/

# Lint code
pylint src/

# Type checking
mypy src/
```

## Key Architecture Components

### Camera Capture Module (`src/camera/`)
- Handles video stream acquisition from webcam or video files
- Returns frames at configurable intervals
- Includes error handling for camera unavailability

### GPT Integration (`src/gpt/`)
- Encodes frames as base64 for API transmission
- Manages OpenAI API calls with retry logic
- Handles rate limiting and token management

### Image Processing (`src/processors/`)
- Pre-processes frames before sending (resize, compression)
- Caches recent frames to avoid redundant API calls
- Manages temporary image storage

### Main Orchestration (`src/main.py`)
- Coordinates camera capture → image processing → GPT analysis
- Manages application lifecycle and error recovery
- Logs analysis results

## Important Conventions & Patterns

### Environment Variables
Required in `.env` file (copy from `.env.example`):
- `OPENAI_API_KEY` - Your OpenAI API key
- `CAMERA_INDEX` - Default camera device (usually 0)
- `FRAME_INTERVAL` - Seconds between captures (e.g., 2)
- `IMAGE_QUALITY` - JPEG quality 0-100

### Frame Processing
- All frames must be encoded as base64 before GPT API calls
- Keep frame resolution at max 1024x1024 to control API costs
- Implement frame skipping to avoid excessive API usage (e.g., only send every Nth frame)

### Error Handling
- Camera failures should trigger graceful fallback (log error, continue)
- API failures should retry with exponential backoff (max 3 retries)
- Always log timestamps with frame captures for debugging

### Dependencies Management
- Keep `requirements.txt` pinned to specific versions for reproducibility
- Use `requirements-dev.txt` for development-only packages (pytest, black, etc.)

### Code Organization
- Single responsibility: each module handles one concern
- Use type hints for function signatures
- API credentials must NEVER be logged or committed

## Testing Strategy
- Unit tests in `tests/` mirror the `src/` structure
- Mock OpenAI API for unit tests (avoid real API calls)
- Integration tests capture from test video files, not live camera

## Common Development Tasks

### Adding a new image processing filter
1. Create function in `src/processors/filters.py`
2. Add unit test in `tests/test_processors.py`
3. Update `src/processors/__init__.py` exports
4. Document parameters in docstring (Google style)

### Debugging camera issues
```bash
python -c "import cv2; print(cv2.getBuildInformation())"
# List available cameras
python src/camera/list_cameras.py
```

### Testing GPT integration without a camera
```bash
# Use test image
python -c "from src.gpt import analyze_image; analyze_image('test_image.jpg')"
```
