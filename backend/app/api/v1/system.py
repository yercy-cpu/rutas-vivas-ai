from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.metrics import HealthOut, MetricsOut
from app.services.metrics_service import MetricsService

router = APIRouter(tags=["Sistema e Impacto"])


@router.get("/health", response_model=HealthOut, summary="Estado de salud del sistema")
def health_check(db: Session = Depends(get_db)) -> HealthOut:
    """Verifica conectividad con PostgreSQL y modo activo del proveedor LLM."""
    return MetricsService(db).get_health()


@router.get("/metrics", response_model=MetricsOut, summary="Métricas básicas del prototipo")
def get_metrics(db: Session = Depends(get_db)) -> MetricsOut:
    """Indicadores de usuarios, catálogo, itinerarios y respaldo de IA en catálogo."""
    return MetricsService(db).get_metrics()
