import uuid

from fastapi.testclient import TestClient


def _login(client: TestClient, email: str, password: str) -> str:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200
    return str(resp.json()["access_token"])


def test_list_destinations_filters_and_pagination(client: TestClient) -> None:
    resp = client.get("/api/v1/destinations?page=1&page_size=5")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 16
    assert len(data["items"]) == 5
    assert data["total_pages"] >= 4
    assert all(item["es_precio_referencial"] is True for item in data["items"])
    assert all(item["es_dato_de_prueba"] is True for item in data["items"])

    filtered = client.get("/api/v1/destinations?categoria=arqueologia&q=Saywite")
    assert filtered.status_code == 200
    f_data = filtered.json()
    assert f_data["total"] >= 1
    assert any("Saywite" in item["nombre"] for item in f_data["items"])

    by_distrito = client.get("/api/v1/destinations?distrito=Tamburco&presupuesto=bajo&duracion=5")
    assert by_distrito.status_code == 200
    assert by_distrito.json()["total"] >= 1


def test_get_destination_detail_and_report(client: TestClient) -> None:
    listing = client.get("/api/v1/destinations?q=Ampay").json()
    dest_id = listing["items"][0]["id"]

    detail = client.get(f"/api/v1/destinations/{dest_id}")
    assert detail.status_code == 200
    body = detail.json()
    assert body["slug"] == "santuario-nacional-ampay"
    assert body["traslado_es_estimacion"] is True
    assert len(body["advertencias_transparencia"]) >= 1
    assert len(body["servicios_relacionados"]) >= 1

    # Reportar sin auth -> 401
    unauth_report = client.post(
        f"/api/v1/destinations/{dest_id}/report",
        json={"motivo": "Horario cambiado"},
    )
    assert unauth_report.status_code == 401

    token = _login(client, "visitante@rutasvivas.pe", "DemoUser2026!")
    report_resp = client.post(
        f"/api/v1/destinations/{dest_id}/report",
        json={"motivo": "Horario cambiado en temporada de lluvia"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert report_resp.status_code == 200
    assert report_resp.json()["total_reportes"] >= 1

    not_found = client.get(f"/api/v1/destinations/{uuid.uuid4()}")
    assert not_found.status_code == 404
    assert not_found.json()["error"]["code"] == "NOT_FOUND"


def test_services_crud_ownership_and_consent_privacy(client: TestClient) -> None:
    vis_token = _login(client, "visitante@rutasvivas.pe", "DemoUser2026!")
    prov1_token = _login(client, "prestador@rutasvivas.pe", "DemoUser2026!")
    prov2_token = _login(client, "hospedaje@rutasvivas.pe", "DemoUser2026!")
    admin_token = _login(client, "admin@rutasvivas.pe", "AdminRutas2026!")

    service_payload = {
        "nombre": "Guiado Botánico Nocturno en Tamburco",
        "categoria": "guia",
        "distrito": "Tamburco",
        "descripcion": "Caminata interpretativa con linternas por senderos seguros del valle.",
        "precio_referencial": 70.0,
        "unidad_precio": "por persona",
        "fuente": "Apurímac Expediciones",
        "consentimiento_contacto_publico": False,
    }

    # Visitante no puede crear servicio
    forbidden_create = client.post(
        "/api/v1/services",
        json=service_payload,
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert forbidden_create.status_code == 403

    # Prestador 1 crea servicio SIN consentimiento público de contacto
    created = client.post(
        "/api/v1/services",
        json=service_payload,
        headers={"Authorization": f"Bearer {prov1_token}"},
    )
    assert created.status_code == 201
    srv = created.json()
    service_id = srv["id"]
    assert srv["es_precio_referencial"] is True
    assert srv["prestador"]["telefono_contacto"] is None
    assert srv["prestador"]["email_contacto"] is None
    assert any("Horario no especificado" in w for w in srv["advertencias_transparencia"])

    # Otro prestador NO puede editarlo
    other_patch = client.patch(
        f"/api/v1/services/{service_id}",
        json={"precio_referencial": 85.0},
        headers={"Authorization": f"Bearer {prov2_token}"},
    )
    assert other_patch.status_code == 403
    assert other_patch.json()["error"]["code"] == "FORBIDDEN"

    # El dueño SÍ puede editar y habilitar contacto público
    owner_patch = client.patch(
        f"/api/v1/services/{service_id}",
        json={"precio_referencial": 80.0, "consentimiento_contacto_publico": True},
        headers={"Authorization": f"Bearer {prov1_token}"},
    )
    assert owner_patch.status_code == 200
    assert float(owner_patch.json()["precio_referencial"]) == 80.0
    assert owner_patch.json()["prestador"]["telefono_contacto"] is not None

    # Admin también puede editar
    admin_patch = client.patch(
        f"/api/v1/services/{service_id}",
        json={"horario_referencial": "18:30 - 21:00"},
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert admin_patch.status_code == 200
    assert admin_patch.json()["horario_referencial"] == "18:30 - 21:00"


def test_reviews_and_moderation_report(client: TestClient) -> None:
    services = client.get("/api/v1/services?page_size=5").json()
    service_id = services["items"][0]["id"]

    # Sin auth no puede opinar
    unauth = client.post(
        f"/api/v1/services/{service_id}/reviews",
        json={"calificacion": 5, "comentario": "Excelente servicio turístico."},
    )
    assert unauth.status_code == 401

    vis_token = _login(client, "visitante@rutasvivas.pe", "DemoUser2026!")
    created = client.post(
        f"/api/v1/services/{service_id}/reviews",
        json={"calificacion": 4, "comentario": "Muy buena atención y puntualidad en la ruta."},
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert created.status_code == 201
    review_id = created.json()["id"]

    listed = client.get(f"/api/v1/services/{service_id}/reviews")
    assert listed.status_code == 200
    assert listed.json()["total"] >= 1

    rep = client.post(
        f"/api/v1/reviews/{review_id}/report",
        json={"motivo": "Comentario fuera de tema"},
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert rep.status_code == 200
    assert rep.json()["total_reportes"] == 1


def test_health_and_metrics_endpoints(client: TestClient) -> None:
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert health.json()["database"] == "ok"

    metrics = client.get("/api/v1/metrics")
    assert metrics.status_code == 200
    m = metrics.json()
    assert m["total_usuarios"] >= 5
    assert m["total_destinos_publicados"] >= 16
    assert m["total_servicios_publicados"] >= 12
    assert m["porcentaje_ia_respaldada_catalogo"] == 100.0
