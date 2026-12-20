from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import engine, get_db
from app.core.deps import get_llm_provider
from app.integrations.fake_llm_provider import FakeLLMProvider
from app.main import app


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """Provee una sesión PostgreSQL aislada con rollback transaccional por test."""
    connection = engine.connect()
    transaction = connection.begin()
    testing_session_local = sessionmaker(
        bind=connection,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )
    session = testing_session_local()
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Cliente HTTP síncrono sobre FastAPI con la sesión de BD inyectada."""

    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_llm_provider] = lambda: FakeLLMProvider()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
