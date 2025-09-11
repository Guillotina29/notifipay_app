from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from twilio.rest import Client
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.date import DateTrigger
import datetime
import os
from dotenv import load_dotenv

# ---------------------------
# Cargar variables de entorno
# ---------------------------
load_dotenv()

# ---------------------------
# Credenciales Twilio
# ---------------------------
account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_number = os.getenv("TWILIO_NUMBER")
mi_numero = os.getenv("MI_NUMERO")

client = Client(account_sid, auth_token)

# ---------------------------
# Inicializar FastAPI
# ---------------------------
app = FastAPI(
    title="Notifipay - API de Recordatorios Personalizados",
    description="Envía recordatorios automáticos por WhatsApp con fecha y hora personalizable.",
    version="2.0"
)

# ---------------------------
# Variables globales
# ---------------------------
recordatorios_fijos = [
    "💡 Pago luz",
    "🚰 Agua",
    "🏠 Alquiler",
    "💰 Ahorro",
    "🏡 Compra casa",
    "🛤️ Pago terreno"
]

notificaciones_activas = True
recordatorios_personalizados = []  # Lista de dicts: {'numero', 'mensaje', 'fecha'}

scheduler = BackgroundScheduler()
scheduler.start()

# ---------------------------
# Modelos
# ---------------------------
class Recordatorio(BaseModel):
    numero: str
    mensaje: str
    fecha: datetime.datetime  # Fecha y hora exacta del recordatorio

class ListaRecordatorios(BaseModel):
    recordatorios: list[Recordatorio]

# ---------------------------
# Funciones auxiliares
# ---------------------------
def enviar_mensaje(numero: str, mensaje: str):
    numero = numero.replace("-", "").replace(" ", "")
    try:
        client.messages.create(
            from_=twilio_number,
            body=mensaje,
            to="whatsapp:+" + numero
        )
        print(f"✅ Mensaje enviado a {numero}")
        return True
    except Exception as e:
        print(f"❌ Error al enviar mensaje a {numero}: {e}")
        return False

def programar_recordatorio(recordatorio: Recordatorio):
    if not notificaciones_activas:
        print("⛔ Notificaciones desactivadas, no se enviará este recordatorio")
        return
    trigger = DateTrigger(run_date=recordatorio.fecha)
    scheduler.add_job(enviar_mensaje, trigger=trigger, args=[recordatorio.numero, recordatorio.mensaje])
    print(f"⏰ Recordatorio programado para {recordatorio.fecha} a {recordatorio.numero}")

# ---------------------------
# Endpoints
# ---------------------------
@app.get("/", response_class=HTMLResponse)
def home():
    recordatorios_html = "".join([f"<li>{r}</li>" for r in recordatorios_fijos])
    return f"""
    <html>
    <head>
        <title>Notifipay - API de Recordatorios</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 0; padding: 0; background: #f4f6f8; color: #333; }}
            .container {{ max-width: 900px; margin: auto; padding: 40px; }}
            h1 {{ text-align: center; color: #007bff; }}
            h2 {{ color: #007bff; }}
            ul {{ list-style-type: none; padding: 0; }}
            li {{ background: #fff; margin: 10px 0; padding: 10px 15px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
            .buttons {{ display: flex; flex-wrap: wrap; justify-content: space-around; margin-top: 30px; }}
            .buttons a {{ text-decoration: none; background-color: #007bff; color: white; padding: 15px 25px; border-radius: 8px; margin: 10px; font-weight: bold; transition: background-color 0.3s; }}
            .buttons a:hover {{ background-color: #0056b3; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 Bienvenido a Notifipay API</h1>
            <p>Envía recordatorios automáticos por WhatsApp con fecha y hora personalizada.</p>
            <div class="buttons">
                <a href="/docs" target="_blank">📄 Ir a Swagger UI</a>
                <a href="/toggle_notificaciones/">🔔 ON/OFF Notificaciones</a>
                <a href="/enviar_a_mi_numero/">✉️ Enviar mensaje de prueba</a>
            </div>
            <h2>📌 Recordatorios fijos</h2>
            <ul>{recordatorios_html}</ul>
            <h2>💡 Recordatorios personalizados</h2>
            <p>Se pueden enviar usando el endpoint <code>/recordatorio/</code> o <code>/recordatorios/</code>.</p>
        </div>
    </body>
    </html>
    """

@app.get("/enviar_a_mi_numero/")
def enviar_a_mi_numero():
    mensaje = "🚀 Hola, mensaje desde la ruta manual."
    enviar_mensaje(mi_numero, mensaje)
    return {"status": "✅ Mensaje enviado a tu número", "mensaje": mensaje}

@app.post("/recordatorio/")
def crear_recordatorio(recordatorio: Recordatorio):
    recordatorios_personalizados.append(recordatorio)
    programar_recordatorio(recordatorio)
    return {"status": "✅ Recordatorio creado", "numero": recordatorio.numero, "fecha": recordatorio.fecha, "mensaje": recordatorio.mensaje}

@app.post("/recordatorios/")
def crear_varios(recordatorios: ListaRecordatorios):
    resultados = []
    for r in recordatorios.recordatorios:
        recordatorios_personalizados.append(r)
        programar_recordatorio(r)
        resultados.append({"numero": r.numero, "fecha": r.fecha, "status": "✅ Programado"})
    return {"resultados": resultados}

@app.post("/toggle_notificaciones/")
def toggle_notificaciones():
    global notificaciones_activas
    notificaciones_activas = not notificaciones_activas
    estado = "✅ ACTIVADAS" if notificaciones_activas else "⛔ DESACTIVADAS"
    return {"status": f"Notificaciones {estado}"}

@app.get("/listar_recordatorios/")
def listar_recordatorios():
    lista = [{"numero": r.numero, "fecha": r.fecha, "mensaje": r.mensaje} for r in recordatorios_personalizados]
    return {"recordatorios_programados": lista}

@app.post("/eliminar_recordatorio/")
def eliminar_recordatorio(numero: str, fecha: datetime.datetime):
    global recordatorios_personalizados
    recordatorios_personalizados = [r for r in recordatorios_personalizados if not (r.numero==numero and r.fecha==fecha)]
    return {"status": "✅ Recordatorio eliminado si existía", "numero": numero, "fecha": fecha}
