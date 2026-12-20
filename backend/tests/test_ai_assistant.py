from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.core.deps import get_llm_provider
from app.integrations.fake_llm_provider import FakeLLMProvider
from app.integrations.gemini_provider import GeminiProvider
from app.integrations.llm_provider import LLMProvider, LLMProviderError
from app.main import app
from app.middleware.rate_limit import ai_rate_limiter
from app.schemas.assistant import ExtractedPreferences
from app.schemas.recommendation import RecommendationResult


def _login(client: TestClient, email: str, password: str) -> str:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200
    return str(resp.json()["access_token"])


def test_ai_chat_requires_auth_and_valid_message(client: TestClient) -> None:
    ai_rate_limiter.reset()
    unauth = client.post("/api/v1/ai/chat", json={"mensaje": "Viaje a Abancay 2 días"})
    assert unauth.status_code == 401

    token = _login(client, "visitante@rutasvivas.pe", "DemoUser2026!")
    too_short = client.post(
        "/api/v1/ai/chat",
        json={"mensaje": "hi"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert too_short.status_code == 422


def test_ai_chat_asks_clarification_when_critical_info_missing(client: TestClient) -> None:
    ai_rate_limiter.reset()
    token = _login(client, "visitante@rutasvivas.pe", "DemoUser2026!")

    resp = client.post(
        "/api/v1/ai/chat",
        json={"mensaje": "Quiero conocer Apurímac pronto, qué me sugieres"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["requiere_aclaracion"] is True
    assert body["itinerario_sugerido"] == []
    assert body["referencias"] == []
    assert body["generado_por_ia"] is True
    assert "días" in body["mensaje"].lower()


def test_ai_chat_abancay_demo_scenario_grounded_in_catalog(client: TestClient) -> None:
    ai_rate_limiter.reset()
    token = _login(client, "visitante@rutasvivas.pe", "DemoUser2026!")

    resp = client.post(
        "/api/v1/ai/chat",
        json={
            "mensaje": "Llego a Abancay por 2 días con presupuesto moderado, me gusta la naturaleza y cultura"
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["requiere_aclaracion"] is False
    assert body["generado_por_ia"] is True
    assert len(body["itinerario_sugerido"]) == 2
    assert len(body["referencias"]) >= 2
    assert all(ref["fuente"] for ref in body["referencias"])
    assert all(ref["es_dato_de_prueba"] is True for ref in body["referencias"])
    assert any("no confirma reservas" in adv.lower() for adv in body["advertencias"])
    assert body["modo_motor"] == "fallback"
    assert body["preferencias_extraidas"]["dias"] == 2
    assert body["preferencias_extraidas"]["presupuesto"] == "moderado"
    assert "naturaleza" in body["preferencias_extraidas"]["intereses"]

    metrics = client.get("/api/v1/metrics").json()
    assert metrics["total_consultas_ia"] >= 1
    assert metrics["porcentaje_ia_respaldada_catalogo"] == 100.0


def test_ai_chat_fallback_when_llm_fails_and_no_pii_sent(client: TestClient) -> None:
    ai_rate_limiter.reset()
    observed_prompts: list[str] = []

    class FailingOrSpyProvider(LLMProvider):
        @property
        def provider_name(self) -> str:
            return "gemini"

        def extract_preferences(self, user_message: str) -> ExtractedPreferences:
            observed_prompts.append(user_message)
            raise LLMProviderError("Simulación de caída de Gemini")

        def compose_itinerary_narrative(
            self,
            user_message: str,
            preferences: ExtractedPreferences,
            recommendation: RecommendationResult,
        ) -> str:
            raise LLMProviderError("Simulación de caída de Gemini")

    app.dependency_overrides[get_llm_provider] = lambda: FailingOrSpyProvider()
    try:
        token = _login(client, "visitante@rutasvivas.pe", "DemoUser2026!")
        resp = client.post(
            "/api/v1/ai/chat",
            json={"mensaje": "2 días en Abancay, naturaleza y cultura, presupuesto moderado"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["requiere_aclaracion"] is False
        assert body["modo_motor"] == "fallback"
        assert len(body["itinerario_sugerido"]) == 2
        assert len(observed_prompts) == 1
        assert "visitante@rutasvivas.pe" not in observed_prompts[0]
    finally:
        app.dependency_overrides.pop(get_llm_provider, None)


def test_gemini_provider_never_receives_user_pii() -> None:
    fake = FakeLLMProvider()
    prefs = fake.extract_preferences("2 días en Abancay naturaleza y cultura")
    captured: dict[str, str] = {}

    class SpyGemini(GeminiProvider):
        def _generate(
            self,
            *,
            system_instruction: str,
            user_prompt: str,
            response_mime_type: str | None = None,
        ) -> str:
            captured["system"] = system_instruction
            captured["prompt"] = user_prompt
            return "Propuesta redactada usando solo el catálogo."

    spy = SpyGemini(api_key="fake-key-for-spy")
    rec = RecommendationResult(itinerario_sugerido=[], referencias=[], advertencias=["Referencial"])
    result = spy.compose_itinerary_narrative("2 días en Abancay", prefs, rec)
    assert "catálogo" in result
    assert "@" not in captured["prompt"]
    assert "NUNCA inventes" in captured["system"]


def test_ai_chat_rate_limit(client: TestClient) -> None:
    ai_rate_limiter.reset()
    token = _login(client, "visitante@rutasvivas.pe", "DemoUser2026!")
    limit = get_settings().ai_rate_limit_per_minute

    for _ in range(limit):
        ok = client.post(
            "/api/v1/ai/chat",
            json={"mensaje": "2 días en Abancay naturaleza"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert ok.status_code == 200

    blocked = client.post(
        "/api/v1/ai/chat",
        json={"mensaje": "2 días en Abancay naturaleza"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMIT_EXCEEDED"
    ai_rate_limiter.reset()


def _register_fresh_user(client: TestClient, email: str) -> str:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "nombre_completo": "Viajero Prueba",
            "email": email,
            "password": "DemoUser2026!",
            "rol": "visitante",
        },
    )
    assert resp.status_code == 201
    return str(resp.json()["access_token"])


def test_ai_chat_multiturn_merges_previous_preferences(client: TestClient) -> None:
    ai_rate_limiter.reset()
    token = _register_fresh_user(client, "multiturn-client@rutasvivas.pe")

    turn1 = client.post(
        "/api/v1/ai/chat",
        json={"mensaje": "llegare a apurimac por 5 dias, estare por abancay y andahuaylas"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert turn1.status_code == 200
    body1 = turn1.json()
    assert body1["requiere_aclaracion"] is True
    assert body1["preferencias_extraidas"]["dias"] == 5
    assert body1["preferencias_extraidas"]["zona"] is None
    assert "5 día(s)" in body1["mensaje"]

    turn2 = client.post(
        "/api/v1/ai/chat",
        json={
            "mensaje": "naturaleza, presupuesto moderado",
            "preferencias_previas": body1["preferencias_extraidas"],
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert turn2.status_code == 200
    body2 = turn2.json()
    assert body2["requiere_aclaracion"] is False
    assert len(body2["itinerario_sugerido"]) == 5
    assert body2["preferencias_extraidas"]["dias"] == 5
    assert body2["preferencias_extraidas"]["presupuesto"] == "moderado"
    assert "naturaleza" in body2["preferencias_extraidas"]["intereses"]
    ai_rate_limiter.reset()


def test_ai_chat_server_side_multiturn_memory_without_client_context(client: TestClient) -> None:
    ai_rate_limiter.reset()
    token = _register_fresh_user(client, "multiturn-server@rutasvivas.pe")

    turn1 = client.post(
        "/api/v1/ai/chat",
        json={"mensaje": "estare en abancay y andahuaylas por 2 dias"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert turn1.status_code == 200
    body1 = turn1.json()
    assert body1["requiere_aclaracion"] is True
    assert body1["preferencias_extraidas"]["dias"] == 2

    # Turno 2 SIN preferencias_previas: el servidor debe recuperar la última aclaración en BD
    turn2 = client.post(
        "/api/v1/ai/chat",
        json={"mensaje": "naturaleza, presupuesto bajo"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert turn2.status_code == 200
    body2 = turn2.json()
    assert body2["requiere_aclaracion"] is False
    assert len(body2["itinerario_sugerido"]) == 2
    assert body2["preferencias_extraidas"]["dias"] == 2
    assert body2["preferencias_extraidas"]["presupuesto"] == "bajo"
    assert "naturaleza" in body2["preferencias_extraidas"]["intereses"]
    ai_rate_limiter.reset()
