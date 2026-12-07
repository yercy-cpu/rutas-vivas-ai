from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.favorite import Favorito
    from app.models.service import Servicio


class Destino(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Destino turístico curado de Apurímac con trazabilidad y transparencia."""

    __tablename__ = "destinos"
    __table_args__ = (
        CheckConstraint(
            "nivel_presupuesto IN ('bajo', 'moderado', 'alto')",
            name="ck_destinos_presupuesto_valido",
        ),
        CheckConstraint("duracion_sugerida_horas > 0", name="ck_destinos_duracion_positiva"),
        Index(
            "ix_destinos_busqueda_texto",
            text("to_tsvector('spanish', coalesce(nombre, '') || ' ' || coalesce(descripcion, ''))"),
            postgresql_using="gin",
        ),
    )

    slug: Mapped[str] = mapped_column(String(160), unique=True, index=True, nullable=False)
    nombre: Mapped[str] = mapped_column(String(180), nullable=False)
    distrito: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    provincia: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    categoria: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    descripcion_corta: Mapped[str] = mapped_column(String(320), nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    nivel_presupuesto: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    precio_referencial_min: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    precio_referencial_max: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    duracion_sugerida_horas: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    horario_referencial: Mapped[str | None] = mapped_column(String(180), nullable=True)
    disponibilidad_referencial: Mapped[str | None] = mapped_column(String(180), nullable=True)
    tiempo_traslado_desde_abancay: Mapped[str | None] = mapped_column(String(160), nullable=True)
    traslado_es_estimacion: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    latitud: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    longitud: Mapped[Decimal | None] = mapped_column(Numeric(9, 6), nullable=True)
    etiquetas: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    recomendaciones_practicas: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    imagen_url: Mapped[str] = mapped_column(String(500), nullable=False)
    fuente: Mapped[str] = mapped_column(String(255), nullable=False)
    ultima_actualizacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    es_dato_de_prueba: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    publicado: Mapped[bool] = mapped_column(Boolean, index=True, nullable=False, default=True)
    reportes_desactualizacion: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    servicios: Mapped[list["Servicio"]] = relationship(back_populates="destino")
    favoritos: Mapped[list["Favorito"]] = relationship(
        back_populates="destino",
        cascade="all, delete-orphan",
    )
