import uuid
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ItineraryDetailIn(BaseModel):
    """Actividad planificada dentro de un día del itinerario."""

    dia: int = Field(..., ge=1, le=14)
    orden: int = Field(..., ge=1, le=20)
    bloque_horario: Literal["manana", "tarde", "noche"] = "manana"
    destino_id: uuid.UUID | None = None
    servicio_id: uuid.UUID | None = None
    titulo_actividad: str = Field(..., min_length=3, max_length=220)
    motivo_recomendacion: str = Field(..., min_length=5, max_length=1500)
    tiempo_traslado_texto: str | None = Field(default=None, max_length=160)
    traslado_es_estimacion: bool = True
    costo_referencial_estimado: Decimal | None = Field(default=None, ge=0)
    notas_practicas: list[str] = Field(default_factory=list)


class ItineraryCreateRequest(BaseModel):
    """Payload para guardar un itinerario personalizado."""

    titulo: str = Field(..., min_length=3, max_length=200, examples=["Fin de semana en Abancay"])
    dias: int = Field(..., ge=1, le=14)
    presupuesto: Literal["bajo", "moderado", "alto"]
    intereses: list[str] = Field(default_factory=list)
    zona_preferida: str | None = Field(default=None, max_length=120)
    notas_generales: str | None = Field(default=None, max_length=2000)
    generado_por_ia: bool = False
    advertencias: list[str] = Field(default_factory=list)
    detalles: list[ItineraryDetailIn] = Field(..., min_length=1)

    @model_validator(mode="after")
    def validate_days_range(self) -> "ItineraryCreateRequest":
        for item in self.detalles:
            if item.dia > self.dias:
                raise ValueError(
                    f"La actividad '{item.titulo_actividad}' tiene día {item.dia}, mayor al total ({self.dias})."
                )
        return self


class ItineraryDetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    dia: int
    orden: int
    bloque_horario: Literal["manana", "tarde", "noche"]
    destino_id: uuid.UUID | None = None
    servicio_id: uuid.UUID | None = None
    destino_nombre: str | None = None
    destino_imagen_url: str | None = None
    servicio_nombre: str | None = None
    titulo_actividad: str
    motivo_recomendacion: str
    tiempo_traslado_texto: str | None = None
    traslado_es_estimacion: bool
    costo_referencial_estimado: Decimal | None = None
    notas_practicas: list[str] = Field(default_factory=list)


class ItineraryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    usuario_id: uuid.UUID
    titulo: str
    dias: int
    presupuesto: Literal["bajo", "moderado", "alto"]
    intereses: list[str] = Field(default_factory=list)
    zona_preferida: str | None = None
    notas_generales: str | None = None
    generado_por_ia: bool
    advertencias: list[str] = Field(default_factory=list)
    creado_en: datetime
    detalles: list[ItineraryDetailOut] = Field(default_factory=list)


class ItineraryListOut(BaseModel):
    items: list[ItineraryOut]
    total: int
