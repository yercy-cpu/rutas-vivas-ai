from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.destination_repo import DestinationRepository
from app.repositories.itinerary_repo import ItineraryRepository
from app.repositories.service_repo import ServiceRepository
from app.repositories.user_repo import UserRepository
from app.schemas.metrics import HealthOut, MetricsOut


class MetricsService:
    """Indicadores operativos y de impacto del MVP."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.user_repo = UserRepository(db)
        self.dest_repo = DestinationRepository(db)
        self.service_repo = ServiceRepository(db)
        self.itinerary_repo = ItineraryRepository(db)
        self.conversation_repo = ConversationRepository(db)

    def get_health(self) -> HealthOut:
        settings = get_settings()
        db_status = "ok"
        try:
            self.db.execute(text("SELECT 1"))
        except Exception:
            db_status = "error"
        return HealthOut(
            status="ok" if db_status == "ok" else "degraded",
            database=db_status,
            llm_mode="gemini" if settings.gemini_api_key else "fallback",
        )

    def get_metrics(self) -> MetricsOut:
        total_conversations = self.conversation_repo.count_all()
        grounded_conversations = self.conversation_repo.count_grounded()
        pct_grounded = (
            round((grounded_conversations / total_conversations) * 100.0, 2)
            if total_conversations > 0
            else 100.0
        )
        return MetricsOut(
            total_usuarios=self.user_repo.count_all(),
            total_destinos_publicados=self.dest_repo.count_published(),
            total_servicios_publicados=self.service_repo.count_published(),
            total_itinerarios_guardados=self.itinerary_repo.count_all(),
            total_consultas_ia=total_conversations,
            porcentaje_ia_respaldada_catalogo=pct_grounded,
        )
