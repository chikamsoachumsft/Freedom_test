#!/usr/bin/env python3
"""
Web App for Stream Answer Display
Shows answers with color-coded display:
A = Black, B = Blue, C = Green, D = Red, E = Yellow
"""

import cv2
import numpy as np
import time
import threading
import sys
import re
import os
import pytesseract
from datetime import datetime
from urllib.parse import urlparse
from flask import Flask, render_template_string, jsonify
from playwright.sync_api import sync_playwright

LOG_FILE = os.path.join(os.path.dirname(__file__), 'answer_log.txt')

# Import our logic
from analyze_video import TextDetector, GeminiAnalyzer, FrameProcessor

app = Flask(__name__)

# Global state
latest_answer = {'num': None, 'answer': '?'}
current_status = "Not started"
lock = threading.Lock()

# Color mapping
COLORS = {
    'A': '#000000',  # Black
    'B': '#0066FF',  # Blue
    'C': '#00AA00',  # Green
    'D': '#FF0000',  # Red
    'E': '#FFD700',  # Yellow/Gold
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Live Answer Color</title>
    <style>
        html, body {
            width: 100%;
            height: 100%;
            margin: 0;
            padding: 0;
            background: #1d2238;
            overflow: hidden;
        }

        body {
            display: flex;
            font-family: 'Segoe UI', Arial, sans-serif;
        }

        .answer-panel {
            flex: 1;
            display: grid;
            place-items: center;
        }

        .answer-label {
            font-size: min(20vw, 220px);
            font-weight: 800;
            line-height: 1;
            color: #ffffff;
            user-select: none;
        }

        /* When multiple panels, shrink font */
        .multi .answer-label {
            font-size: min(14vw, 180px);
        }
    </style>
</head>
<body>
    <div class="answer-panel" id="panel0">
        <div class="answer-label" id="label0">?</div>
    </div>

    <script>
        let lastAnswer = null;
        let lastUpdateTime = Date.now();

        function getColor(letter) {
            const colors = {
                'A': '#000000',
                'B': '#0066FF',
                'C': '#00AA00',
                'D': '#FF0000',
                'E': '#FFD700'
            };
            return colors[letter] || '#1d2238';
        }

        function getTextColor(letter) {
            return (letter === 'E' || letter === 'A') ? '#FFFFFF' : '#FFFFFF';
        }

        function renderPanels(letters) {
            const body = document.body;
            body.innerHTML = '';
            body.classList.toggle('multi', letters.length > 1);

            letters.forEach((letter, i) => {
                const panel = document.createElement('div');
                panel.className = 'answer-panel';
                panel.style.background = getColor(letter);

                const label = document.createElement('div');
                label.className = 'answer-label';
                label.textContent = letter;
                label.style.color = getTextColor(letter);

                panel.appendChild(label);
                body.appendChild(panel);
            });
        }

        function updateAnswers() {
            fetch('/api/answers')
                .then(r => r.json())
                .then(data => {
                    const raw = (data.latest.answer || '?').toUpperCase();
                    if (raw === lastAnswer) {
                        return;
                    }
                    lastAnswer = raw;
                    lastUpdateTime = Date.now();

                    const letters = raw.split(',').map(s => s.trim()).filter(Boolean);
                    renderPanels(letters);
                })
                .catch(() => {});
        }

        // Check for blocked screen every 500ms
        setInterval(() => {
            if (Date.now() - lastUpdateTime > 3000) {
                renderPanels([]);
                document.body.style.background = '#000000';
            }
        }, 500);

        // Poll for answers every 300ms
        setInterval(updateAnswers, 300);
        updateAnswers();
    </script>
</body>
</html>
"""


@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/api/answers')
def api_answers():
    with lock:
        return jsonify({
            'status': current_status,
            'latest': latest_answer.copy()
        })


@app.route('/api/log')
def api_log():
    """View all logged questions and answers."""
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            lines = f.readlines()
        return '<pre>' + ''.join(lines) + '</pre>'
    return '<pre>No answers logged yet.</pre>'


@app.route('/api/test/<answer>')
def test_answer(answer):
    """Test endpoint: /api/test/A or /api/test/A,C,E"""
    global latest_answer, current_status
    with lock:
        latest_answer = {'num': 0, 'answer': answer.upper()}
        current_status = f"TEST -> {answer.upper()}"
    return jsonify({'ok': True, 'answer': answer.upper()})


def extract_top_right_question_number(frame: np.ndarray):
    """Fast OCR from top-right HUD, returning first question number if found."""
    try:
        h, w = frame.shape[:2]
        roi = frame[int(h * 0.02):int(h * 0.25), int(w * 0.60):w]
        if roi.size == 0:
            return None

        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        text = pytesseract.image_to_string(
            thresh,
            config=r'--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789QqUuEeSsTtIiOoNnFf/ '
        )

        # Prefer explicit "Question X of Y" or "X/Y", then fallback to first number.
        match = re.search(r'question\s*(\d+)\s*(?:of\s*\d+)?', text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))

        match = re.search(r'\b(\d{1,3})\s*(?:of|/)\s*\d{1,3}\b', text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))

        match = re.search(r'\b(\d{1,3})\b', text)
        if match:
            return int(match.group(1))
    except Exception:
        pass
    return None


def analyze_with_question_number(analyzer, frame: np.ndarray, ocr_text: str, sequential_num: int) -> tuple:
    """Analyze frame with Gemini, get question number and answer."""
    try:
        # Smaller frame improves request latency while preserving enough detail.
        h, w = frame.shape[:2]
        if w > 1280:
            scale = 1280.0 / w
            frame = cv2.resize(frame, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)

        image = FrameProcessor.frame_to_image(frame)
        
        prompt = f"""Look at the image. Is there a multiple-choice question visible?

If there is NO multiple-choice question (e.g. blank screen, loading, menu, results, or any non-question content), respond ONLY with:
ANSWER: NONE

If there IS a multiple-choice question:
1. Read the question number from the TOP RIGHT (for example "25 of 30" means question 25).
2. Read the full question text.
3. Determine the correct answer(s). Some questions say "select all that apply", "choose two", "choose three", etc. — if so, provide ALL correct answer letters.

OCR text (use as hint only):
{ocr_text[:180]}

Respond in this EXACT format:
QUESTION_NUMBER: [number visible in image, or {sequential_num} if not visible]
QUESTION_TEXT: [the full question text as shown on screen]
ANSWER: [one or more letters separated by commas, e.g. A or A,C or B,D,E — or NONE if no question]"""

        response = analyzer.client.models.generate_content(
            model=analyzer.model_name,
            contents=[image, prompt],
        )
        print(f"Gemini raw: {response.text.strip()}")
        return parse_response(response.text, sequential_num)
    
    except Exception as e:
        print(f"Error: {e}")
        return sequential_num, "ERROR", ""


def parse_response(response_text: str, fallback_num: int) -> tuple:
    """Parse Gemini response to extract question number, question text, and answer(s)."""
    q_num = fallback_num
    q_text = ""
    answers = []
    
    try:
        for line in response_text.split('\n'):
            line_upper = line.upper().strip()
            
            if 'QUESTION_NUMBER:' in line_upper or 'QUESTION NUMBER:' in line_upper:
                parts = line.split(':')
                if len(parts) > 1:
                    match = re.search(r'\b(\d{1,3})\b', parts[1])
                    if match:
                        q_num = int(match.group(1))
            
            if 'QUESTION_TEXT:' in line_upper or 'QUESTION TEXT:' in line_upper:
                parts = line.split(':', 1)
                if len(parts) > 1:
                    q_text = parts[1].strip()
            
            if 'ANSWER:' in line_upper and 'QUESTION' not in line_upper:
                parts = line.split(':')
                if len(parts) > 1:
                    raw = parts[1].strip().upper()
                    if raw == 'NONE' or raw.startswith('NONE'):
                        return q_num, 'NONE', q_text
                    for ch in raw:
                        if ch in ['A', 'B', 'C', 'D', 'E'] and ch not in answers:
                            answers.append(ch)
        
        if not answers:
            if 'NONE' in response_text.upper():
                return q_num, 'NONE', q_text
            for char in response_text.upper():
                if char in ['A', 'B', 'C', 'D', 'E']:
                    answers.append(char)
                    break
                    
    except Exception as e:
        print(f"Parse error: {e}")
    
    answer_str = ','.join(answers) if answers else '?'
    return q_num, answer_str, q_text


def stream_analyzer(url: str):
    """Background thread to analyze stream."""
    global current_status, latest_answer
    
    with lock:
        current_status = "Connecting to stream..."
    
    detector = TextDetector()
    analyzer = GeminiAnalyzer()

    parsed_url = urlparse(url)
    if "vdo.ninja" in parsed_url.netloc and "&autostart" not in url:
        url += "&autostart=1&muted=1"

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--autoplay-policy=no-user-gesture-required", "--mute-audio"]
        )
        
        page = browser.new_page()
        page.set_viewport_size({"width": 1920, "height": 1080})
        page.goto(url, wait_until="networkidle")
        
        with lock:
            current_status = "Waiting for stream..."
        time.sleep(10)
        
        with lock:
            current_status = "Listening for questions..."
        
        question_count = 0
        last_processed_num = None
        answered_questions = {}  # q_num -> answer, lock in first answer
        try:
            while True:
                screenshot_bytes = page.screenshot(type="jpeg", quality=80)
                nparr = np.frombuffer(screenshot_bytes, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if frame is None or frame.size == 0:
                    time.sleep(1)
                    continue

                # Fast path: read question number from top-right first.
                detected_num = extract_top_right_question_number(frame)

                should_analyze = False
                target_num = None
                detected_text = ""

                if detected_num is not None:
                    target_num = detected_num
                    if target_num != last_processed_num:
                        should_analyze = True
                        print(f"[OCR] Detected question number: {detected_num}")
                else:
                    # Fallback when top-right OCR fails.
                    is_new, detected_text = detector.has_new_question(frame)
                    if is_new:
                        question_count += 1
                        target_num = question_count
                        should_analyze = True
                        print(f"[FALLBACK] New visual detected, text: {detected_text[:100]}")

                if should_analyze and target_num is not None:
                    # If we already answered this question, reuse the locked answer
                    if target_num in answered_questions:
                        cached = answered_questions[target_num]
                        with lock:
                            latest_answer = {'num': target_num, 'answer': cached['answer']}
                            current_status = f"Q{target_num} -> {cached['answer']} (cached)"
                        last_processed_num = target_num
                        time.sleep(1)
                        continue

                    q_num, answer, q_text = analyze_with_question_number(analyzer, frame, detected_text, target_num)
                    
                    if answer == 'NONE':
                        # No question on screen — skip
                        print("No question detected, skipping")
                    elif answer == 'ERROR':
                        print(f"Error for Q{q_num}, will retry")
                    else:
                        last_processed_num = q_num
                        question_count = max(question_count, q_num)
                        answered_questions[q_num] = {'answer': answer, 'q_text': q_text}

                        with lock:
                            latest_answer = {'num': q_num, 'answer': answer}
                            current_status = f"Q{q_num} -> {answer}"

                        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        log_line = f"{timestamp} | Q{q_num} | {answer} | {q_text}"
                        print(log_line)
                        with open(LOG_FILE, 'a') as f:
                            f.write(log_line + '\n')

                time.sleep(1)
                
        except Exception as e:
            with lock:
                current_status = f"Error: {e}"
        finally:
            browser.close()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        stream_url = sys.argv[1]
    else:
        default_url = "https://vdo.ninja/?view=m3c7SAH"
        user_url = input(f"Enter livestream URL (or press Enter for default: {default_url}): ").strip()
        stream_url = user_url if user_url else default_url
    
    # Start stream analyzer in background thread
    thread = threading.Thread(target=stream_analyzer, args=(stream_url,), daemon=True)
    thread.start()
    
    print("Starting web server at http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
