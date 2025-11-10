import cv2
import pytesseract
from passporteye import read_mrz

# Accede a la cámara (puede ser 0 u otro número si tienes varias cámaras)
cap = cv2.VideoCapture(0)

print("Presiona 's' para capturar imagen y analizar MRZ")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("Camara - MRZ", frame)

    key = cv2.waitKey(1)
    if key == ord('s'):
        # Guarda la imagen capturada
        cv2.imwrite("captura.jpg", frame)
        print("Imagen capturada")
        break

cap.release()
cv2.destroyAllWindows()

# Leer el MRZ usando passporteye
mrz = read_mrz("captura.jpg")

if mrz:
    mrz_data = mrz.to_dict()
    print("MRZ Detectado:")
    for key, value in mrz_data.items():
        print(f"{key}: {value}")
else:
    print("No se detectó MRZ. Intenta capturar una imagen más clara del documento.")
