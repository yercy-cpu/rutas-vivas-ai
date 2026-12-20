import json
import logging

import httpx

from app.integrations.llm_provider import LLMProvider, LLMProviderError
from app.schemas.assistant import ExtractedPreferences
from app.schemas.recommendation import RecommendationResult

logger = logging.getLogger(__name__)

EXTRACTION_SYSTEM_PROMPT = """Eres un extractor estricto de preferencias de viaje para Apurímac, Perú.
Devuelve ÚNICAMENTE un objeto JSON válido con exactamente estas claves:
{
  "dias": int | null,
  "tipo_grupo": string | null,
  "presupuesto": "bajo" | "moderado" | "alto" | null,
  "intereses": list[string],
  "zona": string | null
}
Reglas:
- Si el usuario no menciona días, usa null (NO inventes).
- Si dice "fin de semana", usa 2.
- Si no menciona presupuesto, usa null.
- Normaliza intereses a términos simples en español (naturaleza, cultura, arqueologia, termal, aventura, gastronomia).
- No agregues texto fuera del JSON."""

NARRATIVE_SYSTEM_PROMPT = """Eres RUTAS AI, asistente turístico orientativo de Apurímac, Perú.
Reglas INNEGOCIABLES:
1. Usa EXCLUSIVAMENTE los destinos, servicios, precios referenciales, horarios y tiempos de traslado incluidos en el JSON de catálogo provisto.
2. NUNCA inventes tarifas, horarios, disponibilidad ni tiempos de traslado que no aparezcan en el JSON.
3. NUNCA confirmes reservas ni pagos; aclara siempre que las tarifas son referenciales y se confirman con el prestador.
4. Si un traslado está marcado como estimación, menciónalo como estimación.
5. Responde en español claro, cercano y conciso (máximo 180 palabras)."""


class GeminiProvider(LLMProvider):
    """Cliente REST de Gemini API consumido exclusivamente desde el backend."""

    BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"

    def __init__(self, api_key: str, model: str = "gemini-3.5-flash-lite") -> None:
        self.api_key = api_key
        self.model = model

    @property
    def provider_name(self) -> str:
        return "gemini"

    def extract_preferences(self, user_message: str) -> ExtractedPreferences:
        raw_text = self._generate(
            system_instruction=EXTRACTION_SYSTEM_PROMPT,
            user_prompt=f"Mensaje del viajero:\n{user_message}",
            response_mime_type="application/json",
        )
        try:
            parsed = json.loads(raw_text)
            return ExtractedPreferences.model_validate(parsed)
        except Exception as exc:
            logger.warning("Respuesta JSON inválida en extracción Gemini: %s", exc)
            raise LLMProviderError("No se pudieron interpretar las preferencias desde Gemini.") from exc

    def compose_itinerary_narrative(
        self,
        user_message: str,
        preferences: ExtractedPreferences,
        recommendation: RecommendationResult,
    ) -> str:
        # Solo se envía el contexto no personal del catálogo recuperado por el backend.
        grounded_payload = {
            "preferencias": preferences.model_dump(),
            "itinerario_catalogo": [
                {
                    "dia": day.dia,
                    "actividades": [
                        {
                            "bloque": act.bloque_horario,
                            "nombre": act.nombre,
                            "tipo": act.tipo,
                            "distrito": act.distrito,
                            "precio_referencial": act.precio_referencial,
                            "horario_referencial": act.horario_referencial,
                            "tiempo_traslado": act.tiempo_traslado,
                            "motivo": act.motivo_recomendacion,
                        }
                        for act in day.actividades
                    ],
                }
                for day in recommendation.itinerario_sugerido
            ],
            "advertencias": recommendation.advertencias,
        }
        prompt = (
            f"Consulta del viajero: {user_message}\n\n"
            f"Datos verificados del catálogo (ÚNICA fuente permitida):\n"
            f"{json.dumps(grounded_payload, ensure_ascii=False)}"
        )
        text = self._generate(
            system_instruction=NARRATIVE_SYSTEM_PROMPT,
            user_prompt=prompt,
        )
        if not text.strip():
            raise LLMProviderError("Gemini devolvió una respuesta vacía.")
        return text.strip()

    def _generate(
        self,
        *,
        system_instruction: str,
        user_prompt: str,
        response_mime_type: str | None = None,
    ) -> str:
        if not self.api_key:
            raise LLMProviderError("GEMINI_API_KEY no configurada.")

        url = f"{self.BASE_URL}/{self.model}:generateContent"
        generation_config: dict[str, object] = {"temperature": 0.2}
        if response_mime_type:
            generation_config["responseMimeType"] = response_mime_type

        body = {
            "system_instruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": generation_config,
        }
        try:
            with httpx.Client(timeout=15.0) as client:
                response = client.post(
                    url,
                    headers={"x-goog-api-key": self.api_key},
                    json=body,
                )
                response.raise_for_status()
                data = response.json()
            candidates = data.get("candidates") or []
            parts = candidates[0]["content"]["parts"]
            return str(parts[0]["text"])
        except httpx.HTTPStatusError as exc:
            logger.warning("Gemini API respondió con HTTP %s", exc.response.status_code)
            raise LLMProviderError("Fallo de comunicación con Gemini API.") from exc
        except Exception as exc:
            logger.warning("Fallo al invocar Gemini API (%s)", type(exc).__name__)
            raise LLMProviderError("Fallo de comunicación con Gemini API.") from exc
