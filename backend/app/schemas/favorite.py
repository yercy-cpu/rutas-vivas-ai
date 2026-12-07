import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class FavoriteCreateRequest(BaseModel):
    """Solicitud para guardar un destino o servicio en favoritos."""

    tipo_item: Literal["destino", "servicio"]
    destino_id: uuid.UUID | None = None
    servicio_id: uuid.UUID | None = None

    @model_validator(mode="after")
    def validate_exactly_one_reference(self) -> "FavoriteCreateRequest":
        if self.tipo_item == "destino":
            if self.destino_id is None or self.servicio_id is not None:
                raise ValueError("Para tipo_item='destino', envía destino_id y deja servicio_id vacío.")
        elif self.servicio_id is None or self.destino_id is not None:
            raise ValueError("Para tipo_item='servicio', envía servicio_id y deja destino_id vacío.")
        return self


class FavoriteOut(BaseModel):
    id: uuid.UUID
    tipo_item: Literal["destino", "servicio"]
    destino_id: uuid.UUID | None = None
    servicio_id: uuid.UUID | None = None
    nombre_item: str
    distrito: str
    categoria: str
    imagen_url: str | None = None
    precio_referencial_texto: str | None = None
    es_dato_de_prueba: bool
    creado_en: datetime


class FavoriteListOut(BaseModel):
    items: list[FavoriteOut] = Field(default_factory=list)
    total: int
