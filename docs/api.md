# Contrato API REST (`/api/v1`) — RUTAS VIVAS AI

Base URL local: `http://localhost:8000/api/v1`  
Especificación OpenAPI interactiva: `http://localhost:8000/docs`

---

## 1. Formato Uniforme de Errores

Todas las respuestas `4xx` y `5xx` utilizan el mismo contrato:

```json
{
  "error": {
    "code": "VALIDATION_ERROR | UNAUTHORIZED | FORBIDDEN | NOT_FOUND | CONFLICT | BUSINESS_RULE_VIOLATION | RATE_LIMIT_EXCEEDED | INTERNAL_ERROR",
    "message": "Mensaje claro para el cliente",
    "details": [
      { "field": "email", "issue": "Correo en uso" }
    ]
  }
}
```

---

## 2. Autenticación (`/auth`)

| Método | Ruta | Auth | Descripción |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/register` | Pública | Registra `visitante` o `prestador` (prohíbe registro público como `admin`) y devuelve JWT Bearer. |
| `POST` | `/auth/login` | Pública | Autentica por `email` y `password` (Argon2id) y devuelve JWT Bearer. |
| `GET` | `/auth/me` | Bearer | Devuelve el perfil autenticado y datos del prestador si aplica. |

---

## 3. Destinos (`/destinations`)

| Método | Ruta | Auth | Descripción |
| :--- | :--- | :--- | :--- |
| `GET` | `/destinations` | Pública | Lista destinos con filtros `distrito`, `categoria`, `presupuesto`, `duracion`, `q` y paginación (`page`, `page_size`). |
| `GET` | `/destinations/{id}` | Pública | Ficha detallada con advertencias de transparencia, recomendaciones prácticas y servicios relacionados. |
| `POST` | `/destinations/{id}/report` | Bearer | Reporta datos desactualizados o incompletos sobre un destino. |

---

## 4. Servicios Locales (`/services`)

| Método | Ruta | Auth / Rol | Descripción |
| :--- | :--- | :--- | :--- |
| `GET` | `/services` | Pública (o Bearer con `mine=true`) | Lista servicios publicados por filtros (`categoria`, `distrito`, `destino_id`, `q`). Con `mine=true` lista los del prestador autenticado. |
| `POST` | `/services` | `prestador` o `admin` | Crea un servicio exigiendo campos mínimos obligatorios y control de consentimiento de contacto público. |
| `PATCH` | `/services/{id}` | Dueño o `admin` | Edita un servicio verificando propiedad (`403` si pertenece a otro prestador). |
| `POST` | `/services/{id}/report` | Bearer | Reporta información incompleta o desactualizada del servicio. |
| `POST` | `/services/upload-image` | `prestador` o `admin` | Sube una imagen (`jpg`, `jpeg`, `png`, `webp` hasta 5 MB) a `/uploads/services`. |

---

## 5. Itinerarios y Favoritos (`/itineraries`, `/favorites`)

| Método | Ruta | Auth | Descripción |
| :--- | :--- | :--- | :--- |
| `POST` | `/itineraries/suggest` | Pública | Genera una propuesta determinista por días usando `RecommendationEngine` sobre PostgreSQL. |
| `POST` | `/itineraries` | Bearer | Guarda un itinerario por días validando integridad referencial de destinos/servicios. |
| `GET` | `/itineraries` | Bearer | Lista los itinerarios propios del usuario autenticado. |
| `GET` | `/itineraries/{id}` | Dueño o `admin` | Devuelve el detalle por días del itinerario (`403` para terceros). |
| `GET` | `/favorites` | Bearer | Lista destinos y servicios guardados como favoritos. |
| `POST` | `/favorites` | Bearer | Agrega un destino o servicio (`409` si ya existe). |
| `DELETE` | `/favorites/{id}` | Dueño o `admin` | Elimina un favorito propio (`403` para terceros). |

---

## 6. Opiniones y Moderación (`/reviews`)

| Método | Ruta | Auth | Descripción |
| :--- | :--- | :--- | :--- |
| `GET` | `/services/{id}/reviews` | Pública | Lista opiniones visibles de un servicio y su calificación promedio. |
| `POST` | `/services/{id}/reviews` | Bearer | Publica una opinión (`calificacion` 1..5 y `comentario`). |
| `POST` | `/reviews/{id}/report` | Bearer | Reporta una opinión para moderación (auto-oculta al alcanzar 3 reportes). |

---

## 7. Asistente IA (`/ai/chat`) y Sistema (`/health`, `/metrics`)

| Método | Ruta | Auth | Descripción |
| :--- | :--- | :--- | :--- |
| `POST` | `/ai/chat` | Bearer (rate-limited) | Flujo de 8 pasos: extracción Pydantic, aclaración si faltan datos, consulta PostgreSQL, `RecommendationEngine`, redacción LLM con fallback determinista y registro auditable. |
| `GET` | `/health` | Pública | Estado de API, PostgreSQL y modo LLM activo (`gemini` o `fallback`). |
| `GET` | `/metrics` | Pública | Indicadores del prototipo (`total_usuarios`, `total_destinos_publicados`, `total_servicios_publicados`, `total_itinerarios_guardados`, `total_consultas_ia`, `porcentaje_ia_respaldada_catalogo`). |
