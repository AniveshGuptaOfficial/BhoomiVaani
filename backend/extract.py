import sys, cv2, pytesseract

sys.stdout.reconfigure(encoding="utf-8")
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

g = cv2.imread(sys.argv[1], 0)
b = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 31, 15)
line = lambda w, h: cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (w, h)))
grid = cv2.dilate(line(40, 1) | line(1, 40), None, iterations=2)
found, _ = cv2.findContours(grid, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
boxes = [cv2.boundingRect(c) for c in found]
boxes = [r for r in boxes if 100 < r[2] < 700 and 50 < r[3] < 200]
bottom = max(r[1] for r in boxes)
cells = sorted(r for r in boxes if r[1] > bottom - 40)   # value row, left to right
if len(cells) != 4:
    sys.exit(f"Expected 4 cells, found {len(cells)}")

for name, lang, (x, y, w, h) in zip(["owner", "father", "khasra", "area"], ["hin", "hin", "eng", "eng"], cells):
    crop = cv2.resize(g[y+8:y+h-8, x+8:x+w-8], None, fx=2, fy=2)
    print(name, "=", pytesseract.image_to_string(crop, lang=lang, config="--psm 7").strip())