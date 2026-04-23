# E-commerce Zapatos con Chat IA

API REST de e-commerce de zapatos con asistente conversacional potenciado por Google Gemini AI, construida con Clean Architecture en Python.

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.11 | Lenguaje principal |
| FastAPI | Framework web y endpoints HTTP |
| SQLAlchemy | ORM para base de datos |
| SQLite | Base de datos ligera |
| Google Gemini AI | IA conversacional |
| Pydantic | Validación de datos |
| Docker | Containerización |
| Pytest | Tests unitarios |

## Arquitectura

El proyecto sigue **Clean Architecture** con 3 capas:

```
Domain (núcleo)       → Entidades y contratos
Application (casos)   → Servicios y DTOs
Infrastructure (impl) → FastAPI, SQLAlchemy, Gemini
```

## Instalación

### Requisitos

- Python 3.10+
- Docker y Docker Compose
- API Key de Google Gemini ([obtener aquí](https://aistudio.google.com/app/apikey))

### Sin Docker

```bash
# 1. Clonar el repositorio
git clone <url-del-repo>
cd e-commerce-chat-ai

# 2. Crear y activar entorno virtual
python -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# Editar .env y agregar tu GEMINI_API_KEY

# 5. Ejecutar la aplicación
uvicorn src.infrastructure.api.main:app --reload
```

### Con Docker (Recomendado)

```bash
# 1. Configurar variables de entorno
cp .env.example .env
# Editar .env y agregar tu GEMINI_API_KEY

# 2. Construir y ejecutar
docker-compose up --build

# 3. Para ejecutar en segundo plano
docker-compose up -d --build

# 4. Ver logs
docker-compose logs -f

# 5. Detener
docker-compose down
```

## Uso

Una vez ejecutando, accede a:

- **API**: http://localhost:8000
- **Documentación interactiva (Swagger)**: http://localhost:8000/docs
- **Documentación alternativa (Redoc)**: http://localhost:8000/redoc

## Endpoints

### Productos

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/products` | Lista todos los productos |
| GET | `/products/{id}` | Obtiene un producto por ID |

### Chat IA

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/chat` | Envía un mensaje al asistente de IA |
| GET | `/chat/history/{session_id}` | Obtiene el historial de una sesión |
| DELETE | `/chat/history/{session_id}` | Elimina el historial de una sesión |

### General

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/` | Información básica de la API |
| GET | `/health` | Estado de la API |

### Ejemplos de uso

**Listar productos:**
```bash
curl http://localhost:8000/products
```

**Enviar mensaje al chat:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "usuario_001", "message": "Busco zapatos Nike para correr"}'
```

**Ver historial:**
```bash
curl http://localhost:8000/chat/history/usuario_001
```

## Tests

```bash
# Ejecutar todos los tests
pytest

# Con reporte de cobertura
pytest --cov=src --cov-report=term-missing

# Un archivo específico
pytest tests/test_entities.py -v
```

## Estructura del Proyecto

```
e-commerce-chat-ai/
├── src/
│   ├── config.py                          # Configuración global
│   ├── domain/                            # Capa de Dominio
│   │   ├── entities.py                    # Product, ChatMessage, ChatContext
│   │   ├── repositories.py                # Interfaces IProductRepository, IChatRepository
│   │   └── exceptions.py                  # Excepciones del dominio
│   ├── application/                       # Capa de Aplicación
│   │   ├── dtos.py                        # DTOs con Pydantic
│   │   ├── product_service.py             # Casos de uso de productos
│   │   └── chat_service.py                # Casos de uso de chat
│   └── infrastructure/                    # Capa de Infraestructura
│       ├── api/main.py                    # Endpoints FastAPI
│       ├── db/                            # Base de datos SQLAlchemy
│       ├── repositories/                  # Implementaciones concretas
│       └── llm_providers/gemini_service.py # Integración con Gemini AI
├── tests/                                 # Tests unitarios
├── evidencias/                            # Screenshots requeridos
├── data/                                  # Base de datos SQLite
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Autor

Samuel Lenis Mira - Universidad EAFIT
