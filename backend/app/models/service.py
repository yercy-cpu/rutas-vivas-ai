import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.destination import Destino
    from app.models.favorite import Favorito
    from app.models.provider import Prestador
    from app.models.review import Opinion


class Servicio(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Servicio turístico ofrecido por un prestador local (guía, hospedaje, restaurante, etc.)."""

    __tablename__ = "servicios"
    __table_args__ = (
        CheckConstraint(
            "categoria IN ('guia', 'hospedaje', 'restaurante', 'experiencia', 'transporte')",
            name="ck_servicios_categoria_valida",
        ),
        CheckConstraint(
            "precio_referencial IS NULL OR precio_referencial >= 0",
            name="ck_servicios_precio_no_negativo",
        ),
        Index(
            "ix_servicios_busqueda_texto",
            text("to_tsvector('spanish', coalesce(nombre, '') || ' ' || coalesce(descripcion, ''))"),
            postgresql_using="gin",
        ),
    )

    prestador_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("prestadores.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    destino_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("destinos.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    nombre: Mapped[str] = mapped_column(String(180), nullable=False)
    categoria: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    distrito: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    precio_referencial: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    unidad_precio: Mapped[str] = mapped_column(
        String(60), nullable=False, default="por persona"
    )
    horario_referencial: Mapped[str | None] = mapped_column(String(180), nullable=True)
    disponibilidad_referencial: Mapped[str | None] = mapped_column(String(180), nullable=True)
    imagen_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    fuente: Mapped[str] = mapped_column(String(255), nullable=False)
    ultima_actualizacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    es_dato_de_prueba: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    publicado: Mapped[bool] = mapped_column(Boolean, index=True, nullable=False, default=True)
    consentimiento_contacto_publico: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    reportes_desactualizacion: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    prestador: Mapped["Prestador"] = relationship(back_populates="servicios")
    destino: Mapped["Destino | None"] = relationship(back_populates="servicios")
    opiniones: Mapped[list["Opinion"]] = relationship(
        back_populates="servicio",
        cascade="all, delete-orphan",
    )
    favoritos: Mapped[list["Favorito"]] = relationship(
        back_populates="servicio",
        cascade="all, delete-orphan",
    )
