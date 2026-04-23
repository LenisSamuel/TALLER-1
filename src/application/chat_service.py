"""
Módulo del servicio de chat de la capa de aplicación.

Orquesta el flujo completo del chat: obtiene productos, recupera historial,
llama a la IA y guarda los mensajes.
"""

from datetime import datetime
from typing import List, Optional

from src.domain.entities import ChatMessage, ChatContext
from src.domain.repositories import IProductRepository, IChatRepository
from src.domain.exceptions import ChatServiceError
from src.application.dtos import (
    ChatMessageRequestDTO,
    ChatMessageResponseDTO,
    ChatHistoryDTO,
)


class ChatService:
    """
    Servicio de aplicación para gestionar el chat con IA.

    Orquesta la interacción entre el repositorio de productos,
    el repositorio de chat y el servicio de IA de Gemini para
    proporcionar respuestas contextuales a los usuarios.

    Attributes:
        product_repo (IProductRepository): Repositorio de productos.
        chat_repo (IChatRepository): Repositorio de mensajes de chat.
        ai_service: Servicio de IA (GeminiService) para generar respuestas.
    """

    def __init__(
        self,
        product_repo: IProductRepository,
        chat_repo: IChatRepository,
        ai_service,
    ):
        """
        Inicializa el servicio con sus dependencias inyectadas.

        Args:
            product_repo (IProductRepository): Repositorio de productos.
            chat_repo (IChatRepository): Repositorio de chat.
            ai_service: Servicio de IA para generar respuestas.
        """
        self.product_repo = product_repo
        self.chat_repo = chat_repo
        self.ai_service = ai_service

    async def process_message(
        self, request: ChatMessageRequestDTO
    ) -> ChatMessageResponseDTO:
        """
        Procesa un mensaje del usuario y genera una respuesta con IA.

        Flujo completo:
        1. Obtiene productos disponibles del repositorio.
        2. Recupera los últimos 6 mensajes del historial.
        3. Crea un ChatContext con el historial.
        4. Llama a la IA con el mensaje, productos y contexto.
        5. Guarda el mensaje del usuario y la respuesta de la IA.
        6. Retorna el DTO con la respuesta.

        Args:
            request (ChatMessageRequestDTO): Mensaje del usuario con session_id.

        Returns:
            ChatMessageResponseDTO: Respuesta generada por la IA con timestamp.

        Raises:
            ChatServiceError: Si hay un error al procesar el mensaje o
                              comunicarse con el servicio de IA.

        Example:
            >>> request = ChatMessageRequestDTO(
            ...     session_id="usuario_001",
            ...     message="Busco zapatos Nike para correr"
            ... )
            >>> response = await chat_service.process_message(request)
            >>> print(response.assistant_message)
            "Tengo varios modelos Nike disponibles para running..."
        """
        try:
            productos = self.product_repo.get_all()

            mensajes_recientes = self.chat_repo.get_recent_messages(
                request.session_id, count=6
            )

            contexto = ChatContext(messages=mensajes_recientes)

            respuesta_ia = await self.ai_service.generate_response(
                user_message=request.message,
                products=productos,
                context=contexto,
            )

            timestamp = datetime.utcnow()

            mensaje_usuario = ChatMessage(
                id=None,
                session_id=request.session_id,
                role="user",
                message=request.message,
                timestamp=timestamp,
            )
            self.chat_repo.save_message(mensaje_usuario)

            mensaje_asistente = ChatMessage(
                id=None,
                session_id=request.session_id,
                role="assistant",
                message=respuesta_ia,
                timestamp=timestamp,
            )
            self.chat_repo.save_message(mensaje_asistente)

            return ChatMessageResponseDTO(
                session_id=request.session_id,
                user_message=request.message,
                assistant_message=respuesta_ia,
                timestamp=timestamp,
            )

        except Exception as e:
            raise ChatServiceError(f"Error al procesar el mensaje: {str(e)}")

    def get_session_history(
        self, session_id: str, limit: Optional[int] = 10
    ) -> List[ChatHistoryDTO]:
        """
        Obtiene el historial de mensajes de una sesión.

        Args:
            session_id (str): Identificador de la sesión.
            limit (Optional[int]): Máximo de mensajes a retornar (por defecto 10).

        Returns:
            List[ChatHistoryDTO]: Lista de mensajes en orden cronológico.
        """
        mensajes = self.chat_repo.get_session_history(session_id, limit=limit)
        return [
            ChatHistoryDTO(
                id=m.id,
                role=m.role,
                message=m.message,
                timestamp=m.timestamp,
            )
            for m in mensajes
        ]

    def clear_session_history(self, session_id: str) -> int:
        """
        Elimina todo el historial de una sesión de chat.

        Args:
            session_id (str): Identificador de la sesión a limpiar.

        Returns:
            int: Número de mensajes eliminados.
        """
        return self.chat_repo.delete_session_history(session_id)
