# Implementation Plan: Portal Pulso FV · farmacovigilancia asistida por IA

**Branch**: `001-pulso-fv` | **Date**: 2026-12-06 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-pulso-fv/spec.md`

## Summary

Portal de lectura pública que presenta la propuesta Pulso FV, comprueba el enunciado y la rúbrica contra el
documento entregado y deja probar el flujo con un simulador determinista y local. `scripts/generar_semilla.py`
convierte `fuente/contenido.py` (la misma fuente del .docx y el .pdf) y `fuente/casos_muestra.py` (12 casos
sintéticos) en una sola fila jsonb de `pulsofv.contenido` (`db/migraciones/003_contenido.sql`). Una API
FastAPI ejecuta el simulador (`flujo.py`, reglas y léxicos de `lexico.py`) en cada petición, sin guardar el
texto, y evalúa 26 comprobaciones contra el documento (`cumplimiento.py`, con `pypdf` para leer el PDF). Un
worker Celery (broker Redis) corre la evaluación en lote de los casos de muestra y arma el ZIP de entregables.
Un frontend Angular 22 + Tailwind 4 con Forest DS muestra 12 rutas. Todo en Docker Swarm detrás de Traefik
en `pulsofv.iagentek.com.mx`.

## Technical Context

**Language/Version**: Python 3.11 (API, worker, scripts) · TypeScript 6.0 (Angular 22.2)

**Primary Dependencies**: FastAPI 0.141, Uvicorn 0.54, Pydantic 2, psycopg 3 + `psycopg_pool`, Celery 5.6
con `redis`, `pypdf` (el simulador y la evaluación usan solo la biblioteca estándar) · Angular 22
(standalone, signals, `httpResource`, View Transitions), Tailwind CSS 4.3

**Storage**: PostgreSQL 15 de Supabase maestría (servicio `supabase-maestria_db`), esquema propio `pulsofv`,
rol `pulsofv_app`, DSN en el secreto Swarm `pulsofv_db_dsn_v1`. Redis 7 con AOF y volumen persistente (`maxmemory 64mb`,
`noeviction`), solo broker (db 0) y resultados (db 1) de Celery, direccionado como `pulsofv_redis` (en la red
compartida `iagenteknet` el nombre corto `redis` resuelve al de otro stack). Volumen `paquetes` compartido
entre `api` y `worker` para los ZIP.

**Testing**: `pytest` sin base de datos (el contenido sale de `fuente/contenido.json` y los entregables de
`dev/entregables/`): pruebas del simulador (`flujo.py`: criterios mínimos, gravedad con negación, duplicado,
plazo, seudonimización, instrucciones incrustadas, determinismo), de la evaluación en lote, del cumplimiento
y de la API con `TestClient`. `bash scripts/verificar.sh` reúne lint, tipos, build, pruebas frontend, guardián,
PostgreSQL desechable y sintaxis Bash. `--e2e` agrega el recorrido sobre el build y la API local. CI añade
PostgreSQL 15, escaneos y auditorías.

**Target Platform**: VPS iaGentek (Linux x86-64, Docker Swarm de un nodo), Traefik v3.7.16 (proveedor Swarm) + Let's Encrypt, red
`iagenteknet`.

**Project Type**: web-service + SPA + worker de cola.

**Performance Goals**: un análisis en milisegundos en la API (< 1 s de punta a punta, SC-005); evaluación de
los 12 casos en el worker en menos de un segundo; primera carga del SPA < 2 s en 4G (SC-006).

**Constraints**: sin autenticación de usuarios; contenido de solo lectura para la app; texto del simulador
≤ 4000 caracteres y cuerpo de petición limitado en Traefik; `api` y `worker` ≤ 384 MiB y 1 CPU, `web` ≤
128 MiB, `redis` ≤ 96 MiB; worker con concurrencia 2, límites de 45 y 60 s y visibilidad de 120 s.

**Scale/Scope**: 5 tablas, una fila de contenido, 12 rutas, 12 casos de muestra, uso de demostración
(decenas de visitas).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principio | Cómo lo cumple el plan | Estado |
|---|---|---|
| Dos capas | Capa A solo en `fuente/contenido.py` y en `pulsofv.contenido`; capa B en `specs/` y `_bmad-output/`; simulador, casos y evaluación rotulados «demostración del diseño» (FR-019) | ✅ |
| I. Fuente única | `generar_semilla.py` importa `contenido.py`; ningún texto académico en el frontend; P.1 lo comprueba contra el .docx | ✅ |
| II. Reglas deterministas y locales | `flujo.py` sin azar ni red; `PARAMETROS` declarados; plazo de 15 días rotulado como parámetro de demostración; términos en inglés rotulados como ejemplo | ✅ |
| III. Seguridad y privacidad | Esquema `pulsofv`, `002_seguridad.sql` (RLS forzado, revocar `anon`/`authenticated`, una política), secreto Swarm, middlewares Traefik, cabecera `portal-pulsofv`, el texto no se guarda (solo `pulsofv.analisis`), contenedores no root | ✅ |
| IV. Accesibilidad / Forest DS | Maestro Forest, contraste calculado, foco de 3 px, estados de actualización y recorrido WCAG 2.2 AA (T067) | ✅ |
| V. Despliegue reproducible | `deploy/deploy.sh` regenera semilla y entregables, etiqueta `:<sha>` y verifica servicio, réplicas, imagen, salud y HTTPS | ✅ |
| VI. Español | UI, errores (`{"detail": "…"}`), rutas, tablas, código y documentación | ✅ |
| VII. Simplicidad | 4 servicios; Celery solo para la evaluación en lote y el ZIP; el análisis no usa la cola | ✅ |
| VIII. La IA no decide | El paso 5 siempre deja `decision: "pendiente"`; no hay ruta que notifique, borre o descarte; evidencia en cada sugerencia; instrucciones incrustadas tratadas como dato | ✅ |

Re-evaluado tras la Fase 1: sin violaciones; no hace falta *Complexity Tracking*.

## Project Structure

### Documentation (this feature)

```text
specs/001-pulso-fv/
├── plan.md              # este archivo
├── research.md          # Fase 0: decisiones R1–R10
├── data-model.md        # Fase 1: tablas del esquema pulsofv y modelo de salida del simulador
├── quickstart.md        # Fase 1: pruebas, servidor local y despliegue
├── contracts/api.md     # Fase 1: contrato REST /api
├── checklists/requisitos.md
└── tasks.md             # Fase 2: T001–T068
```

### Source Code (repository root)

```text
fuente/
├── contenido.py         # copia sincronizada de ../fuente: portada, resumen, lienzo, herramientas, flujo, ética, plan, referencias
├── casos_muestra.py     # propio del portal: 12 casos SINTÉTICOS con etiqueta esperada
└── contenido.json       # GENERADO por scripts/generar_semilla.py (lo usan las pruebas y el servidor local)

backend/
├── app/
│   ├── main.py          # FastAPI: rutas /api, CORS, dependencia anti-CSRF desde_el_portal, PeticionFlujo
│   ├── config.py        # DSN desde DATABASE_URL o /run/secrets/pulsofv_db_dsn (DATABASE_URL_FILE)
│   ├── db.py            # pool psycopg 3 (filas como dict, autocommit)
│   ├── consultas.py     # SQL del esquema pulsofv: contenido, análisis, evaluaciones, entregables, paquetes
│   ├── lexico.py        # léxicos y patrones sin acentos: fármacos, reacciones, gravedad, negación, triage
│   ├── flujo.py         # simulador: seudonimizar, extraer, triage, criterios, gravedad, duplicado, plazo, analizar
│   ├── evaluacion.py    # evaluación en lote contra la etiqueta esperada de los casos de muestra
│   ├── cumplimiento.py  # 26 comprobaciones contra el contenido y el .docx/.pdf (pypdf)
│   ├── celery_app.py    # Celery + Redis, acks tardíos, prefetch 1, límite de 60 s
│   └── tareas.py        # pulsofv.evaluar_muestra · pulsofv.generar_entregable
├── tests/               # conftest.py y pruebas del simulador, la evaluación, el cumplimiento y la API
├── requirements.txt · requirements-dev.txt
└── Dockerfile           # imagen única para api (uvicorn) y worker (celery); usuario 10001

frontend/
├── src/app/
│   ├── paginas/         # resumen, propuesta, lienzo, herramientas, arquitectura, simulador, regulacion,
│   │                    # plan, referencias, cumplimiento, metodologia, entregables
│   ├── componentes/     # encabezado, estado, kpi, icono, paginador, revelar
│   ├── core/            # modelos.ts, formato.ts, movimiento.ts
│   ├── app.routes.ts    # 12 rutas con carga diferida
│   └── app.config.ts    # HttpClient + interceptor X-Requested-With + View Transitions + recarga por versión
├── src/forest/          # Forest Design System
├── src/styles.css       # Tailwind 4 + tokens Forest DS
├── proxy.conf.json      # /api → dominio público
├── proxy.local.json     # /api → http://127.0.0.1:8000 (servidor local)
├── nginx.conf, seguridad-headers*.conf
└── Dockerfile           # node:24 → nginx-unprivileged:1.29 en :8080

db/migraciones/
├── 001_esquema.sql      # esquema pulsofv y 5 tablas
├── 002_seguridad.sql    # rol pulsofv_app, RLS forzado, política, grants (se reaplica al final)
└── 003_contenido.sql    # GENERADO por scripts/generar_semilla.py
db/catalogo_entregables.sql  # GENERADO por scripts/preparar_entregables.py

scripts/
├── generar_semilla.py       # sincroniza ../fuente y genera 003_contenido.sql + contenido.json
├── preparar_entregables.py  # entregables/ (docx, pdf, ZIP de entrega, CSV, figura, specs, BMad) + catálogo SHA-256
└── servidor_local.py        # la misma API sin Postgres ni Redis (consultas en memoria, Celery inmediato)

deploy/
├── stack.yml            # web, api, worker, redis; labels y middlewares Traefik; secreto; volumen
├── deploy.sh            # semilla + entregables, rsync, migraciones, build :<sha>, stack deploy, verificación
└── .env.deploy.ejemplo  # plantilla de los datos del servidor (el real queda fuera del repo)

docs/
├── DISENO.md
└── figuras/arquitectura.png   # Figura 1 del documento (se publica en /figuras)
```

**Structure Decision**: aplicación web (backend + frontend) más fuente, migraciones, generadores y
despliegue en carpetas propias. La fuente académica vive fuera del repo del portal (`../fuente/`), se copia a
`dev/fuente/` para que un clon se pueda reproducir solo y entra a la base únicamente por
`scripts/generar_semilla.py`. `casos_muestra.py` es propio del portal y no pertenece al documento.

## Fases

- **Fase 0** — `research.md`: R1 reglas deterministas frente a servicios de IA, R2 esquema propio `pulsofv`,
  R3 el texto no se guarda, R4 el análisis es síncrono y la evaluación va en Celery, R5 plazo como
  parámetro, R6 léxicos sin acentos con aplanado que conserva la longitud, R7 negación y duda, R8 duplicado
  por similitud ponderada, R9 cumplimiento con pypdf, R10 servidor local sin base.
- **Fase 1** — `data-model.md`, `contracts/api.md`, `quickstart.md`.
- **Fase 2** — `tasks.md` por historia de usuario (US1–US6).
- **Fase 10** — base de operación y calidad, con [evidencia del 6-dic-2026](checklists/accesibilidad-2026-12-06.md).

## Complexity Tracking

Sin violaciones.
