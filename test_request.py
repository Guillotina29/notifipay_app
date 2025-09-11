import requests

# URL de tu API en Render
url = "https://tu-proyecto.onrender.com/recordatorio/"

# Datos que enviarás al endpoint
payload = {
    "numero": "8294533899",   # tu número de WhatsApp personal
    "mensaje": "Hola desde PyCharm 🚀"
}

# Hacer la petición POST
response = requests.post(url, json=payload)

# Mostrar respuesta de la API
print(response.status_code)
print(response.json())
