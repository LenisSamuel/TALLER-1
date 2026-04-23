"""
Módulo de interfaces (contratos) para los repositorios del dominio.

Define QUÉ operaciones se pueden hacer con los datos, sin especificar
CÓMO se implementan. Las implementaciones concretas están en Infrastructure.
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from .entities import Product, ChatMessage


class IProductRepository(ABC):
    """
    Interfaz que define el contrato para acceder a productos.

    Cualquier implementación concreta (SQLite, PostgreSQL, en memoria)
    debe heredar de esta clase e implementar todos sus métodos.
    """

    @abstractmethod
    def get_all(self) -> List[Product]:
        """
        Obtiene todos los productos almacenados.

        Returns:
            List[Product]: Lista con todos los productos.
        """
        pass

    @abstractmethod
    def get_by_id(self, product_id: int) -> Optional[Product]:
        """
        Busca un producto por su identificador único.

        Args:
            product_id (int): ID del producto a buscar.

        Returns:
            Optional[Product]: El producto encontrado, o None si no existe.
        """
        pass

    @abstractmethod
    def get_by_brand(self, brand: str) -> List[Product]:
        """
        Obtiene todos los productos de una marca específica.

        Args:
            brand (str): Nombre de la marca (ej: "Nike", "Adidas").

        Returns:
            List[Product]: Lista de productos de esa marca.
        """
        pass

    @abstractmethod
    def get_by_category(self, category: str) -> List[Product]:
        """
        Obtiene todos los productos de una categoría específica.

        Args:
            category (str): Nombre de la categoría (ej: "Running", "Casual").

        Returns:
            List[Product]: Lista de productos de esa categoría.
        """
        pass

    @abstractmethod
    def save(self, product: Product) -> Product:
        """
        Guarda o actualiza un producto.

        Si el producto tiene ID, lo actualiza. Si no tiene ID, lo crea.

        Args:
            product (Product): Producto a guardar.

        Returns:
            Product: El producto guardado, con ID asignado si era nuevo.
        """
        pass

    @abstractmethod
    def delete(self, product_id: int) -> bool:
        """
        Elimina un producto por su ID.

        Args:
            product_id (int): ID del producto a eliminar.

        Returns:
            bool: True si se eliminó correctamente, False si no existía.
        """
        pass


class IChatRepository(ABC):
    """
    Interfaz que define el contrato para gestionar el historial de conversaciones.

    Permite guardar y recuperar mensajes de chat para mantener
    el contexto conversacional entre el usuario y la IA.
    """

    @abstractmethod
    def save_message(self, message: ChatMessage) -> ChatMessage:
        """
        Guarda un mensaje en el historial de la conversación.

        Args:
            message (ChatMessage): Mensaje a guardar.

        Returns:
            ChatMessage: El mensaje guardado, con ID asignado.
        """
        pass

    @abstractmethod
    def get_session_history(
        self, session_id: str, limit: Optional[int] = None
    ) -> List[ChatMessage]:
        """
        Obtiene el historial completo de una sesión de chat.

        Args:
            session_id (str): Identificador de la sesión.
            limit (Optional[int]): Si se especifica, retorna solo los últimos N mensajes.

        Returns:
            List[ChatMessage]: Mensajes en orden cronológico (más antiguos primero).
        """
        pass

    @abstractmethod
    def delete_session_history(self, session_id: str) -> int:
        """
        Elimina todo el historial de una sesión.

        Args:
            session_id (str): Identificador de la sesión a limpiar.

        Returns:
            int: Número de mensajes eliminados.
        """
        pass

    @abstractmethod
    def get_recent_messages(self, session_id: str, count: int) -> List[ChatMessage]:
        """
        Obtiene los últimos N mensajes de una sesión.

        Es el método clave para mantener el contexto conversacional
        sin sobrecargar el prompt de la IA con mensajes viejos.

        Args:
            session_id (str): Identificador de la sesión.
            count (int): Número de mensajes recientes a obtener.

        Returns:
            List[ChatMessage]: Mensajes en orden cronológico (más antiguos primero).
        """
        pass
