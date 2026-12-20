# RUTAS VIVAS AI — SLAY HACKS 2026 (Devpost Submission Copy)

> Ready-to-copy English submission text for **SLAY HACKS 2026** on Devpost.

---

## Project Name
**RUTAS VIVAS AI**

## Tagline
*Anti-hallucination AI travel companion for Apurímac, Peru — 100% grounded in a verified PostgreSQL catalog.*

## Try it out
- **Live Demo (Railway):** https://frontend-production-3f6b22f9.up.railway.app
- **API Health / Docs:** https://backend-production-2dae7035.up.railway.app/docs
- **GitHub Repository:** https://github.com/yercy-cpu/rutas-vivas-ai

## Built With
`python`, `fastapi`, `postgresql`, `sqlalchemy`, `alembic`, `gemini`, `google-gemini-api`, `react`, `typescript`, `vite`, `tailwindcss`, `tanstack-query`, `docker`, `nginx`, `railway`, `openstreetmap`, `pytest`, `vitest`

---

## Inspiration
Apurímac is one of Peru's most breathtaking yet overlooked Andean regions—home to the **Ampay National Sanctuary**, the carved Inca monolith of **Saywite**, **Laguna de Pacucha**, **Sóndor**, **Pampachiri Stone Forest**, **Cconoc Hot Springs**, and the northern gateway to **Choquequirao**.

Yet travelers face fragmented, outdated information, while local guides, eco-lodges, and family restaurants remain digitally invisible. Even worse, when travelers ask generic AI chatbots to plan trips to regional destinations, LLMs routinely **hallucinate ticket prices, opening hours, and travel times**—breaking trust before the journey even begins.

We built **RUTAS VIVAS AI** (*"Discover Apurímac, Live Every Story"*) to prove that generative AI can promote sustainable regional tourism **responsibly, transparently, and without hallucinations**.

---

## What it does
- **Curated Regional Catalog:** 16 real Apurímac destinations (with photorealistic imagery, coordinates, OpenStreetMap embeds, and direct Google Maps links) plus 12 local tourism services across 3 verified providers.
- **Anti-Hallucination AI Assistant (`RUTAS AI`):**
  - Powered by **Gemini 3.5 Flash Lite** (`gemini-3.5-flash-lite`) strictly decoupled from the database.
  - Supports **multi-turn conversational memory** persisted in PostgreSQL (e.g., Turn 1: *"I'll be in Abancay and Andahuaylas for 2 days"* → Turn 2: *"nature, low budget"*).
  - Returns day-by-day itineraries with clear reasoning, referential pricing badges, travel-time *estimate* labels, and clickable source references.
  - Displays the live engine badge (**`Gemini Live`** vs **`Deterministic Fallback`**) and degrades gracefully if the external LLM is unavailable.
- **Visual Day-by-Day Planner & Saved Itineraries:** One-click itinerary saving with automatic **referential budget totals**, **WhatsApp copy/share**, and **print / PDF** trip sheets.
- **Double Opt-In Privacy for Local Providers:** Dedicated `/panel-prestador` allowing guides, lodges, and restaurants to publish services, upload validated images, and explicitly control whether their contact details are publicly exposed.
- **Community Transparency:** Citizen outage/outdated-data reporting on destinations/services, traveler reviews with auto-moderation thresholds, and live impact metrics (`/api/v1/metrics`).

---

## How we built it
We designed **RUTAS VIVAS AI** around a **Clean N-Layer Architecture** with strict separation of concerns:

```text
React 18 + TypeScript + Vite (Tailwind CSS, TanStack Query)
   └── REST JSON + Bearer JWT (/api/v1)
FastAPI Routers (HTTP + Pydantic v2 DTOs only)
   └── Services (Business rules, Ownership, AssistantService, RecommendationEngine)
          ├── Repositories (Sole SQLAlchemy 2.0 layer → PostgreSQL 16 + GIN Full-Text)
          └── Integrations (LLMProvider Strategy: GeminiProvider | FakeLLMProvider)
```

### Our 8-Step Anti-Hallucination Pipeline (`POST /api/v1/ai/chat`)
1. Per-user sliding-window rate limiting and Pydantic validation.
2. Structured preference extraction via `GeminiProvider` (JSON only, zero PII sent).
3. Multi-turn preference merging (explicit client context + PostgreSQL clarification fallback).
4. If duration or interests are missing, ask for clarification—**never invent defaults**.
5. Authorized read-only query of published destinations, services, and ratings via SQLAlchemy repositories.
6. **Deterministic `RecommendationEngine`** scores and builds the multi-day route (supporting multi-zone queries like *"Abancay y Andahuaylas"*).
7. Grounded narrative generation with `GeminiProvider` (strictly constrained to the retrieved catalog JSON) and automatic fallback to `FakeLLMProvider`.
8. Audit logging to PostgreSQL (`conversaciones`) driving live `% AI grounded in catalog` metrics.

### Cloud Deployment & DevOps
- **Multi-stage Dockerfiles** for both `backend` (non-root `appuser`, automated `alembic upgrade head` + idempotent seed entrypoint, dynamic `$PORT`, `--proxy-headers`) and `frontend` (`nginx:1.27-alpine` with dynamic `${PORT}` template and SPA fallback).
- **Production Security Hardening:** Gemini API key passed via `x-goog-api-key` header (never query string), fail-fast `JWT_SECRET_KEY` validation in production, Argon2id password hashing, path-traversal protection, and Pillow binary verification for uploaded images.
- **Hosted live on Railway** across 3 services: `Postgres`, `backend`, and `frontend`.

---

## Challenges we ran into
- **Multi-turn memory across partial prompts:** Real users naturally split details across messages (*"5 days in Abancay and Andahuaylas"* → *"nature, moderate budget"*). We solved this with dual client/server preference merging and multi-zone tokenization inside `RecommendationEngine`.
- **LLM model deprecation & resilience:** Newer API keys hit HTTP 404 on older Gemini endpoints, which validated our Strategy + Fallback pattern and led us to migrate cleanly to `gemini-3.5-flash-lite` while keeping `pytest` fully isolated and offline.
- **Cloud-ready containerization:** Adapting fixed local Compose ports to Railway's dynamic `$PORT`, normalizing `DATABASE_URL` for `psycopg` v3, handling SPA reloads in Nginx, and configuring strict HTTPS CORS origins.

---

## Accomplishments we're proud of
- **100% catalog-grounded AI** running live with `Gemini Live` **and** deterministic zero-downtime fallback.
- **36 automated tests passing** (**33** backend `pytest` + **3** frontend `vitest`) with **0 lint errors** (`ruff` and `eslint`).
- **Full end-to-end production deployment on Railway** with real PostgreSQL persistence, 16 photorealistic Apurímac destination assets, OpenStreetMap integration, and WhatsApp sharing.
- **Privacy by design** with double opt-in contact consent for rural tourism providers.

---

## What's next for RUTAS VIVAS AI
- Interactive offline trail maps with elevation profiles for high-Andean treks (Choquequirao, Ampay).
- Voice-assisted route guidance for travelers on the move.
- Bilingual Spanish–Quechua Chanka support across the catalog and AI assistant.
- S3/R2 object storage adapter (leveraging our existing `StorageProvider` interface) and online reservation reconciliation.
