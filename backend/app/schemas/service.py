import uuid
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ServiceCategory = Literal["guia", "hospedaje", "restaurante", "experiencia", "transporte"]


class PublicProviderSummaryOut(BaseModel):
    """Información del prestador respetando consentimiento explícito de publicación."""

    id: uuid.UUID
    nombre_comercial: str
    distrito: str
    consentimiento_publicacion: bool
    telefono_contacto: str | None = None
    email_contacto: str | None = None
    direccion_referencia: str | None = None


class ServiceOut(BaseModel):
    """DTO público de servicio local con precio referencial y trazabilidad."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    prestador_id: uuid.UUID
    destino_id: uuid.UUID | None = None
    nombre: str
    categoria: ServiceCategory
    distrito: str
    descripcion: str
    precio_referencial: Decimal | None = None
    unidad_precio: str
    es_precio_referencial: bool = True
    horario_referencial: str | None = None
    disponibilidad_referencial: str | None = None
    imagen_url: str | None = None
    fuente: str
    ultima_actualizacion: datetime
    es_dato_de_prueba: bool
    publicado: bool
    consentimiento_contacto_publico: bool
    reportes_desactualizacion: int = 0
    rating_promedio: float | None = None
    total_opiniones: int = 0
    advertencias_transparencia: list[str] = Field(default_factory=list)
    prestador: PublicProviderSummaryOut


class ServiceCreateRequest(BaseModel):
    """Payload obligatorio para publicar un servicio turístico local."""

    destino_id: uuid.UUID | None = None
    nombre: str = Field(..., min_length=4, max_length=180)
    categoria: ServiceCategory
    distrito: str = Field(..., min_length=2, max_length=100)
    descripcion: str = Field(..., min_length=15, max_length=2500)
    precio_referencial: Decimal = Field(..., ge=0)
    unidad_precio: str = Field(default="por persona", min_length=2, max_length=60)
    horario_referencial: str | None = Field(default=None, max_length=180)
    disponibilidad_referencial: str | None = Field(default=None, max_length=180)
    imagen_url: str | None = Field(default=None, max_length=500)
    fuente: str = Field(..., min_length=3, max_length=255)
    publicado: bool = True
    consentimiento_contacto_publico: bool = Field(
        ...,
        description="Consentimiento explícito del prestador para publicar datos de contacto/ubicación.",
    )


class ServiceUpdateRequest(BaseModel):
    """Actualización parcial de servicio por su prestador dueño o admin."""

    destino_id: uuid.UUID | None = None
    nombre: str | None = Field(default=None, min_length=4, max_length=180)
    categoria: ServiceCategory | None = None
    distrito: str | None = Field(default=None, min_length=2, max_length=100)
    descripcion: str | None = Field(default=None, min_length=15, max_length=2500)
    precio_referencial: Decimal | None = Field(default=None, ge=0)
    unidad_precio: str | None = Field(default=None, min_length=2, max_length=60)
    horario_referencial: str | None = Field(default=None, max_length=180)
    disponibilidad_referencial: str | None = Field(default=None, max_length=180)
    imagen_url: str | None = Field(default=None, max_length=500)
    fuente: str | None = Field(default=None, min_length=3, max_length=255)
    publicado: bool | None = None
    consentimiento_contacto_publico: bool | None = None


class PaginatedServicesOut(BaseModel):
    items: list[ServiceOut]
    total: int
    page: int
    page_size: int
    total_pages: int


class ServiceImageUploadOut(BaseModel):
    imagen_url: str
