import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.destination import Destino
    from app.models.service import Servicio
    from app.models.user import Usuario


class Itinerario(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Itinerario turístico personalizado guardado por un usuario."""

    __tablename__ = "itinerarios"
    __table_args__ = (
        CheckConstraint("dias >= 1 AND dias <= 14", name="ck_itinerarios_dias_rango"),
        CheckConstraint(
            "presupuesto IN ('bajo', 'moderado', 'alto')",
            name="ck_itinerarios_presupuesto_valido",
        ),
    )

    usuario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    titulo: Mapped[str] = mapped_column(String(200), nullable=False)
    dias: Mapped[int] = mapped_column(Integer, nullable=False)
    presupuesto: Mapped[str] = mapped_column(String(20), nullable=False)
    intereses: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    zona_preferida: Mapped[str | None] = mapped_column(String(120), nullable=True)
    notas_generales: Mapped[str | None] = mapped_column(Text, nullable=True)
    generado_por_ia: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    advertencias: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)

    usuario: Mapped["Usuario"] = relationship(back_populates="itinerarios")
    detalles: Mapped[list["ItinerarioDetalle"]] = relationship(
        back_populates="itinerario",
        cascade="all, delete-orphan",
        order_by="ItinerarioDetalle.dia, ItinerarioDetalle.orden",
    )


class ItinerarioDetalle(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Actividad por día y orden dentro de un itinerario."""

    __tablename__ = "itinerario_detalles"
    __table_args__ = (
        CheckConstraint("dia >= 1", name="ck_itinerario_detalles_dia_positivo"),
        CheckConstraint("orden >= 1", name="ck_itinerario_detalles_orden_positivo"),
        CheckConstraint(
            "bloque_horario IN ('manana', 'tarde', 'noche')",
            name="ck_itinerario_detalles_bloque_valido",
        ),
        Index("ix_itinerario_detalles_itinerario_dia_orden", "itinerario_id", "dia", "orden"),
    )

    itinerario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("itinerarios.id", ondelete="CASCADE"),
        nullable=False,
    )
    dia: Mapped[int] = mapped_column(Integer, nullable=False)
    orden: Mapped[int] = mapped_column(Integer, nullable=False)
    bloque_horario: Mapped[str] = mapped_column(String(20), nullable=False, default="manana")
    destino_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("destinos.id", ondelete="SET NULL"),
        nullable=True,
    )
    servicio_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("servicios.id", ondelete="SET NULL"),
        nullable=True,
    )
    titulo_actividad: Mapped[str] = mapped_column(String(220), nullable=False)
    motivo_recomendacion: Mapped[str] = mapped_column(Text, nullable=False)
    tiempo_traslado_texto: Mapped[str | None] = mapped_column(String(160), nullable=True)
    traslado_es_estimacion: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    costo_referencial_estimado: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2), nullable=True
    )
    notas_practicas: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)

    itinerario: Mapped["Itinerario"] = relationship(back_populates="detalles")
    destino: Mapped["Destino | None"] = relationship()
    servicio: Mapped["Servicio | None"] = relationship()
