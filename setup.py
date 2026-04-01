#!/usr/bin/env python3
"""
Interactive setup wizard for configuring Freedom.
"""

import os
import sys
from pathlib import Path

def setup_env_file():
    """Create and configure .env file."""
    env_path = Path('.env')
    
    print("=" * 60)
    print("Freedom Configuration Setup")
    print("=" * 60)
    
    # Check if .env already exists
    if env_path.exists():
        print("\n.env file already exists!")
        response = input("Do you want to reconfigure it? (y/n): ").strip().lower()
        if response != 'y':
            print("Keeping existing .env file")
            return
    
    print("\nLet's configure Freedom...")
    
    # Get Gemini API key
    print("\n1. Google Gemini API Key")
    print("   Get your API key from: https://aistudio.google.com/app/apikey")
    gemini_key = input("   Enter your Gemini API key (or press Enter to skip): ").strip()
    
    if not gemini_key:
        print("   ⚠ Note: You can add GEMINI_API_KEY later in .env file")
        gemini_key = "your_gemini_api_key_here"
    
    # Get camera index
    print("\n2. Camera Configuration")
    print("   Default is 0 (primary camera)")
    camera_idx = input("   Camera index (default 0): ").strip() or "0"
    
    try:
        int(camera_idx)
    except ValueError:
        print("   Invalid input, using default: 0")
        camera_idx = "0"
    
    # Get frame interval
    print("\n3. Frame Analysis Interval")
    print("   Seconds between analyzing frames (lower = more frequent)")
    frame_interval = input("   Frame interval in seconds (default 2): ").strip() or "2"
    
    try:
        float(frame_interval)
    except ValueError:
        print("   Invalid input, using default: 2")
        frame_interval = "2"
    
    # Get image quality
    print("\n4. Image Quality")
    print("   JPEG quality 0-100 (higher = better quality but larger size)")
    img_quality = input("   Image quality (default 85): ").strip() or "85"
    
    try:
        quality = int(img_quality)
        if not (0 <= quality <= 100):
            print("   Invalid range, using default: 85")
            img_quality = "85"
    except ValueError:
        print("   Invalid input, using default: 85")
        img_quality = "85"
    
    # Get log level
    print("\n5. Logging Level")
    print("   Options: DEBUG, INFO, WARNING, ERROR")
    log_level = input("   Log level (default INFO): ").strip().upper() or "INFO"
    
    if log_level not in ['DEBUG', 'INFO', 'WARNING', 'ERROR']:
        print("   Invalid level, using default: INFO")
        log_level = "INFO"
    
    # Create .env content
    env_content = f"""# Freedom Configuration

# Google Gemini API Configuration
GEMINI_API_KEY={gemini_key}

# Camera Configuration
CAMERA_INDEX={camera_idx}
FRAME_INTERVAL={frame_interval}
IMAGE_QUALITY={img_quality}

# Logging Configuration
LOG_LEVEL={log_level}
DEBUG=False

# OCR Configuration
OCR_CONFIDENCE_THRESHOLD=0.3
"""
    
    # Write .env file
    with open(env_path, 'w') as f:
        f.write(env_content)
    
    print("\n" + "=" * 60)
    print("✓ Configuration saved to .env")
    print("=" * 60)
    print("\nConfiguration Summary:")
    print(f"  Gemini API Key: {'*' * 10} (hidden)")
    print(f"  Camera Index: {camera_idx}")
    print(f"  Frame Interval: {frame_interval}s")
    print(f"  Image Quality: {img_quality}")
    print(f"  Log Level: {log_level}")
    
    print("\nNext steps:")
    print("  1. Verify Tesseract OCR is installed")
    print("  2. Run: python test_setup.py (to verify installation)")
    print("  3. Run: python main.py (to start analyzing)")
    print("  Or: python analyze_video.py 'examples/Screen Recording 2026-02-09 081541.mp4'")

def main():
    try:
        setup_env_file()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
