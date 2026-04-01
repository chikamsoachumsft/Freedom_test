#!/usr/bin/env python3
"""
Test script to analyze a video file instead of live webcam.
Useful for testing with the provided sample recording.
"""

import cv2
import logging
import hashlib
import os
from typing import Optional, Tuple
from collections import OrderedDict
import base64
import time
from PIL import Image
import numpy as np
import google.generativeai as genai
import pytesseract

# Configure pytesseract path for Windows
os.environ['PATH'] = r'C:\Program Files\Tesseract-OCR' + os.pathsep + os.environ.get('PATH', '')
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
from config import (
    GEMINI_API_KEY,
    FRAME_INTERVAL,
    IMAGE_QUALITY,
    LOG_LEVEL,
    DEBUG,
    MAX_FRAME_WIDTH,
    MAX_FRAME_HEIGHT,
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
    def frame_to_image(frame: np.ndarray) -> Image.Image:
        """Convert OpenCV frame to PIL Image."""
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return Image.fromarray(frame_rgb)


class TextDetector:
    """Detect and extract text from frames."""

    def __init__(self):
        self.last_detected_text = ""
        self.seen_question_numbers = set()  # Track seen "Question X of Y" numbers
        self.seen_question_texts = []  # Fallback: track seen question texts

    def extract_text(self, frame: np.ndarray) -> str:
        """Extract text from frame using pytesseract."""
        try:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            # Upscale small frames for better OCR accuracy on answer options
            h, w = frame_rgb.shape[:2]
            if w < 1920:
                scale = 1920 / w
                frame_rgb = cv2.resize(frame_rgb, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
            # Use pytesseract with page segmentation mode 6 (block of text)
            custom_config = r'--oem 3 --psm 6'
            text = pytesseract.image_to_string(frame_rgb, config=custom_config)
            return text.strip()
        except Exception as e:
            logger.warning(f"Error extracting text: {e}")
            return ""

    def _extract_question_number(self, text: str) -> Optional[int]:
        """Extract 'Question X of Y' number from OCR text."""
        import re
        # Look for "Question X of Y" pattern (OCR may garble slightly)
        match = re.search(r'[Qq]uestion\s+(\d+)\s+of\s+\d+', text)
        if match:
            return int(match.group(1))
        return None

    def _extract_question_line(self, text: str) -> str:
        """Extract just the main question line(s) from OCR text for comparison."""
        lines = text.split('\n')
        question_lines = []
        for line in lines:
            line_clean = line.strip()
            if not line_clean or len(line_clean) < 10:
                continue
            if '?' in line_clean:
                question_lines.append(line_clean)
                continue
            line_lower = line_clean.lower()
            if any(line_lower.startswith(w) for w in ['what ', 'how ', 'which ',
                    'why ', 'when ', 'where ', 'who ', 'does ', 'do you ', 'can ']):
                question_lines.append(line_clean)
        return ' '.join(question_lines) if question_lines else ""

    def _is_valid_question(self, text: str) -> bool:
        """Filter out OCR noise — only accept text that looks like a real question."""
        if not text or len(text) < 15:
            return False
        ascii_chars = sum(1 for c in text if c.isascii() and (c.isalnum() or c in ' .,?!:;\'"-()@'))
        ratio = ascii_chars / len(text) if text else 0
        if ratio < 0.4:
            return False
        return True

    def _text_similarity(self, a: str, b: str) -> float:
        """Word-level Jaccard similarity using only question lines."""
        if not a or not b:
            return 0.0
        a_q = self._extract_question_line(a)
        b_q = self._extract_question_line(b)
        if not a_q:
            a_q = a
        if not b_q:
            b_q = b
        a_clean = ''.join(c.lower() for c in a_q if c.isalnum() or c == ' ')
        b_clean = ''.join(c.lower() for c in b_q if c.isalnum() or c == ' ')
        if not a_clean or not b_clean:
            return 0.0
        a_words = set(a_clean.split())
        b_words = set(b_clean.split())
        if not a_words or not b_words:
            return 0.0
        intersection = a_words & b_words
        union = a_words | b_words
        return len(intersection) / len(union)

    def has_new_question(self, frame: np.ndarray) -> Tuple[bool, str]:
        """Detect if frame contains a new question."""
        current_text = self.extract_text(frame)
        
        if not current_text:
            return False, ""
        
        # Filter out OCR noise
        if not self._is_valid_question(current_text):
            return False, ""
        
        # Primary dedup: use "Question X of Y" number if available
        q_num = self._extract_question_number(current_text)
        if q_num is not None:
            if q_num in self.seen_question_numbers:
                return False, current_text
            self.seen_question_numbers.add(q_num)
            self.last_detected_text = current_text
            return True, current_text
        
        # Fallback dedup: text similarity for frames without question numbers
        for prev_text in self.seen_question_texts:
            similarity = self._text_similarity(current_text, prev_text)
            if similarity > 0.5:
                return False, current_text
        
        # It's a new question
        self.seen_question_texts.append(current_text)
        self.last_detected_text = current_text
        return True, current_text


class QuestionCache:
    """Cache previously analyzed questions."""

    def __init__(self, max_size: int = QUESTION_CACHE_SIZE):
        self.cache: OrderedDict[str, str] = OrderedDict()
        self.max_size = max_size

    def _get_question_hash(self, question: str) -> str:
        """Generate hash of question."""
        return hashlib.md5(question.encode()).hexdigest()

    def get(self, question: str) -> Optional[str]:
        """Get cached answer."""
        hash_key = self._get_question_hash(question)
        return self.cache.get(hash_key)

    def set(self, question: str, answer: str):
        """Cache answer for question."""
        hash_key = self._get_question_hash(question)
        self.cache[hash_key] = answer
        
        if len(self.cache) > self.max_size:
            self.cache.popitem(last=False)


class GeminiAnalyzer:
    """Analyze frames using Google Gemini API."""

    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY not set in environment variables")
        
        genai.configure(api_key=GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        logger.info("Gemini analyzer initialized")

    def analyze_question(self, frame: np.ndarray, question_text: str) -> str:
        """Analyze question and return predicted answer (A-E)."""
        try:
            image = FrameProcessor.frame_to_image(frame)
            
            prompt = f"""You are analyzing a test question displayed on a screen.
            
Detected question text:
{question_text}

Based on the image shown and the question text provided, analyze the test question carefully.
Determine the correct answer from options A, B, C, D, or E.

Respond with ONLY the answer letter (A, B, C, D, or E) followed by a brief explanation.
Format: ANSWER: [letter]
Explanation: [brief explanation]"""

            response = self.model.generate_content([image, prompt])
            return self._parse_response(response.text)
        
        except Exception as e:
            logger.error(f"Error analyzing with Gemini: {e}")
            return "ERROR"

    def _parse_response(self, response_text: str) -> str:
        """Parse Gemini response to extract answer letter."""
        try:
            lines = response_text.split('\n')
            for line in lines:
                if 'ANSWER:' in line:
                    parts = line.split('ANSWER:')
                    if len(parts) > 1:
                        answer = parts[1].strip().split()[0].upper()
                        if answer in ['A', 'B', 'C', 'D', 'E']:
                            return answer
            
            for char in response_text.upper():
                if char in ['A', 'B', 'C', 'D', 'E']:
                    return char
            
            return "UNKNOWN"
        except Exception as e:
            logger.warning(f"Error parsing response: {e}")
            return "PARSE_ERROR"


class VideoAnalyzerApp:
    """Analyze test questions from video file."""

    def __init__(self, video_path: str):
        self.video_path = video_path
        self.cap: Optional[cv2.VideoCapture] = None
        self.text_detector = TextDetector()
        self.question_cache = QuestionCache()
        self.analyzer = GeminiAnalyzer()
        self.frame_count = 0
        self.questions_analyzed = 0

    def run(self):
        """Run the analyzer on video file."""
        try:
            self.cap = cv2.VideoCapture(self.video_path)
            if not self.cap.isOpened():
                logger.error(f"Failed to open video: {self.video_path}")
                return

            logger.info(f"Analyzing video: {self.video_path}")
            logger.info(f"Press Ctrl+C to stop")
            
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            frame_skip = max(1, int(fps * FRAME_INTERVAL))
            
            logger.info(f"Video FPS: {fps}, Frame skip: {frame_skip}")
            
            frame_idx = 0
            
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    logger.info("End of video reached")
                    break
                
                # Skip frames based on interval
                if frame_idx % frame_skip != 0:
                    frame_idx += 1
                    continue
                
                self.frame_count += 1
                frame_idx += 1
                
                # Resize and process
                frame = FrameProcessor.resize_frame(frame)
                
                # Check for new question
                is_new, question_text = self.text_detector.has_new_question(frame)
                
                if is_new and question_text:
                    logger.info(f"\n{'='*60}")
                    logger.info(f"Frame {self.frame_count}: New question detected!")
                    logger.info(f"Question: {question_text[:500]}")
                    
                    # Check cache
                    cached_answer = self.question_cache.get(question_text)
                    
                    if cached_answer:
                        logger.info(f"[CACHED] Answer: {cached_answer}")
                    else:
                        logger.info("Analyzing with Gemini...")
                        answer = self.analyzer.analyze_question(frame, question_text)
                        logger.info(f"Gemini Answer: {answer}")
                        
                        if answer not in ["ERROR", "UNKNOWN", "PARSE_ERROR"]:
                            self.question_cache.set(question_text, answer)
                    
                    self.questions_analyzed += 1
                    logger.info(f"{'='*60}\n")
        
        except KeyboardInterrupt:
            logger.info("\nAnalysis stopped by user")
        except Exception as e:
            logger.error(f"Error: {e}")
        finally:
            if self.cap:
                self.cap.release()
            logger.info(f"\nAnalysis complete!")
            logger.info(f"Frames processed: {self.frame_count}")
            logger.info(f"Questions analyzed: {self.questions_analyzed}")


def main():
    """Entry point."""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python analyze_video.py <video_file>")
        print("\nExample: python analyze_video.py 'examples/Screen Recording 2026-02-09 081541.mp4'")
        sys.exit(1)
    
    video_path = sys.argv[1]
    app = VideoAnalyzerApp(video_path)
    app.run()


if __name__ == '__main__':
    main()
