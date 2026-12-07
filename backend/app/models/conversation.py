import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.user import Usuario


class Conversacion(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Registro auditable de interacciones con el asistente IA para trazabilidad y métricas."""

    __tablename__ = "conversaciones"

    usuario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    mensaje_usuario: Mapped[str] = mapped_column(Text, nullable=False)
    preferencias_extraidas: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    respuesta_ia: Mapped[str] = mapped_column(Text, nullable=False)
    requiere_aclaracion: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    referencias_catalogo: Mapped[list[dict]] = mapped_column(JSONB, nullable=False, default=list)
    advertencias: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    respaldada_por_catalogo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    uso_fallback: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    usuario: Mapped["Usuario"] = relationship(back_populates="conversaciones")
