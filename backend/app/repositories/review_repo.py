import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.review import Opinion


class ReviewRepository:
    """Repositorio exclusivo de acceso a datos para opiniones y moderación."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_by_service(self, service_id: uuid.UUID) -> list[Opinion]:
        stmt = (
            select(Opinion)
            .options(selectinload(Opinion.usuario))
            .where(
                Opinion.servicio_id == service_id,
                Opinion.oculto_moderacion.is_(False),
            )
            .order_by(Opinion.creado_en.desc())
        )
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, review_id: uuid.UUID) -> Opinion | None:
        return self.db.scalar(select(Opinion).where(Opinion.id == review_id))

    def create(
        self,
        *,
        usuario_id: uuid.UUID,
        servicio_id: uuid.UUID,
        calificacion: int,
        comentario: str,
    ) -> Opinion:
        opinion = Opinion(
            usuario_id=usuario_id,
            servicio_id=servicio_id,
            calificacion=calificacion,
            comentario=comentario.strip(),
        )
        self.db.add(opinion)
        self.db.flush()
        return opinion

    def report(self, opinion: Opinion, motivo: str) -> Opinion:
        opinion.reportado = True
        opinion.motivo_reporte = motivo.strip()
        opinion.total_reportes += 1
        self.db.flush()
        return opinion

    def get_stats_by_service_ids(
        self, service_ids: list[uuid.UUID]
    ) -> dict[uuid.UUID, tuple[float | None, int]]:
        if not service_ids:
            return {}
        stmt = (
            select(
                Opinion.servicio_id,
                func.avg(Opinion.calificacion),
                func.count(Opinion.id),
            )
            .where(
                Opinion.servicio_id.in_(service_ids),
                Opinion.oculto_moderacion.is_(False),
            )
            .group_by(Opinion.servicio_id)
        )
        stats: dict[uuid.UUID, tuple[float | None, int]] = {}
        for s_id, avg_val, count_val in self.db.execute(stmt).all():
            stats[s_id] = (round(float(avg_val), 2) if avg_val is not None else None, int(count_val))
        return stats
