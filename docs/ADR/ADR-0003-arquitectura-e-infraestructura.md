# ADR-0003: Contenedores Docker multi-stage con separación de arquitectura vs infraestructura (AWS requerido para R2/R3)

Estado: propuesta   Autor: <nombre del integrante>   Fecha: 2026-12-20

## Contexto
El sistema debe funcionar de forma reproducible en local, en el envío público de la hackatón y cumplir los requisitos del curso AIS86:
- **R1:** URL pública funcional y repositorio público.
- **R2:** Al menos un componente propio desplegado en **AWS** (API en ECS, Lightsail, EC2 o Lambda + API Gateway).
- **R3:** Observabilidad en **CloudWatch** (peticiones, errores, latencia + al menos 1 alarma).

Actualmente el proyecto corre en contenedores Docker (`db`, `backend`, `frontend`) mediante `docker-compose.yml` con Dockerfiles multi-stage (`backend/Dockerfile` y `frontend/Dockerfile`) y el código está publicado en GitHub. Aún falta confirmar el despliegue definitivo en AWS/CloudWatch y cerrar los ajustes de producción (`$PORT`, normalización de `DATABASE_URL` y `try_files` en Nginx).

## Opciones consideradas (al menos 2)
| Opción | A favor | En contra |
| :--- | :--- | :--- |
| **Backend FastAPI en AWS (ECS Fargate / Lightsail Container / EC2) + PostgreSQL gestionado + Frontend en Vercel/Nginx** | Cumple R2 y R3 nativamente (logs, métricas de peticiones/errores/latencia y alarmas en CloudWatch), reutiliza el `backend/Dockerfile` existente y mantiene bajo costo de mantenimiento. | Requiere configurar variables de entorno, IAM/permisos y ajuste de puerto dinámico (`$PORT`) en Dockerfiles. |
| **Todo en PaaS externo (Railway / Render + Vercel)** | Despliegue muy rápido en minutos desde GitHub con TLS automático. | **No cumple R2 ni R3 del curso** porque no hay un componente propio corriendo en AWS ni panel de CloudWatch. |
| **AWS EKS (Kubernetes)** | Estándar industrial para alta escala y muchos microservicios. | Costo y complejidad operativa totalmente desproporcionados para un MVP estudiantil de 1–3 personas. |

## Decisión
Separamos las decisiones de **arquitectura** (API REST stateless con JWT, CORS restringido, logging JSON estructurado, `StorageProvider` abstracto, `LLMProvider` intercambiable) de las decisiones de **infraestructura** (contenedor Docker multi-stage, proveedor de hosting y motor de BD). Para el curso, elegimos desplegar el **backend FastAPI en AWS** (contenedor propio monitoreado con **CloudWatch**) usando el `backend/Dockerfile` multi-stage, manteniendo el frontend React como bundle estático (Nginx o Vercel) y PostgreSQL 16 como servicio gestionado.

**¿Qué costaría cambiarlo?**
Gracias a la containerización y a la configuración por variables de entorno (`DATABASE_URL`, `CORS_ORIGINS`, `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `VITE_API_BASE_URL`), mover el backend entre EC2, Lightsail, ECS o Railway requiere **cero cambios en la lógica de negocio**; solo cambiar variables de entorno y, si se usa un `postgres://` sin driver explícito, normalizarlo a `postgresql+psycopg://` en `config.py`.

## Consecuencias
+ Portabilidad real entre local (Docker Compose), demo y nube AWS.
+ Logging estructurado en JSON ([logging.py](../../backend/app/core/logging.py)) listo para ser ingerido por CloudWatch Logs.
+ Cumple R2 y R3 al desplegar la API propia en AWS y configurar métricas + 1 alarma en CloudWatch.
− Exige realizar ajustes previos al deploy: normalizar `DATABASE_URL` (`postgresql://` → `postgresql+psycopg://`), soportar `$PORT` dinámico en `backend/Dockerfile` y añadir `try_files $uri $uri/ /index.html;` en Nginx para rutas SPA del frontend.
− Mayor configuración inicial en AWS (grupo de seguridad, variables secretas, alarma de CloudWatch) comparado con un PaaS puro.

## Evidencia
- Contenedores y configuración actual: [docker-compose.yml](../../docker-compose.yml), [backend/Dockerfile](../../backend/Dockerfile), [frontend/Dockerfile](../../frontend/Dockerfile) y [config.py](../../backend/app/core/config.py).
- Repositorio público en GitHub: `https://github.com/cirofuerteguillen/rutas-vivas-ai`.
- **Pendiente para pasar a `aceptada`:** URL pública del backend en AWS, captura de la consola AWS (R2), captura del panel de CloudWatch con peticiones/errores/latencia + 1 alarma configurada (R3) y enlace al PR de ajustes de despliegue.
