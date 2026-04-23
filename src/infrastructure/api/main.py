"""
Módulo principal de la API REST con FastAPI.

Define todos los endpoints del e-commerce y configura la aplicación.
"""

from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from src.infrastructure.db.database import get_db, init_db
from src.infrastructure.repositories.product_repository import SQLProductRepository
from src.infrastructure.repositories.chat_repository import SQLChatRepository
from src.infrastructure.llm_providers.gemini_service import GeminiService
from src.application.product_service import ProductService
from src.application.chat_service import ChatService
from src.application.dtos import (
    ProductDTO,
    ChatMessageRequestDTO,
    ChatMessageResponseDTO,
    ChatHistoryDTO,
)
from src.domain.exceptions import ProductNotFoundError, ChatServiceError


app = FastAPI(
    title="E-commerce Zapatos con Chat IA",
    description=(
        "API REST de e-commerce de zapatos con asistente conversacional "
        "potenciado por Google Gemini AI. Construida con Clean Architecture."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    """
    Evento que se ejecuta al iniciar la aplicación.

    Inicializa la base de datos, crea las tablas necesarias
    y carga los datos iniciales de productos si la BD está vacía.
    """
    init_db()


@app.get("/", tags=["General"])
def root():
    """
    Endpoint raíz con información básica de la API.

    Returns:
        dict: Información general de la API y lista de endpoints disponibles.

    Example:
        GET /
        Response: {"nombre": "E-commerce Zapatos con Chat IA", ...}
    """
    return {
        "nombre": "E-commerce Zapatos con Chat IA",
        "version": "1.0.0",
        "descripcion": "API REST con chat inteligente usando Google Gemini AI",
        "endpoints": {
            "productos": "/products",
            "chat": "/chat",
            "documentacion": "/docs",
        },
    }


@app.get("/health", tags=["General"])
def health_check():
    """
    Endpoint de verificación del estado de la API.

    Retorna el estado actual de la aplicación y la hora del servidor.
    Útil para monitoreo y health checks de Docker.

    Returns:
        dict: Estado de la API y timestamp actual.

    Example:
        GET /health
        Response: {"status": "ok", "timestamp": "2024-01-15T10:30:00"}
    """
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


@app.get("/products", response_model=List[ProductDTO], tags=["Productos"])
def get_products(db: Session = Depends(get_db)):
    """
    Obtiene la lista completa de productos disponibles en el e-commerce.

    Retorna todos los productos registrados en la base de datos,
    incluyendo aquellos sin stock.

    Args:
        db (Session): Sesión de base de datos inyectada por FastAPI.

    Returns:
        List[ProductDTO]: Lista de todos los productos con su información completa.

    Example:
        GET /products
        Response: [
            {"id": 1, "name": "Air Zoom Pegasus 40", "brand": "Nike", "price": 120.0, ...},
            {"id": 2, "name": "Ultraboost 22", "brand": "Adidas", "price": 150.0, ...}
        ]
    """
    repo = SQLProductRepository(db)
    service = ProductService(repo)
    return service.get_all_products()


@app.get("/products/{product_id}", response_model=ProductDTO, tags=["Productos"])
def get_product(product_id: int, db: Session = Depends(get_db)):
    """
    Obtiene un producto específico por su ID.

    Args:
        product_id (int): Identificador único del producto.
        db (Session): Sesión de base de datos inyectada por FastAPI.

    Returns:
        ProductDTO: El producto encontrado con toda su información.

    Raises:
        HTTPException 404: Si no existe ningún producto con ese ID.

    Example:
        GET /products/1
        Response: {"id": 1, "name": "Air Zoom Pegasus 40", "price": 120.0, ...}
    """
    repo = SQLProductRepository(db)
    service = ProductService(repo)
    try:
        return service.get_product_by_id(product_id)
    except ProductNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/chat", response_model=ChatMessageResponseDTO, tags=["Chat IA"])
async def chat(request: ChatMessageRequestDTO, db: Session = Depends(get_db)):
    """
    Procesa un mensaje del usuario y retorna una respuesta generada por IA.

    Flujo:
    1. Recibe el mensaje y el session_id del usuario.
    2. Obtiene el inventario de productos disponibles.
    3. Recupera el historial de la conversación.
    4. Llama a Google Gemini AI con el contexto completo.
    5. Guarda el intercambio en la base de datos.
    6. Retorna la respuesta de la IA.

    Args:
        request (ChatMessageRequestDTO): Cuerpo del request con session_id y message.
        db (Session): Sesión de base de datos inyectada por FastAPI.

    Returns:
        ChatMessageResponseDTO: Respuesta de la IA con el mensaje original y timestamp.

    Raises:
        HTTPException 500: Si ocurre un error al procesar el mensaje o comunicarse con la IA.

    Example:
        POST /chat
        Body: {"session_id": "usuario_001", "message": "Busco zapatos Nike para correr"}
        Response: {
            "session_id": "usuario_001",
            "user_message": "Busco zapatos Nike para correr",
            "assistant_message": "Tengo dos modelos Nike perfectos para running...",
            "timestamp": "2024-01-15T10:30:00"
        }
    """
    product_repo = SQLProductRepository(db)
    chat_repo = SQLChatRepository(db)

    try:
        ai_service = GeminiService()
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))

    service = ChatService(product_repo, chat_repo, ai_service)

    try:
        return await service.process_message(request)
    except ChatServiceError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado al procesar el chat: {str(e)}",
        )


@app.get(
    "/chat/history/{session_id}",
    response_model=List[ChatHistoryDTO],
    tags=["Chat IA"],
)
def get_chat_history(
    session_id: str,
    limit: Optional[int] = 10,
    db: Session = Depends(get_db),
):
    """
    Obtiene el historial de mensajes de una sesión de chat.

    Retorna los mensajes en orden cronológico (del más antiguo al más reciente).

    Args:
        session_id (str): Identificador de la sesión del usuario.
        limit (int): Número máximo de mensajes a retornar (por defecto 10).
        db (Session): Sesión de base de datos inyectada por FastAPI.

    Returns:
        List[ChatHistoryDTO]: Lista de mensajes del historial de la sesión.

    Example:
        GET /chat/history/usuario_001?limit=5
        Response: [
            {"id": 1, "role": "user", "message": "Hola", "timestamp": "..."},
            {"id": 2, "role": "assistant", "message": "¡Hola! ¿En qué puedo ayudarte?", ...}
        ]
    """
    product_repo = SQLProductRepository(db)
    chat_repo = SQLChatRepository(db)
    service = ChatService(product_repo, chat_repo, ai_service=None)
    return service.get_session_history(session_id, limit=limit)


@app.delete("/chat/history/{session_id}", tags=["Chat IA"])
def delete_chat_history(session_id: str, db: Session = Depends(get_db)):
    """
    Elimina todo el historial de mensajes de una sesión de chat.

    Útil para reiniciar una conversación desde cero.

    Args:
        session_id (str): Identificador de la sesión a limpiar.
        db (Session): Sesión de base de datos inyectada por FastAPI.

    Returns:
        dict: Confirmación con el número de mensajes eliminados.

    Example:
        DELETE /chat/history/usuario_001
        Response: {"mensaje": "Historial eliminado", "mensajes_eliminados": 6, "session_id": "usuario_001"}
    """
    product_repo = SQLProductRepository(db)
    chat_repo = SQLChatRepository(db)
    service = ChatService(product_repo, chat_repo, ai_service=None)
    cantidad = service.clear_session_history(session_id)
    return {
        "mensaje": "Historial eliminado",
        "mensajes_eliminados": cantidad,
        "session_id": session_id,
    }
