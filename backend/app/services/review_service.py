import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.user import Usuario
from app.repositories.review_repo import ReviewRepository
from app.repositories.service_repo import ServiceRepository
from app.schemas.destination import ReportContentResponse
from app.schemas.review import (
    ReviewCreateRequest,
    ReviewListOut,
    ReviewOut,
    ReviewReportRequest,
)


class ReviewService:
    """Lógica de negocio de opiniones y moderación comunitaria sobre servicios."""

    AUTO_HIDE_REPORT_THRESHOLD = 3

    def __init__(self, db: Session) -> None:
        self.db = db
        self.review_repo = ReviewRepository(db)
        self.service_repo = ServiceRepository(db)

    def list_reviews(self, service_id: uuid.UUID) -> ReviewListOut:
        servicio = self.service_repo.get_by_id(service_id)
        if servicio is None or not servicio.publicado:
            raise NotFoundError("Servicio turístico no encontrado.")

        opiniones = self.review_repo.list_by_service(service_id)
        items = [
            ReviewOut(
                id=op.id,
                usuario_id=op.usuario_id,
                servicio_id=op.servicio_id,
                autor_nombre=op.usuario.nombre_completo,
                calificacion=op.calificacion,
                comentario=op.comentario,
                reportado=op.reportado,
                total_reportes=op.total_reportes,
                creado_en=op.creado_en,
            )
            for op in opiniones
        ]
        avg = round(sum(i.calificacion for i in items) / len(items), 2) if items else None
        return ReviewListOut(items=items, total=len(items), rating_promedio=avg)

    def create_review(
        self,
        service_id: uuid.UUID,
        current_user: Usuario,
        payload: ReviewCreateRequest,
    ) -> ReviewOut:
        servicio = self.service_repo.get_by_id(service_id)
        if servicio is None or not servicio.publicado:
            raise NotFoundError("Servicio turístico no encontrado.")

        opinion = self.review_repo.create(
            usuario_id=current_user.id,
            servicio_id=service_id,
            calificacion=payload.calificacion,
            comentario=payload.comentario,
        )
        self.db.commit()
        return ReviewOut(
            id=opinion.id,
            usuario_id=opinion.usuario_id,
            servicio_id=opinion.servicio_id,
            autor_nombre=current_user.nombre_completo,
            calificacion=opinion.calificacion,
            comentario=opinion.comentario,
            reportado=opinion.reportado,
            total_reportes=opinion.total_reportes,
            creado_en=opinion.creado_en,
        )

    def report_review(
        self,
        review_id: uuid.UUID,
        _current_user: Usuario,
        payload: ReviewReportRequest,
    ) -> ReportContentResponse:
        opinion = self.review_repo.get_by_id(review_id)
        if opinion is None:
            raise NotFoundError("Opinión no encontrada.")

        updated = self.review_repo.report(opinion, payload.motivo)
        if updated.total_reportes >= self.AUTO_HIDE_REPORT_THRESHOLD:
            updated.oculto_moderacion = True
        self.db.commit()
        return ReportContentResponse(
            message="Opinión reportada para revisión de moderación.",
            total_reportes=updated.total_reportes,
        )
