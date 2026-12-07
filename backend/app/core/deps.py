import uuid
from collections.abc import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.integrations.fake_llm_provider import FakeLLMProvider
from app.integrations.gemini_provider import GeminiProvider
from app.integrations.llm_provider import LLMProvider
from app.models.user import Usuario
from app.repositories.user_repo import UserRepository

_bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    """Obtiene el usuario autenticado a partir del Bearer JWT."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Se requiere autenticación con token Bearer.")

    payload = decode_access_token(credentials.credentials)
    try:
        user_id = uuid.UUID(str(payload["sub"]))
    except ValueError as exc:
        raise UnauthorizedError("Identificador de usuario inválido en el token.") from exc

    user = UserRepository(db).get_by_id(user_id)
    if user is None or not user.activo:
        raise UnauthorizedError("Usuario no encontrado o cuenta inactiva.")
    return user


def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario | None:
    """Retorna el usuario autenticado si existe token válido, o None si no se envió."""
    if credentials is None:
        return None
    return get_current_user(credentials=credentials, db=db)


def require_roles(*allowed_roles: str) -> Callable[[Usuario], Usuario]:
    """Genera una dependencia FastAPI que restringe el acceso por rol."""

    def _role_checker(current_user: Usuario = Depends(get_current_user)) -> Usuario:
        if current_user.rol not in allowed_roles:
            raise ForbiddenError(
                f"Acceso restringido. Se requiere rol: {', '.join(allowed_roles)}."
            )
        return current_user

    return _role_checker


def get_llm_provider() -> LLMProvider:
    """Inyecta GeminiProvider si existe API key configurada, o FakeLLMProvider offline."""
    settings = get_settings()
    if settings.gemini_api_key.strip():
        return GeminiProvider(
            api_key=settings.gemini_api_key.strip(),
            model=settings.gemini_model,
        )
    return FakeLLMProvider()
