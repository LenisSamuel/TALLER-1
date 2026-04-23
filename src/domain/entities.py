"""
Módulo de entidades del dominio.

Contiene las clases principales del negocio: Product, ChatMessage y ChatContext.
Estas clases no dependen de frameworks ni bases de datos.
"""

from dataclasses import dataclass, field
from typing import Optional, List
from datetime import datetime


@dataclass
class Product:
    """
    Entidad que representa un producto (zapato) en el e-commerce.

    Encapsula la lógica de negocio relacionada con productos,
    incluyendo validaciones de precio, stock y disponibilidad.

    Attributes:
        id (Optional[int]): Identificador único del producto.
        name (str): Nombre del producto.
        brand (str): Marca del producto (Nike, Adidas, etc.).
        category (str): Categoría (Running, Casual, Formal).
        size (str): Talla del zapato.
        color (str): Color del producto.
        price (float): Precio en dólares, debe ser mayor a 0.
        stock (int): Cantidad disponible en inventario, no puede ser negativo.
        description (str): Descripción del producto.
    """

    id: Optional[int]
    name: str
    brand: str
    category: str
    size: str
    color: str
    price: float
    stock: int
    description: str

    def __post_init__(self):
        """
        Valida los datos del producto al crearlo.

        Raises:
            ValueError: Si el precio es menor o igual a 0.
            ValueError: Si el stock es negativo.
            ValueError: Si el nombre está vacío.
        """
        if not self.name or not self.name.strip():
            raise ValueError("El nombre del producto no puede estar vacío.")
        if self.price <= 0:
            raise ValueError(f"El precio debe ser mayor a 0. Se recibió: {self.price}")
        if self.stock < 0:
            raise ValueError(f"El stock no puede ser negativo. Se recibió: {self.stock}")

    def is_available(self) -> bool:
        """
        Verifica si el producto tiene stock disponible para la venta.

        Returns:
            bool: True si stock > 0, False en caso contrario.

        Example:
            >>> producto = Product(id=1, name="Nike Air", brand="Nike", category="Running",
            ...                    size="42", color="Negro", price=120.0, stock=5, description="...")
            >>> producto.is_available()
            True
        """
        return self.stock > 0

    def reduce_stock(self, quantity: int) -> None:
        """
        Reduce el stock del producto en la cantidad indicada.

        Se usa cuando se realiza una venta. Valida que haya suficiente
        stock antes de reducir.

        Args:
            quantity (int): Cantidad a descontar del stock. Debe ser positivo.

        Raises:
            ValueError: Si quantity es menor o igual a 0.
            ValueError: Si no hay suficiente stock disponible.

        Example:
            >>> producto.reduce_stock(2)
            >>> print(producto.stock)  # era 5, ahora es 3
            3
        """
        if quantity <= 0:
            raise ValueError("La cantidad a reducir debe ser mayor a 0.")
        if quantity > self.stock:
            raise ValueError(
                f"Stock insuficiente. Disponible: {self.stock}, solicitado: {quantity}"
            )
        self.stock -= quantity

    def increase_stock(self, quantity: int) -> None:
        """
        Aumenta el stock del producto en la cantidad indicada.

        Se usa cuando llega nuevo inventario.

        Args:
            quantity (int): Cantidad a agregar al stock. Debe ser positivo.

        Raises:
            ValueError: Si quantity es menor o igual a 0.

        Example:
            >>> producto.increase_stock(10)
            >>> print(producto.stock)  # era 5, ahora es 15
            15
        """
        if quantity <= 0:
            raise ValueError("La cantidad a agregar debe ser mayor a 0.")
        self.stock += quantity


@dataclass
class ChatMessage:
    """
    Entidad que representa un mensaje dentro de una conversación de chat.

    Cada mensaje pertenece a una sesión (usuario) y tiene un rol que
    indica si fue enviado por el usuario o por el asistente de IA.

    Attributes:
        id (Optional[int]): Identificador único del mensaje.
        session_id (str): Identificador de la sesión del usuario.
        role (str): Quién envió el mensaje: 'user' o 'assistant'.
        message (str): Contenido del mensaje.
        timestamp (datetime): Fecha y hora en que se envió el mensaje.
    """

    id: Optional[int]
    session_id: str
    role: str
    message: str
    timestamp: datetime

    def __post_init__(self):
        """
        Valida los datos del mensaje al crearlo.

        Raises:
            ValueError: Si role no es 'user' ni 'assistant'.
            ValueError: Si message está vacío.
            ValueError: Si session_id está vacío.
        """
        if self.role not in ("user", "assistant"):
            raise ValueError(
                f"El rol debe ser 'user' o 'assistant'. Se recibió: '{self.role}'"
            )
        if not self.message or not self.message.strip():
            raise ValueError("El mensaje no puede estar vacío.")
        if not self.session_id or not self.session_id.strip():
            raise ValueError("El session_id no puede estar vacío.")

    def is_from_user(self) -> bool:
        """
        Indica si el mensaje fue enviado por el usuario.

        Returns:
            bool: True si role == 'user'.
        """
        return self.role == "user"

    def is_from_assistant(self) -> bool:
        """
        Indica si el mensaje fue enviado por el asistente de IA.

        Returns:
            bool: True si role == 'assistant'.
        """
        return self.role == "assistant"


@dataclass
class ChatContext:
    """
    Value Object que encapsula el contexto de una conversación.

    Mantiene los mensajes recientes para que la IA tenga "memoria"
    de la conversación y pueda dar respuestas coherentes.

    Attributes:
        messages (List[ChatMessage]): Lista de mensajes de la conversación.
        max_messages (int): Número máximo de mensajes a considerar (por defecto 6).
    """

    messages: List[ChatMessage]
    max_messages: int = 6

    def get_recent_messages(self) -> List[ChatMessage]:
        """
        Retorna los últimos N mensajes de la conversación.

        Returns:
            List[ChatMessage]: Los últimos max_messages mensajes.

        Example:
            >>> contexto.get_recent_messages()
            [ChatMessage(...), ChatMessage(...)]
        """
        return self.messages[-self.max_messages :]

    def format_for_prompt(self) -> str:
        """
        Formatea el historial de conversación para incluirlo en el prompt de la IA.

        Genera un texto con el historial en el formato:
        "Usuario: mensaje
        Asistente: respuesta
        ..."

        Returns:
            str: Historial formateado como texto plano.

        Example:
            >>> print(contexto.format_for_prompt())
            Usuario: Hola, busco zapatos
            Asistente: ¡Hola! Tengo varias opciones...
        """
        lines = []
        for msg in self.get_recent_messages():
            if msg.is_from_user():
                lines.append(f"Usuario: {msg.message}")
            else:
                lines.append(f"Asistente: {msg.message}")
        return "\n".join(lines)
