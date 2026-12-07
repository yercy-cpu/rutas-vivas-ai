import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import Usuario
from app.schemas.common import ErrorResponse
from app.schemas.destination import (
    DestinationDetailOut,
    PaginatedDestinationsOut,
    ReportContentRequest,
    ReportContentResponse,
)
from app.services.destination_service import DestinationService

router = APIRouter(prefix="/destinations", tags=["Destinos"])


@router.get(
    "",
    response_model=PaginatedDestinationsOut,
    summary="Listar destinos de Apurímac con filtros y paginación",
)
def list_destinations(
    distrito: str | None = Query(default=None, description="Filtrar por distrito exacto"),
    categoria: str | None = Query(default=None, description="Filtrar por categoría"),
    presupuesto: str | None = Query(default=None, description="bajo | moderado | alto"),
    duracion: int | None = Query(default=None, ge=1, le=72, description="Duración máxima en horas"),
    q: str | None = Query(default=None, description="Búsqueda de texto en nombre o descripción"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
) -> PaginatedDestinationsOut:
    """Lista destinos publicados aplicando filtros combinables y paginación."""
    return DestinationService(db).list_destinations(
        distrito=distrito,
        categoria=categoria,
        presupuesto=presupuesto,
        duracion=duracion,
        q=q,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{destination_id}",
    response_model=DestinationDetailOut,
    summary="Obtener detalle completo de un destino",
    responses={404: {"model": ErrorResponse, "description": "Destino no encontrado"}},
)
def get_destination(
    destination_id: uuid.UUID,
    db: Session = Depends(get_db),
) -> DestinationDetailOut:
    """Devuelve la ficha completa, advertencias de transparencia y servicios locales asociados."""
    return DestinationService(db).get_destination(destination_id)


@router.post(
    "/{destination_id}/report",
    response_model=ReportContentResponse,
    summary="Reportar datos desactualizados o incompletos de un destino",
    responses={
        401: {"model": ErrorResponse, "description": "Requiere autenticación"},
        404: {"model": ErrorResponse, "description": "Destino no encontrado"},
    },
)
def report_destination(
    destination_id: uuid.UUID,
    payload: ReportContentRequest,
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReportContentResponse:
    """Registra un reporte ciudadano de desactualización sobre un destino."""
    return DestinationService(db).report_destination(destination_id, payload)
