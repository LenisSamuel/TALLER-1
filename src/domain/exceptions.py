"""
Excepciones personalizadas del dominio.

Representan errores de negocio específicos, más descriptivos
que las excepciones genéricas de Python.
"""


class ProductNotFoundError(Exception):
    """
    Se lanza cuando se busca un producto que no existe en el sistema.

    Attributes:
        message (str): Mensaje descriptivo del error.

    Example:
        >>> raise ProductNotFoundError(product_id=5)
        ProductNotFoundError: Producto con ID 5 no encontrado
    """

    def __init__(self, product_id: int = None):
        """
        Crea la excepción con un mensaje descriptivo.

        Args:
            product_id (int, optional): ID del producto que no se encontró.
        """
        if product_id is not None:
            self.message = f"Producto con ID {product_id} no encontrado"
        else:
            self.message = "Producto no encontrado"
        super().__init__(self.message)


class InvalidProductDataError(Exception):
    """
    Se lanza cuando los datos de un producto son inválidos.

    Por ejemplo, precio negativo o nombre vacío.

    Attributes:
        message (str): Mensaje descriptivo del error.

    Example:
        >>> raise InvalidProductDataError("El precio no puede ser negativo")
        InvalidProductDataError: El precio no puede ser negativo
    """

    def __init__(self, message: str = "Datos de producto inválidos"):
        """
        Crea la excepción con un mensaje personalizado.

        Args:
            message (str): Descripción del error de validación.
        """
        self.message = message
        super().__init__(self.message)


class ChatServiceError(Exception):
    """
    Se lanza cuando ocurre un error en el servicio de chat.

    Puede ser un fallo al comunicarse con la IA o al guardar mensajes.

    Attributes:
        message (str): Mensaje descriptivo del error.

    Example:
        >>> raise ChatServiceError("No se pudo conectar con Gemini AI")
        ChatServiceError: No se pudo conectar con Gemini AI
    """

    def __init__(self, message: str = "Error en el servicio de chat"):
        """
        Crea la excepción con un mensaje personalizado.

        Args:
            message (str): Descripción del error ocurrido.
        """
        self.message = message
        super().__init__(self.message)
