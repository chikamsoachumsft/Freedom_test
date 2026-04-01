#!/usr/bin/env python3
"""
Quick test script to verify Freedom installation and dependencies.
Run this before running main.py to ensure everything is set up correctly.
"""

import sys
import importlib
from pathlib import Path

def test_import(module_name: str, package_name: str = None) -> bool:
    """Test if a module can be imported."""
    try:
        importlib.import_module(module_name)
        print(f"✓ {package_name or module_name}")
        return True
    except ImportError as e:
        print(f"✗ {package_name or module_name}: {e}")
        return False

def test_env_file() -> bool:
    """Check if .env file exists."""
    env_path = Path('.env')
    if env_path.exists():
        print("✓ .env file found")
        return True
    else:
        print("✗ .env file not found. Create one from .env.example")
        return False

def test_config() -> bool:
    """Test if config can be loaded."""
    try:
        from config import GEMINI_API_KEY
        if GEMINI_API_KEY:
            print("✓ GEMINI_API_KEY configured")
            return True
        else:
            print("✗ GEMINI_API_KEY is empty. Set it in .env file")
            return False
    except Exception as e:
        print(f"✗ Error loading config: {e}")
        return False

def test_camera() -> bool:
    """Test camera availability."""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            cap.release()
            print("✓ Camera (index 0) is available")
            return True
        else:
            print("✗ Camera (index 0) not found. Try CAMERA_INDEX=1")
            return False
    except Exception as e:
        print(f"✗ Camera test failed: {e}")
        return False

def test_tesseract() -> bool:
    """Test Tesseract OCR availability."""
    try:
        import pytesseract
        pytesseract.pytesseract.get_tesseract_version()
        print("✓ Tesseract OCR is installed")
        return True
    except Exception as e:
        print(f"✗ Tesseract not available: {e}")
        print("  Install from: https://github.com/UB-Mannheim/tesseract/wiki (Windows)")
        print("  Or: brew install tesseract (macOS) / sudo apt-get install tesseract-ocr (Linux)")
        return False

def main():
    print("=" * 60)
    print("Freedom Installation Test")
    print("=" * 60)
    
    print("\nChecking Python dependencies...")
    deps = [
        ('cv2', 'OpenCV'),
        ('PIL', 'Pillow'),
        ('numpy', 'NumPy'),
        ('google.generativeai', 'Google Generative AI'),
        ('pytesseract', 'pytesseract'),
        ('dotenv', 'python-dotenv'),
    ]
    
    all_ok = True
    for module, name in deps:
        if not test_import(module, name):
            all_ok = False
    
    print("\nChecking configuration...")
    if not test_env_file():
        all_ok = False
    
    if not test_config():
        all_ok = False
    
    print("\nChecking hardware...")
    if not test_camera():
        all_ok = False
    
    if not test_tesseract():
        all_ok = False
    
    print("\n" + "=" * 60)
    if all_ok:
        print("✓ All checks passed! Ready to run: python main.py")
    else:
        print("✗ Some checks failed. See above for details.")
        sys.exit(1)
    print("=" * 60)

if __name__ == '__main__':
    main()
