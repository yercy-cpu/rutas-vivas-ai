import uuid

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, get_optional_user, require_roles
from app.models.user import Usuario
from app.schemas.common import ErrorResponse
from app.schemas.destination import ReportContentRequest, ReportContentResponse
from app.schemas.service import (
    PaginatedServicesOut,
    ServiceCreateRequest,
    ServiceImageUploadOut,
    ServiceOut,
    ServiceUpdateRequest,
)
from app.services.service_catalog_service import ServiceCatalogService

router = APIRouter(prefix="/services", tags=["Servicios Locales"])


@router.get(
    "",
    response_model=PaginatedServicesOut,
    summary="Listar servicios locales con filtros y paginación",
)
def list_services(
    categoria: str | None = Query(default=None),
    distrito: str | None = Query(default=None),
    destino_id: uuid.UUID | None = Query(default=None),
    q: str | None = Query(default=None),
    mine: bool = Query(default=False, description="Si es true, lista los servicios del prestador autenticado"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
    current_user: Usuario | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> PaginatedServicesOut:
    """Lista servicios turísticos publicados o propios del prestador autenticado."""
    return ServiceCatalogService(db).list_services(
        categoria=categoria,
        distrito=distrito,
        destino_id=destino_id,
        mine_only=mine,
        current_user=current_user,
        q=q,
        page=page,
        page_size=page_size,
    )


@router.post(
    "",
    response_model=ServiceOut,
    status_code=status.HTTP_201_CREATED,
    summary="Publicar nuevo servicio turístico",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
def create_service(
    payload: ServiceCreateRequest,
    current_user: Usuario = Depends(require_roles("prestador", "admin")),
    db: Session = Depends(get_db),
) -> ServiceOut:
    """Crea un nuevo servicio en el catálogo bajo la propiedad del prestador autenticado."""
    return ServiceCatalogService(db).create_service(payload, current_user)


@router.patch(
    "/{service_id}",
    response_model=ServiceOut,
    summary="Actualizar un servicio propio (o como admin)",
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def update_service(
    service_id: uuid.UUID,
    payload: ServiceUpdateRequest,
    current_user: Usuario = Depends(require_roles("prestador", "admin")),
    db: Session = Depends(get_db),
) -> ServiceOut:
    """Permite al prestador dueño o administrador modificar datos del servicio."""
    return ServiceCatalogService(db).update_service(service_id, payload, current_user)


@router.post(
    "/{service_id}/report",
    response_model=ReportContentResponse,
    summary="Reportar servicio con datos incompletos o desactualizados",
)
def report_service(
    service_id: uuid.UUID,
    payload: ReportContentRequest,
    _current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReportContentResponse:
    """Registra un reporte de actualización sobre un servicio."""
    return ServiceCatalogService(db).report_service(service_id, payload)


@router.post(
    "/upload-image",
    response_model=ServiceImageUploadOut,
    summary="Subir imagen local de servicio (/uploads)",
)
async def upload_service_image(
    file: UploadFile = File(...),
    _current_user: Usuario = Depends(require_roles("prestador", "admin")),
    db: Session = Depends(get_db),
) -> ServiceImageUploadOut:
    """Guarda una imagen optimizada en /uploads/services y devuelve su URL relativa."""
    content = await file.read(ServiceCatalogService.MAX_IMAGE_BYTES + 1)
    return ServiceCatalogService(db).upload_image(content, file.filename or "imagen.webp")
