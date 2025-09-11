from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

# Aquí sigue tu código (FastAPI, Twilio, APScheduler, etc.)
# ...

# ---------------------------
# Servir archivos estáticos
# ---------------------------
app.mount("/static", StaticFiles(directory="static"), name="static")

# ---------------------------
# Configurar templates
# ---------------------------
templates = Jinja2Templates(directory="templates")

# ---------------------------
# Endpoint principal (usa tu static.html)
# ---------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("static.html", {"request": request})
