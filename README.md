# RUTAS VIVAS AI

> **"Descubre Apurímac, vive cada historia"**  
> MVP desarrollado para **SLAY HACKS 2026** — Plataforma de turismo inteligente para centralizar destinos, guías, hospedajes, gastronomía y experiencias culturales de Apurímac (Perú), con planificador por días y asistente de IA respaldado 100% por catálogo real.

---

## Levantamiento rápido (1 comando)

Requisitos previos: **Docker** y **Docker Compose**.

```bash
cp .env.example .env && docker compose up -d --build
```

Luego aplica las migraciones de Alembic y carga el seed idempotente de Apurímac (16 destinos reales, 12 servicios, 3 prestadores y cuentas demo):

```bash
docker compose exec backend alembic upgrade head
docker compose exec backend python -m scripts.seed
```

*(O usando `Makefile`: `make up`, `make migrate`, `make seed`)*

### Accesos locales
- **Frontend (React + Vite):** http://localhost:5173
- **API Backend (FastAPI):** http://localhost:8000/api/v1/health
- **Documentación interactiva OpenAPI:** http://localhost:8000/docs

### Cuentas demo incluidas (`es_dato_de_prueba = true`)
| Rol | Correo | Contraseña | Uso sugerido |
| :--- | :--- | :--- | :--- |
| `visitante` | `visitante@rutasvivas.pe` | `DemoUser2026!` | Explorar, chatear con RUTAS AI, guardar favoritos e itinerarios |
| `prestador` | `prestador@rutasvivas.pe` | `DemoUser2026!` | Gestionar servicios en `/panel-prestador` |
| `prestador` | `hospedaje@rutasvivas.pe` | `DemoUser2026!` | Killa Wasi Lodge (Tamburco) |
| `prestador` | `sabores@rutasvivas.pe` | `DemoUser2026!` | Fogón de Pachachaca (Abancay) |
| `admin` | `admin@rutasvivas.pe` | `AdminRutas2026!` | Administración y moderación |

---

## Principios de IA y Transparencia

1. **IA orientativa sin alucinaciones:** Gemini se consume exclusivamente desde el backend. Primero extrae preferencias en JSON validado por Pydantic; luego el backend consulta PostgreSQL mediante repositorios autorizados y el `RecommendationEngine` determinista arma el itinerario por días.
2. **Prohibiciones estrictas:** La IA **nunca** accede directamente a la base de datos, **nunca** confirma reservas ni procesa pagos, **nunca** recibe datos personales (PII) y **nunca** inventa horarios, tarifas, disponibilidad ni tiempos de traslado.
3. **Fallback determinista:** Si `GEMINI_API_KEY` está vacía o falla la llamada externa, el sistema responde automáticamente con el itinerario estructurado del catálogo y texto determinista.
4. **Trazabilidad visible en UI:** Todas las tarjetas y vistas muestran badges explícitos: `"Dato de prueba"`, `"Precio referencial"`, `"Generado por IA"` y `"Estimación"` en traslados.

---

## Variables de Entorno

Ver plantilla completa en [`.env.example`](.env.example):

| Variable | Descripción | Valor por defecto |
| :--- | :--- | :--- |
| `DATABASE_URL` | Cadena de conexión PostgreSQL (`psycopg`) | `postgresql+psycopg://rutas_user:...@db:5432/rutas_vivas_db` |
| `JWT_SECRET_KEY` | Secreto de firma JWT (cambiar en producción) | `change-this-...` |
| `CORS_ORIGINS` | Orígenes permitidos separados por coma | `http://localhost:5173,http://127.0.0.1:5173` |
| `GEMINI_API_KEY` | API key de Gemini (vacío = modo fallback) | *(vacío)* |
| `GEMINI_MODEL` | Modelo Gemini a utilizar | `gemini-3.5-flash-lite` |
| `AI_RATE_LIMIT_PER_MINUTE` | Límite de consultas por minuto en `/ai/chat` | `15` |
| `STORAGE_BACKEND` | Backend multimedia (`local` o interfaz S3) | `local` |
| `VITE_API_BASE_URL` | URL base consumida por el frontend | `http://localhost:8000/api/v1` |

---

## Pruebas y Calidad

```bash
# Backend: 24 tests pytest + linter ruff
docker compose exec backend pytest -v
docker compose exec backend ruff check app scripts tests

# Frontend: ESLint + Vitest + Build TypeScript/Vite
npm --prefix frontend run lint
npm --prefix frontend test -- --run
npm --prefix frontend run build
```

---

## Guía de Despliegue en la Nube

1. **Contenedores multi-stage listos para producción:**
   - `backend/Dockerfile` (`target: runtime`) ejecuta `uvicorn app.main:app` como usuario no privilegiado `appuser`.
   - `frontend/Dockerfile` (`target: prod`) compila el bundle estático con `VITE_API_BASE_URL` apuntando al dominio de la API y lo sirve con Nginx (`nginx:1.27-alpine`).
2. **Base de datos y migraciones:** Provisión de PostgreSQL 16 gestionado (RDS, Cloud SQL, Neon o Railway) y ejecución de `alembic upgrade head` + `python -m scripts.seed` en el paso de release.
3. **Secretos y CORS:** Definir `JWT_SECRET_KEY` robusto, `GEMINI_API_KEY` y `CORS_ORIGINS` con el dominio HTTPS del frontend en el gestor de secretos de la plataforma.
4. **Almacenamiento multimedia:** El módulo `app/core/storage.py` define la interfaz `StorageProvider`; para escalar horizontalmente basta implementar `S3StorageProvider` sin tocar los servicios ni routers.

---

## Documentación Adicional y Guion de Demo

- [Arquitectura del Sistema](docs/architecture.md)
- [Contrato REST API v1](docs/api.md)
- [Guion de Demo en Vivo (3 minutos)](docs/demo-script.md)
- Capturas verificadas E2E en [`screenshots/`](screenshots/)

---

## Roadmap (Fuera del alcance de este MVP)

Las siguientes capacidades quedan documentadas como evolución post-hackathon:
- Mapas interactivos avanzados con rutas offline y elevación topográfica.
- Asistente por voz para viajeros en ruta.
- Soporte bilingüe español–quechua chanka en catálogo y asistente.
- Pasarela de pagos en línea y conciliación automática con prestadores.
- Reconocimiento de imágenes de atractivos arqueológicos y flora local.
