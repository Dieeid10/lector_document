import easyocr
import subprocess
import requests

script_path = './init.sh'

def init_container():
    try:
        result = subprocess.run(['bash', script_path, 'init_ollama'], check=True, text=True, capture_output=True)
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("El script falló con el siguiente error:")
        print(e.stderr)
        raise

host = 'localhost'
port = 11444
endpoint = f'http://{host}:{port}/api/chat'

def extract_text():
    reader = easyocr.Reader(['es'], gpu=False)
    ocr_result = reader.readtext('./image_test_dni.jpeg')
    lines = [line[1].strip() for line in ocr_result if line[1].strip()]
    return "\n".join(lines)

def extraer_datos_con_ollama(texto_ocr):
    context = "Eres un asistente experto en la extracción de datos personales de documentos de identidad."

    prompt = f"""
    Extrae los datos personales del siguiente texto OCR de un documento (puede ser DNI, pasaporte o cédula).
    Devuelve un objeto JSON con las claves:
    ["tipo_documento", "apellido", "nombre", "sexo", "nacionalidad", "fecha_nacimiento", "fecha_emision", "fecha_vencimiento", "documento", "tramite"]

    Texto OCR:
    \"\"\"
    {texto_ocr}
    \"\"\"
    Solo devuelve el JSON.
    """

    data = {
        "model": "llama3.1",
        "messages": [
            {"role": "system", "content": context},
            {"role": "user", "content": prompt}
        ],
        "options": {
            "seed": 101,
            "temperature": 0.2
        },
        "stream": False
    }

    try:
        response = requests.post(endpoint, json=data)
        response.raise_for_status()
        response_data = response.json()
        message = response_data.get('message', {}).get('content', 'No se encontró contenido en la respuesta')
        return message
    except requests.exceptions.RequestException as e:
        print(f'Error en la solicitud a Ollama: {e}')
        return None
    finally:
        subprocess.run(['bash', script_path, 'finally_ollama'], check=False, text=True, capture_output=True)

def main():
    try:
        init_container()
        texto_ocr = extract_text()
        print("Texto OCR:\n", texto_ocr)
        resultado_json = extraer_datos_con_ollama(texto_ocr)
        print("Resultado JSON:\n", resultado_json)
    except Exception as e:
        print(f"Error en la ejecución: {e}")

if __name__ == "__main__":
    main()
