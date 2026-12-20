import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.integrations.fake_llm_provider import FakeLLMProvider
from app.integrations.llm_provider import LLMProvider, LLMProviderError
from app.middleware.rate_limit import ai_rate_limiter
from app.models.user import Usuario
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.destination_repo import DestinationRepository
from app.repositories.review_repo import ReviewRepository
from app.repositories.service_repo import ServiceRepository
from app.schemas.assistant import AIChatRequest, AIChatResponse, ExtractedPreferences
from app.schemas.recommendation import RecommendationInput
from app.services.recommendation_engine import RecommendationEngine

logger = logging.getLogger(__name__)


class AssistantService:
    """Orquestador del flujo obligatorio de 8 pasos para el asistente RUTAS AI."""

    def __init__(self, db: Session, llm_provider: LLMProvider | None = None) -> None:
        self.db = db
        self.llm_provider = llm_provider or FakeLLMProvider()
        self.fallback_provider = FakeLLMProvider()
        self.dest_repo = DestinationRepository(db)
        self.service_repo = ServiceRepository(db)
        self.review_repo = ReviewRepository(db)
        self.conv_repo = ConversationRepository(db)
        self.engine = RecommendationEngine()

    def chat(self, current_user: Usuario, payload: AIChatRequest) -> AIChatResponse:
        settings = get_settings()

        # Paso 1: Rate limit por usuario autenticado (longitud ya validada por Pydantic)
        ai_rate_limiter.check(
            key=f"ai_chat:{current_user.id}",
            limit=settings.ai_rate_limit_per_minute,
        )

        used_fallback = self.llm_provider.provider_name == "fallback"

        # Paso 2: Extracción de preferencias estructuradas vía LLMProvider + Pydantic
        try:
            prefs = self.llm_provider.extract_preferences(payload.mensaje)
        except LLMProviderError as exc:
            logger.warning("Fallback en extracción de preferencias: %s", exc)
            prefs = self.fallback_provider.extract_preferences(payload.mensaje)
            used_fallback = True

        # Fusionar preferencias de un turno previo (explícito o desde la última aclaración en BD)
        prev = payload.preferencias_previas
        if prev is None and (prefs.dias is None or len(prefs.intereses) == 0):
            latest = self.conv_repo.get_latest_by_user(current_user.id)
            if (
                latest is not None
                and latest.requiere_aclaracion
                and latest.preferencias_extraidas
                and (datetime.now(UTC) - latest.creado_en) <= timedelta(minutes=10)
            ):
                try:
                    prev = ExtractedPreferences.model_validate(latest.preferencias_extraidas)
                except Exception:
                    prev = None

        if prev is not None:
            merged_intereses = list(dict.fromkeys([*prev.intereses, *prefs.intereses]))
            prefs = ExtractedPreferences(
                dias=prefs.dias if prefs.dias is not None else prev.dias,
                tipo_grupo=prefs.tipo_grupo or prev.tipo_grupo,
                presupuesto=prefs.presupuesto or prev.presupuesto,
                intereses=merged_intereses,
                zona=prefs.zona or prev.zona,
            )

        # Paso 3: Verificar datos críticos sin inventar
        if prefs.dias is None or len(prefs.intereses) == 0:
            clarification = self._build_clarification_message(prefs)
            warnings = [
                "Necesito confirmar duración e intereses antes de armar un itinerario con el catálogo.",
                "Rutas Vivas AI no inventa horarios, tarifas ni confirma reservas.",
            ]
            self.conv_repo.create(
                usuario_id=current_user.id,
                mensaje_usuario=payload.mensaje,
                preferencias_extraidas=prefs.model_dump(),
                respuesta_ia=clarification,
                requiere_aclaracion=True,
                referencias_catalogo=[],
                advertencias=warnings,
                respaldada_por_catalogo=True,
                uso_fallback=used_fallback,
            )
            self.db.commit()
            return AIChatResponse(
                mensaje=clarification,
                requiere_aclaracion=True,
                itinerario_sugerido=[],
                referencias=[],
                advertencias=warnings,
                generado_por_ia=True,
                preferencias_extraidas=prefs,
                modo_motor="fallback" if used_fallback else "gemini",
            )

        # Paso 4: Consulta autorizada exclusivamente desde repositorios PostgreSQL
        destinos = self.dest_repo.get_all_published()
        servicios = self.service_repo.get_all_published()
        stats = self.review_repo.get_stats_by_service_ids([s.id for s in servicios])

        # Paso 5: Motor determinista de recomendación
        rec_input = RecommendationInput(
            dias=prefs.dias,
            tipo_grupo=prefs.tipo_grupo,
            presupuesto=prefs.presupuesto or "moderado",
            intereses=prefs.intereses,
            zona=prefs.zona,
        )
        recommendation = self.engine.build_itinerary(
            preferences=rec_input,
            destinos=destinos,
            servicios=servicios,
            rating_stats=stats,
        )

        # Paso 6 y 7: Redacción narrativa con LLMProvider y fallback determinista
        try:
            narrative = self.llm_provider.compose_itinerary_narrative(
                user_message=payload.mensaje,
                preferences=prefs,
                recommendation=recommendation,
            )
        except LLMProviderError as exc:
            logger.warning("Fallback en redacción de itinerario: %s", exc)
            narrative = self.fallback_provider.compose_itinerary_narrative(
                user_message=payload.mensaje,
                preferences=prefs,
                recommendation=recommendation,
            )
            used_fallback = True

        # Paso 8: Persistir traza auditable y retornar contrato uniforme
        refs_json = [ref.model_dump(mode="json") for ref in recommendation.referencias]
        self.conv_repo.create(
            usuario_id=current_user.id,
            mensaje_usuario=payload.mensaje,
            preferencias_extraidas=prefs.model_dump(),
            respuesta_ia=narrative,
            requiere_aclaracion=False,
            referencias_catalogo=refs_json,
            advertencias=recommendation.advertencias,
            respaldada_por_catalogo=recommendation.respaldado_por_catalogo,
            uso_fallback=used_fallback,
        )
        self.db.commit()

        return AIChatResponse(
            mensaje=narrative,
            requiere_aclaracion=False,
            itinerario_sugerido=recommendation.itinerario_sugerido,
            referencias=recommendation.referencias,
            advertencias=recommendation.advertencias,
            generado_por_ia=True,
            preferencias_extraidas=prefs,
            modo_motor="fallback" if used_fallback else "gemini",
        )

    @staticmethod
    def _build_clarification_message(prefs: ExtractedPreferences) -> str:
        known: list[str] = []
        if prefs.dias is not None:
            known.append(f"{prefs.dias} día(s)")
        if prefs.intereses:
            known.append(f"intereses en {', '.join(prefs.intereses)}")
        if prefs.presupuesto:
            known.append(f"presupuesto {prefs.presupuesto}")
        if prefs.zona:
            known.append(f"zona {prefs.zona}")

        missing: list[str] = []
        if prefs.dias is None:
            missing.append("cuántos días durará tu visita (por ejemplo: 2 días)")
        if len(prefs.intereses) == 0:
            missing.append(
                "qué tipo de experiencias prefieres (naturaleza, cultura, arqueología, termales, aventura o gastronomía)"
            )
        joined = " y ".join(missing)
        prefix = f"Ya tengo anotado: {', '.join(known)}. " if known else ""
        optional_hints: list[str] = []
        if not prefs.presupuesto:
            optional_hints.append("un presupuesto aproximado (bajo, moderado o alto)")
        if not prefs.zona:
            optional_hints.append("una zona como Abancay o Andahuaylas")
        suffix = (
            f" Si quieres, también indícame {' o '.join(optional_hints)}."
            if optional_hints
            else ""
        )
        return (
            f"{prefix}Para recomendarte una ruta real de Apurímac sin inventar opciones, indícame {joined}."
            f"{suffix}"
        )
