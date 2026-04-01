import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# Camera Configuration
CAMERA_INDEX = int(os.getenv('CAMERA_INDEX', 0))
# nominal interval between OCR checks (seconds); adaptive motion override will usually be faster
FRAME_INTERVAL = float(os.getenv('FRAME_INTERVAL', 2))
# minimum time between OCR attempts regardless of motion (prevents overloading)
IMAGE_QUALITY = int(os.getenv('IMAGE_QUALITY', 85))

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

# Image Processing
MAX_FRAME_WIDTH = 1920
MAX_FRAME_HEIGHT = 1080

# OCR Configuration
OCR_CONFIDENCE_THRESHOLD = float(os.getenv('OCR_CONFIDENCE_THRESHOLD', 0.3))

# API Retry Configuration
MAX_RETRIES = 3
RETRY_BACKOFF_FACTOR = 1.5

# Question Cache Configuration
QUESTION_CACHE_SIZE = 100
