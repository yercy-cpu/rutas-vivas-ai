import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.user import Usuario


class UserRepository:
    """Repositorio exclusivo de acceso a datos para usuarios."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, user_id: uuid.UUID) -> Usuario | None:
        stmt = (
            select(Usuario)
            .options(selectinload(Usuario.prestador))
            .where(Usuario.id == user_id)
        )
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> Usuario | None:
        stmt = (
            select(Usuario)
            .options(selectinload(Usuario.prestador))
            .where(func.lower(Usuario.email) == email.strip().lower())
        )
        return self.db.scalar(stmt)

    def create(
        self,
        *,
        nombre_completo: str,
        email: str,
        password_hash: str,
        rol: str,
    ) -> Usuario:
        user = Usuario(
            nombre_completo=nombre_completo.strip(),
            email=email.strip().lower(),
            password_hash=password_hash,
            rol=rol,
            activo=True,
        )
        self.db.add(user)
        self.db.flush()
        return user

    def count_all(self) -> int:
        return int(self.db.scalar(select(func.count()).select_from(Usuario)) or 0)
