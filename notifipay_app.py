from fastapi import FastAPI
from pydantic import BaseModel
from twilio.rest import Client
from apscheduler.schedulers.background import BackgroundScheduler
import datetime
import os
from dotenv import load_dotenv

# 📂 Cargar .env (o Render Environment)
load_dotenv()

app = FastAPI()

# 🔑 Credenciales Twilio
account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_number = os.getenv("TWILIO_NUMBER")
mi_numero = os.getenv("MI_NUMERO")

client = Client(account_sid, auth_token)

# ---------------------------
# 📌 Variables globales
# ---------------------------
recordatorios_fijos = [
    {"titulo": "💡 Pago luz", "monto": None},
    {"titulo": "🚰 Agua", "monto": None},
    {"titulo": "🏠 Alquiler", "monto": None},
    {"titulo": "💰 Ahorro", "monto": None},
    {"titulo": "🏡 Compra casa", "monto": None},
    {"titulo": "🏞️ Pago terreno", "monto": None}
]

TOTAL_MESES = 72
MESES_CUBIERTOS = 25

# ✅ Bandera de control (ON/OFF notificaciones)
notificaciones_activas = True

# ---------------------------
# 📌 Modelos
# ---------------------------
class Recordatorio(BaseModel):
    numero: str
    mensaje: str

class ListaRecordatorios(BaseModel):
    recordatorios: list[Recordatorio]

class MontoRecordatorio(BaseModel):
    titulo: str
    monto: float

# ---------------------------
# 📌 Endpoints
# ---------------------------

@app.get("/")
def home():
    return {"mensaje": "API de recordatorios activa 🚀"}

# ✅ Enviar un mensaje directo a tu número
@app.get("/enviar_a_mi_numero/")
def enviar_a_mi_numero():
    mensaje = "🚀 Hola Eduardo, mensaje desde la ruta manual."
    client.messages.create(
        from_=twilio_number,
        body=mensaje,
        to=mi_numero
    )
    return {"status": "✅ Mensaje enviado a tu número", "mensaje": mensaje}

# ✅ Enviar 1 recordatorio personalizado
@app.post("/recordatorio/")
def enviar_recordatorio(recordatorio: Recordatorio):
    numero = recordatorio.numero.replace("-", "").replace(" ", "")
    client.messages.create(
        from_=twilio_number,
        body=recordatorio.mensaje,
        to="whatsapp:+" + numero
    )
    return {"status": "✅ Enviado", "numero": numero, "mensaje": recordatorio.mensaje}

# ✅ Enviar varios recordatorios personalizados
@app.post("/recordatorios/")
def enviar_varios(recordatorios: ListaRecordatorios):
    resultados = []
    for r in recordatorios.recordatorios:
        numero = r.numero.replace("-", "").replace(" ", "")
        try:
            client.messages.create(
                from_=twilio_number,
                body=r.mensaje,
                to="whatsapp:+" + numero
            )
            resultados.append({"numero": numero, "status": "✅ Enviado"})
        except Exception as e:
            resultados.append({"numero": numero, "status": f"❌ Error: {str(e)}"})
    return {"resultados": resultados}

# ✅ Actualizar monto de un recordatorio fijo
@app.post("/recordatorio/monto/")
def actualizar_monto(monto_recordatorio: MontoRecordatorio):
    global recordatorios_fijos
    for r in recordatorios_fijos:
        if r["titulo"].lower() == monto_recordatorio.titulo.lower():
            r["monto"] = monto_recordatorio.monto
            return {"status": "✅ Monto actualizado", "recordatorio": r}
    return {"status": "❌ Recordatorio no encontrado"}

# ✅ Activar/Desactivar notificaciones (como botón ON/OFF)
@app.post("/toggle_notificaciones/")
def toggle_notificaciones():
    global notificaciones_activas
    notificaciones_activas = not notificaciones_activas
    estado = "✅ ACTIVADAS" if notificaciones_activas else "⛔ DESACTIVADAS"
    return {"status": f"Notificaciones {estado}"}

# ---------------------------
# 📌 Función automática mensual
# ---------------------------
def enviar_mensaje_automatico():
    global notificaciones_activas
    if not notificaciones_activas:
        print("⛔ Notificaciones están desactivadas, no se enviará mensaje.")
        return

    hoy = datetime.date.today()
    mensaje = f"📅 Hoy es {hoy}\n"
    mensaje += f"📊 Progreso: {MESES_CUBIERTOS}/{TOTAL_MESES} completados.\n"
    mensaje += "🔔 Recordatorios pendientes:\n"

    for r in recordatorios_fijos:
        if r["monto"]:
            mensaje += f" - {r['titulo']} → ${r['monto']}\n"
        else:
            mensaje += f" - {r['titulo']}\n"

    try:
        client.messages.create(
            from_=twilio_number,
            body=mensaje,
            to=mi_numero
        )
        print("✅ Recordatorio mensual enviado a tu número")
    except Exception as e:
        print("❌ Error al enviar recordatorio:", e)

# ---------------------------
# 📌 Scheduler: día 29 de cada mes a las 9:00 AM
# ---------------------------
scheduler = BackgroundScheduler()
scheduler.add_job(enviar_mensaje_automatico, "cron", day=29, hour=9, minute=0)
scheduler.start()
