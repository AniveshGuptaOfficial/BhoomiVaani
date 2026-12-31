"""Table-cell extraction for synthetic UP Khatauni (Bhulekh-style) scans.

Pipeline:
1. Adaptive threshold to separate ink from paper.
2. Isolate long horizontal and vertical lines with morphological opening.
3. Combine and dilate the lines into a grid mask, then find cell contours.
4. Keep the bottom row of 4 table cells (the data row under the headers).
5. OCR left-to-right: Hindi for owner/father, English digits for khasra/area.
"""

import os
import shutil
import sys

import cv2
import pytesseract

_WIN_TESSERACT = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
_TESSERACT_CMD = os.environ.get("TESSERACT_CMD") or shutil.which("tesseract")
if not _TESSERACT_CMD and os.path.exists(_WIN_TESSERACT):
    _TESSERACT_CMD = _WIN_TESSERACT
if _TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = _TESSERACT_CMD

_FIELDS = (
    ("owner", "hin"),
    ("father", "hin"),
    ("khasra", "eng"),
    ("area", "eng"),
)


def _line_mask(binary, width, height):
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (width, height))
    return cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)


def _find_cells(gray):
    binary = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 31, 15
    )
    horizontal = _line_mask(binary, 40, 1)
    vertical = _line_mask(binary, 1, 40)
    grid = cv2.dilate(horizontal | vertical, None, iterations=2)

    contours, _ = cv2.findContours(grid, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    boxes = [cv2.boundingRect(c) for c in contours]
    boxes = [r for r in boxes if 100 < r[2] < 700 and 50 < r[3] < 200]
    bottom = max((r[1] for r in boxes), default=0)
    cells = sorted((r for r in boxes if r[1] > bottom - 40), key=lambda r: r[0])
    if len(cells) != 4:
        raise ValueError("Could not find the four table cells")
    return cells


def extract(gray):
    """Return {'owner','father','khasra','area'} strings from a grayscale Khatauni image."""
    if gray is None or getattr(gray, "size", 0) == 0 or getattr(gray, "ndim", 2) != 2:
        raise ValueError("Invalid image")
    cells = _find_cells(gray)
    result = {}
    for (name, lang), (x, y, w, h) in zip(_FIELDS, cells):
        crop = gray[y + 8:y + h - 8, x + 8:x + w - 8]
        crop = cv2.resize(crop, None, fx=2, fy=2)
        result[name] = pytesseract.image_to_string(crop, lang=lang, config="--psm 7").strip()
    return result


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(extract(cv2.imread(sys.argv[1], 0)))
