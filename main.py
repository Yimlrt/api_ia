from fastapi import FastAPI
from app.routes import usuarios, conversaciones, mensajes

app = FastAPI(
    title="API Asistente Virtual IA",
    description="API para gestión de usuarios, conversaciones y mensajes con TinyLlama",
    version="1.0.0"
)

app.include_router(usuarios.router, prefix="/api/v1/usuarios", tags=["Usuarios"])
app.include_router(conversaciones.router, prefix="/api/v1/conversaciones", tags=["Conversaciones"])
app.include_router(mensajes.router, prefix="/api/v1/mensajes", tags=["Mensajes"])

@app.get("/")
def root():
    return {"mensaje": "API Asistente Virtual IA - Activa ✅"}