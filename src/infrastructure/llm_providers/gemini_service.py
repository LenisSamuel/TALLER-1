"""
Módulo del servicio de integración con Google Gemini AI.

Implementa la comunicación con la API de Google Gemini para generar
respuestas contextuales en el chat del e-commerce.
"""

from typing import List

import google.generativeai as genai

from src.config import settings
from src.domain.entities import Product, ChatContext


class GeminiService:
    """
    Servicio de IA que se comunica con la API de Google Gemini.

    Genera respuestas contextuales para el chat del e-commerce,
    teniendo en cuenta el inventario de productos y el historial
    de la conversación.

    Attributes:
        model: Modelo de Google Gemini configurado y listo para usar.
    """

    def __init__(self):
        """
        Inicializa el servicio configurando el cliente de Google Gemini.

        Lee la API key desde las variables de entorno y configura
        el modelo gemini-2.5-flash.

        Raises:
            ValueError: Si GEMINI_API_KEY no está configurada.
        """
        if not settings.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY no está configurada. "
                "Agrégala al archivo .env"
            )
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel("gemini-2.5-flash")

    async def generate_response(
        self,
        user_message: str,
        products: List[Product],
        context: ChatContext,
    ) -> str:
        """
        Genera una respuesta de IA para el mensaje del usuario.

        Construye un prompt completo con el inventario de productos,
        el historial de conversación y el mensaje actual, luego llama
        a la API de Gemini para obtener una respuesta.

        Args:
            user_message (str): Mensaje enviado por el usuario.
            products (List[Product]): Lista de productos disponibles en inventario.
            context (ChatContext): Contexto con el historial de conversación.

        Returns:
            str: Respuesta generada por la IA de Google Gemini.

        Raises:
            Exception: Si hay un error al comunicarse con la API de Gemini.

        Example:
            >>> response = await gemini_service.generate_response(
            ...     user_message="Busco zapatillas Nike para correr",
            ...     products=lista_productos,
            ...     context=contexto_vacio
            ... )
            >>> print(response)
            "¡Hola! Tengo dos modelos Nike perfectos para running..."
        """
        info_productos = self._format_products_info(products)
        historial = context.format_for_prompt()

        prompt = self._build_prompt(user_message, info_productos, historial)

        respuesta = self.model.generate_content(prompt)
        return respuesta.text

    def _build_prompt(
        self, user_message: str, info_productos: str, historial: str
    ) -> str:
        """
        Construye el prompt completo para enviar a Gemini.

        Combina las instrucciones del sistema, el inventario,
        el historial y el mensaje actual del usuario.

        Args:
            user_message (str): Mensaje actual del usuario.
            info_productos (str): Inventario formateado como texto.
            historial (str): Historial de conversación formateado.

        Returns:
            str: Prompt completo listo para enviar a Gemini.
        """
        historial_seccion = ""
        if historial:
            historial_seccion = f"""
HISTORIAL DE LA CONVERSACIÓN:
{historial}
"""

        return f"""Eres un asistente virtual experto en ventas de zapatos para una tienda online.
Tu objetivo es ayudar a los clientes a encontrar el zapato perfecto de manera amigable y profesional.

PRODUCTOS DISPONIBLES EN INVENTARIO:
{info_productos}

INSTRUCCIONES:
- Sé amigable, natural y profesional en español.
- Usa la información del historial para dar respuestas coherentes y personalizadas.
- Recomienda productos específicos cuando sea apropiado, mencionando nombre, precio y disponibilidad.
- Si el cliente pregunta por algo que no tenemos, sé honesto y ofrece alternativas.
- Mantén las respuestas concisas (máximo 3-4 oraciones).
- No repitas el historial en tu respuesta, solo úsalo como contexto.
{historial_seccion}
Cliente: {user_message}

Asistente:"""

    def _format_products_info(self, products: List[Product]) -> str:
        """
        Convierte la lista de productos en un texto legible para el prompt.

        Genera una línea por producto con su información más relevante
        para que la IA pueda hacer recomendaciones precisas.

        Args:
            products (List[Product]): Lista de productos del inventario.

        Returns:
            str: Texto con un producto por línea en formato legible.

        Example:
            >>> texto = gemini_service._format_products_info(productos)
            >>> print(texto)
            - Air Zoom Pegasus 40 | Nike | Running | Talla 42 | $120.0 | Stock: 5
            - Ultraboost 22 | Adidas | Running | Talla 41 | $150.0 | Stock: 3
        """
        if not products:
            return "No hay productos disponibles actualmente."

        lineas = []
        for p in products:
            disponibilidad = f"Stock: {p.stock}" if p.is_available() else "Sin stock"
            lineas.append(
                f"- {p.name} | {p.brand} | {p.category} | "
                f"Talla {p.size} | Color: {p.color} | ${p.price} | {disponibilidad}"
            )
        return "\n".join(lineas)
