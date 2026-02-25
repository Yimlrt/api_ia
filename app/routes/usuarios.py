from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app.schemas import UsuarioCrear, UsuarioRespuesta
from app.services import UsuarioService

router = APIRouter()

@router.post("/", response_model=UsuarioRespuesta, status_code=201)
def crear_usuario(datos: UsuarioCrear, db: Session = Depends(get_db)):
    return UsuarioService(db).crear(datos)

@router.get("/", response_model=List[UsuarioRespuesta])
def listar_usuarios(db: Session = Depends(get_db)):
    return UsuarioService(db).obtener_todos()

@router.get("/{usuario_id}", response_model=UsuarioRespuesta)
def obtener_usuario(usuario_id: int, db: Session = Depends(get_db)):
    return UsuarioService(db).obtener_por_id(usuario_id)

@router.get("/buscar/filtro", response_model=List[UsuarioRespuesta])
def buscar_usuarios(
    nombre:   Optional[str] = None,
    telefono: Optional[str] = None,
    email:    Optional[str] = None,
    db: Session = Depends(get_db)
):
    return UsuarioService(db).buscar(nombre=nombre, telefono=telefono, email=email)