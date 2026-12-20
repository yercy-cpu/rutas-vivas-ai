from functools import lru_cache
from typing import Annotated

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

_INSECURE_DEFAULT_SECRETS = {
    "dev-secret-key-rutas-vivas-ai-apurimac-2026-32chars",
    "change-this-super-secret-jwt-key-in-production-32chars",
}


class Settings(BaseSettings):
    """Configuración centralizada de la aplicación cargada desde variables de entorno."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "RUTAS VIVAS AI"
    app_env: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"
    seed_on_startup: bool = False

    database_url: str = (
        "postgresql+psycopg://rutas_user:rutas_dev_password_change_me@db:5432/rutas_vivas_db"
    )

    jwt_secret_key: str = "dev-secret-key-rutas-vivas-ai-apurimac-2026-32chars"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440

    cors_origins: Annotated[list[str], NoDecode] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]

    storage_backend: str = "local"
    uploads_dir: str = "uploads"
    public_base_url: str = "http://localhost:8000"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash-lite"
    ai_rate_limit_per_minute: int = 15

    @field_validator("database_url", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if isinstance(value, str):
            url = value.strip()
            if url.startswith("postgres://"):
                return "postgresql+psycopg://" + url.removeprefix("postgres://")
            if url.startswith("postgresql://") and not url.startswith("postgresql+"):
                return "postgresql+psycopg://" + url.removeprefix("postgresql://")
            return url
        return value

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [origin.strip().rstrip("/") for origin in value.split(",") if origin.strip()]
        return [origin.strip().rstrip("/") for origin in value if origin.strip()]

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        if self.app_env.strip().lower() == "production" and (
            self.jwt_secret_key in _INSECURE_DEFAULT_SECRETS
            or len(self.jwt_secret_key.strip()) < 32
        ):
            raise ValueError(
                "En producción (APP_ENV=production) debes configurar un JWT_SECRET_KEY seguro de al menos 32 caracteres."
            )
        return self


@lru_cache
def get_settings() -> Settings:
    """Retorna la instancia singleton cacheada de Settings."""
    return Settings()
