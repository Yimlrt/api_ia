from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
import httpx

from app.database import get_db
from app.schemas import MensajeRespuesta, PreguntaAsistente, RespuestaAsistente
from app.services import MensajeService, ConversacionService

router = APIRouter()

#tinyllama url
TINYLLAMA_URL = "http://localhost:8080/completion"  # o la URL en nube


@router.post("/preguntar", response_model=RespuestaAsistente)
async def preguntar_asistente(datos: PreguntaAsistente, db: Session = Depends(get_db)):
    """
    Envía una pregunta al asistente TinyLlama:
    1. Valida conversación activa
    2. Guarda mensaje del usuario
    3. Consulta al modelo TinyLlama
    4. Guarda respuesta del asistente
    5. Retorna la respuesta
    """
    svc = MensajeService(db)
    
   
    svc._verificar_conversacion_activa(datos.conversacion_id)

   
    palabras_fin = {"salir", "fin", "adios", "adiós", "bye", "exit", "terminar"}
    if datos.pregunta.strip().lower() in palabras_fin:
        ConversacionService(db).finalizar(datos.conversacion_id)
        svc.guardar_mensaje(datos.conversacion_id, "usuario", datos.pregunta)
        respuesta_text = "¡Hasta luego! La conversación ha finalizado. 👋"
        svc.guardar_mensaje(datos.conversacion_id, "asistente", respuesta_text)
        return RespuestaAsistente(
            conversacion_id=datos.conversacion_id,
            pregunta=datos.pregunta,
            respuesta=respuesta_text,
            fecha=datetime.utcnow()
        )

   
    svc.guardar_mensaje(datos.conversacion_id, "usuario", datos.pregunta)

   
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(TINYLLAMA_URL, json={"prompt": datos.pregunta})
            respuesta_text = response.json().get("content", "Sin respuesta del modelo")
    except Exception as e:
        respuesta_text = f"[Error al conectar con el modelo: {str(e)}]"

 
    svc.guardar_mensaje(datos.conversacion_id, "asistente", respuesta_text)

    return RespuestaAsistente(
        conversacion_id=datos.conversacion_id,
        pregunta=datos.pregunta,
        respuesta=respuesta_text,
        fecha=datetime.utcnow()
    )


@router.get("/historial/{conversacion_id}", response_model=List[MensajeRespuesta])
def historial_conversacion(conversacion_id: int, db: Session = Depends(get_db)):
    """Retorna todos los mensajes de una conversación"""
    return MensajeService(db).obtener_historial(conversacion_id)


@router.get("/buscar/filtro", response_model=List[MensajeRespuesta])
def buscar_mensajes(
    conversacion_id: Optional[int] = None,
    rol:             Optional[str] = None,
    contenido:       Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Búsqueda por: conversacion_id | rol (usuario/asistente) | contenido"""
    return MensajeService(db).buscar_mensajes(
        conversacion_id=conversacion_id,
        rol=rol,
        contenido=contenido
    )