from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.metrics import HealthOut, MetricsOut
from app.services.metrics_service import MetricsService

router = APIRouter(tags=["Sistema e Impacto"])


@router.get("/health", response_model=HealthOut, summary="Estado de salud del sistema")
def health_check(response: Response, db: Session = Depends(get_db)) -> HealthOut:
    """Verifica conectividad con PostgreSQL y modo activo del proveedor LLM."""
    health = MetricsService(db).get_health()
    if health.database != "ok":
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return health


@router.get("/metrics", response_model=MetricsOut, summary="Métricas básicas del prototipo")
def get_metrics(db: Session = Depends(get_db)) -> MetricsOut:
    """Indicadores de usuarios, catálogo, itinerarios y respaldo de IA en catálogo."""
    return MetricsService(db).get_metrics()
