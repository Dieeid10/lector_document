from transformers import pipeline
import easyocr
import re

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
print("Dirección encontrada:", direccion)