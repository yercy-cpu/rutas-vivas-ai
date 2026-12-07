from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.middleware.cors import configure_cors
from app.middleware.error_handler import register_exception_handlers

settings = get_settings()
configure_logging(settings.debug)


def create_app() -> FastAPI:
    """Fábrica principal de la aplicación FastAPI."""
    application = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="API REST para RUTAS VIVAS AI — Turismo inteligente en Apurímac, Perú.",
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    configure_cors(application, settings)
    register_exception_handlers(application)

    uploads_path = Path(settings.uploads_dir)
    uploads_path.mkdir(parents=True, exist_ok=True)
    application.mount("/uploads", StaticFiles(directory=str(uploads_path)), name="uploads")

    application.include_router(api_v1_router, prefix=settings.api_v1_prefix)

    return application


app = create_app()
