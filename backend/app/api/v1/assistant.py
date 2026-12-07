from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, get_llm_provider
from app.integrations.llm_provider import LLMProvider
from app.models.user import Usuario
from app.schemas.assistant import AIChatRequest, AIChatResponse
from app.schemas.common import ErrorResponse
from app.services.assistant_service import AssistantService

router = APIRouter(prefix="/ai", tags=["Asistente RUTAS AI"])


@router.post(
    "/chat",
    response_model=AIChatResponse,
    summary="Consultar al asistente turístico RUTAS AI",
    responses={
        401: {"model": ErrorResponse, "description": "Autenticación requerida"},
        422: {"model": ErrorResponse, "description": "Mensaje inválido"},
        429: {"model": ErrorResponse, "description": "Límite de consultas superado"},
    },
)
def chat_with_assistant(
    payload: AIChatRequest,
    current_user: Usuario = Depends(get_current_user),
    llm_provider: LLMProvider = Depends(get_llm_provider),
    db: Session = Depends(get_db),
) -> AIChatResponse:
    """Ejecuta el flujo de 8 pasos con respaldo exclusivo en el catálogo PostgreSQL."""
    return AssistantService(db=db, llm_provider=llm_provider).chat(current_user, payload)
