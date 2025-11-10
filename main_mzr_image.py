from passporteye import read_mrz

# Ruta de la imagen que contiene la zona MRZ (puede ser JPG, PNG, etc.)
image_path = "back_dni.jpeg"

# Analizar la imagen
mrz = read_mrz(image_path)

if mrz:
    mrz_data = mrz.to_dict()
    print('Los datos extraídos son:', mrz_data.get('names'))
    print("MRZ detectado correctamente:")
    for key, value in mrz_data.items():
        print(f"{key}: {value}")
else:
    print("No se detectó MRZ en la imagen.")