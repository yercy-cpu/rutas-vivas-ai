from fastapi import Depends
from fastapi.testclient import TestClient

from app.core.deps import require_roles
from app.core.security import create_access_token
from app.main import app
from app.models.user import Usuario


def test_register_visitante_and_me(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "nombre_completo": "Rosa Huamán",
            "email": "rosa.nueva@demo.pe",
            "password": "PasswordSegura2026!",
            "rol": "visitante",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "rosa.nueva@demo.pe"
    assert data["user"]["rol"] == "visitante"
    assert data["user"]["prestador"] is None

    me_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "rosa.nueva@demo.pe"


def test_register_prestador_with_consent(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "nombre_completo": "Julio Cárdenas",
            "email": "julio.guia@demo.pe",
            "password": "PasswordSegura2026!",
            "rol": "prestador",
            "nombre_comercial": "Andes Apurímac Tours",
            "distrito": "Abancay",
            "telefono_contacto": "+51 983 000 111",
            "consentimiento_publicacion": True,
        },
    )
    assert response.status_code == 201
    user = response.json()["user"]
    assert user["rol"] == "prestador"
    assert user["prestador"]["nombre_comercial"] == "Andes Apurímac Tours"
    assert user["prestador"]["consentimiento_publicacion"] is True
    assert user["prestador"]["fecha_consentimiento"] is not None


def test_register_prestador_missing_required_fields_returns_validation_error(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "nombre_completo": "Sin Empresa",
            "email": "sin.empresa@demo.pe",
            "password": "PasswordSegura2026!",
            "rol": "prestador",
        },
    )
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"


def test_register_admin_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "nombre_completo": "Intento Admin",
            "email": "hacker@demo.pe",
            "password": "PasswordSegura2026!",
            "rol": "admin",
        },
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_register_duplicate_email_returns_conflict(client: TestClient) -> None:
    payload = {
        "nombre_completo": "Usuario Uno",
        "email": "duplicado@demo.pe",
        "password": "PasswordSegura2026!",
        "rol": "visitante",
    }
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    dup = client.post("/api/v1/auth/register", json=payload)
    assert dup.status_code == 409
    assert dup.json()["error"]["code"] == "CONFLICT"


def test_login_seeded_user_and_invalid_password(client: TestClient) -> None:
    ok_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "visitante@rutasvivas.pe", "password": "DemoUser2026!"},
    )
    assert ok_resp.status_code == 200
    assert ok_resp.json()["user"]["rol"] == "visitante"

    bad_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "visitante@rutasvivas.pe", "password": "ClaveIncorrecta"},
    )
    assert bad_resp.status_code == 401
    assert bad_resp.json()["error"]["code"] == "UNAUTHORIZED"


def test_me_requires_valid_bearer_token(client: TestClient) -> None:
    no_auth = client.get("/api/v1/auth/me")
    assert no_auth.status_code == 401
    assert no_auth.json()["error"]["code"] == "UNAUTHORIZED"

    bad_auth = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.jwt.token"},
    )
    assert bad_auth.status_code == 401
    assert bad_auth.json()["error"]["code"] == "UNAUTHORIZED"


def test_require_roles_blocks_unauthorized_role(client: TestClient) -> None:
    @app.get("/api/v1/_test/provider-only")
    def _provider_only(
        user: Usuario = Depends(require_roles("prestador", "admin")),
    ) -> dict[str, str]:
        return {"rol": user.rol}

    try:
        login_vis = client.post(
            "/api/v1/auth/login",
            json={"email": "visitante@rutasvivas.pe", "password": "DemoUser2026!"},
        )
        vis_token = login_vis.json()["access_token"]
        forbidden = client.get(
            "/api/v1/_test/provider-only",
            headers={"Authorization": f"Bearer {vis_token}"},
        )
        assert forbidden.status_code == 403
        assert forbidden.json()["error"]["code"] == "FORBIDDEN"

        login_prov = client.post(
            "/api/v1/auth/login",
            json={"email": "prestador@rutasvivas.pe", "password": "DemoUser2026!"},
        )
        prov_token = login_prov.json()["access_token"]
        allowed = client.get(
            "/api/v1/_test/provider-only",
            headers={"Authorization": f"Bearer {prov_token}"},
        )
        assert allowed.status_code == 200
        assert allowed.json()["rol"] == "prestador"

        # Token manipulado o con sub inexistente
        ghost_token = create_access_token(
            subject="00000000-0000-0000-0000-000000000000",
            role="admin",
        )
        ghost_resp = client.get(
            "/api/v1/_test/provider-only",
            headers={"Authorization": f"Bearer {ghost_token}"},
        )
        assert ghost_resp.status_code == 401
    finally:
        app.router.routes = [
            r for r in app.router.routes if getattr(r, "path", "") != "/api/v1/_test/provider-only"
        ]
