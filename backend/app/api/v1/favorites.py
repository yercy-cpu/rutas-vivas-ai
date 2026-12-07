import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import Usuario
from app.schemas.common import ErrorResponse, MessageResponse
from app.schemas.favorite import FavoriteCreateRequest, FavoriteListOut, FavoriteOut
from app.services.favorite_service import FavoriteService

router = APIRouter(prefix="/favorites", tags=["Favoritos"])


@router.get(
    "",
    response_model=FavoriteListOut,
    summary="Listar mis destinos y servicios favoritos",
    responses={401: {"model": ErrorResponse}},
)
def list_favorites(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FavoriteListOut:
    return FavoriteService(db).list_favorites(current_user)


@router.post(
    "",
    response_model=FavoriteOut,
    status_code=status.HTTP_201_CREATED,
    summary="Agregar destino o servicio a favoritos",
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def add_favorite(
    payload: FavoriteCreateRequest,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FavoriteOut:
    return FavoriteService(db).add_favorite(current_user, payload)


@router.delete(
    "/{favorite_id}",
    response_model=MessageResponse,
    summary="Eliminar un favorito propio",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def remove_favorite(
    favorite_id: uuid.UUID,
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    return FavoriteService(db).remove_favorite(favorite_id, current_user)
