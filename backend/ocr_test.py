import sys
import pytesseract
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

image = Image.open("../data/images/khatauni_01.png")
text = pytesseract.image_to_string(image, lang="hin")
print(text)

with open("../data/result_01.txt", "w", encoding="utf-8") as f:
    f.write(text)