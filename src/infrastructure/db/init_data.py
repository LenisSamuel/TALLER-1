"""
Módulo para cargar los datos iniciales de productos en la base de datos.

Se ejecuta al arrancar la aplicación y solo inserta productos
si la tabla está vacía.
"""

from src.infrastructure.db.database import SessionLocal
from src.infrastructure.db.models import ProductModel


def load_initial_data() -> None:
    """
    Carga 10 productos de ejemplo en la base de datos si está vacía.

    Verifica si ya existen productos antes de insertar para evitar
    duplicados al reiniciar la aplicación.

    Returns:
        None

    Note:
        Los productos cubren diferentes marcas, categorías, tallas y precios
        para que el chat de IA tenga variedad de opciones para recomendar.
    """
    db = SessionLocal()
    try:
        cantidad = db.query(ProductModel).count()
        if cantidad > 0:
            return

        productos_iniciales = [
            ProductModel(
                name="Air Zoom Pegasus 40",
                brand="Nike",
                category="Running",
                size="42",
                color="Negro/Blanco",
                price=120.0,
                stock=5,
                description="Zapatilla de running con amortiguación Air Zoom. Ideal para corredores diarios.",
            ),
            ProductModel(
                name="Ultraboost 22",
                brand="Adidas",
                category="Running",
                size="41",
                color="Blanco",
                price=150.0,
                stock=3,
                description="Alta amortiguación con tecnología Boost. Perfecta para largas distancias.",
            ),
            ProductModel(
                name="Suede Classic XXI",
                brand="Puma",
                category="Casual",
                size="40",
                color="Azul Marino",
                price=80.0,
                stock=10,
                description="Clásico urbano con parte superior de ante. Estilo retro atemporal.",
            ),
            ProductModel(
                name="Chuck Taylor All Star",
                brand="Converse",
                category="Casual",
                size="43",
                color="Blanco",
                price=65.0,
                stock=8,
                description="El icónico zapato de lona. Estilo casual para el día a día.",
            ),
            ProductModel(
                name="Old Skool",
                brand="Vans",
                category="Casual",
                size="41",
                color="Negro/Blanco",
                price=75.0,
                stock=6,
                description="Zapatilla de skate clásica con franja lateral característica.",
            ),
            ProductModel(
                name="Gel-Kayano 29",
                brand="Asics",
                category="Running",
                size="44",
                color="Azul/Amarillo",
                price=135.0,
                stock=4,
                description="Control de movimiento y estabilidad máxima para corredores de pronación.",
            ),
            ProductModel(
                name="Fresh Foam 1080v12",
                brand="New Balance",
                category="Running",
                size="42",
                color="Gris",
                price=145.0,
                stock=2,
                description="Máxima amortiguación Fresh Foam para corredores de larga distancia.",
            ),
            ProductModel(
                name="Birkenstock Arizona",
                brand="Birkenstock",
                category="Casual",
                size="40",
                color="Marrón",
                price=90.0,
                stock=7,
                description="Sandalia con soporte de arco ortopédico. Comodidad todo el día.",
            ),
            ProductModel(
                name="Oxford Clásico",
                brand="Clarks",
                category="Formal",
                size="43",
                color="Marrón Oscuro",
                price=110.0,
                stock=5,
                description="Zapato Oxford de cuero genuino. Elegante para ocasiones formales.",
            ),
            ProductModel(
                name="React Infinity Run 3",
                brand="Nike",
                category="Running",
                size="41",
                color="Rojo/Negro",
                price=130.0,
                stock=4,
                description="Diseñado para reducir lesiones con amortiguación React de Nike.",
            ),
        ]

        db.add_all(productos_iniciales)
        db.commit()
        print("✅ Datos iniciales cargados: 10 productos insertados.")
    except Exception as e:
        db.rollback()
        print(f"❌ Error al cargar datos iniciales: {e}")
    finally:
        db.close()
