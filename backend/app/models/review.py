import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.service import Servicio
    from app.models.user import Usuario


class Opinion(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Opinión verificada por autenticación sobre un servicio local, con soporte de reporte."""

    __tablename__ = "opiniones"
    __table_args__ = (
        CheckConstraint("calificacion >= 1 AND calificacion <= 5", name="ck_opiniones_calif_rango"),
    )

    usuario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    servicio_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("servicios.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    calificacion: Mapped[int] = mapped_column(Integer, nullable=False)
    comentario: Mapped[str] = mapped_column(Text, nullable=False)
    reportado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    motivo_reporte: Mapped[str | None] = mapped_column(String(255), nullable=True)
    total_reportes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    oculto_moderacion: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    usuario: Mapped["Usuario"] = relationship(back_populates="opiniones")
    servicio: Mapped["Servicio"] = relationship(back_populates="opiniones")
