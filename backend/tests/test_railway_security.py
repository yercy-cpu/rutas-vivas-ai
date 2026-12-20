from io import BytesIO
from pathlib import Path
from typing import Any

import httpx
import pytest
from PIL import Image
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.exceptions import BusinessRuleError
from app.core.storage import LocalStorageProvider
from app.integrations.gemini_provider import GeminiProvider
from app.services.service_catalog_service import ServiceCatalogService


def test_database_url_normalization_for_railway() -> None:
    s1 = Settings(database_url="postgres://user:pass@host:5432/db", _env_file=None)
    assert s1.database_url == "postgresql+psycopg://user:pass@host:5432/db"

    s2 = Settings(database_url="postgresql://user:pass@host:5432/db", _env_file=None)
    assert s2.database_url == "postgresql+psycopg://user:pass@host:5432/db"

    s3 = Settings(database_url="postgresql+psycopg://user:pass@host:5432/db", _env_file=None)
    assert s3.database_url == "postgresql+psycopg://user:pass@host:5432/db"


def test_cors_origins_strips_trailing_slashes() -> None:
    s = Settings(
        cors_origins="https://rutas-front.up.railway.app/, https://demo.example.com/// , ",
        _env_file=None,
    )
    assert s.cors_origins == [
        "https://rutas-front.up.railway.app",
        "https://demo.example.com",
    ]


def test_production_rejects_default_or_short_jwt_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(app_env="production", jwt_secret_key="short-secret", _env_file=None)

    with pytest.raises(ValidationError):
        Settings(
            app_env="production",
            jwt_secret_key="change-this-super-secret-jwt-key-in-production-32chars",
            _env_file=None,
        )

    valid = Settings(
        app_env="production",
        jwt_secret_key="a" * 48,
        _env_file=None,
    )
    assert valid.app_env == "production"


def test_local_storage_blocks_path_traversal(tmp_path: Path) -> None:
    uploads_dir = tmp_path / "uploads"
    storage = LocalStorageProvider(str(uploads_dir))
    outside_file = tmp_path / "secret.txt"
    outside_file.write_text("do not delete", encoding="utf-8")

    storage.delete("/uploads/../secret.txt")
    assert outside_file.exists()


def test_upload_image_validates_real_image_content(db_session: Session, tmp_path: Path) -> None:
    storage = LocalStorageProvider(str(tmp_path / "uploads"))
    service = ServiceCatalogService(db_session, storage=storage)

    with pytest.raises(BusinessRuleError):
        service.upload_image(b"not-a-real-image-file", "fake.jpg")

    buffer = BytesIO()
    Image.new("RGB", (8, 8), color=(34, 102, 68)).save(buffer, format="PNG")
    result = service.upload_image(buffer.getvalue(), "real.png")
    assert result.imagen_url.startswith("/uploads/services/")
    assert result.imagen_url.endswith(".png")


def test_gemini_provider_sends_api_key_in_header_not_query(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, Any] = {}

    class _DummyResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, Any]:
            return {
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": '{"dias": 2, "tipo_grupo": null, "presupuesto": "moderado", "intereses": ["naturaleza"], "zona": "Abancay"}'
                                }
                            ]
                        }
                    }
                ]
            }

    class _DummyClient:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            pass

        def __enter__(self) -> "_DummyClient":
            return self

        def __exit__(self, *args: Any) -> None:
            return None

        def post(self, url: str, **kwargs: Any) -> _DummyResponse:
            captured["url"] = url
            captured["kwargs"] = kwargs
            return _DummyResponse()

    monkeypatch.setattr(httpx, "Client", _DummyClient)

    provider = GeminiProvider(api_key="test-secret-api-key")
    prefs = provider.extract_preferences("2 días en Abancay con naturaleza")
    assert prefs.dias == 2
    assert "params" not in captured["kwargs"]
    assert captured["kwargs"]["headers"]["x-goog-api-key"] == "test-secret-api-key"
    assert "test-secret-api-key" not in captured["url"]
