"""
Configuración global de Pytest.

Define fixtures compartidas que pueden usarse en todos los archivos de test.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.infrastructure.db.database import Base


@pytest.fixture(scope="session")
def test_engine():
    """
    Crea un motor de base de datos en memoria para los tests.

    Usa SQLite en memoria (:memory:) para que los tests sean
    rápidos y no dejen archivos en disco.
    """
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_db(test_engine):
    """
    Crea una sesión de base de datos para cada test.

    Hace rollback al finalizar cada test para mantener
    los tests aislados entre sí.
    """
    TestSession = sessionmaker(bind=test_engine)
    session = TestSession()
    yield session
    session.rollback()
    session.close()
