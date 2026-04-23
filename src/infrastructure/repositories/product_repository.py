"""
Módulo de la implementación concreta del repositorio de productos.

Implementa IProductRepository usando SQLAlchemy y SQLite.
"""

from typing import List, Optional

from sqlalchemy.orm import Session

from src.domain.entities import Product
from src.domain.repositories import IProductRepository
from src.infrastructure.db.models import ProductModel


class SQLProductRepository(IProductRepository):
    """
    Implementación concreta del repositorio de productos usando SQLAlchemy.

    Se conecta a la base de datos SQLite para realizar operaciones CRUD
    sobre la tabla 'products'.

    Attributes:
        db (Session): Sesión activa de SQLAlchemy.
    """

    def __init__(self, db: Session):
        """
        Inicializa el repositorio con una sesión de base de datos.

        Args:
            db (Session): Sesión de SQLAlchemy inyectada por FastAPI.
        """
        self.db = db

    def get_all(self) -> List[Product]:
        """
        Obtiene todos los productos de la base de datos.

        Returns:
            List[Product]: Lista de todas las entidades Product.
        """
        modelos = self.db.query(ProductModel).all()
        return [self._model_to_entity(m) for m in modelos]

    def get_by_id(self, product_id: int) -> Optional[Product]:
        """
        Busca un producto por su ID en la base de datos.

        Args:
            product_id (int): ID del producto a buscar.

        Returns:
            Optional[Product]: La entidad Product si existe, None si no.
        """
        modelo = self.db.query(ProductModel).filter(ProductModel.id == product_id).first()
        if modelo is None:
            return None
        return self._model_to_entity(modelo)

    def get_by_brand(self, brand: str) -> List[Product]:
        """
        Obtiene todos los productos de una marca específica.

        La búsqueda no distingue entre mayúsculas y minúsculas.

        Args:
            brand (str): Nombre de la marca.

        Returns:
            List[Product]: Lista de productos de esa marca.
        """
        modelos = (
            self.db.query(ProductModel)
            .filter(ProductModel.brand.ilike(f"%{brand}%"))
            .all()
        )
        return [self._model_to_entity(m) for m in modelos]

    def get_by_category(self, category: str) -> List[Product]:
        """
        Obtiene todos los productos de una categoría específica.

        La búsqueda no distingue entre mayúsculas y minúsculas.

        Args:
            category (str): Nombre de la categoría.

        Returns:
            List[Product]: Lista de productos de esa categoría.
        """
        modelos = (
            self.db.query(ProductModel)
            .filter(ProductModel.category.ilike(f"%{category}%"))
            .all()
        )
        return [self._model_to_entity(m) for m in modelos]

    def save(self, product: Product) -> Product:
        """
        Guarda o actualiza un producto en la base de datos.

        Si el producto tiene ID, lo actualiza. Si no tiene ID, lo inserta.

        Args:
            product (Product): Entidad del producto a guardar.

        Returns:
            Product: La entidad guardada con ID asignado.
        """
        if product.id is not None:
            modelo = self.db.query(ProductModel).filter(ProductModel.id == product.id).first()
            if modelo:
                modelo.name = product.name
                modelo.brand = product.brand
                modelo.category = product.category
                modelo.size = product.size
                modelo.color = product.color
                modelo.price = product.price
                modelo.stock = product.stock
                modelo.description = product.description
            else:
                modelo = self._entity_to_model(product)
                self.db.add(modelo)
        else:
            modelo = self._entity_to_model(product)
            self.db.add(modelo)

        self.db.commit()
        self.db.refresh(modelo)
        return self._model_to_entity(modelo)

    def delete(self, product_id: int) -> bool:
        """
        Elimina un producto de la base de datos por su ID.

        Args:
            product_id (int): ID del producto a eliminar.

        Returns:
            bool: True si se eliminó, False si no existía.
        """
        modelo = self.db.query(ProductModel).filter(ProductModel.id == product_id).first()
        if modelo is None:
            return False
        self.db.delete(modelo)
        self.db.commit()
        return True

    def _model_to_entity(self, modelo: ProductModel) -> Product:
        """
        Convierte un modelo ORM de SQLAlchemy en una entidad del dominio.

        Args:
            modelo (ProductModel): Modelo ORM de la base de datos.

        Returns:
            Product: Entidad del dominio.
        """
        return Product(
            id=modelo.id,
            name=modelo.name,
            brand=modelo.brand,
            category=modelo.category,
            size=modelo.size,
            color=modelo.color,
            price=modelo.price,
            stock=modelo.stock,
            description=modelo.description,
        )

    def _entity_to_model(self, entity: Product) -> ProductModel:
        """
        Convierte una entidad del dominio en un modelo ORM de SQLAlchemy.

        Args:
            entity (Product): Entidad del dominio.

        Returns:
            ProductModel: Modelo ORM listo para guardar en la base de datos.
        """
        return ProductModel(
            name=entity.name,
            brand=entity.brand,
            category=entity.category,
            size=entity.size,
            color=entity.color,
            price=entity.price,
            stock=entity.stock,
            description=entity.description,
        )
