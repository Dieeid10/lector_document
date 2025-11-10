import cv2
import easyocr
from mrz.parser.td3 import MRZTD3

# Inicializar EasyOCR
reader = easyocr.Reader(['en'])

# Abrir la cámara
cap = cv2.VideoCapture(0)

print("Presiona 's' para escanear MRZ - 'q' para salir")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Mostrar video en vivo
    cv2.imshow('Escaneo MRZ (presiona s para escanear)', frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('s'):  # Capturar frame y procesar
        print("Procesando imagen...")

        # Guardar frame actual como imagen temporal
        filename = "temp_frame.jpg"
        cv2.imwrite(filename, frame)

        # Leer texto con EasyOCR
        results = reader.readtext(filename, detail=0)
        mrz_lines = [line.replace(' ', '') for line in results if '<' in line]

        if len(mrz_lines) >= 2:
            mrz_text = mrz_lines[0] + mrz_lines[1]
            print("\n🔍 MRZ Detectado:\n", mrz_text)

            try:
                mrz = MRZTD3(code=mrz_text)
                print("\n✅ Datos extraídos:")
                for k, v in mrz.fields().items():
                    print(f"{k}: {v}")
            except Exception as e:
                print("⚠️ Error al parsear MRZ:", e)
        else:
            print("❌ No se detectaron suficientes líneas MRZ.")

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()