# ADR-0002: Usar PostgreSQL 16 relacional con Alembic y almacenamiento local abstraído para multimedia

Estado: aceptada   Autor: <nombre del integrante>   Fecha: 2026-12-20

## Contexto
RUTAS VIVAS AI necesita almacenar datos altamente estructurados y relacionados: `usuarios`, `prestadores`, `destinos`, `servicios`, `itinerarios`, `itinerario_detalles`, `favoritos`, `opiniones` y `conversaciones` (9 tablas). Además requiere integridad referencial estricta (FKs, unicidad en favoritos por usuario/item, rango 1–5 en opiniones, validaciones de roles y presupuestos), búsqueda de texto en español sobre destinos y servicios, campos de auditoría (`fuente`, `ultima_actualizacion`, `es_dato_de_prueba`) y soporte para imágenes subidas por prestadores. El presupuesto es bajo y la prioridad es confiabilidad y consistencia en el MVP.

## Opciones consideradas (al menos 2)
| Opción | A favor | En contra |
| :--- | :--- | :--- |
| **PostgreSQL 16 (relacional) + JSONB + `/uploads` con interfaz `StorageProvider`** | Integridad referencial real (FKs, `CHECK`, `UNIQUE`), transacciones ACID para itinerarios/detalles, soporte `JSONB` para etiquetas/notas/trazas de IA e índices GIN `to_tsvector('spanish', ...)` sin añadir otro motor de búsqueda. | Requiere gestionar migraciones de esquema (Alembic) y backups; `/uploads` en disco local no comparte estado entre múltiples réplicas sin migrar a S3. |
| **Base de datos documental (MongoDB)** | Esquema flexible para guardar itinerarios y respuestas de IA en un solo documento. | Pierde integridad referencial nativa entre usuarios, prestadores, servicios, favoritos y opiniones, aumentando el riesgo de datos huérfanos o inconsistencias en reportes. |
| **Base de datos de grafos (Neo4j / Relate)** | Ideal para consultas de rutas complejas o recomendaciones multinivel por relaciones. | Añade complejidad innecesaria para nuestro dominio actual de filtros y CRUDs; no era un requisito de SLAY HACKS 2026. |

## Decisión
Elegimos **PostgreSQL 16** (gestionado exclusivamente por **Alembic** como única fuente de verdad del esquema) combinando tablas relacionales con columnas `JSONB` para metadatos semiestructurados, y abstraemos los archivos multimedia detrás de `StorageProvider` (`app/core/storage.py`) empezando en disco local (`/uploads`) para migrar fácilmente a S3 en producción.

**¿Qué pasa si la base de datos falla?**
- El endpoint `GET /api/v1/health` ejecuta `SELECT 1` y responde `{"status": "degraded", "database": "error"}` para monitoreo y alarmas.
- En el frontend, las consultas vía TanStack Query muestran estados de error claros en lugar de pantallas en blanco.
- En producción, el riesgo de pérdida de datos se mitiga con backups automáticos del proveedor gestionado y ejecución idempotente de `alembic upgrade head` y `scripts/seed.py`.

## Consecuencias
+ Garantía de integridad en BD (`CHECK` en roles, presupuestos, calificaciones 1–5 y `UNIQUE` en favoritos).
+ Búsqueda de texto rápido en español gracias al índice GIN sin infraestructura adicional.
+ Migraciones reproducibles y auditables (`backend/alembic/versions/206fd41eaff1_initial_schema.py`).
− El almacenamiento local en `/uploads` es efímero en contenedores de nube; antes de escalar horizontalmente o recibir imágenes reales de usuarios en producción debe implementarse `S3StorageProvider`.
− Si la instancia única de PostgreSQL cae sin réplica en espera (*standby*), las lecturas y escrituras del catálogo y login quedan temporalmente indisponibles (sin alta disponibilidad en el MVP).

## Evidencia
- Modelos SQLAlchemy 2.0 en `backend/app/models/` y migración inicial [206fd41eaff1_initial_schema.py](../../backend/alembic/versions/206fd41eaff1_initial_schema.py).
- Seed idempotente verificado (2 ejecuciones seguidas sin duplicar registros): `usuarios=5, prestadores=3, destinos=16, servicios=12, favoritos=1, opiniones=1`.
- Interfaz de almacenamiento desacoplada en [storage.py](../../backend/app/core/storage.py).
- **Pendiente de completar:** enlace al Pull Request de revisión y captura de prueba de `GET /api/v1/health` con BD activa/simulada caída en `docs/DEVLOG.md`.
