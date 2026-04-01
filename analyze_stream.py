#!/usr/bin/env python3
"""
Stream Analyzer
Connects to a live video stream URL (like VDO.Ninja) via headless Chromium
and processes frames through our existing Gemini Vision + OCR deduplication pipeline.
"""

import cv2
import numpy as np
import time
import logging
import sys
import re
from urllib.parse import urlparse
from difflib import SequenceMatcher
from playwright.sync_api import sync_playwright

# Import our finely tuned visual & API logic
from analyze_video import TextDetector, GeminiAnalyzer

# Configure logging - only warnings and errors during runtime
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def normalize_question(text: str) -> str:
    """Normalize question text for comparison - strip numbers, whitespace, punctuation, OCR garbage."""
    # Remove common OCR garbage characters
    text = re.sub(r'[§™@#$%^&*|{}[\]<>~`]+', '', text)
    # Remove question numbers like "1.", "Q1", "Question 1", etc.
    text = re.sub(r'^(question\s*)?\d+[\.\)\:]?\s*', '', text.lower().strip())
    # Remove UI elements/labels
    text = re.sub(r'multiple choice item.*?select', '', text, flags=re.IGNORECASE)
    text = re.sub(r'previous|next|help|navigation', '', text, flags=re.IGNORECASE)
    # Remove extra whitespace and line breaks
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def extract_question_core(text: str) -> str:
    """Extract just the main question text, ignoring options and UI elements."""
    normalized = normalize_question(text)
    # Try to extract just the question line (usually ends with ?)
    match = re.search(r'what\s+is\s+\w+\??', normalized)
    if match:
        return match.group(0)
    match = re.search(r'which\s+\w+.*?\??', normalized)
    if match:
        return match.group(0)
    match = re.search(r'how\s+\w+.*?\??', normalized)
    if match:
        return match.group(0)
    # Return first 100 chars if no pattern match
    return normalized[:100]


def is_same_question(q1: str, q2: str, threshold: float = 0.70) -> bool:
    """Check if two questions are essentially the same using similarity ratio."""
    # First try core question extraction
    core1 = extract_question_core(q1)
    core2 = extract_question_core(q2)
    
    # Exact match on core question
    if core1 == core2 and len(core1) > 10:
        return True
    
    # Fuzzy match on core
    core_ratio = SequenceMatcher(None, core1, core2).ratio()
    if core_ratio >= 0.8:
        return True
    
    # Fallback to full normalized comparison
    norm_q1 = normalize_question(q1)
    norm_q2 = normalize_question(q2)
    
    if norm_q1 == norm_q2:
        return True
    
    ratio = SequenceMatcher(None, norm_q1, norm_q2).ratio()
    return ratio >= threshold


def extract_question_number(text: str) -> int:
    """
    Try to extract question number from OCR text.
    Looks for patterns like 'Question 1', 'Q1', '1.', '1)', etc.
    Returns the number if found, otherwise 0.
    """
    # Try to find question number patterns
    patterns = [
        r'question\s*(\d+)',           # Question 1, Question 5
        r'^\s*q\s*(\d+)',               # Q1, Q 5
        r'^\s*(\d+)\s*[\.\.\)]',       # 1. or 1)
        r'item\s*(\d+)',                # Item 1
        r'#\s*(\d+)',                   # #1
    ]
    
    text_lower = text.lower()
    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            return int(match.group(1))
    return 0


def find_cached_answer(question_text: str, answered_questions: dict) -> tuple:
    """
    Check if this question was already answered.
    Returns (question_number, answer) if found, otherwise (None, None).
    """
    for q_num, (cached_text, answer) in answered_questions.items():
        if is_same_question(question_text, cached_text):
            return q_num, answer
    return None, None


def analyze_with_question_number(analyzer, frame: np.ndarray, ocr_text: str, sequential_num: int) -> tuple:
    """
    Analyze the frame with Gemini, asking for both the question number (from image) and answer.
    Returns (question_number, answer).
    Uses sequential_num as fallback if Gemini can't read the number from image.
    """
    import google.generativeai as genai
    from analyze_video import FrameProcessor
    
    try:
        image = FrameProcessor.frame_to_image(frame)
        
        prompt = f"""You are an expert test-taking AI analyzing a multiple-choice question displayed on a screen.

I am providing you with:
1. An image of the screen showing the test question and options.
2. An OCR text attempt (often garbled/inaccurate).

IMPORTANT TASKS:
1. Look at the TOP RIGHT corner of the image - there should be a question number displayed (like "Question 5 of 20" or similar). Extract this number.
2. Read the actual question and options from the IMAGE (not OCR).
3. Determine the correct answer letter.

OCR text (use as hint only):
{ocr_text[:500]}

Respond in this EXACT format:
QUESTION_NUMBER: [number visible in image, or {sequential_num} if not visible]
ANSWER: [A, B, C, D, or E]"""

        response = analyzer.model.generate_content([image, prompt])
        return _parse_number_and_answer(response.text, sequential_num)
    
    except Exception as e:
        logger.error(f"Error in analyze_with_question_number: {e}")
        return sequential_num, "ERROR"


def _parse_number_and_answer(response_text: str, fallback_num: int) -> tuple:
    """Parse Gemini response to extract question number and answer."""
    q_num = fallback_num
    answer = "UNKNOWN"
    
    try:
        lines = response_text.split('\n')
        for line in lines:
            line_upper = line.upper().strip()
            
            # Extract question number
            if 'QUESTION_NUMBER:' in line_upper or 'QUESTION NUMBER:' in line_upper:
                parts = line.split(':')
                if len(parts) > 1:
                    num_str = ''.join(filter(str.isdigit, parts[1]))
                    if num_str:
                        q_num = int(num_str)
            
            # Extract answer
            if 'ANSWER:' in line_upper:
                parts = line.split(':')
                if len(parts) > 1:
                    ans = parts[1].strip().split()[0].upper() if parts[1].strip() else ""
                    if ans and ans[0] in ['A', 'B', 'C', 'D', 'E']:
                        answer = ans[0]
        
        # Fallback: look for standalone letter
        if answer == "UNKNOWN":
            for char in response_text.upper():
                if char in ['A', 'B', 'C', 'D', 'E']:
                    answer = char
                    break
                    
    except Exception as e:
        logger.warning(f"Error parsing response: {e}")
    
    return q_num, answer


def process_live_stream(url: str, check_interval: float = 3.0):
    """
    Connects to target URL in headless Playwright, extracts live video frames, 
    and checks for new questions using visual deduplication.
    Sequential forward-only processing - no caching.
    """
    print(f"Connecting to stream: {url}")
    
    # Initialize our highly-tuned logic processors
    detector = TextDetector()
    analyzer = GeminiAnalyzer()

    # VDO.Ninja links sometimes need specific query arguments to auto-play or avoid prompts
    parsed_url = urlparse(url)
    if "vdo.ninja" in parsed_url.netloc and "&autostart" not in url:
        url += "&autostart=1&muted=1"

    with sync_playwright() as p:
        # Launch Chromium with autoplay policies completely disabled so stream starts immediately
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--autoplay-policy=no-user-gesture-required",
                "--mute-audio"
            ]
        )
        
        page = browser.new_page()
        # Set a massive viewport so the stream renders nicely for OCR upscaling
        page.set_viewport_size({"width": 1920, "height": 1080})
        
        page.goto(url, wait_until="networkidle")
        
        # Give the stream a generous buffer to negotiate WebRTC connection
        print("Waiting for stream to connect...")
        time.sleep(10)
        
        print("Listening for questions... (Ctrl+C to stop)")
        print("\n=== ANSWERS ===")
        
        question_count = 0  # Sequential counter - always goes forward
        try:
            while True:
                # 1. Grab raw byte screenshot from the headless browser window
                screenshot_bytes = page.screenshot(type="jpeg", quality=90)
                
                # 2. Decode the raw bytes directly into an OpenCV numpy frame structure!
                nparr = np.frombuffer(screenshot_bytes, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if frame is None or frame.size == 0:
                    logger.warning("Empty frame returned from browser.")
                    time.sleep(check_interval)
                    continue

                # 3. Pass frame into our visual deduplicator
                is_new, detected_text_hint = detector.has_new_question(frame)
                
                if is_new:
                    # Always increment - forward only, no caching
                    question_count += 1
                    
                    # Analyze with Gemini - get both question number and answer
                    q_num, answer = analyze_with_question_number(analyzer, frame, detected_text_hint, question_count)
                    
                    # Output in clean format: "1 a"
                    print(f"{q_num} {answer.lower()}")
                    sys.stdout.flush()
                
                # Check stream again periodically 
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            print("\nStopped.")
        except Exception as e:
            print(f"\nError: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        target_url = sys.argv[1]
    else:
        # Default test URL if none provided
        target_url = "https://vdo.ninja/?view=m3c7SAH"
        
    process_live_stream(target_url, check_interval=3.0)