"""
Tests unitarios para las entidades del dominio.

Verifica que las validaciones y métodos de Product,
ChatMessage y ChatContext funcionan correctamente.
"""

import pytest
from datetime import datetime

from src.domain.entities import Product, ChatMessage, ChatContext


# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def producto_valido():
    """Retorna un producto con datos válidos para usar en los tests."""
    return Product(
        id=1,
        name="Nike Air Zoom",
        brand="Nike",
        category="Running",
        size="42",
        color="Negro",
        price=120.0,
        stock=5,
        description="Zapatilla de running con amortiguación Air Zoom.",
    )


@pytest.fixture
def mensaje_usuario():
    """Retorna un mensaje de usuario válido."""
    return ChatMessage(
        id=1,
        session_id="sesion_001",
        role="user",
        message="Hola, busco zapatos para correr",
        timestamp=datetime.utcnow(),
    )


@pytest.fixture
def mensaje_asistente():
    """Retorna un mensaje de asistente válido."""
    return ChatMessage(
        id=2,
        session_id="sesion_001",
        role="assistant",
        message="¡Hola! Tengo varias opciones de running.",
        timestamp=datetime.utcnow(),
    )


# ─── Tests de Product ─────────────────────────────────────────────────────────

class TestProduct:
    """Pruebas para la entidad Product."""

    def test_producto_valido_se_crea_correctamente(self, producto_valido):
        """Un producto con datos correctos debe crearse sin errores."""
        assert producto_valido.name == "Nike Air Zoom"
        assert producto_valido.price == 120.0
        assert producto_valido.stock == 5

    def test_precio_cero_lanza_error(self):
        """El precio igual a 0 debe lanzar ValueError."""
        with pytest.raises(ValueError, match="precio"):
            Product(
                id=None, name="Zapato", brand="Nike", category="Running",
                size="42", color="Negro", price=0, stock=5,
                description="Test",
            )

    def test_precio_negativo_lanza_error(self):
        """El precio negativo debe lanzar ValueError."""
        with pytest.raises(ValueError):
            Product(
                id=None, name="Zapato", brand="Nike", category="Running",
                size="42", color="Negro", price=-10.0, stock=5,
                description="Test",
            )

    def test_stock_negativo_lanza_error(self):
        """El stock negativo debe lanzar ValueError."""
        with pytest.raises(ValueError, match="stock"):
            Product(
                id=None, name="Zapato", brand="Nike", category="Running",
                size="42", color="Negro", price=100.0, stock=-1,
                description="Test",
            )

    def test_nombre_vacio_lanza_error(self):
        """El nombre vacío debe lanzar ValueError."""
        with pytest.raises(ValueError):
            Product(
                id=None, name="", brand="Nike", category="Running",
                size="42", color="Negro", price=100.0, stock=5,
                description="Test",
            )

    def test_is_available_con_stock(self, producto_valido):
        """is_available() debe retornar True si hay stock."""
        assert producto_valido.is_available() is True

    def test_is_available_sin_stock(self, producto_valido):
        """is_available() debe retornar False si stock es 0."""
        producto_valido.stock = 0
        assert producto_valido.is_available() is False

    def test_reduce_stock_funciona(self, producto_valido):
        """reduce_stock() debe descontar la cantidad correctamente."""
        producto_valido.reduce_stock(3)
        assert producto_valido.stock == 2

    def test_reduce_stock_insuficiente_lanza_error(self, producto_valido):
        """reduce_stock() debe lanzar ValueError si no hay suficiente stock."""
        with pytest.raises(ValueError, match="insuficiente"):
            producto_valido.reduce_stock(10)

    def test_reduce_stock_cantidad_invalida(self, producto_valido):
        """reduce_stock() con cantidad <= 0 debe lanzar ValueError."""
        with pytest.raises(ValueError):
            producto_valido.reduce_stock(0)

    def test_increase_stock_funciona(self, producto_valido):
        """increase_stock() debe agregar la cantidad correctamente."""
        producto_valido.increase_stock(10)
        assert producto_valido.stock == 15

    def test_increase_stock_cantidad_invalida(self, producto_valido):
        """increase_stock() con cantidad <= 0 debe lanzar ValueError."""
        with pytest.raises(ValueError):
            producto_valido.increase_stock(-5)


# ─── Tests de ChatMessage ─────────────────────────────────────────────────────

class TestChatMessage:
    """Pruebas para la entidad ChatMessage."""

    def test_mensaje_usuario_valido(self, mensaje_usuario):
        """Un mensaje de usuario válido debe crearse correctamente."""
        assert mensaje_usuario.role == "user"
        assert mensaje_usuario.is_from_user() is True
        assert mensaje_usuario.is_from_assistant() is False

    def test_mensaje_asistente_valido(self, mensaje_asistente):
        """Un mensaje de asistente válido debe crearse correctamente."""
        assert mensaje_asistente.role == "assistant"
        assert mensaje_asistente.is_from_assistant() is True
        assert mensaje_asistente.is_from_user() is False

    def test_rol_invalido_lanza_error(self):
        """Un rol diferente de 'user' o 'assistant' debe lanzar ValueError."""
        with pytest.raises(ValueError, match="rol"):
            ChatMessage(
                id=None, session_id="s1", role="admin",
                message="Hola", timestamp=datetime.utcnow(),
            )

    def test_mensaje_vacio_lanza_error(self):
        """Un mensaje vacío debe lanzar ValueError."""
        with pytest.raises(ValueError, match="mensaje"):
            ChatMessage(
                id=None, session_id="s1", role="user",
                message="", timestamp=datetime.utcnow(),
            )

    def test_session_id_vacio_lanza_error(self):
        """Un session_id vacío debe lanzar ValueError."""
        with pytest.raises(ValueError, match="session_id"):
            ChatMessage(
                id=None, session_id="", role="user",
                message="Hola", timestamp=datetime.utcnow(),
            )


# ─── Tests de ChatContext ─────────────────────────────────────────────────────

class TestChatContext:
    """Pruebas para el value object ChatContext."""

    def test_get_recent_messages_retorna_ultimos_n(self):
        """get_recent_messages() debe retornar solo los últimos max_messages."""
        mensajes = [
            ChatMessage(id=i, session_id="s1", role="user",
                        message=f"Mensaje {i}", timestamp=datetime.utcnow())
            for i in range(1, 9)  # 8 mensajes
        ]
        contexto = ChatContext(messages=mensajes, max_messages=6)
        recientes = contexto.get_recent_messages()
        assert len(recientes) == 6
        assert recientes[0].message == "Mensaje 3"

    def test_format_for_prompt_genera_texto_correcto(self, mensaje_usuario, mensaje_asistente):
        """format_for_prompt() debe generar el texto correcto."""
        contexto = ChatContext(messages=[mensaje_usuario, mensaje_asistente])
        texto = contexto.format_for_prompt()
        assert "Usuario:" in texto
        assert "Asistente:" in texto
        assert "busco zapatos para correr" in texto

    def test_format_for_prompt_vacio(self):
        """format_for_prompt() con lista vacía debe retornar string vacío."""
        contexto = ChatContext(messages=[])
        assert contexto.format_for_prompt() == ""
