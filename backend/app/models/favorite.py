import uuid
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.destination import Destino
    from app.models.service import Servicio
    from app.models.user import Usuario


class Favorito(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Destino o servicio marcado como favorito por un usuario."""

    __tablename__ = "favoritos"
    __table_args__ = (
        CheckConstraint(
            "tipo_item IN ('destino', 'servicio')",
            name="ck_favoritos_tipo_item_valido",
        ),
        CheckConstraint(
            "(destino_id IS NOT NULL AND servicio_id IS NULL AND tipo_item = 'destino') OR "
            "(servicio_id IS NOT NULL AND destino_id IS NULL AND tipo_item = 'servicio')",
            name="ck_favoritos_exactamente_un_item",
        ),
        UniqueConstraint("usuario_id", "destino_id", name="uq_favoritos_usuario_destino"),
        UniqueConstraint("usuario_id", "servicio_id", name="uq_favoritos_usuario_servicio"),
    )

    usuario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    tipo_item: Mapped[str] = mapped_column(String(20), nullable=False)
    destino_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("destinos.id", ondelete="CASCADE"),
        nullable=True,
    )
    servicio_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("servicios.id", ondelete="CASCADE"),
        nullable=True,
    )

    usuario: Mapped["Usuario"] = relationship(back_populates="favoritos")
    destino: Mapped["Destino | None"] = relationship(back_populates="favoritos")
    servicio: Mapped["Servicio | None"] = relationship(back_populates="favoritos")
