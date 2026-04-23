"""
Módulo de configuración de la base de datos con SQLAlchemy.

Configura el motor de conexión, la sesión y la clase base para los modelos ORM.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from src.config import settings


engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Clase base de la que heredan todos los modelos ORM."""
    pass


def get_db():
    """
    Genera una sesión de base de datos para usar en los endpoints de FastAPI.

    Usa el patrón yield para garantizar que la sesión siempre se cierre,
    incluso si ocurre una excepción durante el procesamiento del request.

    Yields:
        Session: Sesión activa de SQLAlchemy.

    Example:
        En un endpoint de FastAPI:
        >>> @app.get("/productos")
        ... def get_productos(db: Session = Depends(get_db)):
        ...     return db.query(ProductModel).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Inicializa la base de datos creando todas las tablas definidas en los modelos.

    Esta función debe llamarse al arrancar la aplicación. Si las tablas ya
    existen, SQLAlchemy las omite sin borrar los datos existentes.
    Después de crear las tablas, carga los datos iniciales si la BD está vacía.

    Returns:
        None

    Note:
        Importa los modelos aquí para que SQLAlchemy los registre antes
        de llamar a create_all().
    """
    from src.infrastructure.db import models  # noqa: F401 - necesario para registrar modelos
    from src.infrastructure.db.init_data import load_initial_data

    Base.metadata.create_all(bind=engine)
    load_initial_data()
