from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app.schemas import ConversacionCrear, ConversacionRespuesta
from app.services import ConversacionService

router = APIRouter()

@router.post("/iniciar", response_model=ConversacionRespuesta, status_code=201)
def iniciar_conversacion(datos: ConversacionCrear, db: Session = Depends(get_db)):
    """Inicia una nueva conversación (sesión) con el asistente"""
    return ConversacionService(db).iniciar(datos)

@router.put("/finalizar/{conversacion_id}", response_model=ConversacionRespuesta)
def finalizar_conversacion(conversacion_id: int, db: Session = Depends(get_db)):
    """
    Finaliza una conversación activa.
    Una conversación finaliza cuando:
    - El usuario envía 'salir', 'fin', 'adios', 'bye' desde WhatsApp
    - Se llama directamente este endpoint
    - Pasa tiempo de inactividad (configurable)
    """
    return ConversacionService(db).finalizar(conversacion_id)

@router.get("/", response_model=List[ConversacionRespuesta])
def listar_conversaciones(db: Session = Depends(get_db)):
    return ConversacionService(db).obtener_todas()

@router.get("/{conversacion_id}", response_model=ConversacionRespuesta)
def obtener_conversacion(conversacion_id: int, db: Session = Depends(get_db)):
    return ConversacionService(db).obtener_por_id(conversacion_id)

@router.get("/buscar/filtro", response_model=List[ConversacionRespuesta])
def buscar_conversaciones(
    usuario_id: Optional[int] = None,
    estado:     Optional[str] = None,
    tema:       Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Búsqueda por: usuario_id | estado (activa/finalizada) | tema"""
    return ConversacionService(db).buscar(usuario_id=usuario_id, estado=estado, tema=tema)