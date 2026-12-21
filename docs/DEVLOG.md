# DEVLOG — RUTAS VIVAS AI

> Historia técnica real del proyecto, documentada desde el diseño inicial hasta la verificación final (AIS86 Arquitectura de Software · UNAMBA · 2026-II · SLAY HACKS 2026).

---

## A. Ficha

### Problema y para quién
- **Problema:** La oferta turística de Apurímac (Abancay, Tamburco, Curahuasi, Cachora, Pacucha, Andahuaylas, Pampachiri y Chalhuanca) está dispersa en redes sociales y sitios desactualizados. Los viajeros no distinguen precios reales, horarios ni tiempos de traslado, y los chatbots genéricos suelen inventar datos. Además, los pequeños prestadores locales (guías, hospedajes, cocinas típicas) tienen poca visibilidad digital y necesitan control sobre si publican o no su teléfono y dirección.
- **Para quién:**
  1. **Viajeros** (locales, nacionales o extranjeros) que desean armar un itinerario realista por días.
  2. **Prestadores locales** de Apurímac que desean publicar sus servicios con tarifas referenciales y consentimiento explícito.
  3. **Administradores** encargados de revisar reportes ciudadanos y moderación de opiniones.
- **Evidencia del problema:** Necesidad regional observable en Abancay y Andahuaylas (destinos como Santuario Nacional de Ampay, Saywite, Laguna de Pacucha, Sóndor y Pampachiri carecen de un catálogo unificado con trazabilidad). *(Puedes añadir aquí una cita, entrevista o captura local si cuentas con ella.)*

### Hackatón elegida y por qué
- **Hackatón:** **SLAY HACKS 2026** (`slayy-hacks.devpost.com`, exclusiva para estudiantes).
- **Por qué:** Tema libre con IA para resolver un problema real; permite abordar una necesidad concreta de Apurímac y valora explícitamente la **ejecución técnica (30%)** y el **uso responsable de la IA**.
- **Criterios de evaluación:**
  - Innovación y creatividad (**30%**) → IA híbrida anti-alucinaciones (`Gemini` + `RecommendationEngine` + `FakeLLMProvider`).
  - Ejecución técnica y complejidad (**30%**) → Arquitectura Clean N-capas, PostgreSQL + Alembic, seguridad JWT/Argon2id y Docker.
  - Diseño y experiencia de usuario (**20%**) → Paleta andina moderna, mobile-first, badges de transparencia y accesibilidad.
  - Presentación e impacto (**20%**) → Demo E2E reproducible y métricas reales en `/api/v1/metrics`.

### 3 Escenarios de calidad
1. **Confiabilidad de IA:** Ante cualquier consulta válida al asistente (ej. *2 días en Abancay, moderado, naturaleza y cultura*), el 100% de los destinos y precios salen del catálogo real en PostgreSQL; si la API de Gemini falla o no hay clave, el sistema responde con fallback determinista sin caerse.
2. **Privacidad y propiedad:** Ningún usuario puede editar servicios ajenos ni leer itinerarios de terceros (`403 Forbidden`), y el contacto de un prestador permanece oculto (`null`) si no otorgó consentimiento explícito.
3. **Usabilidad y responsividad:** En computadora (`1440×900`) y celular (`390×844`), el viajero puede explorar, filtrar y guardar rutas sin desbordamiento horizontal, con imágenes WebP ligeras y cero errores en consola.

---

## B. Bitácora

### 2026-11-29 · `<tu nombre>` — Fase 0: Planificación y arquitectura
- **Intentamos:** Definir la arquitectura N-capas, el diagrama ER (9 tablas), los contratos JSON de `/api/v1` y la estructura de carpetas antes de escribir código.
- **Salió mal:** Al principio había riesgo de acoplar directamente la IA a la base de datos o mezclar lógica de negocio en routers FastAPI.
- **Decidimos:** Separar estrictamente `api/v1/` → `schemas/` → `services/` → `repositories/` → `models/`, más `integrations/` para aislar `LLMProvider`. → [ADR-0001](adr/ADR-0001-estilo-arquitectonico.md) y [ADR-0002](adr/ADR-0002-datos.md)
- **Evidencia:** Plan de arquitectura en [docs/architecture.md](architecture.md) y contratos en [docs/api.md](api.md).

### 2026-11-30 · `<tu nombre>` — Fase 1: Docker, PostgreSQL, Alembic y Seed
- **Intentamos:** Levantar `db` y `backend` con `docker compose up -d --build`, generar la migración inicial (`206fd41eaff1`) y ejecutar `seed.py` dos veces.
- **Salió mal:**
  1. El build de Docker falló en `COPY tests ./tests` porque `backend/tests/` aún no existía.
  2. El backend se reiniciaba al iniciar porque `pydantic-settings` intentaba parsear `CORS_ORIGINS` como JSON en lugar de lista separada por comas (`SettingsError`).
  3. `ruff` reportó un índice GIN mal definido (`mapped_column` duplicado en `__table_args__`).
- **Decidimos:** Crear `backend/tests/__init__.py`, usar `Annotated[list[str], NoDecode]` en `config.py`, definir el índice GIN con `text("to_tsvector('spanish', ...)")` y montar `pyproject.toml` en el contenedor. → [ADR-0002](adr/ADR-0002-datos.md) y [ADR-0003](adr/ADR-0003-arquitectura-e-infraestructura.md)
- **Evidencia:** Migración `206fd41eaff1_initial_schema.py` aplicada; `seed.py` idempotente en 2 corridas (`usuarios=5, prestadores=3, destinos=16, servicios=12`); `/uploads/seed/santuario-nacional-ampay.webp` responde `200 OK` (`9440` bytes).

### 2026-11-30 · `<tu nombre>` — Fases 2 a 4: Auth JWT, Catálogo, Itinerarios y Favoritos
- **Intentamos:** Implementar autenticación Argon2id + JWT, catálogo de destinos/servicios con filtros y paginación, opiniones/reportes, itinerarios y favoritos.
- **Salió mal:** Al ejecutar `test_get_destination_detail_and_report` buscando `?q=Ampay`, apareció primero *Parque Ecológico Mirador Taraccasa* porque también mencionaba al nevado y se ordenaba solo alfabéticamente.
- **Decidimos:** Priorizar coincidencias en el título (`Destino.nombre.ilike(...)`) antes del orden alfabético en `DestinationRepository.list_destinations`. Además se reforzó el ocultamiento de contacto sin consentimiento (`consentimiento_contacto_publico`) y bloqueo de registro público como `admin` (`422`). → [ADR-0001](adr/ADR-0001-estilo-arquitectonico.md)
- **Evidencia:** `pytest -v` pasando **15/15** pruebas en verde y `ruff check app scripts tests` sin errores.

### 2026-11-30 · `<tu nombre>` — Fases 5 y 6: Motor determinista e Integración IA
- **Intentamos:** Crear `RecommendationEngine` (100% determinista) e integrar `GeminiProvider` + `FakeLLMProvider` en `POST /api/v1/ai/chat` con rate limit por usuario.
- **Salió mal:** No había `GEMINI_API_KEY` configurada en `.env`, por lo que no se pudo ejecutar una prueba real contra los servidores de Google en esta etapa. Además `ruff` marcó orden de importaciones en `router.py` y `test_recommendation_engine.py`.
- **Decidimos:** Mantener `FakeLLMProvider` como fallback automático y verificar `GeminiProvider` con *spy/mock* asegurando cero envío de PII y manejo de errores (`LLMProviderError` → fallback). Queda pendiente la medición real de ≥ 20 casos contra Gemini para completar R4. → [ADR-0004](adr/ADR-0004-componente-de-ia.md)
- **Evidencia:** `pytest -v` pasando **24/24** pruebas en verde (`2.15s`) y `ruff check` en `All checks passed!`.

### 2026-11-30 · `<tu nombre>` — Fases 7 y 8: Frontend React, Linting y Verificación E2E
- **Intentamos:** Construir el frontend completo en React + TypeScript + Tailwind, compilarlo, correr Vitest/ESLint y probar el flujo E2E en navegador (desktop y móvil).
- **Salió mal:**
  1. **Error generado por IA:** `package.json` se generó con `"globals": "^25.14.0"`, una versión inexistente en npm que falló con `ETARGET`.
  2. ESLint lanzó una advertencia en `AuthContext.tsx` por exportar `useAuth` junto al proveedor `AuthProvider`.
  3. **Bug visual detectado en captura real:** en la portada (`1440×900`), las 4 tarjetas de métricas quedaban parcialmente recortadas detrás del banner verde porque faltaba `relative z-10`. Además, el HMR de Vite dentro de Docker en Windows no aplicó el cambio hasta reiniciar el contenedor `frontend`.
- **Decidimos:** Corregir `"globals": "^15.14.0"`, separar `auth-context.ts` de `AuthContext.tsx`, añadir `relative z-10` en `HomePage.tsx` y reiniciar el contenedor para verificar la nueva captura.
- **Evidencia:** `eslint .` (**0 errores, 0 advertencias**), `vitest --run` (**3/3 verde**), `npm run build` OK, 0 errores en consola y capturas en [`screenshots/`](../screenshots/) (`home-desktop.png`, `chat-rutas-ai.png`, `destination-detail.png`, `saved-itinerary.png`, `home-mobile.png`, `explorer-mobile.png`).

### 2026-12-07 y 2026-12-20 · `<tu nombre>` — Publicación en GitHub, ADRs y Presentaciones
- **Intentamos:** Inicializar Git, subir el proyecto a GitHub, redactar los 4 ADR del curso AIS86 y preparar presentaciones explicativas.
- **Salió mal:** `git add .` inicialmente incluyó el archivo temporal `frontend/tsconfig.tsbuildinfo`; además se detectó que `backend/Dockerfile` y `frontend/Dockerfile` requieren ajustes menores (`$PORT`, normalización `postgresql+psycopg://` y `try_files` en Nginx) antes de desplegar en nube/AWS.
- **Decidimos:** Agregar `*.tsbuildinfo` a `.gitignore`, desindexarlo antes del commit inicial (`b706fcd`), documentar los 4 ADR honestos (marcando `ADR-0003` y `ADR-0004` como `propuesta` mientras falten AWS y los 20 casos reales) y crear las presentaciones en `docs/`.
- **Evidencia:** Repo público `https://github.com/cirofuerteguillen/rutas-vivas-ai` (rama `main`, 186 archivos, `.env` excluido) y archivos en [`docs/adr/`](adr/).

---

## C. Cierre

### Diagrama final (C4)
```mermaid
flowchart LR
    U["Viajero / Prestador / Admin"] --> FE["Frontend Web (React + Vite + TypeScript)"]
    FE -- "HTTPS / JSON + JWT" --> BE["API Backend (FastAPI · Monolito Modular)"]
    BE --> RE["RecommendationEngine (Determinista)"]
    BE --> DB[("PostgreSQL 16 (9 tablas + GIN)")]
    BE --> ST["StorageProvider (/uploads → S3)"]
    BE -- "HTTPS (sin PII)" --> LLM["Google Gemini API (gemini-2.5-flash)"]
    BE -. "Si falla o sin clave" .-> FB["FakeLLMProvider (Fallback local)"]
```

### Qué cambiamos respecto al plan y por qué
- Se añadió **`POST /api/v1/itineraries/suggest`** para que el planificador visual funcione de forma determinista sin depender del chat de IA.
- Se agregaron **reportes de desactualización en destinos y servicios** (`POST /destinations/{id}/report`, `POST /services/{id}/report`), además del reporte en opiniones.
- Se priorizó el **fallback determinista** (`FakeLLMProvider`) para garantizar demos en vivo sin caídas por red o cuota.
- Queda pendiente para cierre completo del curso: **despliegue del componente propio en AWS + panel CloudWatch (R2/R3)** y **evaluación de ≥ 20 casos en vivo con Gemini (R4)**.

### Consumo de créditos de AWS e IA
- **Gemini API durante desarrollo:** `US$ 0.00` (se operó en modo `fallback` y pruebas simuladas/mock).
- **Entorno local (Docker + PostgreSQL):** `US$ 0.00`.
- **Créditos AWS:** *`<completar monto real tras desplegar R2/R3>`*.

### Qué haríamos distinto
- Desplegar la primera versión en **AWS** desde el inicio para configurar CloudWatch temprano y probar `$PORT` / `DATABASE_URL` antes del cierre.
- Ejecutar la batería de **≥ 20 casos reales con Gemini** desde la primera semana para comparar latencia, aciertos y costo con evidencia temprana.
- Conectar **Amazon S3** desde el inicio en lugar de `/uploads` local para facilitar escalamiento horizontal.

### Cómo usamos la IA para programar
- **Herramientas usadas:** Asistente agéntico en IDE (Antigravity / Gemini) para planificación por fases, generación de módulos, pruebas y revisión visual.
- **Qué funcionó bien:** Aceleró la arquitectura limpia por capas, la creación del seed idempotente de Apurímac, la redacción de pruebas `pytest`/`Vitest` y la documentación técnica.
- **Qué no funcionó sin revisión humana:** Generó una versión inexistente en npm (`globals@^25.14.0`), no previó `NoDecode` en `pydantic-settings` para `CORS_ORIGINS`, dejó un error de `z-index` en `HomePage.tsx` y un `COPY tests ./tests` adelantado en el `Dockerfile`. Cada punto se detectó y corrigió ejecutando comandos y pruebas reales en terminal y navegador.
