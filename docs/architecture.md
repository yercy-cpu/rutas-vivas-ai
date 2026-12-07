# Arquitectura de RUTAS VIVAS AI

## 1. Visión General (Clean / N-Capas Ligera)

El sistema separa estrictamente presentación, HTTP/validación, reglas de negocio, acceso a datos e integraciones externas:

```text
React + Vite (features/)
   └── lib/api/client.ts (HTTP + JWT + manejo uniforme de errores)
          │
          ▼  HTTPS / REST JSON (/api/v1)
FastAPI (api/v1/) — solo HTTP, Pydantic DTOs y Depends
   └── services/ — reglas de negocio, propiedad, trazabilidad y RecommendationEngine
          ├── repositories/ — única capa que consulta PostgreSQL (SQLAlchemy 2.0)
          └── integrations/ — LLMProvider (GeminiProvider | FakeLLMProvider) + StorageProvider
```

### Reglas de Dependencia
1. Los routers (`app/api/v1/`) **nunca** contienen consultas SQL ni lógica de negocio.
2. Los esquemas (`app/schemas/`) son DTOs Pydantic v2 desacoplados de las entidades ORM (`app/models/`).
3. Solo `app/repositories/` importa sesiones y consultas de SQLAlchemy.
4. `RecommendationEngine` es 100% determinista y opera únicamente sobre registros reales cargados por repositorios.
5. `GeminiProvider` nunca recibe datos personales (`email`, `password`, `usuario_id`) ni tiene acceso a la base de datos.

---

## 2. Flujo de 8 Pasos del Asistente (`POST /api/v1/ai/chat`)

```mermaid
sequenceDiagram
    actor Viajero
    participant API as FastAPI Router (/ai/chat)
    participant RL as RateLimiter
    participant AS as AssistantService
    participant LLM as LLMProvider (Gemini / Fallback)
    participant DB as Repositorios PostgreSQL
    participant RE as RecommendationEngine

    Viajero->>API: POST /ai/chat { mensaje } + JWT
    API->>AS: chat(current_user, payload)
    AS->>RL: Validar límite por usuario (15/min)
    AS->>LLM: Extraer JSON { dias, tipo_grupo, presupuesto, intereses, zona }
    alt Faltan días o intereses
        AS-->>Viajero: requiere_aclaracion=true (sin inventar datos)
    else Datos completos
        AS->>DB: Consultar destinos, servicios publicados y estadísticas
        DB-->>AS: Catálogo real verificado
        AS->>RE: Filtrar, puntuar y armar itinerario por días
        RE-->>AS: Días + motivos + precios referenciales + estimaciones
        AS->>LLM: Redactar propuesta (prompt estricto anti-alucinación)
        Note over AS,LLM: Si Gemini falla, FakeLLMProvider redacta fallback determinista
        AS->>DB: Guardar traza en conversaciones (respaldada_por_catalogo)
        AS-->>Viajero: AIChatResponse completo
    end
```

---

## 3. Modelo Entidad-Relación (PostgreSQL + Alembic)

```mermaid
erDiagram
    USUARIOS ||--o| PRESTADORES : "perfil comercial"
    USUARIOS ||--o{ ITINERARIOS : "crea"
    USUARIOS ||--o{ FAVORITOS : "guarda"
    USUARIOS ||--o{ OPINIONES : "escribe"
    USUARIOS ||--o{ CONVERSACIONES : "consulta"

    PRESTADORES ||--o{ SERVICIOS : "ofrece"
    DESTINOS ||--o{ SERVICIOS : "asocia"
    DESTINOS ||--o{ ITINERARIO_DETALLES : "incluye"
    SERVICIOS ||--o{ ITINERARIO_DETALLES : "complementa"
    SERVICIOS ||--o{ OPINIONES : "recibe"
    ITINERARIOS ||--|{ ITINERARIO_DETALLES : "contiene"
```

### Trazabilidad y Privacidad en Datos
- **Catálogo (`destinos`, `servicios`):** campos `fuente`, `ultima_actualizacion`, `es_dato_de_prueba` y `reportes_desactualizacion`.
- **Consentimiento (`prestadores`, `servicios`):** los campos `telefono_contacto`, `email_contacto` y `direccion_referencia` permanecen ocultos (`null`) en respuestas públicas salvo que tanto `prestador.consentimiento_publicacion` como `servicio.consentimiento_contacto_publico` sean `true`.
- **Almacenamiento (`/uploads`):** `StorageProvider` (`app/core/storage.py`) abstrae el guardado local para migrar a Amazon S3 / Cloud Storage sin alterar la lógica de negocio.
