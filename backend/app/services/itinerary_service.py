import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.itinerary import Itinerario
from app.models.user import Usuario
from app.repositories.destination_repo import DestinationRepository
from app.repositories.itinerary_repo import ItineraryRepository
from app.repositories.review_repo import ReviewRepository
from app.repositories.service_repo import ServiceRepository
from app.schemas.itinerary import (
    ItineraryCreateRequest,
    ItineraryDetailOut,
    ItineraryListOut,
    ItineraryOut,
)
from app.schemas.recommendation import RecommendationInput, RecommendationResult
from app.services.recommendation_engine import RecommendationEngine


class ItineraryService:
    """Lógica de negocio de creación, consulta y propiedad de itinerarios."""

    DEFAULT_WARNINGS = [
        "Los costos mostrados son referenciales y deben verificarse directamente con el prestador.",
        "Los traslados marcados como 'estimación' pueden variar según clima o transporte disponible.",
    ]

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = ItineraryRepository(db)
        self.dest_repo = DestinationRepository(db)
        self.service_repo = ServiceRepository(db)
        self.review_repo = ReviewRepository(db)
        self.engine = RecommendationEngine()

    def suggest_itinerary(self, preferences: RecommendationInput) -> RecommendationResult:
        """Genera una sugerencia determinista por días usando únicamente el catálogo real."""
        destinos = self.dest_repo.get_all_published()
        servicios = self.service_repo.get_all_published()
        stats = self.review_repo.get_stats_by_service_ids([s.id for s in servicios])
        return self.engine.build_itinerary(
            preferences=preferences,
            destinos=destinos,
            servicios=servicios,
            rating_stats=stats,
        )

    def create_itinerary(
        self,
        current_user: Usuario,
        payload: ItineraryCreateRequest,
    ) -> ItineraryOut:
        detalles_data: list[dict] = []
        for item in payload.detalles:
            if item.destino_id is not None and self.dest_repo.get_by_id(item.destino_id) is None:
                raise NotFoundError(f"El destino {item.destino_id} no existe en el catálogo.")
            if (
                item.servicio_id is not None
                and self.service_repo.get_by_id(item.servicio_id) is None
            ):
                raise NotFoundError(f"El servicio {item.servicio_id} no existe en el catálogo.")
            detalles_data.append(
                {
                    "dia": item.dia,
                    "orden": item.orden,
                    "bloque_horario": item.bloque_horario,
                    "destino_id": item.destino_id,
                    "servicio_id": item.servicio_id,
                    "titulo_actividad": item.titulo_actividad.strip(),
                    "motivo_recomendacion": item.motivo_recomendacion.strip(),
                    "tiempo_traslado_texto": (
                        item.tiempo_traslado_texto.strip()
                        if item.tiempo_traslado_texto
                        else None
                    ),
                    "traslado_es_estimacion": item.traslado_es_estimacion,
                    "costo_referencial_estimado": item.costo_referencial_estimado,
                    "notas_practicas": item.notas_practicas,
                }
            )

        warnings = payload.advertencias or list(self.DEFAULT_WARNINGS)
        itinerario = self.repo.create(
            usuario_id=current_user.id,
            titulo=payload.titulo,
            dias=payload.dias,
            presupuesto=payload.presupuesto,
            intereses=payload.intereses,
            zona_preferida=payload.zona_preferida,
            notas_generales=payload.notas_generales,
            generado_por_ia=payload.generado_por_ia,
            advertencias=warnings,
            detalles_data=detalles_data,
        )
        self.db.commit()
        fresh = self.repo.get_by_id(itinerario.id)
        assert fresh is not None
        return self._to_itinerary_out(fresh)

    def list_my_itineraries(self, current_user: Usuario) -> ItineraryListOut:
        items = self.repo.list_by_user(current_user.id)
        return ItineraryListOut(
            items=[self._to_itinerary_out(item) for item in items],
            total=len(items),
        )

    def get_itinerary(self, itinerary_id: uuid.UUID, current_user: Usuario) -> ItineraryOut:
        itinerario = self.repo.get_by_id(itinerary_id)
        if itinerario is None:
            raise NotFoundError("Itinerario no encontrado.")
        if current_user.rol != "admin" and itinerario.usuario_id != current_user.id:
            raise ForbiddenError("No tienes permiso para acceder a este itinerario.")
        return self._to_itinerary_out(itinerario)

    @staticmethod
    def _to_itinerary_out(itinerario: Itinerario) -> ItineraryOut:
        detalles_out = [
            ItineraryDetailOut(
                id=d.id,
                dia=d.dia,
                orden=d.orden,
                bloque_horario=d.bloque_horario,  # type: ignore[arg-type]
                destino_id=d.destino_id,
                servicio_id=d.servicio_id,
                destino_nombre=d.destino.nombre if d.destino else None,
                destino_imagen_url=d.destino.imagen_url if d.destino else None,
                servicio_nombre=d.servicio.nombre if d.servicio else None,
                titulo_actividad=d.titulo_actividad,
                motivo_recomendacion=d.motivo_recomendacion,
                tiempo_traslado_texto=d.tiempo_traslado_texto,
                traslado_es_estimacion=d.traslado_es_estimacion,
                costo_referencial_estimado=d.costo_referencial_estimado,
                notas_practicas=d.notas_practicas,
            )
            for d in itinerario.detalles
        ]
        return ItineraryOut(
            id=itinerario.id,
            usuario_id=itinerario.usuario_id,
            titulo=itinerario.titulo,
            dias=itinerario.dias,
            presupuesto=itinerario.presupuesto,  # type: ignore[arg-type]
            intereses=itinerario.intereses,
            zona_preferida=itinerario.zona_preferida,
            notas_generales=itinerario.notas_generales,
            generado_por_ia=itinerario.generado_por_ia,
            advertencias=itinerario.advertencias,
            creado_en=itinerario.creado_en,
            detalles=detalles_out,
        )
