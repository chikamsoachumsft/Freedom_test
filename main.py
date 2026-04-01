"""
Freedom - Real-time Webcam Test Question Analyzer

This module provides all functionality for analyzing test questions from
webcam streams using Gemini API.
"""

import cv2
import logging
import hashlib
import os
from typing import Optional, Iterator, Dict, Tuple
from collections import OrderedDict
import base64
import time
from io import BytesIO
from PIL import Image
import numpy as np
import google.generativeai as genai
import pytesseract

# Configure pytesseract path for Windows
os.environ['PATH'] = r'C:\Program Files\Tesseract-OCR' + os.pathsep + os.environ.get('PATH', '')
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
from config import (
    GEMINI_API_KEY,
    CAMERA_INDEX,
    FRAME_INTERVAL,
    IMAGE_QUALITY,
    LOG_LEVEL,
    DEBUG,
    MAX_FRAME_WIDTH,
    MAX_FRAME_HEIGHT,
    OCR_CONFIDENCE_THRESHOLD,
    MAX_RETRIES,
    RETRY_BACKOFF_FACTOR,
    QUESTION_CACHE_SIZE,
)

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CameraCapture:
    """Handles live webcam stream capture."""

    def __init__(self, camera_index: int = CAMERA_INDEX):
        self.camera_index = camera_index
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_open = False

    def initialize(self) -> bool:
        """Initialize camera connection."""
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                logger.error(f"Failed to open camera {self.camera_index}")
                return False
            self.is_open = True
            logger.info(f"Camera {self.camera_index} initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Error initializing camera: {e}")
            return False

    def get_frame(self) -> Optional[np.ndarray]:
        """Get a single frame from the camera."""
        if not self.is_open or self.cap is None:
            return None
        try:
            ret, frame = self.cap.read()
            if not ret:
                logger.warning("Failed to read frame from camera")
                return None
            return frame
        except Exception as e:
            logger.error(f"Error reading frame: {e}")
            return None

    def stream_frames(self) -> Iterator[np.ndarray]:
        """Stream frames from camera continuously."""
        if not self.is_open:
            logger.warning("Camera not initialized. Call initialize() first.")
            return

        while self.is_open:
            frame = self.get_frame()
            if frame is not None:
                yield frame

    def release(self):
        """Release camera resource."""
        if self.cap is not None:
            self.cap.release()
        self.is_open = False
        logger.info("Camera released")

    def __enter__(self):
        self.initialize()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()


class FrameProcessor:
    """Process and format frames for API consumption."""

    @staticmethod
    def resize_frame(frame: np.ndarray) -> np.ndarray:
        """Resize frame to fit API constraints."""
        height, width = frame.shape[:2]
        if width > MAX_FRAME_WIDTH or height > MAX_FRAME_HEIGHT:
            scale = min(MAX_FRAME_WIDTH / width, MAX_FRAME_HEIGHT / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            return cv2.resize(frame, (new_width, new_height))
        return frame

    @staticmethod
    def frame_to_base64(frame: np.ndarray) -> str:
        """Convert frame to base64 string."""
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, IMAGE_QUALITY])
        return base64.b64encode(buffer).decode('utf-8')

    @staticmethod
    def frame_to_image(frame: np.ndarray) -> Image.Image:
        """Convert OpenCV frame to PIL Image."""
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return Image.fromarray(frame_rgb)


class TextDetector:
    """Detect and extract text from frames."""

    def __init__(self):
        self.last_detected_text = ""
        self.seen_question_images = []  # Image-based deduplication

    def extract_text(self, frame: np.ndarray) -> str:
        """Extract text from frame using pytesseract, ignoring top UI nav noise."""
        try:
            # Crop the top 12% to remove noise like browser tabs and URL bars
            h, w = frame.shape[:2]
            crop_start_y = int(h * 0.12)
            cropped_frame = frame[crop_start_y:h, 0:w]
            
            frame_rgb = cv2.cvtColor(cropped_frame, cv2.COLOR_BGR2RGB)
            # Upscale small frames for better OCR accuracy on answer options
            h_c, w_c = frame_rgb.shape[:2]
            if w_c < 1920:
                scale = 1920 / w_c
                frame_rgb = cv2.resize(frame_rgb, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
            # Use pytesseract with page segmentation mode 6 (block of text)
            custom_config = r'--oem 3 --psm 6'
            text = pytesseract.image_to_string(frame_rgb, config=custom_config)
            return text.strip()
        except Exception as e:
            logger.warning(f"Error extracting text: {e}")
            return ""

    def _is_valid_question(self, text: str) -> bool:
        """Filter out OCR noise — only accept text that looks like a real question."""
        if not text or len(text) < 15:
            return False
        ascii_chars = sum(1 for c in text if c.isascii() and (c.isalnum() or c in ' .,?!:;\'"-()@'))
        ratio = ascii_chars / len(text) if text else 0
        if ratio < 0.4:
            return False
        return True

    def has_new_question(self, frame: np.ndarray) -> Tuple[bool, str]:
        """Detect if frame contains a new question using visual image-based matching."""
        # 1. Grab the center mass of the screen to avoid top-nav and bottom-nav variations
        h, w = frame.shape[:2]
        center_crop = frame[int(h*0.25):int(h*0.75), int(w*0.1):int(w*0.9)]
        
        # 2. Convert to grayscale and blur heavily to eliminate video compression artifacts 
        # and minor mouse hovering effects.
        gray = cv2.cvtColor(center_crop, cv2.COLOR_BGR2GRAY)
        current_img_sig = cv2.GaussianBlur(gray, (15, 15), 0)
        
        # 3. Compare with previously seen question frames (Visual Exact Match)
        is_new = True
        for prev_img in reversed(self.seen_question_images):
            if current_img_sig.shape == prev_img.shape:
                # Calculate absolute pixel difference between the images
                diff = cv2.absdiff(current_img_sig, prev_img)
                
                # Count how many pixels have a significant change (ignoring slight encoding noise)
                changed_pixels = np.sum(diff > 25)
                
                # If fewer than 1000 pixels changed significantly, the text hasn't changed.
                # (1000 pixels is about a few words of text difference)
                if changed_pixels < 1000:
                    is_new = False
                    break
        
        # If it matches an old image perfectly, don't run OCR or API
        if not is_new:
            return False, self.last_detected_text
            
        # It's a genuinely new question visually! Extract the text for the API hint
        current_text = self.extract_text(frame)
        
        # Filter out literal loading screens or completely empty frames
        if not current_text or not self._is_valid_question(current_text):
            return False, ""
            
        logger.info(f"New question visually detected! Proceeding to answer.")
        
        # Save signature image
        self.seen_question_images.append(current_img_sig)
        if len(self.seen_question_images) > 10:
            self.seen_question_images.pop(0)  # Keep memory footprint small
            
        self.last_detected_text = current_text
        return True, current_text

class QuestionCache:
    """Cache previously analyzed questions to avoid duplicate API calls."""

    def __init__(self, max_size: int = QUESTION_CACHE_SIZE):
        self.cache: OrderedDict[str, str] = OrderedDict()
        self.max_size = max_size

    def _get_question_hash(self, question: str) -> str:
        """Generate hash of question for efficient caching."""
        return hashlib.md5(question.encode()).hexdigest()

    def get(self, question: str) -> Optional[str]:
        """Get cached answer for question, if available."""
        hash_key = self._get_question_hash(question)
        return self.cache.get(hash_key)

    def set(self, question: str, answer: str):
        """Cache answer for question."""
        hash_key = self._get_question_hash(question)
        self.cache[hash_key] = answer
        
        # Keep cache size bounded
        if len(self.cache) > self.max_size:
            self.cache.popitem(last=False)

    def clear(self):
        """Clear cache."""
        self.cache.clear()


class GeminiAnalyzer:
    """Analyze frames using Google Gemini API."""

    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not set in environment variables")
        
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        logger.info("Gemini analyzer initialized")

    def analyze_question(self, frame: np.ndarray, question_text: str) -> str:
        """Analyze question frame and return predicted answer (A-E)."""
        try:
            # Convert frame to PIL Image
            image = FrameProcessor.frame_to_image(frame)

            prompt = f"""You are an expert test-taking AI analyzing a multiple-choice question displayed on a screen.

I am providing you with two inputs:
1. An image of the screen showing the test question and options.
2. An attempt at extracting the text via OCR (Optical Character Recognition).

IMPORTANT: The OCR text is often inaccurate, garbled, or missing parts of the options due to screen formatting. Use the OCR text merely as a hint, but heavily rely on the VISUAL IMAGE of the screen to read the exact question and all the multiple-choice options. Fill in any gaps from the OCR text by carefully reading the raw image.

Detected OCR text attempt:
{question_text}

Instructions:
1. Review the Image to see the true question and all available options.
2. Determine the objectively correct answer from the visible options. 
3. Respond with ONLY the single correct answer letter (e.g., A, B, C, D, or E) corresponding to the correct option, followed by a brief explanation.

Format:
ANSWER: [letter]
Explanation: [brief explanation]"""
Format: ANSWER: [letter]
Explanation: [brief explanation]"""

            response = self.model.generate_content([image, prompt])
            return self._parse_response(response.text)
        
        except Exception as e:
            logger.error(f"Error analyzing question with Gemini: {e}")
            return "ERROR"

    def _parse_response(self, response_text: str) -> str:
        """Parse Gemini response to extract answer letter."""
        try:
            lines = response_text.split('\n')
            for line in lines:
                if 'ANSWER:' in line:
                    # Extract the letter
                    parts = line.split('ANSWER:')
                    if len(parts) > 1:
                        answer = parts[1].strip().split()[0].upper()
                        if answer in ['A', 'B', 'C', 'D', 'E']:
                            return answer
            
            # Fallback: look for any single letter A-E in response
            for char in response_text.upper():
                if char in ['A', 'B', 'C', 'D', 'E']:
                    return char
            
            return "UNKNOWN"
        except Exception as e:
            logger.warning(f"Error parsing Gemini response: {e}")
            return "PARSE_ERROR"


class WebcamAnalyzerApp:
    """Main application orchestrating webcam analysis."""

    def __init__(self):
        self.camera = CameraCapture(CAMERA_INDEX)
        self.text_detector = TextDetector()
        self.question_cache = QuestionCache()
        self.analyzer = GeminiAnalyzer()
        self.frame_count = 0
        self.questions_analyzed = 0

    def run(self, duration: Optional[int] = None):
        """Run the analyzer."""
        if not self.camera.initialize():
            logger.error("Failed to initialize camera")
            return

        logger.info("Starting webcam analysis... Press Ctrl+C to stop.")
        
        try:
            start_time = time.time()
            last_frame_time = 0
            
            for frame in self.camera.stream_frames():
                current_time = time.time()
                self.frame_count += 1
                
                # Check duration limit
                if duration and (current_time - start_time) > duration:
                    logger.info(f"Duration limit reached ({duration}s)")
                    break
                
                # Frame interval throttling
                if (current_time - last_frame_time) < FRAME_INTERVAL:
                    continue
                
                last_frame_time = current_time
                
                # Resize frame for processing
                frame = FrameProcessor.resize_frame(frame)
                
                # Check for new question
                is_new, question_text = self.text_detector.has_new_question(frame)
                
                if is_new and question_text:
                    logger.info(f"\n{'='*60}")
                    logger.info(f"New question detected!")
                    logger.info(f"Question text: {question_text}")
                    
                    # Check cache first
                    cached_answer = self.question_cache.get(question_text)
                    
                    if cached_answer:
                        logger.info(f"[CACHED] Answer: {cached_answer}")
                    else:
                        # Analyze with Gemini
                        logger.info("Analyzing with Gemini...")
                        answer = self.analyzer.analyze_question(frame, question_text)
                        logger.info(f"Gemini Answer: {answer}")
                        
                        # Cache the result
                        if answer not in ["ERROR", "UNKNOWN", "PARSE_ERROR"]:
                            self.question_cache.set(question_text, answer)
                    
                    self.questions_analyzed += 1
                    logger.info(f"{'='*60}\n")
        
        except KeyboardInterrupt:
            logger.info("\nAnalysis stopped by user")
        
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        
        finally:
            self.camera.release()
            logger.info(f"\nAnalysis complete!")
            logger.info(f"Frames processed: {self.frame_count}")
            logger.info(f"Questions analyzed: {self.questions_analyzed}")


def main():
    """Entry point."""
    app = WebcamAnalyzerApp()
    app.run()


if __name__ == '__main__':
    main()
