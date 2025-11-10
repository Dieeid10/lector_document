import { pipeline } from '@huggingface/transformers'

const generator = await pipeline('text-generation', 'Xenova/distilgpt2')
const text = `Apellido / Surname
BASSI
Nombre / Name
DIEGO LEANDRO

Sexo / Sex
Nacionalidad / Nationality
Ejemplar M ARGENTINA E

Fecha de nacimiento / Date of birth 25 JUN/ JUN 1992
Fecha de emisión / Date of issue 24 JUL/ JUL 2015
22
FIRMA IDENTIFICADOI SIGNATURE

Fecha de vencimiento / Date of expiry 24 JUL/ JUL 2030  
nto / Document

Tramite № \( / \) Of. ident.
00388280869
7108`

// Define el contexto del sistema
const system = `System: 
You are an assistant that extracts personal data from a certain text and returns it as a javascript object with key and value.
Example:
    {
        "nombre": "Juan Pérez",
        "edad": 35,
        "correo": "juan.perez@example.com",
        "telefono": "+34 600 123 456",
        "direccion": {
            "calle": "Calle Mayor 123",
            "ciudad": "Madrid",
            "codigo_postal": "28013",
            "pais": "España"
        },
        "ocupacion": "Ingeniero de software",
        "intereses": ["tecnología", "fútbol", "lectura"]
    }

The text to be analyzed and data extracted is as follows:
    ${text}
`

const output = await generator(system, {
  temperature: 2,
  max_new_tokens: 10,
  repetition_penalty: 1.5,
  no_repeat_ngram_size: 2,
  num_beams: 2,
  num_return_sequences: 2,
})

console.log(output)