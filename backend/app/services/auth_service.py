from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, ForbiddenError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import Usuario
from app.repositories.provider_repo import ProviderRepository
from app.repositories.user_repo import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserOut


class AuthService:
    """Lógica de negocio de autenticación, registro y perfiles por rol."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.user_repo = UserRepository(db)
        self.provider_repo = ProviderRepository(db)

    def register(self, payload: RegisterRequest) -> TokenResponse:
        existing = self.user_repo.get_by_email(payload.email)
        if existing is not None:
            raise ConflictError(
                message="Ya existe una cuenta registrada con ese correo electrónico.",
                details=[{"field": "email", "issue": "Correo en uso"}],
            )

        user = self.user_repo.create(
            nombre_completo=payload.nombre_completo,
            email=payload.email,
            password_hash=hash_password(payload.password),
            rol=payload.rol,
        )

        if payload.rol == "prestador":
            assert payload.nombre_comercial is not None
            assert payload.distrito is not None
            consent_date = datetime.now(UTC) if payload.consentimiento_publicacion else None
            self.provider_repo.create(
                usuario_id=user.id,
                nombre_comercial=payload.nombre_comercial,
                ruc_o_documento=payload.ruc_o_documento,
                telefono_contacto=payload.telefono_contacto,
                email_contacto=payload.email_contacto,
                distrito=payload.distrito,
                direccion_referencia=payload.direccion_referencia,
                descripcion=payload.descripcion,
                consentimiento_publicacion=payload.consentimiento_publicacion,
                fecha_consentimiento=consent_date,
                es_dato_de_prueba=False,
            )

        self.db.commit()
        fresh_user = self.user_repo.get_by_id(user.id)
        assert fresh_user is not None

        token = create_access_token(subject=str(fresh_user.id), role=fresh_user.rol)
        return TokenResponse(access_token=token, user=UserOut.model_validate(fresh_user))

    def login(self, payload: LoginRequest) -> TokenResponse:
        user = self.user_repo.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.password_hash):
            raise UnauthorizedError("Correo electrónico o contraseña incorrectos.")

        if not user.activo:
            raise ForbiddenError("Esta cuenta se encuentra deshabilitada.")

        token = create_access_token(subject=str(user.id), role=user.rol)
        return TokenResponse(access_token=token, user=UserOut.model_validate(user))

    @staticmethod
    def to_user_out(user: Usuario) -> UserOut:
        return UserOut.model_validate(user)
