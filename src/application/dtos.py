"""
Módulo de DTOs (Data Transfer Objects) de la capa de aplicación.

Los DTOs usan Pydantic para validar automáticamente los datos
que entran y salen de la API.
"""

from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime


class ProductDTO(BaseModel):
    """
    DTO para transferir datos de un producto entre capas.

    Pydantic valida automáticamente los tipos de datos. Se usa tanto
    para recibir datos de creación como para retornar productos al cliente.

    Attributes:
        id (Optional[int]): ID del producto (None si es nuevo).
        name (str): Nombre del producto.
        brand (str): Marca del producto.
        category (str): Categoría del producto.
        size (str): Talla del zapato.
        color (str): Color del producto.
        price (float): Precio en dólares.
        stock (int): Cantidad en inventario.
        description (str): Descripción del producto.
    """

    id: Optional[int] = None
    name: str
    brand: str
    category: str
    size: str
    color: str
    price: float
    stock: int
    description: str

    @validator("price")
    def price_must_be_positive(cls, v):
        """
        Valida que el precio sea mayor a 0.

        Args:
            v (float): Valor del precio a validar.

        Returns:
            float: El precio validado.

        Raises:
            ValueError: Si el precio es menor o igual a 0.
        """
        if v <= 0:
            raise ValueError("El precio debe ser mayor a 0")
        return v

    @validator("stock")
    def stock_must_be_non_negative(cls, v):
        """
        Valida que el stock no sea negativo.

        Args:
            v (int): Valor del stock a validar.

        Returns:
            int: El stock validado.

        Raises:
            ValueError: Si el stock es negativo.
        """
        if v < 0:
            raise ValueError("El stock no puede ser negativo")
        return v

    class Config:
        """Configuración del modelo Pydantic."""
        from_attributes = True


class ChatMessageRequestDTO(BaseModel):
    """
    DTO para recibir un mensaje del usuario en el endpoint de chat.

    Attributes:
        session_id (str): Identificador único de la sesión del usuario.
        message (str): Texto del mensaje enviado por el usuario.
    """

    session_id: str
    message: str

    @validator("message")
    def message_not_empty(cls, v):
        """
        Valida que el mensaje no esté vacío.

        Args:
            v (str): Texto del mensaje.

        Returns:
            str: El mensaje validado.

        Raises:
            ValueError: Si el mensaje está vacío o solo tiene espacios.
        """
        if not v or not v.strip():
            raise ValueError("El mensaje no puede estar vacío")
        return v.strip()

    @validator("session_id")
    def session_id_not_empty(cls, v):
        """
        Valida que el session_id no esté vacío.

        Args:
            v (str): Identificador de sesión.

        Returns:
            str: El session_id validado.

        Raises:
            ValueError: Si el session_id está vacío.
        """
        if not v or not v.strip():
            raise ValueError("El session_id no puede estar vacío")
        return v.strip()


class ChatMessageResponseDTO(BaseModel):
    """
    DTO para retornar la respuesta del chat al cliente.

    Contiene tanto el mensaje del usuario como la respuesta
    generada por la IA.

    Attributes:
        session_id (str): Identificador de la sesión.
        user_message (str): Mensaje original del usuario.
        assistant_message (str): Respuesta generada por la IA.
        timestamp (datetime): Fecha y hora de la respuesta.
    """

    session_id: str
    user_message: str
    assistant_message: str
    timestamp: datetime


class ChatHistoryDTO(BaseModel):
    """
    DTO para mostrar un mensaje del historial de chat.

    Se usa en el endpoint GET /chat/history/{session_id}.

    Attributes:
        id (int): ID del mensaje.
        role (str): Quién envió el mensaje ('user' o 'assistant').
        message (str): Contenido del mensaje.
        timestamp (datetime): Fecha y hora del mensaje.
    """

    id: int
    role: str
    message: str
    timestamp: datetime

    class Config:
        """Configuración del modelo Pydantic."""
        from_attributes = True
