from twilio.rest import Client
from fastapi import FastAPI
from apscheduler.schedulers.background import BackgroundScheduler
import datetime
import os
from dotenv import load_dotenv

# 🔹 Carga variables de entorno desde .env
load_dotenv()

app = FastAPI()

# 🔑 Credenciales Twilio desde .env
account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_number = os.getenv("TWILIO_NUMBER")  # Sandbox Twilio
client = Client(account_sid, auth_token)

# Tu número personal (puedes ponerlo en .env también si quieres)
mi_numero = os.getenv("MI_NUMERO")

# Lista de clientes activos
clientes = {
    "18294533899": {"activo": True},
}

# ✅ Función que envía mensaje automático
def enviar_mensaje_automatico():
    mensaje = f"📅 Hoy es {datetime.date.today()} - Recordatorio automático 🚀"
    for numero, data in clientes.items():
        if data["activo"]:
            try:
                client.messages.create(
                    from_=twilio_number,
                    body=mensaje,
                    to=f"whatsapp:+{numero}"
                )
                print("✅ Mensaje enviado:", mensaje, "a", numero)
            except Exception as e:
                print("❌ Error con", numero, e)

# ✅ Enviar mensaje directo a tu número desde un endpoint
@app.get("/enviar_a_mi_numero/")
def enviar_a_mi_numero():
    try:
        mensaje = "🚀 Hola Eduardo, mensaje desde la ruta manual."
        client.messages.create(
            from_=twilio_number,
            body=mensaje,
            to=mi_numero
        )
        return {"status": "✅ Mensaje enviado", "numero": mi_numero, "mensaje": mensaje}
    except Exception as e:
        return {"status": "❌ Error", "detalle": str(e)}

# ✅ Endpoint para que otros envíen su mensaje
@app.post("/recordatorio/")
def enviar_recordatorio(numero: str, mensaje: str):
    try:
        numero = numero.replace("-", "").replace(" ", "")
        client.messages.create(
            from_=twilio_number,
            body=mensaje,
            to=f"whatsapp:+{numero}"
        )
        return {"status": "✅ Mensaje enviado", "numero": numero, "mensaje": mensaje}
    except Exception as e:
        return {"status": "❌ Error", "detalle": str(e)}

# ✅ Endpoints para agregar o quitar clientes
@app.post("/agregar_cliente/")
def agregar_cliente(numero: str):
    clientes[numero] = {"activo": True}
    return {"status": "✅ Cliente agregado", "numero": numero}

@app.post("/eliminar_cliente/")
def eliminar_cliente(numero: str):
    if numero in clientes:
        clientes[numero]["activo"] = False
        return {"status": "✅ Cliente eliminado", "numero": numero}
    return {"status": "❌ Cliente no encontrado"}

# ✅ Scheduler: mensaje automático cada 29 del mes a las 9:00 AM
scheduler = BackgroundScheduler()
scheduler.add_job(enviar_mensaje_automatico, "cron", day=29, hour=9, minute=0)
scheduler.start()
