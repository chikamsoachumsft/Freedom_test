# Testing Guide - Step by Step

## Quick Testing Checklist

### Step 1: Verify Dependencies
```bash
python test_setup.py
```

### Step 2: Configure Environment
```bash
python setup.py
# Or: cp .env.example .env && edit .env to add GEMINI_API_KEY
```

### Step 3: Test with Example Video
```bash
python analyze_video.py "examples/Screen Recording 2026-02-09 081541.mp4"
```

### Step 4: Test with Live Webcam (Optional)
```bash
python main.py
```

---

## Expected Test Results

When testing with the video, you should see:

```
Analyzing video: examples/Screen Recording 2026-02-09 081541.mp4
Video FPS: 30.0, Frame skip: 60

Frame 1: New question detected!
Question: [text extracted from video]
Analyzing with Gemini...
Gemini Answer: [A/B/C/D/E]

...more questions detected...

Analysis complete!
Frames processed: [number]
Questions analyzed: [number]
```

---

## Troubleshooting

See TESTING.md for detailed troubleshooting.
