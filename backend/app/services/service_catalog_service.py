import math
import uuid
from datetime import UTC, datetime
from io import BytesIO

from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import BusinessRuleError, ForbiddenError, NotFoundError
from app.core.storage import LocalStorageProvider, StorageProvider
from app.models.service import Servicio
from app.models.user import Usuario
from app.repositories.destination_repo import DestinationRepository
from app.repositories.provider_repo import ProviderRepository
from app.repositories.review_repo import ReviewRepository
from app.repositories.service_repo import ServiceRepository
from app.schemas.destination import ReportContentRequest, ReportContentResponse
from app.schemas.service import (
    PaginatedServicesOut,
    PublicProviderSummaryOut,
    ServiceCreateRequest,
    ServiceImageUploadOut,
    ServiceOut,
    ServiceUpdateRequest,
)


class ServiceCatalogService:
    """Lógica de negocio para el catálogo de servicios turísticos locales."""

    MAX_IMAGE_BYTES = 5 * 1024 * 1024

    def __init__(
        self,
        db: Session,
        storage: StorageProvider | None = None,
    ) -> None:
        self.db = db
        self.repo = ServiceRepository(db)
        self.provider_repo = ProviderRepository(db)
        self.destination_repo = DestinationRepository(db)
        self.review_repo = ReviewRepository(db)
        self.storage = storage or LocalStorageProvider(get_settings().uploads_dir)

    def list_services(
        self,
        *,
        categoria: str | None = None,
        distrito: str | None = None,
        destino_id: uuid.UUID | None = None,
        mine_only: bool = False,
        current_user: Usuario | None = None,
        q: str | None = None,
        page: int = 1,
        page_size: int = 12,
    ) -> PaginatedServicesOut:
        prestador_id: uuid.UUID | None = None
        include_unpublished = False

        if mine_only:
            if current_user is None:
                raise ForbiddenError("Debes iniciar sesión para ver tus servicios.")
            provider = self.provider_repo.get_by_user_id(current_user.id)
            if provider is None and current_user.rol != "admin":
                raise ForbiddenError("No cuentas con un perfil de prestador asociado.")
            if provider is not None and current_user.rol != "admin":
                prestador_id = provider.id
            include_unpublished = True

        items, total = self.repo.list_services(
            categoria=categoria,
            distrito=distrito,
            destino_id=destino_id,
            prestador_id=prestador_id,
            q=q,
            include_unpublished=include_unpublished,
            page=page,
            page_size=page_size,
        )
        stats = self.review_repo.get_stats_by_service_ids([s.id for s in items])
        total_pages = math.ceil(total / page_size) if total > 0 else 1

        return PaginatedServicesOut(
            items=[self._to_service_out(item, stats.get(item.id)) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    def create_service(
        self,
        payload: ServiceCreateRequest,
        current_user: Usuario,
    ) -> ServiceOut:
        provider = self.provider_repo.get_by_user_id(current_user.id)
        if provider is None:
            raise BusinessRuleError(
                "El usuario autenticado no tiene un perfil comercial de prestador registrado."
            )

        if payload.destino_id is not None:
            destino = self.destination_repo.get_by_id(payload.destino_id)
            if destino is None:
                raise NotFoundError("El destino asociado al servicio no existe.")

        if payload.consentimiento_contacto_publico and not provider.consentimiento_publicacion:
            provider.consentimiento_publicacion = True
            provider.fecha_consentimiento = datetime.now(UTC)

        now = datetime.now(UTC)
        servicio = self.repo.create(
            prestador_id=provider.id,
            destino_id=payload.destino_id,
            nombre=payload.nombre,
            categoria=payload.categoria,
            distrito=payload.distrito,
            descripcion=payload.descripcion,
            precio_referencial=payload.precio_referencial,
            unidad_precio=payload.unidad_precio,
            horario_referencial=payload.horario_referencial,
            disponibilidad_referencial=payload.disponibilidad_referencial,
            imagen_url=payload.imagen_url,
            fuente=payload.fuente,
            ultima_actualizacion=now,
            publicado=payload.publicado,
            consentimiento_contacto_publico=payload.consentimiento_contacto_publico,
        )
        self.db.commit()
        fresh = self.repo.get_by_id(servicio.id)
        assert fresh is not None
        return self._to_service_out(fresh, None)

    def update_service(
        self,
        service_id: uuid.UUID,
        payload: ServiceUpdateRequest,
        current_user: Usuario,
    ) -> ServiceOut:
        servicio = self.repo.get_by_id(service_id)
        if servicio is None:
            raise NotFoundError("Servicio turístico no encontrado.")

        if current_user.rol != "admin" and servicio.prestador.usuario_id != current_user.id:
            raise ForbiddenError("Solo el prestador propietario o un administrador puede editar este servicio.")

        updates = payload.model_dump(exclude_unset=True)
        if "destino_id" in updates and updates["destino_id"] is not None:
            if self.destination_repo.get_by_id(updates["destino_id"]) is None:
                raise NotFoundError("El destino asociado no existe.")

        if updates.get("consentimiento_contacto_publico") is True and not servicio.prestador.consentimiento_publicacion:
            servicio.prestador.consentimiento_publicacion = True
            servicio.prestador.fecha_consentimiento = datetime.now(UTC)

        for field, value in updates.items():
            if isinstance(value, str):
                value = value.strip()
            setattr(servicio, field, value)

        servicio.ultima_actualizacion = datetime.now(UTC)
        self.db.commit()
        fresh = self.repo.get_by_id(servicio.id)
        assert fresh is not None
        stats = self.review_repo.get_stats_by_service_ids([fresh.id])
        return self._to_service_out(fresh, stats.get(fresh.id))

    def report_service(
        self, service_id: uuid.UUID, _payload: ReportContentRequest
    ) -> ReportContentResponse:
        servicio = self.repo.get_by_id(service_id)
        if servicio is None:
            raise NotFoundError("Servicio turístico no encontrado.")
        total = self.repo.increment_report(servicio)
        self.db.commit()
        return ReportContentResponse(
            message="Reporte registrado. Revisaremos la información de este servicio.",
            total_reportes=total,
        )

    def upload_image(self, content: bytes, filename: str) -> ServiceImageUploadOut:
        if len(content) == 0:
            raise BusinessRuleError("El archivo de imagen está vacío.")
        if len(content) > self.MAX_IMAGE_BYTES:
            raise BusinessRuleError("La imagen supera el tamaño máximo permitido de 5 MB.")
        try:
            with Image.open(BytesIO(content)) as img:
                img_format = (img.format or "").upper()
                img.verify()
        except (UnidentifiedImageError, OSError, SyntaxError) as exc:
            raise BusinessRuleError(
                "El archivo no es una imagen válida (JPG, PNG o WebP)."
            ) from exc
        if img_format not in {"JPEG", "PNG", "WEBP"}:
            raise BusinessRuleError(
                "El archivo no es una imagen válida (JPG, PNG o WebP)."
            )
        try:
            url = self.storage.save_bytes(content=content, filename=filename, subfolder="services")
        except ValueError as exc:
            raise BusinessRuleError(str(exc)) from exc
        return ServiceImageUploadOut(imagen_url=url)

    @staticmethod
    def _to_service_out(
        servicio: Servicio,
        rating_stat: tuple[float | None, int] | None,
    ) -> ServiceOut:
        expose_contact = (
            servicio.consentimiento_contacto_publico
            and servicio.prestador.consentimiento_publicacion
        )
        provider_summary = PublicProviderSummaryOut(
            id=servicio.prestador.id,
            nombre_comercial=servicio.prestador.nombre_comercial,
            distrito=servicio.prestador.distrito,
            consentimiento_publicacion=servicio.prestador.consentimiento_publicacion,
            telefono_contacto=servicio.prestador.telefono_contacto if expose_contact else None,
            email_contacto=servicio.prestador.email_contacto if expose_contact else None,
            direccion_referencia=servicio.prestador.direccion_referencia if expose_contact else None,
        )

        warnings = [
            f"Precio referencial actualizado el {servicio.ultima_actualizacion.strftime('%Y-%m-%d')}. Confirmar con el prestador."
        ]
        if not servicio.horario_referencial:
            warnings.append("Horario no especificado; coordinar directamente con el prestador.")
        if not servicio.disponibilidad_referencial:
            warnings.append("Disponibilidad sujeta a confirmación previa con el prestador.")
        if not expose_contact:
            warnings.append("Datos de contacto ocultos por preferencia de privacidad del prestador.")

        avg_rating, total_reviews = rating_stat if rating_stat else (None, 0)

        return ServiceOut(
            id=servicio.id,
            prestador_id=servicio.prestador_id,
            destino_id=servicio.destino_id,
            nombre=servicio.nombre,
            categoria=servicio.categoria,  # type: ignore[arg-type]
            distrito=servicio.distrito,
            descripcion=servicio.descripcion,
            precio_referencial=servicio.precio_referencial,
            unidad_precio=servicio.unidad_precio,
            es_precio_referencial=True,
            horario_referencial=servicio.horario_referencial,
            disponibilidad_referencial=servicio.disponibilidad_referencial,
            imagen_url=servicio.imagen_url,
            fuente=servicio.fuente,
            ultima_actualizacion=servicio.ultima_actualizacion,
            es_dato_de_prueba=servicio.es_dato_de_prueba,
            publicado=servicio.publicado,
            consentimiento_contacto_publico=servicio.consentimiento_contacto_publico,
            reportes_desactualizacion=servicio.reportes_desactualizacion,
            rating_promedio=avg_rating,
            total_opiniones=total_reviews,
            advertencias_transparencia=warnings,
            prestador=provider_summary,
        )
