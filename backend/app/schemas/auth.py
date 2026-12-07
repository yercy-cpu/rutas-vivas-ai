import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class RegisterRequest(BaseModel):
    """Solicitud de registro de visitante o prestador turístico."""

    nombre_completo: str = Field(..., min_length=3, max_length=150, examples=["Lucía Quispe"])
    email: EmailStr = Field(..., examples=["lucia@demo.pe"])
    password: str = Field(..., min_length=8, max_length=128, examples=["MiClaveSegura2026"])
    rol: Literal["visitante", "prestador"] = Field(default="visitante")

    # Campos opcionales requeridos únicamente cuando rol == 'prestador'
    nombre_comercial: str | None = Field(default=None, max_length=180)
    ruc_o_documento: str | None = Field(default=None, max_length=30)
    telefono_contacto: str | None = Field(default=None, max_length=40)
    email_contacto: EmailStr | None = Field(default=None)
    distrito: str | None = Field(default=None, max_length=100)
    direccion_referencia: str | None = Field(default=None, max_length=255)
    descripcion: str | None = Field(default=None, max_length=1500)
    consentimiento_publicacion: bool = Field(
        default=False,
        description="Autorización explícita del prestador para publicar contacto y ubicación.",
    )

    @model_validator(mode="after")
    def validate_provider_fields(self) -> "RegisterRequest":
        if self.rol == "prestador":
            if not self.nombre_comercial or not self.nombre_comercial.strip():
                raise ValueError("El nombre comercial es obligatorio para cuentas de prestador.")
            if not self.distrito or not self.distrito.strip():
                raise ValueError("El distrito es obligatorio para cuentas de prestador.")
        return self


class LoginRequest(BaseModel):
    """Credenciales de inicio de sesión."""

    email: EmailStr = Field(..., examples=["visitante@rutasvivas.pe"])
    password: str = Field(..., min_length=1, examples=["DemoUser2026!"])


class ProviderOut(BaseModel):
    """DTO de perfil comercial de prestador desacoplado de ORM."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nombre_comercial: str
    ruc_o_documento: str | None = None
    telefono_contacto: str | None = None
    email_contacto: str | None = None
    distrito: str
    direccion_referencia: str | None = None
    descripcion: str | None = None
    consentimiento_publicacion: bool
    fecha_consentimiento: datetime | None = None
    es_dato_de_prueba: bool


class UserOut(BaseModel):
    """DTO público del usuario autenticado."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nombre_completo: str
    email: EmailStr
    rol: Literal["visitante", "prestador", "admin"]
    activo: bool
    creado_en: datetime
    prestador: ProviderOut | None = None


class TokenResponse(BaseModel):
    """Respuesta estándar de autenticación JWT."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserOut
