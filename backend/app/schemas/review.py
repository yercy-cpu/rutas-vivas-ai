import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReviewCreateRequest(BaseModel):
    calificacion: int = Field(..., ge=1, le=5, examples=[5])
    comentario: str = Field(..., min_length=5, max_length=1500)


class ReviewReportRequest(BaseModel):
    motivo: str = Field(..., min_length=4, max_length=255, examples=["Contenido inapropiado o spam"])


class ReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    usuario_id: uuid.UUID
    servicio_id: uuid.UUID
    autor_nombre: str
    calificacion: int
    comentario: str
    reportado: bool
    total_reportes: int
    creado_en: datetime


class ReviewListOut(BaseModel):
    items: list[ReviewOut]
    total: int
    rating_promedio: float | None = None
