from passporteye import read_mrz

# Cargar la imagen
mrz = read_mrz("ejemplo_pasaporte.png")  # Reemplaza con la ruta real

# Verificar si se detectó
if mrz:
    mrz_data = mrz.to_dict()
    print(mrz_data)
else:
    print("No se pudo leer la MRZ")