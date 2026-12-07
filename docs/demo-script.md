# Guion de Demo en Vivo (3 minutos) — RUTAS VIVAS AI

**Objetivo para el jurado (SLAY HACKS 2026):** Demostrar cómo un visitante planifica un fin de semana real en Apurímac sin alucinaciones de IA, con transparencia total entre catálogo verificado, sugerencias generadas por IA y datos que deben confirmarse con el prestador local.

---

## Minuto 0:00 – 0:40 · Problema y Propuesta de Valor (Inicio)
1. Abrir http://localhost:5173 en pantalla completa.
2. Mostrar el lema **"Descubre Apurímac, vive cada historia"** y las **4 tarjetas de métricas en vivo** (`/api/v1/metrics`):
   - **16** destinos reales de Apurímac (Ampay, Saywite, Choquequirao, Pacucha, Sóndor, Pampachiri, Cconoc, etc.).
   - **12** servicios locales publicados con consentimiento.
   - **100%** de respuestas de IA respaldadas por catálogo real.
3. Destacar los badges de confianza visibles desde la portada: **`Dato de prueba`** y **`Precio referencial`**.

---

## Minuto 0:40 – 1:40 · Escenario E2E con RUTAS AI (`/login` → `/asistente`)
1. Ir a **Ingresar**, usar **Demo Visitante** (`visitante@rutasvivas.pe`) y entrar a **RUTAS AI**.
2. Hacer clic en la pregunta sugerida (o escribir):  
   > *"Llego a Abancay por 2 días, presupuesto moderado, me interesa naturaleza y cultura"*
3. Mostrar al jurado la respuesta estructurada:
   - Badge **`Generado por IA`** y **`Respaldado por catálogo real`**.
   - **Jornada 1 y Jornada 2** armadas por el `RecommendationEngine` determinista sobre PostgreSQL (por ejemplo: Mirador Taraccasa, Santuario Nacional de Ampay con guiado local, Baños Termales de Cconoc / Cañón del Apurímac).
   - Cada actividad explica **por qué fue recomendada**, muestra **`Precio referencial`**, marca los tiempos de traslado como **`Estimación`** y adjunta advertencias explícitas de que **la IA nunca confirma reservas ni pagos**.

---

## Minuto 1:40 – 2:25 · Trazabilidad, Detalle de Destino y Guardado
1. Hacer clic en una fuente verificada del catálogo (ej. **Santuario Nacional de Ampay**) para abrir `/destinos/:id`.
2. Enseñar:
   - Ficha técnica con fuente (`SERNANP / DIRCETUR Apurímac`), recomendaciones prácticas, botón **Reportar dato** y alerta de transparencia.
   - Sección **Servicios locales relacionados** (guías, hospedajes) con tarifas referenciales y **opiniones de viajeros**.
3. Volver o usar el **Planificador por días** (`/planificador`), presionar **Guardar itinerario** y mostrar la vista persistida en `/itinerarios/:id` (y cómo sube el indicador `total_itinerarios_guardados` en Inicio).

---

## Minuto 2:25 – 3:00 · Empoderamiento Local, Seguridad e Impacto
1. Mostrar brevemente el flujo de **Prestador** (`/panel-prestador` con cuenta `prestador@rutasvivas.pe`): formulario de creación/edición con **consentimiento explícito** antes de exponer teléfono o dirección.
2. Cerrar destacando la robustez técnica:
   - Separación limpia por capas (FastAPI + PostgreSQL + Alembic + React/TypeScript).
   - Fallback determinista sin API key (cero caídas en vivo).
   - **24 pruebas backend (`pytest`) + 3 pruebas frontend (`vitest`) + 0 errores de linter (`ruff` / `eslint`) y 0 errores en consola en desktop y móvil.**
