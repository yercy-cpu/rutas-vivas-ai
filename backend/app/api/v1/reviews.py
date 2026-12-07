import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import Usuario
from app.schemas.common import ErrorResponse
from app.schemas.destination import ReportContentResponse
from app.schemas.review import (
    ReviewCreateRequest,
    ReviewListOut,
    ReviewOut,
    ReviewReportRequest,
)
from app.services.review_service import ReviewService

router = APIRouter(tags=["Opiniones y Moderación"])


@router.get(
    "/services/{service_id}/reviews",
    response_model=ReviewListOut,
    summary="Listar opiniones de un servicio",
    responses={404: {"model": ErrorResponse}},
)
def list_service_reviews(
    service_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> ReviewListOut:
    """Devuelve las opiniones visibles de un servicio y su calificación promedio."""
    return ReviewService(db).list_reviews(service_id)


@router.post(
    "/services/{service_id}/reviews",
    response_model=ReviewOut,
    status_code=status.HTTP_201_CREATED,
    summary="Publicar opinión sobre un servicio (requiere autenticación)",
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def create_service_review(
    service_id: uuid.UUID,
    payload: ReviewCreateRequest,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReviewOut:
    """Registra una opinión autenticada sobre un servicio publicado."""
    return ReviewService(db).create_review(service_id, current_user, payload)


@router.post(
    "/reviews/{review_id}/report",
    response_model=ReportContentResponse,
    summary="Reportar una opinión para moderación",
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def report_review(
    review_id: uuid.UUID,
    payload: ReviewReportRequest,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReportContentResponse:
    """Marca una opinión como reportada para moderación."""
    return ReviewService(db).report_review(review_id, current_user, payload)
