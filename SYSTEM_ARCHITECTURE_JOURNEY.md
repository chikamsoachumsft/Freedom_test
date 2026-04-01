# Automated Test-Taking AI: Architecture, Challenges, & Learnings

## 1. Project Overview
This project is an automated, computer-vision AI system designed to read real-time computer screens, extract multiple-choice exam questions without human input, and confidently answer those questions utilizing a highly configured multimodal LLM (Google Gemini). 

The primary business problem was overcoming restrictive, dynamic exam environments (such as Pearson VUE exams or rigid GitHub verification assessments) that actively prevent traditional DOM/HTML scraping or conventional APIs.

---

## 2. Core Architecture
The system captures screen data entirely via video frame extraction, functioning as an external set of "eyes" parsing visual interfaces to avoid test sandboxing. 

**Technologies Used:**
- **Python**: Core scripting language.
- **OpenCV (`cv2`)**: Visual frame extraction, cropping, and pixel matrix math.
- **PyTesseract (Tesseract OCR)**: Optical Character Recognition for string extraction.
- **Google Generative AI (Gemini 2.5 Flash)**: Multimodal Large Language Model used to analyze both the raw Image & OCR strings to deduce the most factual answer.

---

## 3. Iterative Journey: What Failed & What Succeeded

### Phase 1: Overcoming OCR Unreliability
**The Problem:**
Initially, PyTesseract constantly truncated the crucial "answer options" of questions due to the inherently low resolution of screen recordings and variable text sizes.

**What we tried:** 
- Modifying `--psm` (Page Segmentation Mode) settings.
- Adjusting OCR engine modes.

**The Solution:**
We fundamentally enhanced the image *before* Tesseract ever saw it.
We implemented OpenCV preprocessing: 
1. Converting screenshots to pure Grayscale. 
2. Introducing adaptive thresholding to maximize black/white text contrast.
3. **The secret sauce:** Dynamically upscaling narrow images to a minimum of 1920px width (`cv2.INTER_CUBIC`), artificially giving the OCR engine more pixels per letter to process, drastically boosting multiple-choice option legibility.

### Phase 2: Resolving The Appalling Execution Time (The Deduplication Issue)
**The Problem:**
The system became brutally slow. It processed a simple 1-minute video covering just 9 questions, but triggered **19 to 24 expensive API calls**.

**The Cause:** 
Our initial deduplication logic was deeply flawed. We were capturing text from the screen and hashing/comparing the first 200 character strings to see if the question had changed. However, browsers have highly variable "noise" at the top of the window (tabs flickering, time variations, browser URL bars). A single pixel altering an `e` to a `c` made the script believe a brand-new question had loaded on the screen, repeatedly re-pinging the LLM.

**Attempt 1: Layout-Dependent Parsing (Scrapped)**
We initially considered explicitly looking for the string pattern `Question X of Y` to group our questions. 
- *Why we abandoned it:* A new requirement dictated the tool must work generically across completely different websites (like Pearson Vue). Hard-coding dependencies on specific UI strings would make the system perfectly brittle.

**Attempt 2: Continuous Text Substring Sequencing (Failed)**
We attempted heavy text sterilization utilizing `SequenceMatcher` to find the longest continuous block of identical text between frames (ignoring the browser headers entirely). 
- *Why it failed:* Video compression artifacts constantly changed the raw letters Tesseract outputted frame-by-frame. The text was just too volatile to rely on for deduplication.

**Attempt 3: Layout-Agnostic Visual Differencing (The Final Solution)**
We successfully moved entirely away from text-based similarity and over to **Visual Mathematics**.
- We told OpenCV to capture only the "center mass" of the screen (ignoring highly variable browser headers and footers). 
- We applied heavy `cv2.GaussianBlur` to destroy any small video compression artifacts or subtle mouse hovering effects.
- We compared the raw pixel matrices using `cv2.absdiff()`. Only if a large aggregate block of pixels violently shifted (meaning the UI literally changed pages) did we flag the frame as a new question. 
- *Result:* Reduced API hits from 24 perfectly down to the factual 11 questions matching reality, saving major compute runtime.

### Phase 3: Mitigating the Flawed OCR 
**The Problem:**
Even with upscaling, Tesseract OCR struggles heavily with stylized CSS, missing subtle letters in crucial multiple-choice arrays. 

**The Solution:**
Instead of fighting the OCR limitations entirely in Python, we shifted the burden of reality to the AI. We restructured the LLM prompt to run a **Multimodal Strategy**.
We pass *both* the raw screenshot Image AND the Tesseract OCR payload into Gemini simultaneously. In the heavily structured prompt, we specifically alert the AI: *"The text I am passing you is historically garbled; use it purely as a hint, but rely visually on the screenshot I am attaching to extract the factual answers in case there are missing words."* 

---

## 4. Key Engineering Decisions / Interview Talking Points
1. **Never trust OCR as a source of truth for UI State:** Visual hashing (pixel deltas) is immensely cheaper computationally and significantly more stable than text-similarity matching for detecting state changes in a localized UI. 
2. **Embrace LLM Vision:** Sometimes fighting Python OpenCV scripts for 10 hours to read garbled text isn’t worth the return when modern multimodal LLMs can simply "look" at the screen to fill in the missing gaps instantly.
3. **Cross-Platform Scalability requires feature ignorance:** We actively avoided building logic that relied on DOM layouts, HTML class names, or specific textual keywords (like "Next Question" buttons), making our application universally adaptable to any testing client without maintaining fragile CSS selectors.