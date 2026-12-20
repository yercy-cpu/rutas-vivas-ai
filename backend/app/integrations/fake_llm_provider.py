import re
import unicodedata

from app.integrations.llm_provider import LLMProvider
from app.schemas.assistant import ExtractedPreferences
from app.schemas.recommendation import RecommendationResult


def _norm(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


class FakeLLMProvider(LLMProvider):
    """Proveedor determinista offline para tests y fallback seguro sin API key."""

    @property
    def provider_name(self) -> str:
        return "fallback"

    def extract_preferences(self, user_message: str) -> ExtractedPreferences:
        norm = _norm(user_message)

        dias: int | None = None
        day_match = re.search(r"\b(\d{1,2})\s*(?:dias?|d)\b", norm)
        if day_match:
            parsed = int(day_match.group(1))
            if 1 <= parsed <= 14:
                dias = parsed
        elif "fin de semana" in norm or "weekend" in norm:
            dias = 2
        elif "un dia" in norm or "1 dia" in norm or "full day" in norm:
            dias = 1

        presupuesto: str | None = None
        if any(k in norm for k in ("bajo", "economico", "barato", "mochilero")):
            presupuesto = "bajo"
        elif any(k in norm for k in ("alto", "lujo", "premium")):
            presupuesto = "alto"
        elif any(k in norm for k in ("moderado", "medio", "intermedio", "normal")):
            presupuesto = "moderado"

        tipo_grupo: str | None = None
        if any(k in norm for k in ("familia", "ninos", "hijos")):
            tipo_grupo = "familia"
        elif any(k in norm for k in ("pareja", "novios", "esposos")):
            tipo_grupo = "pareja"
        elif any(k in norm for k in ("amigos", "grupo")):
            tipo_grupo = "amigos"
        elif any(k in norm for k in ("solo", "sola")):
            tipo_grupo = "solo"

        interest_keywords = {
            "naturaleza": ("naturaleza", "bosque", "laguna", "catarata", "paisaje", "ecoturismo"),
            "cultura": ("cultura", "historia", "tradicion", "patrimonio"),
            "arqueologia": ("arqueologia", "ruinas", "inca", "chanka", "saywite", "sondor", "choquequirao"),
            "termal": ("termal", "termales", "banos", "relax", "aguas calientes"),
            "aventura": ("aventura", "trekking", "caminata", "canon", "mirador"),
            "gastronomia": ("gastronomia", "comida", "comer", "platos", "anis", "trucha"),
        }
        intereses: list[str] = [
            key
            for key, terms in interest_keywords.items()
            if any(term in norm for term in terms)
        ]

        zones = (
            ("Abancay", ("abancay", "tamburco", "pachachaca", "ampay")),
            ("Andahuaylas", ("andahuaylas", "pacucha", "sondor", "pampachiri")),
            ("Curahuasi", ("curahuasi", "saywite", "cconoc")),
            ("San Pedro de Cachora", ("cachora", "choquequirao", "capuliyoc")),
            ("Chalhuanca", ("chalhuanca", "aymaraes", "pincahuacho")),
        )
        matched_zones = [label for label, keys in zones if any(k in norm for k in keys)]
        zona: str | None = matched_zones[0] if len(matched_zones) == 1 else None

        return ExtractedPreferences(
            dias=dias,
            tipo_grupo=tipo_grupo,
            presupuesto=presupuesto,  # type: ignore[arg-type]
            intereses=intereses,
            zona=zona,
        )

    def compose_itinerary_narrative(
        self,
        user_message: str,
        preferences: ExtractedPreferences,
        recommendation: RecommendationResult,
    ) -> str:
        if not recommendation.itinerario_sugerido:
            return (
                "No encontré coincidencias publicadas en el catálogo actual de Apurímac para "
                "armar un itinerario completo. Te recomiendo explorar el catálogo o ampliar la zona."
            )

        zona_txt = f" en la zona de {preferences.zona}" if preferences.zona else " en Apurímac"
        pres_txt = preferences.presupuesto or "moderado"
        intereses_txt = ", ".join(preferences.intereses) if preferences.intereses else "tu viaje"

        lines = [
            f"Aquí tienes una propuesta referencial de {len(recommendation.itinerario_sugerido)} día(s){zona_txt} "
            f"(presupuesto {pres_txt}, enfoque en {intereses_txt}), armada únicamente con registros reales del catálogo:"
        ]
        for day in recommendation.itinerario_sugerido:
            act_names = ", ".join(act.nombre for act in day.actividades)
            lines.append(f"• Día {day.dia}: {act_names}.")
        lines.append(
            "Recuerda que los precios son referenciales, los traslados marcados como 'estimación' pueden variar "
            "y Rutas Vivas AI no confirma reservas ni procesa pagos."
        )
        return "\n".join(lines)
