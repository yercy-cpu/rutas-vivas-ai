import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import Usuario
from app.schemas.common import ErrorResponse
from app.schemas.itinerary import (
    ItineraryCreateRequest,
    ItineraryListOut,
    ItineraryOut,
)
from app.schemas.recommendation import RecommendationInput, RecommendationResult
from app.services.itinerary_service import ItineraryService

router = APIRouter(prefix="/itineraries", tags=["Itinerarios"])


@router.post(
    "/suggest",
    response_model=RecommendationResult,
    summary="Generar propuesta determinista de itinerario por días",
)
def suggest_itinerary(
    payload: RecommendationInput,
    db: Session = Depends(get_db),
) -> RecommendationResult:
    """Arma un itinerario por días desde PostgreSQL usando el motor determinista."""
    return ItineraryService(db).suggest_itinerary(payload)


@router.post(
    "",
    response_model=ItineraryOut,
    status_code=status.HTTP_201_CREATED,
    summary="Guardar itinerario personalizado",
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
def create_itinerary(
    payload: ItineraryCreateRequest,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ItineraryOut:
    """Guarda un itinerario generado por el planificador o asistente IA."""
    return ItineraryService(db).create_itinerary(current_user, payload)


@router.get(
    "",
    response_model=ItineraryListOut,
    summary="Listar mis itinerarios guardados",
    responses={401: {"model": ErrorResponse}},
)
def list_itineraries(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ItineraryListOut:
    """Lista los itinerarios pertenecientes al usuario autenticado."""
    return ItineraryService(db).list_my_itineraries(current_user)


@router.get(
    "/{itinerary_id}",
    response_model=ItineraryOut,
    summary="Obtener detalle de un itinerario guardado",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def get_itinerary(
    itinerary_id: uuid.UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ItineraryOut:
    """Devuelve la programación por días de un itinerario propio."""
    return ItineraryService(db).get_itinerary(itinerary_id, current_user)
