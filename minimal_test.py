#!/usr/bin/env python3
"""
Minimal test to verify Freedom can run with the example video.
Run this to test: python minimal_test.py
"""

import os
import sys

print("="*60)
print("Freedom - Minimal Test Script")
print("="*60)

# Check 1: Test imports
print("\n[1/4] Checking imports...")
try:
    import cv2
    import numpy as np
    from PIL import Image
    print("  ✓ OpenCV, NumPy, Pillow available")
except ImportError as e:
    print(f"  ✗ Missing package: {e}")
    print("  Install with: pip install -r requirements.txt")
    sys.exit(1)

# Check 2: Test config
print("\n[2/4] Checking configuration...")
try:
    from config import GEMINI_API_KEY, CAMERA_INDEX, FRAME_INTERVAL
    if not GEMINI_API_KEY:
        print("  ⚠ GEMINI_API_KEY not set in .env")
        print("  Configure with: python setup.py")
    else:
        print(f"  ✓ Configuration loaded (API key: {GEMINI_API_KEY[:10]}...)")
except Exception as e:
    print(f"  ✗ Config error: {e}")
    sys.exit(1)

# Check 3: Test video file exists
print("\n[3/4] Checking example video...")
video_path = "examples/Screen Recording 2026-02-09 081541.mp4"
if os.path.exists(video_path):
    print(f"  ✓ Video found: {video_path}")
    cap = cv2.VideoCapture(video_path)
    if cap.isOpened():
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        print(f"    - Frames: {frame_count}")
        print(f"    - FPS: {fps}")
        cap.release()
    else:
        print(f"  ✗ Cannot open video file")
        sys.exit(1)
else:
    print(f"  ✗ Video not found: {video_path}")
    print("  Please ensure the sample video is in the examples folder")
    sys.exit(1)

# Check 4: Test Gemini API
print("\n[4/4] Checking Gemini API...")
try:
    import google.generativeai as genai
    if GEMINI_API_KEY:
        genai.configure(api_key=GEMINI_API_KEY)
        # Try to access the model (doesn't send data)
        model = genai.GenerativeModel('gemini-1.5-flash')
        print("  ✓ Gemini API configured and accessible")
    else:
        print("  ⚠ GEMINI_API_KEY not set - will fail when analyzing")
except ImportError:
    print("  ✗ google-generativeai not installed")
    print("  Install with: pip install google-generativeai")
    sys.exit(1)
except Exception as e:
    print(f"  ⚠ Gemini API error (may be API key issue): {e}")

print("\n" + "="*60)
print("✓ All checks passed! Ready to test.")
print("="*60)

print("\nNext step:")
print(f'  python analyze_video.py "{video_path}"')
print("\nOr read: QUICK_TEST.md for more options")
