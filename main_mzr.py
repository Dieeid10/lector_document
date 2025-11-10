import cv2
import easyocr
import re
from datetime import datetime

# Inicializar EasyOCR (especificar idiomas necesarios para MRZ)
reader = easyocr.Reader(['en'])  # MRZ generalmente usa caracteres ingleses incluso en otros idiomas

# Iniciar cámara
cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

print("Enfoca el MRZ de tu documento (parte inferior) en la cámara")
print("Presiona 's' para capturar y procesar")
print("Presiona 'q' para salir")

def parse_mrz(mrz_lines):
    """Función para parsear las líneas MRZ y extraer información"""
    data = {
        'document_type': '',
        'country': '',
        'surname': '',
        'given_names': '',
        'document_number': '',
        'nationality': '',
        'birth_date': '',
        'sex': '',
        'expiry_date': '',
        'personal_number': ''
    }
    
    if len(mrz_lines) >= 2:
        # MRZ tipo TD1 (3 líneas)
        if len(mrz_lines) == 3:
            line1, line2, line3 = mrz_lines
            data['document_type'] = line1[0:2]
            data['country'] = line1[2:5]
            data['document_number'] = line1[5:14]
            # ... (continuar con el parsing para formato TD1)
        
        # MRZ tipo TD2/3 (2 líneas)
        else:
            line1, line2 = mrz_lines
            data['document_type'] = line1[0:2]
            data['country'] = line1[2:5]
            
            # Extraer apellido y nombres
            name_parts = line1[5:].split('<<', 1)
            data['surname'] = name_parts[0].replace('<', ' ').strip()
            if len(name_parts) > 1:
                data['given_names'] = name_parts[1].replace('<', ' ').strip()
            
            # Extraer número de documento, nacionalidad, etc. de la segunda línea
            data['document_number'] = line2[0:9].replace('<', '')
            data['nationality'] = line2[10:13]
            
            # Fecha de nacimiento (YYMMDD)
            birth_date = line2[13:19]
            if birth_date.isdigit():
                data['birth_date'] = datetime.strptime(birth_date, '%y%m%d').strftime('%d/%m/%Y')
            
            # Sexo (M/F/<)
            data['sex'] = line2[20]
            
            # Fecha de expiración (YYMMDD)
            expiry_date = line2[21:27]
            if expiry_date.isdigit():
                data['expiry_date'] = datetime.strptime(expiry_date, '%y%m%d').strftime('%d/%m/%Y')
            
            # Número personal (opcional)
            data['personal_number'] = line2[28:42].replace('<', '').strip()
    
    return data

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Mostrar el video
    cv2.imshow('Captura MRZ - Presiona "s" para capturar', frame)
    
    key = cv2.waitKey(1)
    
    if key == ord('s'):  # Presionar 's' para capturar
        # Convertir a escala de grises
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Aplicar umbral adaptativo para mejorar el contraste
        thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                      cv2.THRESH_BINARY, 11, 2)
        
        # Usar EasyOCR para detectar texto
        results = reader.readtext(thresh, detail=0, paragraph=True)
        
        # Filtrar líneas MRZ (generalmente tienen muchos '<' y siguen un patrón específico)
        mrz_lines = [line for line in results if 
                    len(line) >= 30 and 
                    any(c.isupper() or c.isdigit() or c == '<' for c in line)]
        
        if mrz_lines:
            print("\nLíneas MRZ detectadas:")
            for i, line in enumerate(mrz_lines, 1):
                print(f"Línea {i}: {line}")
            
            # Parsear información del MRZ
            parsed_data = parse_mrz(mrz_lines)
            
            print("\nInformación extraída:")
            print("--------------------")
            for key, value in parsed_data.items():
                print(f"{key.replace('_', ' ').title()}: {value}")
            print("--------------------\n")
            
            # Guardar imagen capturada para referencia
            cv2.imwrite('mrz_captured.jpg', frame)
            print("Imagen guardada como 'mrz_captured.jpg'")
        else:
            print("\nNo se detectaron líneas MRZ válidas. Intenta nuevamente.")
        
        # Mostrar imagen procesada brevemente
        cv2.imshow('Imagen Procesada', thresh)
        cv2.waitKey(2000)
        cv2.destroyWindow('Imagen Procesada')
    
    elif key == ord('q'):  # Presionar 'q' para salir
        break

cap.release()
cv2.destroyAllWindows()