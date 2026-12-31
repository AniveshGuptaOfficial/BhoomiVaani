# BhoomiVaani (भूमिवाणी)

**Understand your land records. Speak your correction. Draft your application.**

A Hindi-first, bilingual (हिन्दी / English) web app built for **Hack Uttar Pradesh 2026** (*Track: AI for Bharat & Vernacular Tech*) by **Team God Emperor Doom** (**Anivesh Gupta**). BhoomiVaani lets a citizen read a UP Khatauni land-record photo, verify the extracted fields, hear a plain-language explanation, speak or type corrections for **one or more** details (owner name, father/husband name, and/or area), and generate a printable formal application under **Section 38 of the UP Revenue Code, 2006**.

> **Live Demo:** https://bhoomivaani.onrender.com/
> *(Free Render instance hosted in Singapore — the first request after 15 minutes of inactivity may take ~50–60 s to wake up. Click **"✨ डेमो खतौनी आज़माएँ / Try Demo Khatauni"** inside the app to run live OCR instantly without uploading a file.)*

---

## Features

1. **Khatauni Table OCR (`POST /upload`)** — OpenCV isolates the 4-column record table and Tesseract (`hin` + `eng`) extracts the owner name, father/husband name, Khasra number, and area (hectares). The browser accepts PNG/JPG/WEBP up to 10 MB and validates files client-side before upload.
2. **Guided 4-Step Flow with Human-in-the-Loop Verification** — A stepper (Upload → Verify → Understand → Draft Letter) guards and ticks off completed steps. Every extracted field is editable, the live unit converter shows square metres, acres, and approximate UP bigha, and edits invalidate downstream steps and any already-generated letter.
3. **Bilingual Plain-Language Explanation + Glossary** — Renders a neutral explanation in Hindi or English (with Devanagari names transliterated to Roman in English mode), five tappable highlighted terms, and a six-term revenue glossary accordion.
4. **Audio Narration (Text-to-Speech)** — Reads the on-screen explanation aloud via the browser `SpeechSynthesis` API in Hindi (`hi-IN`) or English (`en-IN`), with 0.75x / 1x / 1.2x speed, an animated equalizer, and run-id cancellation. English narration is spoken as **one continuous utterance**, expands abbreviations ("Khasra No." → "Khasra Number", "sq. m" → "square meters", "Father/Husband:" → "recorded under Father or Husband:"), and converts any remaining Devanagari names to Roman.
5. **Multi-Select Corrections with Voice or Typing** — Users can select any combination of **owner name**, **father/husband name**, and **area (hectares)** corrections. Each block supports per-mode Hindi voice input (`SpeechRecognition`, `hi-IN`; switching modes stops the previous mic, "aborted" errors are ignored, Devanagari digits are normalised), typed input, a before → after diff strip, a same-value warning, and a similarity warning when a name is very different from the recorded value. Area corrections always show an SDM/Tehsildar and map-verification (*paimaish*) note.
6. **Section 38 Application Drafts + Export** — Generates an editable (A4 preview, `contenteditable`) application tailored to a single correction or combined for multiple corrections, with the relevant officer line (SDM/Tehsildar for area), enclosures list, and optional village/tehsil/district/address/mobile/date fields that live-update the draft. Copy, download as `.txt`, or print/save as PDF — each export opens a language dialog so the user can export in **Hindi or English** regardless of the current UI language. Print CSS uses `@page` A4 rules.
7. **Synthetic Demo Khatauni + Start Over** — The "Try Demo Khatauni" button draws a synthetic Khatauni on an HTML5 Canvas (no external asset) and sends it through the real `/upload` OCR pipeline. "Start Over" resets fields, optional details, letter, speed, speech state, file input, preview images, and steps.

---

## Project Structure

```text
BhoomiVaani/
├── frontend/
│   └── index.html          # Single zero-dependency HTML/CSS/JS app (bilingual UI, demo canvas, TTS, voice, letter export)
├── backend/
│   ├── main.py             # FastAPI server (/, /health, /upload)
│   ├── extract.py          # OpenCV table-cell detection + Tesseract OCR (hin + eng)
│   ├── ocr_test.py         # Local Pillow + pytesseract sanity script (not used by the server)
│   └── requirements.txt    # Python dependencies (FastAPI, Uvicorn, OpenCV headless, pytesseract, ...)
├── Dockerfile              # Render container (python:3.11-slim + Tesseract hin/eng)
├── render.yaml             # Render free Docker web service blueprint (Singapore, /health)
├── .dockerignore
└── BhoomiVaani_HackUP2026.pptx   # 10-slide project pitch deck
```

*(The local synthetic `data/` dataset and `backend/venv/` are excluded from this public repository via `.gitignore`.)*

---

## Architecture

```mermaid
flowchart LR
    A[User uploads photo or demo canvas PNG] --> B[FastAPI /upload]
    B --> C[OpenCV table-cell detection]
    C --> D[Tesseract OCR: hin + eng]
    D --> E[Editable review form + unit converter]
    E --> F[Bilingual explanation + glossary + TTS]
    E --> G[Multi-select corrections: voice or typing]
    G --> H[Editable Section 38 draft: single or combined]
    H --> I[Export dialog: Hindi / English, txt or Print/PDF]
```

The server is **stateless**: uploaded images are processed in memory for OCR and are not stored or logged by the application.

---

## Scope & Roadmap (Honest v1 Boundaries)

**v1 — what this repository actually does**

- Targets **Uttar Pradesh Khatauni** records laid out as a simplified **4-column synthetic table** (owner name, father/husband name, Khasra number, area in hectares). The OCR pipeline was built and measured only on our synthetic dataset (below).
- **Not** a production Bhulekh parser: real UP Bhulekh Khatauni scans are denser (multiple owners/plots, remarks, stamps, handwriting, skew/warping, regional layouts) and are **not** claimed to be solved in v1.
- Grammar and workflow cover **UP Section 38** only, with Hindi and English UI. v1 does **not** cover all 28 states, other land records, or assisted e-filing.

**Phase 2 (planned, not in v1)**

- **Hybrid OCR + Vision AI**: layout-aware table detection/dewarping and a vision-language model fallback for dense real Bhulekh scans, with confidence scores and mandatory human verification of every field.
- **Pluggable state packs**: state-specific record schemas, OCR language/layout configs, glossaries, and application templates/forms so additional states can be added as configuration rather than rewrites.

**Phase 3 (exploratory)**

- Assisted workflows such as tehsil/office guidance, application tracking, and integration with authorised e-governance portals — only with official APIs and privacy review.

---

## Evaluation (Synthetic Dataset Only)

Evaluated on 20 **synthetic** Khatauni images kept locally in `data/` (excluded from this public repository via `.gitignore`). Every field is scored as an exact match after whitespace trimming:

| Split | Images | Total Fields | Exact Match | Owner | Father/Husband | Khasra | Area |
|---|---:|---:|---:|---:|---:|---:|---:|
| Clean | 12 | 48 | **47 / 48 (97.9%)** | 12/12 | 12/12 | 11/12 | 12/12 |
| Noisy (blurred/tilted) | 8 | 32 | **27 / 32 (84.4%)** | 5/8 | 7/8 | 8/8 | 7/8 |
| **Combined** | **20** | **80** | **74 / 80 (92.5%)** | **17/20** | **19/20** | **19/20** | **19/20** |

> **Important limitation:** These numbers come from a simplified 4-column **synthetic** layout, not real dense UP Bhulekh scans. Real records contain multiple owners, remarks, and stamps. That is why every field is editable and must be confirmed by the user, and why Phase 2 targets real-world layouts.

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

Open `http://127.0.0.1:8000` in Chrome or Edge. Health check: `http://127.0.0.1:8000/health` (returns Tesseract language list including `hin`).

From the repository root you can also run: `uvicorn main:app --app-dir backend --port 8000`.

---

## Deploy on Render (Free Docker Web Service)

This repository includes `Dockerfile`, `.dockerignore`, and `render.yaml` configured for Render's **Free** Docker tier:

- `runtime: docker`, `plan: free` ($0/month), `region: singapore` (lower latency for India), `healthCheckPath: /health`, `autoDeploy: true`.
- Container uses `opencv-python-headless`, `OMP_THREAD_LIMIT=1`, and a single Uvicorn worker to fit within the 512 MB RAM limit.
- `.dockerignore` excludes `data/`, `backend/venv/`, caches, and `*.pptx` from the build context.

1. Push the latest commit to GitHub (`main`).
2. In Render, click **New + → Blueprint** (or **Web Service**) and connect `AniveshGuptaOfficial/BhoomiVaani` (Render can read `render.yaml` directly; choose **Runtime: Docker**, **Instance Type: Free**, **Region: Singapore**, **Health Check Path: `/health`** if configuring manually).
3. Deploy and copy your live `https://*.onrender.com` URL.

*(Free Render instances sleep after 15 minutes of inactivity and take ~50–60 seconds to wake up on the first request; the UI shows a "waking up server" status pill until `/health` responds.)*

---

## Privacy & Disclaimers

- **No real land records** — no real land records, phone numbers, or personal data are stored in this public repository; the synthetic `data/` folder and `backend/venv/` are git-ignored.
- **No server-side storage** — `/upload` reads up to 10 MB in memory, runs OCR, and returns the four fields; nothing is written to disk or saved in a database. The UI footer states: *"Your documents aren't saved on our server. Please confirm details at your local tehsil before submitting."*
- **Not legal advice** — Explanations and application drafts are informational aids only. Users should confirm details, the correct officer, and filing steps at their local tehsil office.
- **Speech processing** — Voice recognition uses the browser's `SpeechRecognition` API (best in Chrome/Edge), which may send audio to the browser vendor's speech service; typing is always available as a fallback. Text-to-speech uses on-device/browser `speechSynthesis` voices, whose availability varies by OS/browser.

---

## Open-Source Frameworks, Packages & APIs

- **Backend:** [FastAPI](https://fastapi.tiangolo.com/), [Uvicorn](https://www.uvicorn.org/), [python-multipart](https://github.com/Kludex/python-multipart), [NumPy](https://numpy.org/)
- **Computer Vision & OCR:** [OpenCV](https://opencv.org/) (`opencv-python-headless`), [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) (`eng`, `hin`), [pytesseract](https://github.com/madmaze/pytesseract), and [Pillow](https://python-pillow.org/) (used only by the local synthetic dataset tooling / `ocr_test.py`, not required by the server)
- **Frontend & Browser APIs (zero external libraries):** Vanilla HTML/CSS/JS in a single `frontend/index.html`; HTML5 [Canvas API](https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API) for the synthetic demo Khatauni; HTML [`<dialog>`](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/dialog) for the image lightbox and export language dialog; [Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API) — [`SpeechSynthesis`](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis) and [`SpeechRecognition`](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition); [Clipboard API](https://developer.mozilla.org/en-US/docs/Web/API/Clipboard_API); `Blob` + `URL.createObjectURL` for `.txt` downloads; CSS [`@page`](https://developer.mozilla.org/en-US/docs/Web/CSS/@page) and [`@media print`](https://developer.mozilla.org/en-US/docs/Web/CSS/@media) for A4 Print/PDF export
- **Container & Deployment:** [Docker](https://www.docker.com/) (`python:3.11-slim`), [Render](https://render.com/) (free Docker web service)
