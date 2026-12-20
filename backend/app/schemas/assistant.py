from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.recommendation import CatalogReferenceOut, SuggestedDayOut


class ExtractedPreferences(BaseModel):
    """Preferencias estructuradas extraídas desde lenguaje natural."""

    dias: int | None = Field(default=None, ge=1, le=14)
    tipo_grupo: str | None = Field(default=None, max_length=60)
    presupuesto: Literal["bajo", "moderado", "alto"] | None = None
    intereses: list[str] = Field(default_factory=list)
    zona: str | None = Field(default=None, max_length=100)


class AIChatRequest(BaseModel):
    """Mensaje enviado por el usuario autenticado al asistente RUTAS AI."""

    mensaje: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        examples=[
            "Llego a Abancay por 2 días, presupuesto moderado, me interesan naturaleza y cultura"
        ],
    )
    preferencias_previas: ExtractedPreferences | None = None


class AIChatResponse(BaseModel):
    """Contrato obligatorio de respuesta del asistente IA."""

    mensaje: str
    requiere_aclaracion: bool
    itinerario_sugerido: list[SuggestedDayOut] = Field(default_factory=list)
    referencias: list[CatalogReferenceOut] = Field(default_factory=list)
    advertencias: list[str] = Field(default_factory=list)
    generado_por_ia: Literal[True] = True
    preferencias_extraidas: ExtractedPreferences | None = None
    modo_motor: Literal["gemini", "fallback"] = "fallback"
