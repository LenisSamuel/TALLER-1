"""
Tests unitarios para los servicios de la capa de aplicación.

Usa mocks de los repositorios para probar la lógica de negocio
de ProductService y ChatService de forma aislada.
"""

import pytest
from datetime import datetime
from unittest.mock import MagicMock, AsyncMock

from src.domain.entities import Product, ChatMessage
from src.domain.exceptions import ProductNotFoundError
from src.application.product_service import ProductService
from src.application.chat_service import ChatService
from src.application.dtos import ProductDTO, ChatMessageRequestDTO


# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def producto_ejemplo():
    """Retorna un producto de ejemplo para usar en los tests."""
    return Product(
        id=1,
        name="Nike Air Zoom",
        brand="Nike",
        category="Running",
        size="42",
        color="Negro",
        price=120.0,
        stock=5,
        description="Zapatilla de running.",
    )


@pytest.fixture
def mock_product_repo(producto_ejemplo):
    """Crea un mock del repositorio de productos con datos de prueba."""
    repo = MagicMock()
    repo.get_all.return_value = [producto_ejemplo]
    repo.get_by_id.return_value = producto_ejemplo
    repo.get_by_brand.return_value = [producto_ejemplo]
    repo.get_by_category.return_value = [producto_ejemplo]
    repo.save.return_value = producto_ejemplo
    repo.delete.return_value = True
    return repo


@pytest.fixture
def mock_chat_repo():
    """Crea un mock del repositorio de chat."""
    repo = MagicMock()
    repo.get_recent_messages.return_value = []
    repo.save_message.side_effect = lambda m: m
    repo.get_session_history.return_value = []
    repo.delete_session_history.return_value = 3
    return repo


@pytest.fixture
def mock_ai_service():
    """Crea un mock del servicio de IA que retorna una respuesta fija."""
    service = MagicMock()
    service.generate_response = AsyncMock(
        return_value="¡Hola! Tengo varias opciones de running para ti."
    )
    return service


# ─── Tests de ProductService ──────────────────────────────────────────────────

class TestProductService:
    """Pruebas para el servicio de productos."""

    def test_get_all_products_retorna_lista(self, mock_product_repo, producto_ejemplo):
        """get_all_products() debe retornar todos los productos como DTOs."""
        service = ProductService(mock_product_repo)
        resultado = service.get_all_products()

        assert len(resultado) == 1
        assert resultado[0].name == producto_ejemplo.name
        mock_product_repo.get_all.assert_called_once()

    def test_get_product_by_id_existente(self, mock_product_repo, producto_ejemplo):
        """get_product_by_id() debe retornar el producto cuando existe."""
        service = ProductService(mock_product_repo)
        resultado = service.get_product_by_id(1)

        assert resultado.id == 1
        assert resultado.name == producto_ejemplo.name

    def test_get_product_by_id_no_existente(self, mock_product_repo):
        """get_product_by_id() debe lanzar ProductNotFoundError si no existe."""
        mock_product_repo.get_by_id.return_value = None
        service = ProductService(mock_product_repo)

        with pytest.raises(ProductNotFoundError):
            service.get_product_by_id(999)

    def test_get_available_products_filtra_sin_stock(self, mock_product_repo):
        """get_available_products() debe retornar solo productos con stock > 0."""
        sin_stock = Product(
            id=2, name="Zapato Agotado", brand="Puma", category="Casual",
            size="40", color="Rojo", price=50.0, stock=0,
            description="Sin stock.",
        )
        mock_product_repo.get_all.return_value = [
            Product(id=1, name="Con Stock", brand="Nike", category="Running",
                    size="42", color="Negro", price=100.0, stock=3,
                    description="Con stock."),
            sin_stock,
        ]
        service = ProductService(mock_product_repo)
        resultado = service.get_available_products()

        assert len(resultado) == 1
        assert resultado[0].name == "Con Stock"

    def test_delete_product_existente(self, mock_product_repo):
        """delete_product() debe retornar True al eliminar un producto existente."""
        service = ProductService(mock_product_repo)
        resultado = service.delete_product(1)
        assert resultado is True

    def test_delete_product_no_existente(self, mock_product_repo):
        """delete_product() debe lanzar ProductNotFoundError si no existe."""
        mock_product_repo.get_by_id.return_value = None
        service = ProductService(mock_product_repo)

        with pytest.raises(ProductNotFoundError):
            service.delete_product(999)


# ─── Tests de ChatService ─────────────────────────────────────────────────────

class TestChatService:
    """Pruebas para el servicio de chat."""

    @pytest.mark.asyncio
    async def test_process_message_retorna_respuesta(
        self, mock_product_repo, mock_chat_repo, mock_ai_service
    ):
        """process_message() debe retornar un DTO con la respuesta de la IA."""
        service = ChatService(mock_product_repo, mock_chat_repo, mock_ai_service)
        request = ChatMessageRequestDTO(
            session_id="sesion_test",
            message="Busco zapatos para correr",
        )

        resultado = await service.process_message(request)

        assert resultado.session_id == "sesion_test"
        assert resultado.user_message == "Busco zapatos para correr"
        assert "running" in resultado.assistant_message.lower() or len(resultado.assistant_message) > 0

    @pytest.mark.asyncio
    async def test_process_message_guarda_dos_mensajes(
        self, mock_product_repo, mock_chat_repo, mock_ai_service
    ):
        """process_message() debe guardar el mensaje del usuario y la respuesta."""
        service = ChatService(mock_product_repo, mock_chat_repo, mock_ai_service)
        request = ChatMessageRequestDTO(
            session_id="sesion_test",
            message="Hola",
        )

        await service.process_message(request)

        assert mock_chat_repo.save_message.call_count == 2

    def test_get_session_history(self, mock_product_repo, mock_chat_repo, mock_ai_service):
        """get_session_history() debe retornar el historial de la sesión."""
        mock_chat_repo.get_session_history.return_value = [
            ChatMessage(
                id=1, session_id="s1", role="user",
                message="Hola", timestamp=datetime.utcnow()
            )
        ]
        service = ChatService(mock_product_repo, mock_chat_repo, mock_ai_service)
        resultado = service.get_session_history("s1", limit=10)

        assert len(resultado) == 1
        assert resultado[0].role == "user"

    def test_clear_session_history(self, mock_product_repo, mock_chat_repo, mock_ai_service):
        """clear_session_history() debe retornar la cantidad de mensajes eliminados."""
        service = ChatService(mock_product_repo, mock_chat_repo, mock_ai_service)
        cantidad = service.clear_session_history("sesion_test")

        assert cantidad == 3
        mock_chat_repo.delete_session_history.assert_called_once_with("sesion_test")
