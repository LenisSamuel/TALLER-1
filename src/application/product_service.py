"""
Módulo del servicio de productos de la capa de aplicación.

Orquesta los casos de uso relacionados con productos usando
el repositorio inyectado por dependencia.
"""

from typing import List, Optional

from src.domain.entities import Product
from src.domain.repositories import IProductRepository
from src.domain.exceptions import ProductNotFoundError
from src.application.dtos import ProductDTO


class ProductService:
    """
    Servicio de aplicación para gestionar los productos del e-commerce.

    Implementa los casos de uso de productos coordinando el acceso
    a datos a través del repositorio inyectado.

    Attributes:
        product_repo (IProductRepository): Repositorio de productos inyectado.
    """

    def __init__(self, product_repo: IProductRepository):
        """
        Inicializa el servicio con el repositorio de productos.

        Args:
            product_repo (IProductRepository): Implementación del repositorio.
        """
        self.product_repo = product_repo

    def get_all_products(self) -> List[ProductDTO]:
        """
        Obtiene todos los productos disponibles en el sistema.

        Returns:
            List[ProductDTO]: Lista completa de productos.

        Example:
            >>> productos = service.get_all_products()
            >>> print(len(productos))
            10
        """
        products = self.product_repo.get_all()
        return [self._entity_to_dto(p) for p in products]

    def get_product_by_id(self, product_id: int) -> ProductDTO:
        """
        Busca y retorna un producto por su ID.

        Args:
            product_id (int): ID del producto a buscar.

        Returns:
            ProductDTO: El producto encontrado.

        Raises:
            ProductNotFoundError: Si no existe ningún producto con ese ID.
        """
        product = self.product_repo.get_by_id(product_id)
        if product is None:
            raise ProductNotFoundError(product_id)
        return self._entity_to_dto(product)

    def get_available_products(self) -> List[ProductDTO]:
        """
        Obtiene solo los productos que tienen stock disponible.

        Returns:
            List[ProductDTO]: Lista de productos con stock > 0.
        """
        products = self.product_repo.get_all()
        available = [p for p in products if p.is_available()]
        return [self._entity_to_dto(p) for p in available]

    def search_products(
        self, brand: Optional[str] = None, category: Optional[str] = None
    ) -> List[ProductDTO]:
        """
        Filtra productos por marca y/o categoría.

        Si se pasan ambos filtros, se aplican los dos (AND).
        Si no se pasa ningún filtro, retorna todos los productos.

        Args:
            brand (Optional[str]): Marca por la que filtrar.
            category (Optional[str]): Categoría por la que filtrar.

        Returns:
            List[ProductDTO]: Lista de productos que cumplen los filtros.
        """
        if brand:
            products = self.product_repo.get_by_brand(brand)
        elif category:
            products = self.product_repo.get_by_category(category)
        else:
            products = self.product_repo.get_all()

        if brand and category:
            products = [p for p in products if p.category.lower() == category.lower()]

        return [self._entity_to_dto(p) for p in products]

    def create_product(self, product_dto: ProductDTO) -> ProductDTO:
        """
        Crea un nuevo producto en el sistema.

        Args:
            product_dto (ProductDTO): Datos del producto a crear.

        Returns:
            ProductDTO: El producto creado con su ID asignado.
        """
        entity = self._dto_to_entity(product_dto)
        saved = self.product_repo.save(entity)
        return self._entity_to_dto(saved)

    def update_product(self, product_id: int, product_dto: ProductDTO) -> ProductDTO:
        """
        Actualiza los datos de un producto existente.

        Args:
            product_id (int): ID del producto a actualizar.
            product_dto (ProductDTO): Nuevos datos del producto.

        Returns:
            ProductDTO: El producto actualizado.

        Raises:
            ProductNotFoundError: Si no existe el producto con ese ID.
        """
        existing = self.product_repo.get_by_id(product_id)
        if existing is None:
            raise ProductNotFoundError(product_id)

        entity = self._dto_to_entity(product_dto)
        entity.id = product_id
        saved = self.product_repo.save(entity)
        return self._entity_to_dto(saved)

    def delete_product(self, product_id: int) -> bool:
        """
        Elimina un producto del sistema.

        Args:
            product_id (int): ID del producto a eliminar.

        Returns:
            bool: True si se eliminó correctamente.

        Raises:
            ProductNotFoundError: Si no existe el producto con ese ID.
        """
        existing = self.product_repo.get_by_id(product_id)
        if existing is None:
            raise ProductNotFoundError(product_id)
        return self.product_repo.delete(product_id)

    def _entity_to_dto(self, product: Product) -> ProductDTO:
        """
        Convierte una entidad Product en un ProductDTO.

        Args:
            product (Product): Entidad del dominio.

        Returns:
            ProductDTO: DTO con los datos del producto.
        """
        return ProductDTO(
            id=product.id,
            name=product.name,
            brand=product.brand,
            category=product.category,
            size=product.size,
            color=product.color,
            price=product.price,
            stock=product.stock,
            description=product.description,
        )

    def _dto_to_entity(self, dto: ProductDTO) -> Product:
        """
        Convierte un ProductDTO en una entidad Product.

        Args:
            dto (ProductDTO): DTO con los datos del producto.

        Returns:
            Product: Entidad del dominio.
        """
        return Product(
            id=dto.id,
            name=dto.name,
            brand=dto.brand,
            category=dto.category,
            size=dto.size,
            color=dto.color,
            price=dto.price,
            stock=dto.stock,
            description=dto.description,
        )
