# ADR-0001: Adoptar un monolito modular en capas (FastAPI + React) en lugar de microservicios

Estado: aceptada   Autor: <nombre del integrante>   Fecha: 2026-12-20

## Contexto
RUTAS VIVAS AI es un MVP para la hackatón SLAY HACKS 2026 y el curso AIS86 (UNAMBA, 2026-II), desarrollado en plazo corto por un equipo pequeño (1 a 3 integrantes) con presupuesto mínimo (nivel gratuito / hackathon). La escala inicial del prototipo es reducida: 16 destinos, 12 servicios locales, 3 prestadores, 5 usuarios demo y tráfico estimado de decenas de usuarios concurrentes en demo y pruebas (límite configurado de 15 consultas/min por usuario en `/api/v1/ai/chat`). Necesitamos velocidad de desarrollo, facilidad para depurar y mantener, sin pagar la complejidad operativa de sistemas distribuidos.

## Opciones consideradas (al menos 2)
| Opción | A favor | En contra |
| :--- | :--- | :--- |
| **Monolito modular en capas (FastAPI + React SPA)** | Un solo despliegue de backend, transacciones ACID locales en PostgreSQL, migraciones únicas con Alembic, depuración simple y cero latencia de red entre módulos. | Si un módulo específico creciera masivamente de forma aislada (ej. IA), habría que escalarlo junto al resto o extraerlo después. |
| **Microservicios separados (Auth, Catálogo, Itinerarios, IA)** | Escalamiento independiente por dominio y aislamiento de fallos entre procesos. | Sobrecarga operativa alta para un equipo pequeño: múltiples Dockerfiles, gateways, trazabilidad distribuida, transacciones eventuales y mayor costo en la nube. |
| **Arquitectura serverless pura (AWS Lambda por endpoint)** | Pago por uso y escalado automático sin gestionar servidores en reposo. | Arranques en frío (*cold starts*), fragmentación de configuración y mayor fricción para mantener sesiones SQLAlchemy/PostgreSQL y tests locales con Docker Compose. |

## Decisión
Elegimos un **monolito modular en capas** (`api/v1/` → `schemas/` → `services/` → `repositories/` → `models/`, más `integrations/` y `middleware/` en el backend; y `features/` en el frontend React) porque con nuestra escala de MVP y equipo de hasta 3 personas ofrece el mejor equilibrio entre orden arquitectónico, velocidad de entrega y facilidad de prueba sin sobreingeniería.

## Consecuencias
+ Código desacoplado y fácil de explicar/auditar: cada dominio tiene su router, schema DTO, servicio y repositorio propio.
+ Un solo comando levanta todo localmente (`docker compose up -d --build`) y las pruebas de integración corren con rollback transaccional sobre PostgreSQL real.
+ Permite extraer `AssistantService` o `RecommendationEngine` en el futuro porque ya están aislados detrás de interfaces (`LLMProvider`).
− Todos los módulos del backend comparten el mismo proceso, memoria y ciclo de despliegue.
− Si un bug no controlado consume memoria o CPU en un endpoint pesado, afecta a los demás endpoints del mismo contenedor.

## Evidencia
- Estructura modular en [docs/architecture.md](../architecture.md) y código en `backend/app/` (`api/v1/`, `services/`, `repositories/`, `integrations/`).
- Pruebas automatizadas pasando (24/24 en `pytest`, 3/3 en `vitest`), verificables con `docker compose exec backend pytest -v`.
- **Pendiente de completar:** enlace al Pull Request de revisión de este ADR y entrada en `docs/DEVLOG.md`.
