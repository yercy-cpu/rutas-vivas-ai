import re
import unicodedata
import uuid
from dataclasses import dataclass
from decimal import Decimal

from app.models.destination import Destino
from app.models.service import Servicio
from app.schemas.recommendation import (
    CatalogReferenceOut,
    RecommendationInput,
    RecommendationResult,
    SuggestedActivityOut,
    SuggestedDayOut,
)


def _normalize_text(value: str) -> str:
    """Normaliza tildes y mayúsculas para comparación determinista en español."""
    nfkd = unicodedata.normalize("NFKD", value.strip().lower())
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


INTEREST_SYNONYMS: dict[str, set[str]] = {
    "naturaleza": {"naturaleza", "bosque", "laguna", "catarata", "ecoturismo", "trekking", "paisaje"},
    "cultura": {"cultura", "historia", "tradicion", "patrimonio", "artesania", "ciudad"},
    "arqueologia": {"arqueologia", "inca", "chanka", "ruinas", "monolito", "cultura", "historia"},
    "termal": {"termal", "termales", "banos", "relax", "descanso"},
    "aventura": {"aventura", "trekking", "caminata", "canon", "mirador", "deporte"},
    "gastronomia": {"gastronomia", "comida", "culinaria", "cocina", "sabores", "trucha"},
}

BUDGET_RANK: dict[str, int] = {"bajo": 1, "moderado": 2, "alto": 3}


@dataclass
class _ScoredDestination:
    destino: Destino
    score: float
    reasons: list[str]


class RecommendationEngine:
    """Motor 100% determinista de filtrado, scoring y armado de itinerarios sobre catálogo real."""

    BASE_WARNINGS: tuple[str, ...] = (
        "Todos los precios son referenciales y deben confirmarse directamente con el prestador o administración.",
        "Los tiempos de traslado marcados como 'estimación' pueden variar según clima o estado de la vía.",
        "Rutas Vivas AI orienta tu viaje, pero no confirma reservas ni procesa pagos en línea.",
    )

    def build_itinerary(
        self,
        preferences: RecommendationInput,
        destinos: list[Destino],
        servicios: list[Servicio],
        rating_stats: dict[uuid.UUID, tuple[float | None, int]] | None = None,
    ) -> RecommendationResult:
        """Filtra, puntúa y organiza destinos y servicios reales en un itinerario por días."""
        stats = rating_stats or {}
        if not destinos:
            return RecommendationResult(
                itinerario_sugerido=[],
                referencias=[],
                advertencias=[
                    *self.BASE_WARNINGS,
                    "No se encontraron destinos publicados en el catálogo para generar una propuesta.",
                ],
                respaldado_por_catalogo=False,
            )

        services_by_dest: dict[uuid.UUID, list[Servicio]] = {}
        services_by_district: dict[str, list[Servicio]] = {}
        for srv in servicios:
            if not srv.publicado:
                continue
            if srv.destino_id is not None:
                services_by_dest.setdefault(srv.destino_id, []).append(srv)
            services_by_district.setdefault(_normalize_text(srv.distrito), []).append(srv)

        scored = self._score_destinations(preferences, destinos, services_by_dest, stats)
        selected_dests = self._select_diverse_destinations(scored, preferences.dias)

        days_plan: list[SuggestedDayOut] = []
        references_map: dict[tuple[str, uuid.UUID], CatalogReferenceOut] = {}
        used_service_ids: set[uuid.UUID] = set()
        missing_data_detected = False

        cursor = 0
        for day_num in range(1, preferences.dias + 1):
            day_activities: list[SuggestedActivityOut] = []
            day_dests: list[_ScoredDestination] = []

            for slot_idx, block in enumerate(("manana", "tarde"), start=1):
                if cursor >= len(selected_dests):
                    break
                item = selected_dests[cursor]
                cursor += 1
                day_dests.append(item)
                d = item.destino

                if not d.horario_referencial or not d.disponibilidad_referencial:
                    missing_data_detected = True

                day_activities.append(
                    self._destination_to_activity(
                        orden=slot_idx,
                        bloque=block,
                        scored=item,
                    )
                )
                references_map[("destino", d.id)] = CatalogReferenceOut(
                    id=d.id,
                    tipo="destino",
                    nombre=d.nombre,
                    fuente=d.fuente,
                    es_dato_de_prueba=d.es_dato_de_prueba,
                )

            # Complementar el día con un servicio local real relacionado (guía/restaurante/hospedaje)
            if day_dests:
                complementary = self._pick_complementary_service(
                    day_dests=day_dests,
                    services_by_dest=services_by_dest,
                    services_by_district=services_by_district,
                    used_service_ids=used_service_ids,
                    stats=stats,
                )
                if complementary is not None:
                    used_service_ids.add(complementary.id)
                    if not complementary.horario_referencial or not complementary.disponibilidad_referencial:
                        missing_data_detected = True
                    day_activities.append(
                        self._service_to_activity(
                            orden=len(day_activities) + 1,
                            bloque="noche" if complementary.categoria == "hospedaje" else "tarde",
                            servicio=complementary,
                            related_dest_name=day_dests[0].destino.nombre,
                        )
                    )
                    references_map[("servicio", complementary.id)] = CatalogReferenceOut(
                        id=complementary.id,
                        tipo="servicio",
                        nombre=complementary.nombre,
                        fuente=complementary.fuente,
                        es_dato_de_prueba=complementary.es_dato_de_prueba,
                    )

            if day_activities:
                summary_names = " · ".join(
                    act.nombre for act in day_activities[:2]
                )
                days_plan.append(
                    SuggestedDayOut(
                        dia=day_num,
                        resumen_dia=f"Jornada {day_num}: {summary_names}",
                        actividades=day_activities,
                    )
                )

        warnings = list(self.BASE_WARNINGS)
        if missing_data_detected:
            warnings.append(
                "Algunos registros no cuentan con horario o disponibilidad exacta; confirma directamente antes de tu visita."
            )

        return RecommendationResult(
            itinerario_sugerido=days_plan,
            referencias=list(references_map.values()),
            advertencias=warnings,
            respaldado_por_catalogo=len(references_map) > 0,
        )

    def _score_destinations(
        self,
        preferences: RecommendationInput,
        destinos: list[Destino],
        services_by_dest: dict[uuid.UUID, list[Servicio]],
        stats: dict[uuid.UUID, tuple[float | None, int]],
    ) -> list[_ScoredDestination]:
        norm_interests = self._expand_interests(preferences.intereses)
        norm_zone = _normalize_text(preferences.zona) if preferences.zona else ""
        norm_group = _normalize_text(preferences.tipo_grupo) if preferences.tipo_grupo else ""
        target_budget = BUDGET_RANK.get(preferences.presupuesto, 2)

        scored_list: list[_ScoredDestination] = []
        for dest in destinos:
            if not dest.publicado:
                continue

            score = 10.0
            reasons: list[str] = []

            # 1. Afinidad por zona (provincia o distrito; soporta múltiples zonas como "Abancay y Andahuaylas")
            dest_district = _normalize_text(dest.distrito)
            dest_province = _normalize_text(dest.provincia)
            if norm_zone:
                zone_tokens = [
                    token.strip()
                    for token in re.split(r"\s*(?:,|/|\by\b)\s*", norm_zone)
                    if token.strip()
                ]
                if any(
                    token in dest_district or token in dest_province
                    for token in zone_tokens
                ):
                    score += 35.0
                    reasons.append(f"ubicado en la zona de {dest.provincia} ({dest.distrito})")
                else:
                    score -= 10.0

            # 2. Afinidad por intereses (categoría + etiquetas)
            dest_cat = _normalize_text(dest.categoria)
            dest_tags = {_normalize_text(tag) for tag in (dest.etiquetas or [])}
            matched_interests: list[str] = []
            for raw_interest in preferences.intereses:
                norm_i = _normalize_text(raw_interest)
                synonyms = INTEREST_SYNONYMS.get(norm_i, {norm_i})
                if dest_cat in synonyms or bool(dest_tags & synonyms):
                    score += 24.0
                    matched_interests.append(raw_interest.strip().lower())

            if not matched_interests and norm_interests and (dest_cat in norm_interests or bool(dest_tags & norm_interests)):
                score += 18.0
                matched_interests.append(dest.categoria)

            if matched_interests:
                reasons.append(f"coincide con tu interés en {', '.join(matched_interests)}")

            # 3. Compatibilidad de presupuesto
            dest_budget = BUDGET_RANK.get(dest.nivel_presupuesto, 2)
            if dest_budget == target_budget:
                score += 16.0
                reasons.append(f"se ajusta al presupuesto {preferences.presupuesto}")
            elif dest_budget < target_budget:
                score += 12.0
                reasons.append("tarifa referencial accesible dentro de tu presupuesto")
            else:
                score -= 18.0

            # 4. Duración viable para viajes cortos
            if preferences.dias <= 2 and dest.duracion_sugerida_horas > 8:
                score -= 22.0
            elif dest.duracion_sugerida_horas <= 4:
                score += 8.0

            # 5. Afinidad por tipo de grupo
            if norm_group and norm_group in dest_tags:
                score += 8.0
                reasons.append(f"recomendado para viaje en {preferences.tipo_grupo}")

            # 6. Valoración de servicios locales asociados
            linked_services = services_by_dest.get(dest.id, [])
            ratings = [stats[s.id][0] for s in linked_services if s.id in stats and stats[s.id][0] is not None]
            if ratings:
                avg_rating = sum(ratings) / len(ratings)
                score += avg_rating * 2.5
                reasons.append(f"cuenta con servicios locales valorados ({avg_rating:.1f}/5)")

            if not reasons:
                reasons.append(f"atractivo destacado de {dest.provincia} en categoría {dest.categoria}")

            scored_list.append(_ScoredDestination(destino=dest, score=round(score, 2), reasons=reasons))

        scored_list.sort(key=lambda x: (-x.score, x.destino.nombre))
        return scored_list

    @staticmethod
    def _expand_interests(intereses: list[str]) -> set[str]:
        expanded: set[str] = set()
        for item in intereses:
            norm = _normalize_text(item)
            expanded.add(norm)
            expanded.update(INTEREST_SYNONYMS.get(norm, set()))
        return expanded

    @staticmethod
    def _select_diverse_destinations(
        scored: list[_ScoredDestination],
        dias: int,
    ) -> list[_ScoredDestination]:
        max_dests = min(len(scored), dias * 2)
        if max_dests == 0:
            return []

        chosen: list[_ScoredDestination] = []
        used_categories: dict[str, int] = {}

        # Primera pasada: priorizar puntaje balanceando variedad de categorías
        for candidate in scored:
            if len(chosen) >= max_dests:
                break
            cat = candidate.destino.categoria
            if used_categories.get(cat, 0) < max(1, dias):
                chosen.append(candidate)
                used_categories[cat] = used_categories.get(cat, 0) + 1

        # Segunda pasada si aún faltan cupos para completar los días
        chosen_ids = {c.destino.id for c in chosen}
        for candidate in scored:
            if len(chosen) >= max_dests:
                break
            if candidate.destino.id not in chosen_ids:
                chosen.append(candidate)
                chosen_ids.add(candidate.destino.id)

        return chosen

    @staticmethod
    def _pick_complementary_service(
        *,
        day_dests: list[_ScoredDestination],
        services_by_dest: dict[uuid.UUID, list[Servicio]],
        services_by_district: dict[str, list[Servicio]],
        used_service_ids: set[uuid.UUID],
        stats: dict[uuid.UUID, tuple[float | None, int]],
    ) -> Servicio | None:
        candidates: list[Servicio] = []
        for item in day_dests:
            candidates.extend(services_by_dest.get(item.destino.id, []))
        if not candidates:
            for item in day_dests:
                candidates.extend(services_by_district.get(_normalize_text(item.destino.distrito), []))

        available = [srv for srv in candidates if srv.id not in used_service_ids]
        if not available:
            return None

        available.sort(
            key=lambda s: (
                -(stats.get(s.id, (None, 0))[0] or 4.0),
                s.precio_referencial if s.precio_referencial is not None else Decimal("9999"),
                s.nombre,
            )
        )
        return available[0]

    @staticmethod
    def _destination_to_activity(
        *,
        orden: int,
        bloque: str,
        scored: _ScoredDestination,
    ) -> SuggestedActivityOut:
        d = scored.destino
        if d.precio_referencial_min is not None and d.precio_referencial_max is not None:
            price_text = f"S/ {d.precio_referencial_min:.0f} - S/ {d.precio_referencial_max:.0f} (referencial)"
            estimated_cost = (d.precio_referencial_min + d.precio_referencial_max) / Decimal("2")
        else:
            price_text = "Tarifa no registrada; consultar en sede (referencial)"
            estimated_cost = None

        horario = d.horario_referencial or "Horario no registrado; confirmar antes de viajar"
        if d.tiempo_traslado_desde_abancay:
            traslado = (
                f"{d.tiempo_traslado_desde_abancay} (estimación)"
                if d.traslado_es_estimacion and "estimaci" not in d.tiempo_traslado_desde_abancay.lower()
                else d.tiempo_traslado_desde_abancay
            )
        else:
            traslado = "Tiempo de traslado no registrado (estimación: confirmar en ruta)"

        motivo = f"Seleccionado porque está {'; '.join(scored.reasons[:3])}."
        return SuggestedActivityOut(
            orden=orden,
            bloque_horario=bloque,  # type: ignore[arg-type]
            destino_id=d.id,
            servicio_id=None,
            nombre=d.nombre,
            tipo="destino",
            distrito=d.distrito,
            categoria=d.categoria,
            motivo_recomendacion=motivo,
            precio_referencial=price_text,
            costo_referencial_estimado=estimated_cost,
            horario_referencial=horario,
            tiempo_traslado=traslado,
            traslado_es_estimacion=True if not d.tiempo_traslado_desde_abancay else d.traslado_es_estimacion,
            notas_practicas=list(d.recomendaciones_practicas or []),
            es_dato_de_prueba=d.es_dato_de_prueba,
        )

    @staticmethod
    def _service_to_activity(
        *,
        orden: int,
        bloque: str,
        servicio: Servicio,
        related_dest_name: str,
    ) -> SuggestedActivityOut:
        if servicio.precio_referencial is not None:
            price_text = f"S/ {servicio.precio_referencial:.0f} {servicio.unidad_precio} (referencial)"
            estimated_cost = servicio.precio_referencial
        else:
            price_text = "Precio referencial por confirmar con el prestador"
            estimated_cost = None

        horario = servicio.horario_referencial or "Horario sujeto a coordinación con el prestador"
        return SuggestedActivityOut(
            orden=orden,
            bloque_horario=bloque,  # type: ignore[arg-type]
            destino_id=servicio.destino_id,
            servicio_id=servicio.id,
            nombre=servicio.nombre,
            tipo="servicio",
            distrito=servicio.distrito,
            categoria=servicio.categoria,
            motivo_recomendacion=(
                f"Servicio local ({servicio.categoria}) en {servicio.distrito} complementario a tu visita a {related_dest_name}."
            ),
            precio_referencial=price_text,
            costo_referencial_estimado=estimated_cost,
            horario_referencial=horario,
            tiempo_traslado="Coordinar punto de encuentro con el prestador (estimación)",
            traslado_es_estimacion=True,
            notas_practicas=[
                f"Ofrecido por {servicio.prestador.nombre_comercial}. Confirmar disponibilidad previa."
            ],
            es_dato_de_prueba=servicio.es_dato_de_prueba,
        )
