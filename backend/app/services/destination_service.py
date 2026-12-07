import math
import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.destination import Destino
from app.repositories.destination_repo import DestinationRepository
from app.schemas.destination import (
    DestinationDetailOut,
    DestinationListItemOut,
    PaginatedDestinationsOut,
    RelatedServiceSummaryOut,
    ReportContentRequest,
    ReportContentResponse,
)


class DestinationService:
    """Lógica de negocio del catálogo de destinos turísticos de Apurímac."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = DestinationRepository(db)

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
    ) -> PaginatedDestinationsOut:
        items, total = self.repo.list_destinations(
            distrito=distrito,
            categoria=categoria,
            presupuesto=presupuesto,
            duracion=duracion,
            q=q,
            page=page,
            page_size=page_size,
        )
        total_pages = math.ceil(total / page_size) if total > 0 else 1
        return PaginatedDestinationsOut(
            items=[DestinationListItemOut.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    def get_destination(self, destination_id: uuid.UUID) -> DestinationDetailOut:
        destino = self.repo.get_by_id(destination_id)
        if destino is None:
            raise NotFoundError("Destino turístico no encontrado.")

        warnings = self._build_transparency_warnings(destino)
        related_services = [
            RelatedServiceSummaryOut(
                id=srv.id,
                nombre=srv.nombre,
                categoria=srv.categoria,
                distrito=srv.distrito,
                precio_referencial=srv.precio_referencial,
                unidad_precio=srv.unidad_precio,
                es_precio_referencial=True,
                horario_referencial=srv.horario_referencial,
                disponibilidad_referencial=srv.disponibilidad_referencial,
                imagen_url=srv.imagen_url,
                nombre_comercial_prestador=srv.prestador.nombre_comercial,
                es_dato_de_prueba=srv.es_dato_de_prueba,
            )
            for srv in destino.servicios
            if srv.publicado
        ]

        base = DestinationListItemOut.model_validate(destino).model_dump()
        return DestinationDetailOut(
            **base,
            descripcion=destino.descripcion,
            horario_referencial=destino.horario_referencial,
            disponibilidad_referencial=destino.disponibilidad_referencial,
            tiempo_traslado_desde_abancay=destino.tiempo_traslado_desde_abancay,
            traslado_es_estimacion=destino.traslado_es_estimacion,
            latitud=destino.latitud,
            longitud=destino.longitud,
            recomendaciones_practicas=destino.recomendaciones_practicas,
            reportes_desactualizacion=destino.reportes_desactualizacion,
            advertencias_transparencia=warnings,
            servicios_relacionados=related_services,
        )

    def report_destination(
        self, destination_id: uuid.UUID, _payload: ReportContentRequest
    ) -> ReportContentResponse:
        destino = self.repo.get_by_id(destination_id)
        if destino is None:
            raise NotFoundError("Destino turístico no encontrado.")
        total = self.repo.increment_report(destino)
        self.db.commit()
        return ReportContentResponse(
            message="Reporte registrado. El equipo revisará y actualizará la ficha del destino.",
            total_reportes=total,
        )

    @staticmethod
    def _build_transparency_warnings(destino: Destino) -> list[str]:
        warnings = [
            f"Los precios son referenciales (última actualización: {destino.ultima_actualizacion.strftime('%Y-%m-%d')})."
        ]
        if not destino.horario_referencial:
            warnings.append("Horario no registrado en catálogo; confirmar antes de viajar.")
        if not destino.disponibilidad_referencial:
            warnings.append(
                "Disponibilidad no verificada en tiempo real; consultar con operadores locales."
            )
        if destino.precio_referencial_min is None and destino.precio_referencial_max is None:
            warnings.append("Tarifa de ingreso no disponible; confirmar en sede o municipio.")
        if destino.traslado_es_estimacion:
            warnings.append(
                "El tiempo de traslado indicado es una estimación y puede variar según clima o vía."
            )
        return warnings
