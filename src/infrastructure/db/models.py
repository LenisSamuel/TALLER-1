"""
Módulo de modelos ORM de la base de datos.

Define las tablas de la base de datos usando SQLAlchemy.
Cada clase representa una tabla con sus columnas.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Index

from src.infrastructure.db.database import Base


class ProductModel(Base):
    """
    Modelo ORM que representa la tabla 'products' en la base de datos.

    Almacena la información de cada zapato disponible en el e-commerce.

    Attributes:
        id (int): Clave primaria, autoincremental.
        name (str): Nombre del producto (máx 200 caracteres).
        brand (str): Marca del producto (máx 100 caracteres).
        category (str): Categoría del producto (máx 100 caracteres).
        size (str): Talla del zapato (máx 20 caracteres).
        color (str): Color del producto (máx 50 caracteres).
        price (float): Precio en dólares.
        stock (int): Cantidad disponible en inventario.
        description (str): Descripción detallada del producto.
    """

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    brand = Column(String(100), index=True)
    category = Column(String(100), index=True)
    size = Column(String(20))
    color = Column(String(50))
    price = Column(Float)
    stock = Column(Integer, default=0)
    description = Column(Text)


class ChatMemoryModel(Base):
    """
    Modelo ORM que representa la tabla 'chat_memory' en la base de datos.

    Almacena cada mensaje del historial de conversaciones entre los
    usuarios y el asistente de IA.

    Attributes:
        id (int): Clave primaria, autoincremental.
        session_id (str): Identificador único de la sesión del usuario.
        role (str): Quién envió el mensaje ('user' o 'assistant').
        message (str): Contenido del mensaje.
        timestamp (datetime): Fecha y hora en que se envió el mensaje.
    """

    __tablename__ = "chat_memory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(100), nullable=False, index=True)
    role = Column(String(20), nullable=False)
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
