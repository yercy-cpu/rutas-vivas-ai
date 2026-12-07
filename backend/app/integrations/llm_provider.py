from abc import ABC, abstractmethod

from app.schemas.assistant import ExtractedPreferences
from app.schemas.recommendation import RecommendationResult


class LLMProviderError(Exception):
    """Error controlado al invocar un proveedor externo de lenguaje."""


class LLMProvider(ABC):
    """Interfaz abstracta para proveedores LLM (Gemini o Fake/Fallback)."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Nombre identificador del proveedor activo."""

    @abstractmethod
    def extract_preferences(self, user_message: str) -> ExtractedPreferences:
        """Extrae preferencias estructuradas desde el texto del viajero."""

    @abstractmethod
    def compose_itinerary_narrative(
        self,
        user_message: str,
        preferences: ExtractedPreferences,
        recommendation: RecommendationResult,
    ) -> str:
        """Redacta una respuesta clara usando exclusivamente el itinerario recuperado del catálogo."""
