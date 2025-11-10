from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from transformers import pipeline
from passporteye import read_mrz
import easyocr
import re
import os

app = FastAPI()

@app.get("/")
async def read_back():
    reader = easyocr.Reader(['es'], gpu=False)
    ocr_result = reader.readtext('./back_dni.jpeg')
    lines = [line[1].strip() for line in ocr_result if line[1].strip()]
    texto_ocr = ', '.join(lines)
    print("Texto OCR:\n", texto_ocr)

    # Extracción de CUIL
    cuil = re.search(r'\b(20|23|24|27|30|33|34)[-\s]?\d{8}[-\s]?\d\b', texto_ocr)
    print("El CUIL es:", cuil.group(0) if cuil else "No se encontró un CUIL válido.")

    # Extracción de dirección con manejo de casos en inglés
    def extraer_direccion(texto):
        # Primero intentamos el caso normal (sin términos en inglés)
        regex_normal = r"DOMICILIO,\s*(?!ADDRESS|DIRECTION|LOCATION|P\.O\. BOX)([^,]+)"
        match_normal = re.search(regex_normal, texto, re.IGNORECASE)
        
        if match_normal:
            return match_normal.group(1).strip()
        
        # Si no se encontró en el caso normal, probamos el caso con inglés
        regex_ingles = r"DOMICILIO,\s*(?:ADDRESS|DIRECTION|LOCATION),\s*([^,]+)"
        match_ingles = re.search(regex_ingles, texto, re.IGNORECASE)
        
        if match_ingles:
            return match_ingles.group(1).strip()
        
        return "No se pudo extraer la dirección"

    direccion = extraer_direccion(texto_ocr)
    response = {
        "cuil": cuil.group(0) if cuil else "No se encontró un CUIL válido.",
        "direccion": direccion
    }
    return JSONResponse(content=response, status_code=200)

def limpiar_texto(t):
    return re.sub(r'\s+', ' ', t).strip().upper()

@app.get("/get_data_document")
async def get_data():
    reader = easyocr.Reader(['es'], gpu=False)
    ocr_result = reader.readtext('./ejemplo_pasaporte.png')

    # Extraer solo los textos reconocidos
    lines = [line[1].strip() for line in ocr_result if line[1].strip()]
    texto_ocr = ', '.join(lines)
    
    response = {
        "texto_ocr": texto_ocr
    }
    return JSONResponse(content=response, status_code=200)

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/jpg", "image/webp"}

@app.post("/get_data_mrz")
async def get_data_mrz(file: UploadFile = File(...)):
    print(f"Content-Type recibido: {file.content_type}")

    if file.content_type not in ALLOWED_IMAGE_TYPES:
        print("Tipo de archivo no permitido")
        raise HTTPException(
            status_code=400,
            detail=f"Tipo de archivo no permitido: {file.content_type}. Solo se permiten imágenes JPEG, PNG, WEBP."
        )
    
    TEMP_DIR = "./temp"
    os.makedirs(TEMP_DIR, exist_ok=True)
    temp_file_path = os.path.join(TEMP_DIR, f"temp_{file.filename}")
    
    with open(temp_file_path, "wb") as temp_file:
        temp_file.write(file.file.read())

    print(f"Archivo guardado en: {temp_file_path}")
    
    mrz = read_mrz(temp_file_path)
    print(f"Resultado MRZ: {mrz}")

    if mrz:
        mrz_data = mrz.to_dict()
        return JSONResponse(content=mrz_data, status_code=200)
    else:
        print("No se detectó MRZ")
        raise HTTPException(
            status_code=400,
            detail="No se detectó MRZ en la imagen."
        )