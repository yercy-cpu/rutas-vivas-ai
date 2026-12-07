import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.service import Servicio
    from app.models.user import Usuario


class Prestador(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Perfil comercial de un prestador turístico local con consentimiento de publicación."""

    __tablename__ = "prestadores"

    usuario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    nombre_comercial: Mapped[str] = mapped_column(String(180), nullable=False)
    ruc_o_documento: Mapped[str | None] = mapped_column(String(30), nullable=True)
    telefono_contacto: Mapped[str | None] = mapped_column(String(40), nullable=True)
    email_contacto: Mapped[str | None] = mapped_column(String(255), nullable=True)
    distrito: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    direccion_referencia: Mapped[str | None] = mapped_column(String(255), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    consentimiento_publicacion: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    fecha_consentimiento: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    es_dato_de_prueba: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    usuario: Mapped["Usuario"] = relationship(back_populates="prestador")
    servicios: Mapped[list["Servicio"]] = relationship(
        back_populates="prestador",
        cascade="all, delete-orphan",
    )
