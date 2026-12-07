import uuid

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.destination import Destino
from app.models.service import Servicio


class DestinationRepository:
    """Repositorio exclusivo de acceso a datos para destinos turísticos."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_destinations(
        self,
        *,
        distrito: str | None = None,
        categoria: str | None = None,
        presupuesto: str | None = None,
        duracion: int | None = None,
        q: str | None = None,
        page: int = 1,
        page_size: int = 12,
    ) -> tuple[list[Destino], int]:
        stmt = select(Destino).where(Destino.publicado.is_(True))

        if distrito:
            stmt = stmt.where(func.lower(Destino.distrito) == distrito.strip().lower())
        if categoria:
            stmt = stmt.where(func.lower(Destino.categoria) == categoria.strip().lower())
        if presupuesto:
            stmt = stmt.where(func.lower(Destino.nivel_presupuesto) == presupuesto.strip().lower())
        if duracion is not None:
            stmt = stmt.where(Destino.duracion_sugerida_horas <= duracion)
        if q and q.strip():
            term = q.strip()
            pattern = f"%{term}%"
            ts_vector = func.to_tsvector(
                "spanish",
                func.coalesce(Destino.nombre, "") + " " + func.coalesce(Destino.descripcion, ""),
            )
            stmt = stmt.where(
                or_(
                    Destino.nombre.ilike(pattern),
                    Destino.descripcion_corta.ilike(pattern),
                    Destino.distrito.ilike(pattern),
                    Destino.provincia.ilike(pattern),
                    ts_vector.op("@@")(func.plainto_tsquery("spanish", term)),
                )
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = int(self.db.scalar(count_stmt) or 0)

        offset = (page - 1) * page_size
        order_clauses = [Destino.nombre.asc()]
        if q and q.strip():
            order_clauses.insert(0, Destino.nombre.ilike(f"%{q.strip()}%").desc())
        items = list(
            self.db.scalars(
                stmt.order_by(*order_clauses).offset(offset).limit(page_size)
            ).all()
        )
        return items, total

    def get_by_id(self, destination_id: uuid.UUID) -> Destino | None:
        stmt = (
            select(Destino)
            .options(selectinload(Destino.servicios).selectinload(Servicio.prestador))
            .where(Destino.id == destination_id, Destino.publicado.is_(True))
        )
        return self.db.scalar(stmt)

    def get_all_published(self) -> list[Destino]:
        stmt = select(Destino).where(Destino.publicado.is_(True)).order_by(Destino.nombre.asc())
        return list(self.db.scalars(stmt).all())

    def increment_report(self, destination: Destino) -> int:
        destination.reportes_desactualizacion += 1
        self.db.flush()
        return destination.reportes_desactualizacion

    def count_published(self) -> int:
        return int(
            self.db.scalar(
                select(func.count()).select_from(Destino).where(Destino.publicado.is_(True))
            )
            or 0
        )
