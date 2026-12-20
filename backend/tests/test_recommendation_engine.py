import uuid
from datetime import UTC, datetime
from decimal import Decimal

from fastapi.testclient import TestClient

from app.models.destination import Destino
from app.models.provider import Prestador
from app.models.service import Servicio
from app.schemas.recommendation import RecommendationInput
from app.services.recommendation_engine import RecommendationEngine


def _make_fake_catalog() -> tuple[list[Destino], list[Servicio]]:
    now = datetime.now(UTC)
    provider = Prestador(
        id=uuid.uuid4(),
        usuario_id=uuid.uuid4(),
        nombre_comercial="Guías del Valle",
        distrito="Abancay",
        consentimiento_publicacion=True,
        es_dato_de_prueba=True,
    )
    d_ampay = Destino(
        id=uuid.uuid4(),
        slug="ampay",
        nombre="Santuario Nacional de Ampay",
        distrito="Tamburco",
        provincia="Abancay",
        categoria="naturaleza",
        descripcion_corta="Bosque de intimpa",
        descripcion="Bosque nativo",
        nivel_presupuesto="bajo",
        precio_referencial_min=Decimal("15"),
        precio_referencial_max=Decimal("40"),
        duracion_sugerida_horas=4,
        horario_referencial="08:00 - 16:00",
        disponibilidad_referencial="Todo el año",
        tiempo_traslado_desde_abancay="25 min desde Abancay",
        traslado_es_estimacion=True,
        etiquetas=["naturaleza", "trekking"],
        recomendaciones_practicas=["Llevar impermeable"],
        imagen_url="/uploads/seed/ampay.webp",
        fuente="SERNANP",
        ultima_actualizacion=now,
        es_dato_de_prueba=True,
        publicado=True,
    )
    d_saywite = Destino(
        id=uuid.uuid4(),
        slug="saywite",
        nombre="Conjunto Arqueológico de Saywite",
        distrito="Curahuasi",
        provincia="Abancay",
        categoria="arqueologia",
        descripcion_corta="Monolito inca",
        descripcion="Complejo ceremonial",
        nivel_presupuesto="bajo",
        precio_referencial_min=Decimal("10"),
        precio_referencial_max=Decimal("30"),
        duracion_sugerida_horas=2,
        horario_referencial=None,  # Sin horario registrado a propósito
        disponibilidad_referencial=None,
        tiempo_traslado_desde_abancay=None,
        traslado_es_estimacion=True,
        etiquetas=["cultura", "historia"],
        recomendaciones_practicas=[],
        imagen_url="/uploads/seed/saywite.webp",
        fuente="MinCul",
        ultima_actualizacion=now,
        es_dato_de_prueba=True,
        publicado=True,
    )
    d_pacucha = Destino(
        id=uuid.uuid4(),
        slug="pacucha",
        nombre="Laguna de Pacucha",
        distrito="Pacucha",
        provincia="Andahuaylas",
        categoria="naturaleza",
        descripcion_corta="Laguna andina",
        descripcion="Laguna en Andahuaylas",
        nivel_presupuesto="moderado",
        precio_referencial_min=Decimal("20"),
        precio_referencial_max=Decimal("50"),
        duracion_sugerida_horas=4,
        horario_referencial="07:00 - 17:00",
        disponibilidad_referencial="Todo el año",
        tiempo_traslado_desde_abancay="3 h 15 min",
        traslado_es_estimacion=True,
        etiquetas=["naturaleza", "familia"],
        recomendaciones_practicas=[],
        imagen_url="/uploads/seed/pacucha.webp",
        fuente="DIRCETUR",
        ultima_actualizacion=now,
        es_dato_de_prueba=True,
        publicado=True,
    )
    d_choque = Destino(
        id=uuid.uuid4(),
        slug="choquequirao",
        nombre="Ruta a Choquequirao",
        distrito="San Pedro de Cachora",
        provincia="Abancay",
        categoria="arqueologia",
        descripcion_corta="Ciudadela inca",
        descripcion="Trek largo",
        nivel_presupuesto="alto",
        precio_referencial_min=Decimal("200"),
        precio_referencial_max=Decimal("450"),
        duracion_sugerida_horas=12,
        horario_referencial="05:00",
        disponibilidad_referencial="Abril a noviembre",
        tiempo_traslado_desde_abancay="1 h 30 min",
        traslado_es_estimacion=True,
        etiquetas=["arqueologia", "trekking"],
        recomendaciones_practicas=[],
        imagen_url="/uploads/seed/choque.webp",
        fuente="DIRCETUR",
        ultima_actualizacion=now,
        es_dato_de_prueba=True,
        publicado=True,
    )
    srv_ampay = Servicio(
        id=uuid.uuid4(),
        prestador_id=provider.id,
        destino_id=d_ampay.id,
        nombre="Guiado en Ampay",
        categoria="guia",
        distrito="Tamburco",
        descripcion="Guiado certificado",
        precio_referencial=Decimal("65"),
        unidad_precio="por persona",
        horario_referencial="08:00",
        disponibilidad_referencial="Previa reserva",
        fuente="Guías del Valle",
        ultima_actualizacion=now,
        es_dato_de_prueba=True,
        publicado=True,
        consentimiento_contacto_publico=True,
    )
    srv_ampay.prestador = provider
    return [d_ampay, d_saywite, d_pacucha, d_choque], [srv_ampay]


def test_recommendation_engine_is_deterministic_and_explains_reasons() -> None:
    destinos, servicios = _make_fake_catalog()
    engine = RecommendationEngine()
    prefs = RecommendationInput(
        dias=2,
        presupuesto="moderado",
        intereses=["naturaleza", "cultura"],
        zona="Abancay",
    )

    first = engine.build_itinerary(prefs, destinos, servicios)
    second = engine.build_itinerary(prefs, destinos, servicios)

    assert first.model_dump() == second.model_dump()
    assert len(first.itinerario_sugerido) == 2
    assert first.respaldado_por_catalogo is True

    all_activities = [act for day in first.itinerario_sugerido for act in day.actividades]
    dest_names = [act.nombre for act in all_activities if act.tipo == "destino"]
    assert "Santuario Nacional de Ampay" in dest_names
    assert "Conjunto Arqueológico de Saywite" in dest_names
    assert all(act.motivo_recomendacion for act in all_activities)
    assert all(act.traslado_es_estimacion for act in all_activities)
    assert any("estimación" in act.tiempo_traslado.lower() for act in all_activities)

    # Saywite tenía horario faltante -> advertencia explícita sin inventar horario
    saywite_act = next(a for a in all_activities if "Saywite" in a.nombre)
    assert "no registrado" in saywite_act.horario_referencial.lower()
    assert any("no cuentan con horario" in w.lower() for w in first.advertencias)


def test_recommendation_engine_zone_priority_and_empty_catalog() -> None:
    destinos, servicios = _make_fake_catalog()
    engine = RecommendationEngine()

    andahuaylas_res = engine.build_itinerary(
        RecommendationInput(dias=1, presupuesto="moderado", intereses=["naturaleza"], zona="Andahuaylas"),
        destinos,
        servicios,
    )
    first_dest = andahuaylas_res.itinerario_sugerido[0].actividades[0]
    assert first_dest.nombre == "Laguna de Pacucha"

    empty_res = engine.build_itinerary(
        RecommendationInput(dias=2, presupuesto="bajo", intereses=["naturaleza"], zona="Abancay"),
        [],
        [],
    )
    assert empty_res.itinerario_sugerido == []
    assert empty_res.respaldado_por_catalogo is False
    assert len(empty_res.referencias) == 0


def test_suggest_itinerary_endpoint_with_seeded_catalog(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/itineraries/suggest",
        json={
            "dias": 2,
            "presupuesto": "moderado",
            "intereses": ["naturaleza", "cultura"],
            "zona": "Abancay",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["itinerario_sugerido"]) == 2
    assert data["respaldado_por_catalogo"] is True
    assert len(data["referencias"]) >= 2
    assert all(ref["es_dato_de_prueba"] is True for ref in data["referencias"])


def test_recommendation_engine_supports_multiple_zones() -> None:
    destinos, servicios = _make_fake_catalog()
    engine = RecommendationEngine()
    prefs = RecommendationInput(
        dias=2,
        presupuesto="moderado",
        intereses=["naturaleza"],
        zona="Abancay y Andahuaylas",
    )

    scored = engine._score_destinations(prefs, destinos, {}, {})
    by_slug = {item.destino.slug: item for item in scored}
    assert any("Abancay" in r for r in by_slug["ampay"].reasons)
    assert any("Andahuaylas" in r for r in by_slug["pacucha"].reasons)
    assert by_slug["pacucha"].score > 40.0
    assert by_slug["ampay"].score > 40.0
