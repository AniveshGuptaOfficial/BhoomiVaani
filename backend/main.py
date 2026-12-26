import cv2, numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from extract import extract

app = FastAPI()

@app.post("/upload")
def upload(file: UploadFile = File(...)):
    image = cv2.imdecode(np.frombuffer(file.file.read(), np.uint8), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise HTTPException(400, "Please upload a PNG or JPG image")
    try:
        return extract(image)
    except ValueError as error:
        raise HTTPException(422, str(error))

from fastapi.responses import FileResponse

@app.get("/")
def home():
    return FileResponse("index.html")