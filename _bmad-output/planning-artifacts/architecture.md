---
name: 'Pulso FV · farmacovigilancia asistida por IA'
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: 'API en capas con simulador determinista y cola de trabajos (fuente → semilla jsonb → Postgres → reglas locales → SPA)'
scope: 'Generadores de semilla y entregables, backend FastAPI/Celery, frontend Angular y despliegue Swarm del portal (capa B)'
status: final
created: '2026-12-06'
updated: '2026-12-06'
binds: [FR-001..FR-030, SC-001..SC-010]
sources:
  - ../../.specify/memory/constitution.md
  - ../../specs/001-pulso-fv/spec.md
  - ../../specs/001-pulso-fv/plan.md
  - ../../specs/001-pulso-fv/data-model.md
  - ../../specs/001-pulso-fv/contracts/api.md
  - ../../docs/DISENO.md
companions: [prd.md, epics.md]
---

# Architecture Spine — Pulso FV · farmacovigilancia asistida por IA

> La planificación detallada vive en la integración de Spec Kit (`specs/001-pulso-fv/`). Este documento fija
> solo las reglas que mantienen coherentes las piezas. Describe el **portal** (capa B); el documento académico
> (capa A) son solo datos y textos.

## Design Paradigm

```mermaid
flowchart LR
  CON[../fuente/contenido.py · textos] --> SEM[scripts/generar_semilla.py]
  CAS[fuente/casos_muestra.py · 12 casos sintéticos] --> SEM
  CON --> DOC[../fuente/construir.py → .docx / .pdf]
  SEM -->|003_contenido.sql · una fila jsonb| PG[(Supabase maestría · esquema pulsofv)]
  SEM -->|contenido.json| TST[pruebas · servidor local]
  DOC --> ENT[scripts/preparar_entregables.py → entregables/ + catálogo SHA-256]
  USR[Navegador] -->|HTTPS| TR[Traefik v3]
  TR -->|Host| WEB[web · nginx :8080 · Angular]
  TR -->|Host + /api| API[api · FastAPI :8000]
  API -->|pulsofv_app, RLS| PG
  API -->|flujo.py analiza en la petición| API
  API -->|encola| RD[(pulsofv_redis)]
  RD --> WK[worker · Celery]
  WK --> PG
  WK --> VOL[(volumen paquetes)]
  API --> VOL
```

Capas del backend: `main.py` (HTTP, validación Pydantic) → `flujo.py` (simulador, función pura sobre
`lexico.py`) / `evaluacion.py` (usa `flujo.py`) / `cumplimiento.py` → `consultas.py` (SQL) → `db.py`. `flujo.py`,
`lexico.py` y `evaluacion.py` no tocan la base ni la red.

## Invariants & Rules

### AD-1 — `fuente/contenido.py` es la única fuente de textos [ADOPTED]
- **Binds:** FR-001, SC-001
- **Prevents:** que el portal y el .pdf digan cosas distintas.
- **Rule:** el contenido entra solo por `scripts/generar_semilla.py` desde `contenido.py`; el frontend no
  contiene texto académico. P.1 compara el contenido con el .docx en cada consulta de *Cumplimiento*.

### AD-2 — Reglas deterministas y locales [ADOPTED]
- **Binds:** FR-009, FR-018, SC-004
- **Prevents:** costo, llaves, azar y envío de texto de salud a un tercero.
- **Rule:** el simulador usa solo la biblioteca estándar, sin azar ni red; los parámetros (`PARAMETROS`) están
  declarados y se leen de la fila de contenido; misma entrada, misma fecha de recepción y mismo día, misma salida.

### AD-3 — Dos capas separadas; la demostración no sustituye [ADOPTED]
- **Binds:** FR-001, FR-019
- **Prevents:** presentar el simulador como prueba de concepto del documento.
- **Rule:** ids de capa A (apartados del documento, M.x y C1–C5) solo en datos y comprobaciones; ids de capa B
  (`US`, `FR`, `T`, épicas) solo en artefactos de planificación. El simulador, los casos y la evaluación llevan
  el rótulo «demostración del diseño, no prueba de concepto del documento».

### AD-4 — Un simulador para todo [ADOPTED]
- **Binds:** FR-008, FR-022, SC-003
- **Prevents:** que la API, la evaluación en lote y el servidor local analicen distinto.
- **Rule:** `POST /api/flujo/analizar`, la tarea `pulsofv.evaluar_muestra` y `servidor_local.py` llaman a
  `flujo.analizar()`; la evaluación compara contra la etiqueta `esperado`, que la API pública nunca entrega.

### AD-5 — Aislamiento de datos [ADOPTED]
- **Binds:** FR-027, SC-007
- **Rule:** esquema propio `pulsofv`; RLS habilitado y forzado; `public`, `anon` y `authenticated` sin
  privilegios; una política por tabla para `pulsofv_app` con `search_path = pulsofv`; la API solo lee contenido
  y catálogo y escribe en `analisis`, `evaluaciones` y `paquetes`. DSN en el secreto `pulsofv_db_dsn_v1`.

### AD-6 — El texto no se guarda [ADOPTED]
- **Binds:** FR-019, SC-010
- **Prevents:** que un portal de farmacovigilancia guarde datos de salud que alguien pegó por error.
- **Rule:** el análisis se calcula y se devuelve; solo se inserta un agregado anónimo (canal, veredicto, válido,
  grave, duplicado, prioridad, huella de 12 caracteres). Si la inserción falla, el análisis se entrega igual. La
  salida muestra solo el texto seudonimizado.

### AD-7 — Trabajo pesado fuera de la API [ADOPTED]
- **Binds:** FR-022, FR-024
- **Rule:** la evaluación en lote y el ZIP van solo como tareas Celery (`pulsofv.evaluar_muestra`,
  `pulsofv.generar_entregable`). La API inserta la fila, encola y responde 202; la fila en Postgres es la
  fuente del estado. El análisis de un reporte es síncrono y no usa la cola.

### AD-8 — Seguridad en el borde [ADOPTED]
- **Binds:** FR-027
- **Rule:** HSTS, cabeceras de la API, límite de tasa (general y de escritura) y de cuerpo como middlewares de
  Traefik (`pulsofv-hsts`, `pulsofv-cabeceras-api`, `pulsofv-limite`, `pulsofv-limite-escritura`,
  `pulsofv-cuerpo`); CSP y demás cabeceras del SPA en nginx; la API valida rangos y la cabecera
  `X-Requested-With: portal-pulsofv`. Descargas solo de rutas del catálogo. Contenedores sin root.

### AD-9 — Despliegue por sha [ADOPTED]
- **Binds:** SC-008
- **Rule:** imágenes `:<sha corto>` (sufijo `-dirty` si hay cambios sin confirmar); solo `deploy/deploy.sh`
  despliega y verifica; el stack usa el SHA del commit. El portal está en vivo desde el 6-dic-2026.

### AD-10 — Redis con nombre de servicio completo [ADOPTED]
- **Binds:** FR-022, FR-024, FR-030
- **Prevents:** que la API o el worker hablen con el Redis de otro stack.
- **Rule:** se direcciona como `pulsofv_redis`; en `iagenteknet` el nombre corto `redis` resuelve al servicio de
  otro stack. Redis usa AOF, volumen persistente y `noeviction`.

### AD-11 — Léxicos sin acentos y evidencia estructurada [ADOPTED]
- **Binds:** FR-010, FR-012, FR-014
- **Rule:** los patrones están en minúsculas y sin acentos; `aplanar()` convierte carácter por carácter y
  conserva la longitud para ubicar cada señal en el texto interno. La interfaz muestra el valor verificado o enmascarado. La negación y la duda se examinan en una ventana corta del mismo enunciado.

### AD-12 — La IA no decide [ADOPTED]
- **Binds:** FR-017
- **Rule:** el paso 5 deja siempre `requiere_revision_humana: true` y `decision: "pendiente"`; ninguna ruta
  notifica, borra, fusiona ni descarta; las instrucciones incrustadas en el texto se tratan como dato.

### AD-13 — Movimiento nativo [ADOPTED]
- **Binds:** FR-029, SC-009
- **Rule:** View Transitions (`withViewTransitions()`) y CSS propio, sin biblioteca de animación; todo se anula
  con `prefers-reduced-motion: reduce` (`sinMovimiento()`). El estado de cada paso se comunica con texto e
  icono. `bash scripts/verificar.sh --e2e` comprueba la navegación por teclado y el foco de 3 px en el build de producción.

```mermaid
flowchart TD
  paginas --> componentes
  paginas --> core
  componentes --> core
  main --> flujo
  main --> cumplimiento
  main --> consultas
  flujo --> lexico
  evaluacion --> flujo
  tareas --> evaluacion
  tareas --> consultas
  consultas --> db
```

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Naming | Español, `snake_case` en Python y SQL, un archivo `.ts` por página o componente; tablas en el esquema `pulsofv` |
| Pasos | `"1"`, `"2"`, `"3"`, `"4.1"`…`"4.5"`, `"5"`, `"6"`; estado `ok` · `alerta` · `omitido` · `info` |
| Filas de resultado | `etiqueta`, `valor`, `estado` (`ok` · `falta` · `alerta` · `info`) y `evidencia` (`{texto, inicio, fin}` o `null`) |
| Fechas | ISO `AAAA-MM-DD` en JSON; el frontend las muestra en español |
| Errores | `{"detail": "<mensaje en español>"}` + código HTTP; la UI lo muestra o lo traduce (403, 429, 503) |
| Estados de trabajos | `pendiente` → `completada` \| `error` |
| Demostración | rótulo «demostración del diseño» en la UI y en la evaluación |
| Frontend | standalone, signals, `httpResource`; `estado.ts` para carga/vacío/error |
| Configuración | DSN en `/run/secrets/pulsofv_db_dsn` (`DATABASE_URL_FILE`); en local `DATABASE_URL`, `REDIS_URL`, `REDIS_RESULT_URL`, `ENTREGABLES_DIR`, `PAQUETES_DIR`, `CORS_ORIGINS` |

## Stack

| Name | Version |
| --- | --- |
| Python | 3.11 |
| FastAPI + Uvicorn | 0.141 + 0.54 |
| psycopg | 3.x (con `psycopg_pool`) |
| pypdf | ≥ 5 |
| Celery | 5.6 |
| Redis | 7 |
| PostgreSQL (Supabase maestría) | 15 |
| Angular | 22.2 |
| Tailwind CSS | 4.3 |
| Traefik | v3 |
| Docker Swarm | nodo único iaGentek |

## Structural Seed

```text
dev/                       # repo github.com/azulls1/pulsofv, dentro de «Actividad 1 individual/»
  fuente/             # copia de ../fuente (contenido.py), casos_muestra.py propio y contenido.json generado
  backend/app/        # main, config, db, consultas, lexico, flujo, evaluacion, cumplimiento, celery_app, tareas
  backend/tests/      # conftest, pruebas del simulador, la evaluación, el cumplimiento y la API
  frontend/src/app/   # paginas/ (12 rutas), componentes/ (6), core/ (modelos, formato, movimiento)
  db/migraciones/     # 001_esquema.sql, 002_seguridad.sql, 003_contenido.sql (generada)
  scripts/            # generar_semilla.py, preparar_entregables.py, servidor_local.py
  deploy/             # stack.yml, deploy.sh, .env.deploy.ejemplo
  docs/               # DISENO.md, figuras/arquitectura.png
  specs/              # Spec Kit (capa B)
  _bmad-output/       # BMad (capa B)
```

```mermaid
flowchart LR
  subgraph stack["Stack Swarm pulsofv"]
    web --- api --- worker --- redis[pulsofv_redis]
  end
  api -. supabase_maestria_internal .- SUPA[(supabase-maestria_db)]
  worker -. supabase_maestria_internal .- SUPA
  web --- NET{{"iagenteknet · Traefik"}}
  api --- NET
```

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| Contenido del documento (FR-001…FR-007) | `/api/contenido`, `/api/resumen`, `paginas/{resumen,propuesta,lienzo,herramientas,arquitectura,regulacion,plan,referencias}.ts` | AD-1, AD-3 |
| Simulador (FR-008…FR-019) | `flujo.py`, `lexico.py`, `/api/casos`, `/api/flujo/analizar`, `paginas/simulador.ts` | AD-2, AD-4, AD-6, AD-11, AD-12 |
| Cumplimiento (FR-020, FR-021) | `cumplimiento.py` (pypdf), `/api/cumplimiento`, `paginas/cumplimiento.ts` | AD-1 |
| Evaluación en lote (FR-022) | `evaluacion.py`, `tareas.py`, `/api/evaluacion`, panel en `simulador.ts` | AD-4, AD-7, AD-10 |
| Entregables y metodología (FR-023…FR-025) | `scripts/preparar_entregables.py`, `/api/entregables`, `tareas.py`, volumen, `paginas/{entregables,metodologia}.ts` | AD-7, AD-8 |
| Seguridad (FR-027, SC-007) | `002_seguridad.sql`, `main.py`, labels Traefik, `frontend/nginx.conf` | AD-5, AD-8 |
| Accesibilidad (FR-029, SC-009) | `styles.css`, `componentes/`, `core/movimiento.ts` | AD-13 |
| Despliegue (SC-008) | `deploy/` | AD-9, AD-10 |
| Desarrollo local | `scripts/servidor_local.py`, `frontend/proxy.local.json` | AD-4 |

## Deferred

- Autenticación y edición en línea: no hay escrituras de contenido; se reabre solo si el portal se vuelve
  multi-actividad.
- Conectar servicios reales de IA o la base de seguridad: el documento declara que no incluye implementación.
- Guardar análisis completos para depurar: contradice AD-6.
- Caché de lecturas: una fila y < 100 ms; no hace falta.
- Observabilidad más allá de `/api/health` y los registros de Swarm: uso de demostración.
