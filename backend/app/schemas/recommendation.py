import uuid
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class RecommendationInput(BaseModel):
    """Preferencias estructuradas para el motor determinista de recomendación."""

    dias: int = Field(..., ge=1, le=14)
    tipo_grupo: str | None = None
    presupuesto: Literal["bajo", "moderado", "alto"] = "moderado"
    intereses: list[str] = Field(default_factory=list)
    zona: str | None = None


class SuggestedActivityOut(BaseModel):
    orden: int
    bloque_horario: Literal["manana", "tarde", "noche"]
    destino_id: uuid.UUID | None = None
    servicio_id: uuid.UUID | None = None
    nombre: str
    tipo: Literal["destino", "servicio"]
    distrito: str
    categoria: str
    motivo_recomendacion: str
    precio_referencial: str
    costo_referencial_estimado: Decimal | None = None
    horario_referencial: str
    tiempo_traslado: str
    traslado_es_estimacion: bool = True
    notas_practicas: list[str] = Field(default_factory=list)
    es_dato_de_prueba: bool


class SuggestedDayOut(BaseModel):
    dia: int
    resumen_dia: str
    actividades: list[SuggestedActivityOut] = Field(default_factory=list)


class CatalogReferenceOut(BaseModel):
    id: uuid.UUID
    tipo: Literal["destino", "servicio"]
    nombre: str
    fuente: str
    es_dato_de_prueba: bool


class RecommendationResult(BaseModel):
    """Salida determinista estructurada del motor de recomendación."""

    itinerario_sugerido: list[SuggestedDayOut] = Field(default_factory=list)
    referencias: list[CatalogReferenceOut] = Field(default_factory=list)
    advertencias: list[str] = Field(default_factory=list)
    respaldado_por_catalogo: bool = True
