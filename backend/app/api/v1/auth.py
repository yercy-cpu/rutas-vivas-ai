from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import Usuario
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut
from app.schemas.common import ErrorResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar visitante o prestador",
    responses={
        409: {"model": ErrorResponse, "description": "Correo ya registrado"},
        422: {"model": ErrorResponse, "description": "Error de validación"},
    },
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Crea una cuenta nueva (`visitante` o `prestador`) y retorna un JWT de acceso."""
    return AuthService(db).register(payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Iniciar sesión",
    responses={
        401: {"model": ErrorResponse, "description": "Credenciales incorrectas"},
        403: {"model": ErrorResponse, "description": "Cuenta inactiva"},
    },
)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Autentica por correo y contraseña y retorna token Bearer JWT."""
    return AuthService(db).login(payload)


@router.get(
    "/me",
    response_model=UserOut,
    summary="Obtener perfil autenticado",
    responses={
        401: {"model": ErrorResponse, "description": "Token ausente o inválido"},
    },
)
def me(current_user: Usuario = Depends(get_current_user)) -> UserOut:
    """Retorna la información del usuario autenticado y su perfil de prestador si aplica."""
    return AuthService.to_user_out(current_user)
