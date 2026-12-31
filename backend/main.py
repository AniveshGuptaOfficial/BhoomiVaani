from pathlib import Path

import cv2
import numpy as np
import pytesseract
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

try:  # imported as part of a package (e.g. `uvicorn backend.main:app`)
    from .extract import extract
except ImportError:  # imported with `--app-dir backend` (Docker / local dev)
    from extract import extract

app = FastAPI(title="BhoomiVaani")
INDEX_FILE = Path(__file__).resolve().parent.parent / "frontend" / "index.html"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024


@app.get("/")
def home():
    return FileResponse(INDEX_FILE)


@app.get("/health")
def health():
    try:
        langs = sorted(pytesseract.get_languages(config=""))
    except Exception as error:
        raise HTTPException(503, f"Tesseract unavailable: {error}")
    return {"status": "ok", "tesseract_langs": langs}


@app.post("/upload")
def upload(file: UploadFile = File(...)):
    raw = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "File is too large (max 10 MB)")
    if not raw:
        raise HTTPException(400, "Please upload a PNG, JPG, or WEBP image")
    try:
        image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_GRAYSCALE)
    except cv2.error:
        image = None
    if image is None or image.size == 0:
        raise HTTPException(400, "Please upload a PNG, JPG, or WEBP image")
    try:
        return extract(image)
    except ValueError as error:
        raise HTTPException(422, str(error))
