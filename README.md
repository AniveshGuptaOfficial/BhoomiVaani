# BhoomiVaani

**Understand your land documents. Speak your problem. Get help taking action.**

A Hindi-first web application built for **Hack Uttar Pradesh 2026** (*Track: AI for Bharat & Vernacular Tech*) by **Team God Emperor Doom** (**Anivesh Gupta**). BhoomiVaani helps citizens read a UP Khatauni land record photo, verify the extracted fields, hear a plain-Hindi explanation, speak corrections in Hindi (owner name, father/husband name, or area), and generate a printable formal application under **Section 38 of the UP Revenue Code, 2006**.

> **Live Demo:** https://bhoomivaani.onrender.com/  
> *(Free Render instance — first load after 15 min idle may take ~50–60 s to wake up. Click **"✨ डेमो खतौनी आज़माएँ"** inside the app to test live OCR without uploading a file.)*

---

## Features

1. **Khatauni Table OCR (`POST /upload`)** — OpenCV isolates the 4-column record table and Tesseract (`hin` + `eng`) extracts owner name, father/husband name, Khasra number, and area (hectares).
2. **Human-in-the-Loop Verification** — All extracted fields are editable so the user can check and fix mistakes before generating an explanation or letter.
3. **Plain-Hindi Explanation + Audio** — Explains each field in simple Hindi (including hectare-to-square-meter conversion) with browser Text-to-Speech (`SpeechSynthesis`, `hi-IN`).
4. **Voice Input for Corrections** — Users can switch between **owner name spelling**, **father/husband name**, and **area (hectares)** corrections, speaking the corrected value in Hindi (`SpeechRecognition`, `hi-IN`) or typing it directly.
5. **Application Draft & Print/PDF** — Generates an editable Hindi Section 38 (UP Revenue Code, 2006) draft tailored to the selected correction type (with an extra SDM/Tehsildar verification note for area corrections), ready to copy, download as `.txt`, or print/save as PDF.

---

## Project Structure

```text
BhoomiVaani/
├── frontend/
│   └── index.html          # Bilingual 4-step web UI, demo canvas, TTS & voice input
├── backend/
│   ├── main.py             # FastAPI server (/, /health, /upload)
│   ├── extract.py          # OpenCV table-cell detection + Tesseract OCR (hin + eng)
│   ├── ocr_test.py         # Initial OCR test script
│   └── requirements.txt    # Python dependencies (opencv-python-headless)
├── Dockerfile              # Render container config (Python 3.11 + Tesseract hin/eng)
├── render.yaml             # Render free Docker service blueprint
└── BhoomiVaani_HackUP2026.pptx
```

*(Local `data/` test dataset and `backend/venv/` are excluded via `.gitignore`.)*

---

## Architecture

```mermaid
flowchart LR
    A[User uploads Khatauni image] --> B[FastAPI /upload]
    B --> C[OpenCV table-cell detection]
    C --> D[Tesseract OCR: hin + eng]
    D --> E[Editable review form]
    E --> F[Plain-Hindi explanation + TTS]
    E --> G[Hindi voice / text input for corrected name]
    G --> H[Editable Section 38 application draft]
    H --> I[Print / Save as PDF]
```

---

## Evaluation (Synthetic Dataset Only)

Evaluated on 20 **synthetic** Khatauni images kept locally in `data/` (excluded from this public repository via `.gitignore`):

| Split | Images | Total Fields | Exact Match | Owner | Father/Husband | Khasra | Area |
|---|---:|---:|---:|---:|---:|---:|---:|
| Clean | 12 | 48 | **47 / 48 (97.9%)** | 12/12 | 12/12 | 11/12 | 12/12 |
| Noisy (blurred/tilted) | 8 | 32 | **27 / 32 (84.4%)** | 5/8 | 7/8 | 8/8 | 7/8 |
| **Combined** | **20** | **80** | **74 / 80 (92.5%)** | **17/20** | **19/20** | **19/20** | **19/20** |

> **Important limitation:** These scores are on a simplified 4-column **synthetic** layout, not real UP Bhulekh Khatauni scans. Real land records contain denser tables, multiple owners, remarks, and stamps. That is why every extracted field is editable and must be confirmed by the user.

---

## Run Locally

### Prerequisites
- Python 3.10+
- [Tesseract OCR](https://tesseract-ocr.github.io/tessdoc/Installation.html) with **Hindi (`hin`)** and **English (`eng`)** language data installed.
  *(If Tesseract is in a custom location, set the `TESSERACT_CMD` environment variable.)*

### Setup

```bash
cd backend
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Linux/macOS:
# source venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000` in Chrome or Edge. Health check is available at `http://127.0.0.1:8000/health`.

---

## Deploy on Render (Free Docker Web Service)

This repository includes a `Dockerfile`, `.dockerignore`, and `render.yaml` configured for Render's free Docker tier (uses `opencv-python-headless`, `OMP_THREAD_LIMIT=1`, and a single Uvicorn worker to fit within 512 MB RAM).

1. Push the latest commit to GitHub.
2. In Render, click **New + → Web Service** and connect `AniveshGuptaOfficial/BhoomiVaani`.
3. Choose **Runtime: Docker**, **Instance Type: Free**, and set **Health Check Path** to `/health`.
4. Deploy and copy your live `https://*.onrender.com` URL.

*(Note: Free Render instances sleep after 15 minutes of inactivity and take ~50–60 seconds to wake up on the first request.)*

---

## Privacy & Disclaimers

- **No real land records** are stored in this public repository; `data/` is git-ignored.
- **Not legal advice:** Explanations and application drafts are informational aids only. Users should verify details and filing steps at their local tehsil office.
- **Browser speech APIs:** Voice recognition (`Web Speech API`) depends on browser support (best in Chrome/Edge) and may send audio to the browser vendor's speech service.

---

## Open-Source Frameworks, Packages & APIs

- **Backend:** [FastAPI](https://fastapi.tiangolo.com/), [Uvicorn](https://www.uvicorn.org/), `python-multipart`
- **Image Processing & OCR:** [OpenCV](https://opencv.org/) (`opencv-python-headless`), [NumPy](https://numpy.org/), [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) (`eng`, `hin`), [pytesseract](https://github.com/madmaze/pytesseract)
- **Frontend & Browser APIs:** Vanilla HTML/CSS/JS, Web Speech API (`SpeechSynthesis` & `SpeechRecognition`), browser `window.print()` PDF export
- **Container & Deployment:** Python 3.11-slim Docker image, [Render](https://render.com/)
