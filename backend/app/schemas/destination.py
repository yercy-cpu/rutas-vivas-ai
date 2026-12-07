import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class RelatedServiceSummaryOut(BaseModel):
    """Resumen de servicio local asociado a un destino."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nombre: str
    categoria: str
    distrito: str
    precio_referencial: Decimal | None = None
    unidad_precio: str
    es_precio_referencial: bool = True
    horario_referencial: str | None = None
    disponibilidad_referencial: str | None = None
    imagen_url: str | None = None
    nombre_comercial_prestador: str
    es_dato_de_prueba: bool


class DestinationListItemOut(BaseModel):
    """Elemento resumido de destino turístico para el explorador y destacados."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    nombre: str
    distrito: str
    provincia: str
    categoria: str
    descripcion_corta: str
    nivel_presupuesto: str
    precio_referencial_min: Decimal | None = None
    precio_referencial_max: Decimal | None = None
    es_precio_referencial: bool = True
    duracion_sugerida_horas: int
    imagen_url: str
    fuente: str
    ultima_actualizacion: datetime
    es_dato_de_prueba: bool
    etiquetas: list[str] = Field(default_factory=list)


class DestinationDetailOut(DestinationListItemOut):
    """Detalle completo del destino con trazabilidad, advertencias y servicios locales."""

    descripcion: str
    horario_referencial: str | None = None
    disponibilidad_referencial: str | None = None
    tiempo_traslado_desde_abancay: str | None = None
    traslado_es_estimacion: bool = True
    latitud: Decimal | None = None
    longitud: Decimal | None = None
    recomendaciones_practicas: list[str] = Field(default_factory=list)
    reportes_desactualizacion: int = 0
    advertencias_transparencia: list[str] = Field(default_factory=list)
    servicios_relacionados: list[RelatedServiceSummaryOut] = Field(default_factory=list)


class PaginatedDestinationsOut(BaseModel):
    items: list[DestinationListItemOut]
    total: int
    page: int
    page_size: int
    total_pages: int


class ReportContentRequest(BaseModel):
    motivo: str = Field(
        ...,
        min_length=5,
        max_length=255,
        examples=["Tarifa u horario desactualizado"],
    )
    detalle: str | None = Field(default=None, max_length=1000)


class ReportContentResponse(BaseModel):
    message: str
    total_reportes: int
