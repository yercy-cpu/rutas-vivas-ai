import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.favorite import Favorito


class FavoriteRepository:
    """Repositorio exclusivo de acceso a datos para favoritos."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_user(self, user_id: uuid.UUID) -> list[Favorito]:
        stmt = (
            select(Favorito)
            .options(selectinload(Favorito.destino), selectinload(Favorito.servicio))
            .where(Favorito.usuario_id == user_id)
            .order_by(Favorito.creado_en.desc())
        )
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, favorite_id: uuid.UUID) -> Favorito | None:
        stmt = (
            select(Favorito)
            .options(selectinload(Favorito.destino), selectinload(Favorito.servicio))
            .where(Favorito.id == favorite_id)
        )
        return self.db.scalar(stmt)

    def find_existing(
        self,
        *,
        user_id: uuid.UUID,
        tipo_item: str,
        destino_id: uuid.UUID | None,
        servicio_id: uuid.UUID | None,
    ) -> Favorito | None:
        stmt = select(Favorito).where(
            Favorito.usuario_id == user_id,
            Favorito.tipo_item == tipo_item,
        )
        if tipo_item == "destino":
            stmt = stmt.where(Favorito.destino_id == destino_id)
        else:
            stmt = stmt.where(Favorito.servicio_id == servicio_id)
        return self.db.scalar(stmt)

    def create(
        self,
        *,
        user_id: uuid.UUID,
        tipo_item: str,
        destino_id: uuid.UUID | None,
        servicio_id: uuid.UUID | None,
    ) -> Favorito:
        fav = Favorito(
            usuario_id=user_id,
            tipo_item=tipo_item,
            destino_id=destino_id,
            servicio_id=servicio_id,
        )
        self.db.add(fav)
        self.db.flush()
        return fav

    def delete(self, favorite: Favorito) -> None:
        self.db.delete(favorite)
        self.db.flush()
