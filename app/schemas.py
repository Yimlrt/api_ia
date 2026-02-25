from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

class EstadoConversacion(str, Enum):
    activa     = "activa"
    finalizada = "finalizada"


class UsuarioCrear(BaseModel):
    nombre:   str       = Field(..., min_length=2, max_length=100, example="Juan Pérez")
    telefono: str       = Field(..., min_length=7, max_length=20,  example="+573001234567")
    email:    Optional[EmailStr] = None

    @field_validator("nombre")
    @classmethod
    def nombre_no_vacio(cls, v):
        if not v.strip():
            raise ValueError("El nombre no puede estar vacío")
        return v.strip()

    @field_validator("telefono")
    @classmethod
    def telefono_valido(cls, v):
        if not v.strip():
            raise ValueError("El teléfono no puede estar vacío")
        return v.strip()

class UsuarioRespuesta(BaseModel):
    id:             int
    nombre:         str
    telefono:       str
    email:          Optional[str]
    fecha_registro: datetime
    activo:         bool

    class Config:
        from_attributes = True



class ConversacionCrear(BaseModel):
    usuario_id: int  = Field(..., example=1)
    tema:       Optional[str] = Field(None, max_length=200, example="Inteligencia Artificial")

class ConversacionFinalizar(BaseModel):
    conversacion_id: int = Field(..., example=1)

class ConversacionRespuesta(BaseModel):
    id:           int
    usuario_id:   int
    tema:         Optional[str]
    estado:       EstadoConversacion
    fecha_inicio: datetime
    fecha_fin:    Optional[datetime]

    class Config:
        from_attributes = True


class MensajeCrear(BaseModel):
    conversacion_id: int  = Field(..., example=1)
    contenido:       str  = Field(..., min_length=1, example="¿Qué es la inteligencia artificial?")

    @field_validator("contenido")
    @classmethod
    def contenido_no_vacio(cls, v):
        if not v.strip():
            raise ValueError("El mensaje no puede estar vacío")
        return v.strip()

class MensajeRespuesta(BaseModel):
    id:              int
    conversacion_id: int
    rol:             str
    contenido:       str
    fecha_mensaje:   datetime

    class Config:
        from_attributes = True


class PreguntaAsistente(BaseModel):
    conversacion_id: int = Field(..., example=1)
    pregunta:        str = Field(..., min_length=1, example="Explícame qué es el machine learning")

    @field_validator("pregunta")
    @classmethod
    def pregunta_no_vacia(cls, v):
        if not v.strip():
            raise ValueError("La pregunta no puede estar vacía")
        return v.strip()

class RespuestaAsistente(BaseModel):
    conversacion_id: int
    pregunta:        str
    respuesta:       str
    fecha:           datetime