import uuid

from fastapi.testclient import TestClient


def _login(client: TestClient, email: str, password: str) -> str:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200
    return str(resp.json()["access_token"])


def test_itineraries_crud_and_ownership(client: TestClient) -> None:
    # Sin autenticación -> 401
    assert client.get("/api/v1/itineraries").status_code == 401

    vis_token = _login(client, "visitante@rutasvivas.pe", "DemoUser2026!")
    other_token = _login(client, "prestador@rutasvivas.pe", "DemoUser2026!")

    dest = client.get("/api/v1/destinations?q=Ampay").json()["items"][0]
    srv = client.get("/api/v1/services?page_size=2").json()["items"][0]

    payload = {
        "titulo": "Fin de semana en Abancay",
        "dias": 2,
        "presupuesto": "moderado",
        "intereses": ["naturaleza", "cultura"],
        "zona_preferida": "Abancay",
        "generado_por_ia": True,
        "detalles": [
            {
                "dia": 1,
                "orden": 1,
                "bloque_horario": "manana",
                "destino_id": dest["id"],
                "titulo_actividad": "Visita al Santuario Nacional de Ampay",
                "motivo_recomendacion": "Alta afinidad con naturaleza cerca de Abancay.",
                "tiempo_traslado_texto": "25 min desde Abancay (estimación)",
                "traslado_es_estimacion": True,
                "costo_referencial_estimado": 30.0,
                "notas_practicas": ["Llevar impermeable"],
            },
            {
                "dia": 2,
                "orden": 1,
                "bloque_horario": "tarde",
                "servicio_id": srv["id"],
                "titulo_actividad": srv["nombre"],
                "motivo_recomendacion": "Experiencia local complementaria del catálogo.",
                "traslado_es_estimacion": True,
            },
        ],
    }

    created = client.post(
        "/api/v1/itineraries",
        json=payload,
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert created.status_code == 201
    it_data = created.json()
    it_id = it_data["id"]
    assert it_data["titulo"] == "Fin de semana en Abancay"
    assert len(it_data["detalles"]) == 2
    assert len(it_data["advertencias"]) >= 1

    listed = client.get(
        "/api/v1/itineraries",
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert listed.status_code == 200
    assert listed.json()["total"] >= 1

    detail = client.get(
        f"/api/v1/itineraries/{it_id}",
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert detail.status_code == 200
    assert detail.json()["detalles"][0]["destino_nombre"] is not None

    # Otro usuario no puede ver itinerario privado
    forbidden = client.get(
        f"/api/v1/itineraries/{it_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert forbidden.status_code == 403

    # Destino inexistente en detalle -> 404
    bad_payload = dict(payload)
    bad_payload["detalles"] = [
        {
            "dia": 1,
            "orden": 1,
            "bloque_horario": "manana",
            "destino_id": str(uuid.uuid4()),
            "titulo_actividad": "Destino inválido",
            "motivo_recomendacion": "Prueba de integridad referencial.",
        }
    ]
    bad_resp = client.post(
        "/api/v1/itineraries",
        json=bad_payload,
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert bad_resp.status_code == 404


def test_favorites_add_duplicate_and_delete_ownership(client: TestClient) -> None:
    vis_token = _login(client, "visitante@rutasvivas.pe", "DemoUser2026!")
    other_token = _login(client, "prestador@rutasvivas.pe", "DemoUser2026!")

    dest = client.get("/api/v1/destinations?q=Saywite").json()["items"][0]
    srv = client.get("/api/v1/services?page_size=2").json()["items"][0]

    # Agregar destino favorito
    add_dest = client.post(
        "/api/v1/favorites",
        json={"tipo_item": "destino", "destino_id": dest["id"]},
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert add_dest.status_code == 201
    fav_dest_id = add_dest.json()["id"]

    # Duplicado -> 409
    dup = client.post(
        "/api/v1/favorites",
        json={"tipo_item": "destino", "destino_id": dest["id"]},
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert dup.status_code == 409

    # Agregar servicio favorito
    add_srv = client.post(
        "/api/v1/favorites",
        json={"tipo_item": "servicio", "servicio_id": srv["id"]},
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert add_srv.status_code == 201

    listed = client.get(
        "/api/v1/favorites",
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert listed.status_code == 200
    assert listed.json()["total"] >= 2

    # Otro usuario no puede eliminar favorito ajeno
    forbidden_del = client.delete(
        f"/api/v1/favorites/{fav_dest_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert forbidden_del.status_code == 403

    # Dueño sí puede eliminar
    ok_del = client.delete(
        f"/api/v1/favorites/{fav_dest_id}",
        headers={"Authorization": f"Bearer {vis_token}"},
    )
    assert ok_del.status_code == 200
