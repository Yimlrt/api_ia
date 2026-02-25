from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import datetime
from fastapi import HTTPException, status
from app import models, schemas


class UsuarioService:

    def __init__(self, db: Session):
        self.db = db

    def crear(self, datos: schemas.UsuarioCrear) -> models.Usuario:
        # Verificar duplicados
        if self.db.query(models.Usuario).filter(models.Usuario.telefono == datos.telefono).first():
            raise HTTPException(status_code=400, detail="El teléfono ya está registrado")

        usuario = models.Usuario(**datos.model_dump())
        self.db.add(usuario)
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    def obtener_todos(self) -> list[models.Usuario]:
        return self.db.query(models.Usuario).filter(models.Usuario.activo == True).all()

    def obtener_por_id(self, usuario_id: int) -> models.Usuario:
        usuario = self.db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        return usuario

    def buscar(self, nombre: str = None, telefono: str = None, email: str = None):
        """Búsqueda por mínimo 3 parámetros"""
        query = self.db.query(models.Usuario)
        if nombre:
            query = query.filter(models.Usuario.nombre.ilike(f"%{nombre}%"))
        if telefono:
            query = query.filter(models.Usuario.telefono.ilike(f"%{telefono}%"))
        if email:
            query = query.filter(models.Usuario.email.ilike(f"%{email}%"))
        return query.all()



class ConversacionService:

    def __init__(self, db: Session):
        self.db = db

    def iniciar(self, datos: schemas.ConversacionCrear) -> models.Conversacion:
        # Verificar que el usuario existe
        UsuarioService(self.db).obtener_por_id(datos.usuario_id)

        conversacion = models.Conversacion(
            usuario_id=datos.usuario_id,
            tema=datos.tema,
            estado=models.EstadoConversacion.activa
        )
        self.db.add(conversacion)
        self.db.commit()
        self.db.refresh(conversacion)
        return conversacion

    def finalizar(self, conversacion_id: int) -> models.Conversacion:
        """
        Finalizar conversación: se registra la fecha_fin y se cambia estado.
        En asistentes virtuales, una conversación/sesión finaliza cuando:
        - El usuario manda un comando como 'salir', 'fin', 'bye'
        - Se llama explícitamente este endpoint
        - Pasa un tiempo de inactividad (se puede implementar con un job)
        """
        conv = self.db.query(models.Conversacion).filter(
            models.Conversacion.id == conversacion_id
        ).first()

        if not conv:
            raise HTTPException(status_code=404, detail="Conversación no encontrada")
        if conv.estado == models.EstadoConversacion.finalizada:
            raise HTTPException(status_code=400, detail="La conversación ya está finalizada")

        conv.estado    = models.EstadoConversacion.finalizada
        conv.fecha_fin = datetime.utcnow()
        self.db.commit()
        self.db.refresh(conv)
        return conv

    def obtener_todas(self) -> list[models.Conversacion]:
        return self.db.query(models.Conversacion).all()

    def buscar(
        self,
        usuario_id: int = None,
        estado: str = None,
        tema: str = None
    ) -> list[models.Conversacion]:
        """Búsqueda por 3 parámetros: usuario, estado, tema"""
        query = self.db.query(models.Conversacion)
        if usuario_id:
            query = query.filter(models.Conversacion.usuario_id == usuario_id)
        if estado:
            query = query.filter(models.Conversacion.estado == estado)
        if tema:
            query = query.filter(models.Conversacion.tema.ilike(f"%{tema}%"))
        return query.all()

    def obtener_por_id(self, conversacion_id: int) -> models.Conversacion:
        conv = self.db.query(models.Conversacion).filter(
            models.Conversacion.id == conversacion_id
        ).first()
        if not conv:
            raise HTTPException(status_code=404, detail="Conversación no encontrada")
        return conv


class MensajeService:

    def __init__(self, db: Session):
        self.db = db

    def _verificar_conversacion_activa(self, conversacion_id: int):
        conv = ConversacionService(self.db).obtener_por_id(conversacion_id)
        if conv.estado == models.EstadoConversacion.finalizada:
            raise HTTPException(
                status_code=400,
                detail="No se puede enviar mensajes a una conversación finalizada"
            )
        return conv

    def guardar_mensaje(self, conversacion_id: int, rol: str, contenido: str) -> models.Mensaje:
        mensaje = models.Mensaje(
            conversacion_id=conversacion_id,
            rol=rol,
            contenido=contenido
        )
        self.db.add(mensaje)
        self.db.commit()
        self.db.refresh(mensaje)
        return mensaje

    def obtener_historial(self, conversacion_id: int) -> list[models.Mensaje]:
        ConversacionService(self.db).obtener_por_id(conversacion_id)  # valida existencia
        return self.db.query(models.Mensaje).filter(
            models.Mensaje.conversacion_id == conversacion_id
        ).order_by(models.Mensaje.fecha_mensaje).all()

    def buscar_mensajes(
        self,
        conversacion_id: int = None,
        rol: str = None,
        contenido: str = None
    ) -> list[models.Mensaje]:
        """Búsqueda por 3 parámetros: conversación, rol, contenido"""
        query = self.db.query(models.Mensaje)
        if conversacion_id:
            query = query.filter(models.Mensaje.conversacion_id == conversacion_id)
        if rol:
            query = query.filter(models.Mensaje.rol == rol)
        if contenido:
            query = query.filter(models.Mensaje.contenido.ilike(f"%{contenido}%"))
        return query.all()