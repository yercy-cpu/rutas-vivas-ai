# ADR-0004: Usar Gemini 2.5 Flash solo para extracción/redacción con motor determinista y fallback offline

Estado: propuesta   Autor: <nombre del integrante>   Fecha: 2026-12-20

## Contexto
En turismo regional (Apurímac), el mayor riesgo de usar un LLM directamente como chatbot es la **alucinación**: inventar tarifas, horarios, tiempos de traslado o prometer reservas inexistentes. Además debemos proteger datos personales (no enviar PII a terceros), controlar costos de API en un MVP estudiantil y evitar caídas en vivo si la API externa falla o agota su cuota.

Por requisito **R4** del curso AIS86, esta decisión debe justificarse con **al menos 20 casos de prueba** midiendo aciertos, latencia y costo, comparando contra una alternativa sin IA o con otro modelo.

## Opciones consideradas (al menos 2)
| Opción | A favor | En contra |
| :--- | :--- | :--- |
| **Enfoque híbrido: `GeminiProvider` (`gemini-2.5-flash`) + `RecommendationEngine` determinista + `FakeLLMProvider` (fallback)** | Comprende lenguaje natural libre en español, pero la selección de destinos/servicios/precios/horarios es 100% determinista desde PostgreSQL. Cero riesgo de confirmar reservas ni inventar registros, cero PII al LLM y resiliencia total si falla la API. | Requiere mantener dos pasos (extracción JSON + redacción) y un prompt estricto; en modo fallback basado en regex pierde flexibilidad ante redacciones muy ambiguas. |
| **Solo reglas / sin IA (`RecommendationEngine` + `FakeLLMProvider`)** | Costo US$ 0, latencia de pocos milisegundos, 100% reproducible y sin dependencia de internet ni claves externas. | Rígido frente a consultas abiertas, errores tipográficos o preferencias expresadas de forma coloquial. |
| **LLM directo con prompt libre (sin motor determinista)** | Una sola llamada a la API y respuestas muy fluidas. | Alto riesgo de alucinaciones en precios/horarios/traslados de Apurímac y menor trazabilidad frente al catálogo real. |

## Decisión
**Incluimos IA (`gemini-2.5-flash` vía REST API) únicamente en dos funciones** de `/api/v1/ai/chat`:
1. Extraer preferencias del mensaje del viajero en JSON validado por Pydantic (`dias`, `tipo_grupo`, `presupuesto`, `intereses`, `zona`).
2. Redactar la respuesta narrativa usando exclusivamente el JSON recuperado de PostgreSQL.

**Descartamos la IA** en: autenticación, permisos, filtrado/scoring del catálogo, cálculo de tarifas, persistencia en BD, reservas y pagos (esos pasos son 100% deterministas en backend). Si faltan datos críticos (`dias` o `intereses`), se pide aclaración sin inventar. Si `GEMINI_API_KEY` está vacía o falla Gemini, `AssistantService` activa automáticamente `FakeLLMProvider` (fallback determinista).

**¿Qué hacemos cuando se equivoca?**
- Si devuelve JSON inválido en extracción → `LLMProviderError` → fallback automático a `FakeLLMProvider`.
- Si devuelve texto vacío o falla por red/cuota → fallback determinista sin caída para el usuario.
- Toda respuesta adjunta referencias clickeables al catálogo real (`fuente`, `es_dato_de_prueba`), marca traslados como `"estimación"` y recuerda que no confirma reservas ni pagos.
- Cada interacción se audita en la tabla `conversaciones` (`respaldada_por_catalogo`, `uso_fallback`) y se expone en `GET /api/v1/metrics`.

## Consecuencias
+ Alta confiabilidad: los datos de catálogo no pueden ser alterados ni inventados por el modelo.
+ Privacidad por diseño: solo el texto de la consulta y el resumen no personal del catálogo salen hacia Gemini.
+ Continuidad garantizada en vivo incluso sin API key o con caída de red.
− Latencia adicional cuando Gemini está activo (llamadas HTTP externas con timeout de 15 s) frente al modo determinista local.
− Requiere completar una evaluación empírica real de 20+ casos contra `gemini-2.5-flash` en vivo.

## Evidencia
- Implementación: [gemini_provider.py](../../backend/app/integrations/gemini_provider.py), [fake_llm_provider.py](../../backend/app/integrations/fake_llm_provider.py), [recommendation_engine.py](../../backend/app/services/recommendation_engine.py) y [assistant_service.py](../../backend/app/services/assistant_service.py).
- Tests actuales (con provider simulado/fallback): [test_ai_assistant.py](../../backend/tests/test_ai_assistant.py) y [test_recommendation_engine.py](../../backend/tests/test_recommendation_engine.py) — pasan en `pytest`.
- **Pendiente obligatorio para R4 (completar con mediciones reales antes de pasar a `aceptada`):**

| Alternativa evaluada | Casos probados | Aciertos en extracción/ruta | Latencia promedio (ms) | Costo estimado (USD / 1000 consultas) |
| :--- | :---: | :---: | :---: | :---: |
| **Sin IA (`FakeLLMProvider` + `RecommendationEngine`)** | *<mín. 20>* | *<medir>* | *<medir>* | $0.00 |
| **Con IA (`gemini-2.5-flash` + `RecommendationEngine`)** | *<mín. 20>* | *<medir>* | *<medir>* | *<medir según tokens>* |
