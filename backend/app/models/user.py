from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.conversation import Conversacion
    from app.models.favorite import Favorito
    from app.models.itinerary import Itinerario
    from app.models.provider import Prestador
    from app.models.review import Opinion


class Usuario(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Cuenta de usuario autenticada en la plataforma (visitante, prestador o admin)."""

    __tablename__ = "usuarios"
    __table_args__ = (
        CheckConstraint(
            "rol IN ('visitante', 'prestador', 'admin')",
            name="ck_usuarios_rol_valido",
        ),
    )

    nombre_completo: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    rol: Mapped[str] = mapped_column(String(20), nullable=False, default="visitante")
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    prestador: Mapped["Prestador | None"] = relationship(
        back_populates="usuario",
        uselist=False,
        cascade="all, delete-orphan",
    )
    itinerarios: Mapped[list["Itinerario"]] = relationship(
        back_populates="usuario",
        cascade="all, delete-orphan",
    )
    favoritos: Mapped[list["Favorito"]] = relationship(
        back_populates="usuario",
        cascade="all, delete-orphan",
    )
    opiniones: Mapped[list["Opinion"]] = relationship(
        back_populates="usuario",
        cascade="all, delete-orphan",
    )
    conversaciones: Mapped[list["Conversacion"]] = relationship(
        back_populates="usuario",
        cascade="all, delete-orphan",
    )
