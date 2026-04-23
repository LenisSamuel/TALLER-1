"""
Módulo de la implementación concreta del repositorio de chat.

Implementa IChatRepository usando SQLAlchemy y SQLite para
persistir el historial de conversaciones.
"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from src.domain.entities import ChatMessage
from src.domain.repositories import IChatRepository
from src.infrastructure.db.models import ChatMemoryModel


class SQLChatRepository(IChatRepository):
    """
    Implementación concreta del repositorio de chat usando SQLAlchemy.

    Persiste y recupera mensajes de la tabla 'chat_memory' en SQLite,
    manteniendo el historial de conversaciones por sesión.

    Attributes:
        db (Session): Sesión activa de SQLAlchemy.
    """

    def __init__(self, db: Session):
        """
        Inicializa el repositorio con una sesión de base de datos.

        Args:
            db (Session): Sesión de SQLAlchemy inyectada por FastAPI.
        """
        self.db = db

    def save_message(self, message: ChatMessage) -> ChatMessage:
        """
        Guarda un mensaje en la tabla chat_memory.

        Args:
            message (ChatMessage): Mensaje a guardar.

        Returns:
            ChatMessage: El mensaje guardado con su ID asignado.
        """
        modelo = self._entity_to_model(message)
        self.db.add(modelo)
        self.db.commit()
        self.db.refresh(modelo)
        return self._model_to_entity(modelo)

    def get_session_history(
        self, session_id: str, limit: Optional[int] = None
    ) -> List[ChatMessage]:
        """
        Obtiene el historial de mensajes de una sesión en orden cronológico.

        Args:
            session_id (str): Identificador de la sesión.
            limit (Optional[int]): Si se especifica, retorna solo los últimos N mensajes.

        Returns:
            List[ChatMessage]: Mensajes en orden cronológico (más antiguos primero).
        """
        query = (
            self.db.query(ChatMemoryModel)
            .filter(ChatMemoryModel.session_id == session_id)
            .order_by(ChatMemoryModel.timestamp.asc())
        )

        if limit is not None:
            total = query.count()
            if total > limit:
                query = query.offset(total - limit)

        modelos = query.all()
        return [self._model_to_entity(m) for m in modelos]

    def delete_session_history(self, session_id: str) -> int:
        """
        Elimina todos los mensajes de una sesión de la base de datos.

        Args:
            session_id (str): Identificador de la sesión a limpiar.

        Returns:
            int: Número de mensajes eliminados.
        """
        cantidad = (
            self.db.query(ChatMemoryModel)
            .filter(ChatMemoryModel.session_id == session_id)
            .count()
        )
        self.db.query(ChatMemoryModel).filter(
            ChatMemoryModel.session_id == session_id
        ).delete()
        self.db.commit()
        return cantidad

    def get_recent_messages(self, session_id: str, count: int) -> List[ChatMessage]:
        """
        Obtiene los últimos N mensajes de una sesión en orden cronológico.

        Primero obtiene los más recientes (orden descendente) y luego
        invierte la lista para que queden en orden cronológico correcto.

        Args:
            session_id (str): Identificador de la sesión.
            count (int): Número de mensajes recientes a obtener.

        Returns:
            List[ChatMessage]: Mensajes en orden cronológico (más antiguos primero).
        """
        modelos = (
            self.db.query(ChatMemoryModel)
            .filter(ChatMemoryModel.session_id == session_id)
            .order_by(ChatMemoryModel.timestamp.desc())
            .limit(count)
            .all()
        )
        modelos.reverse()
        return [self._model_to_entity(m) for m in modelos]

    def _model_to_entity(self, modelo: ChatMemoryModel) -> ChatMessage:
        """
        Convierte un modelo ORM de SQLAlchemy en una entidad del dominio.

        Args:
            modelo (ChatMemoryModel): Modelo ORM de la base de datos.

        Returns:
            ChatMessage: Entidad del dominio.
        """
        return ChatMessage(
            id=modelo.id,
            session_id=modelo.session_id,
            role=modelo.role,
            message=modelo.message,
            timestamp=modelo.timestamp or datetime.utcnow(),
        )

    def _entity_to_model(self, entity: ChatMessage) -> ChatMemoryModel:
        """
        Convierte una entidad del dominio en un modelo ORM de SQLAlchemy.

        Args:
            entity (ChatMessage): Entidad del dominio.

        Returns:
            ChatMemoryModel: Modelo ORM listo para guardar en la base de datos.
        """
        return ChatMemoryModel(
            session_id=entity.session_id,
            role=entity.role,
            message=entity.message,
            timestamp=entity.timestamp,
        )
