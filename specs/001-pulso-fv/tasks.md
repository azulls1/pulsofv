---

description: "Lista de tareas — Portal Pulso FV · farmacovigilancia asistida por IA"
---

# Tasks: Portal Pulso FV · farmacovigilancia asistida por IA

**Input**: `specs/001-pulso-fv/` (plan, spec, research, data-model, contracts)

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/api.md

**Tests**: pruebas del backend con `pytest` (simulador, evaluación en lote, cumplimiento y API), `ng build`,
revisión con el servidor local y, cuando exista el registro DNS, verificación en producción; el contenido y el
cumplimiento se comprueban además en `/api/cumplimiento`.

**Organization**: por historia de usuario del **portal** (US1–US6). Estas tareas son de la capa B; no
confundir con los apartados del documento (capa A), que son contenido.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: puede ir en paralelo (archivos distintos, sin dependencias)
- **[Story]**: historia del portal (US1…US6)

## Path Conventions

`backend/app/`, `backend/tests/`, `frontend/src/app/{paginas,componentes,core}/` (un archivo `.ts` por
página o componente), `fuente/`, `db/migraciones/`, `scripts/`, `deploy/`.

---

## Phase 1: Setup

- [X] T001 Inicializar el repositorio en `dev/` (remoto `github.com/azulls1/pulsofv`, rama `main`) con `.gitignore` y `.dockerignore` (`.venv/`, `node_modules/`, `dist/`, `.env.deploy`, `.paquetes_local/`, carpetas locales de los instaladores del método)
- [X] T002 Preparar el desarrollo guiado por especificaciones (integración de Spec Kit v1.2.2: `.specify/`, constitución → spec → plan → tareas) y el método BMad 6.12.4 de planeación ágil (`_bmad-output/`: brief, PRD, arquitectura, épicas, estado del sprint)
- [X] T003 Redactar `docs/DISENO.md` como documento de diseño de referencia
- [X] T004 [P] Esqueleto de `backend/` (FastAPI, `requirements.txt` con pypdf, `requirements-dev.txt` con pytest y httpx, `Dockerfile` único para api y worker con usuario 10001)
- [X] T005 [P] Esqueleto de `frontend/` (Angular 22 standalone, Tailwind 4, `nginx.conf` sin privilegios en :8080, `Dockerfile` node:24 → nginx-unprivileged:1.29)
- [X] T006 [P] Forest DS en `frontend/src/forest/` y tokens (colores, Sora / DM Sans / JetBrains Mono) en `frontend/src/styles.css`

---

## Phase 2: Foundational

**⚠️ CRITICAL**: ninguna historia empieza antes de terminar esta fase.

- [X] T007 `db/migraciones/001_esquema.sql`: esquema `pulsofv` y 5 tablas (`contenido` de una fila, `analisis`, `evaluaciones`, `entregables`, `paquetes`) con índices por fecha (data-model.md)
- [X] T008 `db/migraciones/002_seguridad.sql`: rol `pulsofv_app` con `search_path = pulsofv`, revocar esquema, tablas y secuencias a `public`/`anon`/`authenticated`, RLS habilitado y forzado, una política por tabla, grants
- [X] T009 `scripts/generar_semilla.py`: sincroniza `../fuente/contenido.py` a `fuente/`, agrega el enunciado literal (12 mínimos y rúbrica C1–C5), la tabla de normas, los parámetros del simulador y los 12 casos de muestra, y genera `db/migraciones/003_contenido.sql` (una transacción, `on conflict do update`) y `fuente/contenido.json`
- [X] T010 [P] `backend/app/config.py` (DSN desde `DATABASE_URL` o `/run/secrets/pulsofv_db_dsn`; Redis, carpetas y CORS desde el entorno) y `backend/app/db.py` (pool psycopg 3)
- [X] T011 [P] `backend/app/main.py`: CORS (`GET`, `POST`; cabeceras `content-type`, `x-requested-with`), dependencia `desde_el_portal` (`X-Requested-With: portal-pulsofv` → 403), errores `{"detail": …}` en español, sin `/docs` ni `/openapi.json`
- [X] T012 [P] `backend/app/celery_app.py`: Celery 5.6 + Redis (db 0 broker, db 1 resultados), JSON, `acks_late`, prefetch 1, `time_limit=60`
- [X] T013 `GET /api/health` con db y redis; 503 «degradado» si falta alguno (FR-030)
- [X] T014 [P] `backend/app/consultas.py`: SQL del esquema `pulsofv` (contenido, registrar análisis, evaluaciones, entregables, paquetes y sus purgas)
- [X] T015 [P] `frontend/src/app/core/modelos.ts` (tipos del contrato) y `core/formato.ts` (formatos con espacio de miles y coma decimal)
- [X] T016 [P] `frontend/src/app/app.config.ts`: interceptor de la cabecera `portal-pulsofv`, `withComponentInputBinding`, `withViewTransitions` y recarga única si falta un *chunk* de un despliegue anterior
- [X] T017 [P] `componentes/estado.ts` (carga, vacío, error con reintento), `encabezado.ts`, `icono.ts` (trazos propios, sin librería) y `kpi.ts` (FR-028)
- [X] T018 Shell del portal (`app.ts`, `app.html`): barra lateral con grupos, insignia de cumplimiento calculada, `lang="es-MX"`, «Saltar al contenido», menú móvil y pie con el repositorio

**Checkpoint**: base cargada, API en pie, shell navegable.

---

## Phase 3: User Story 1 — Probar el flujo en el simulador (P1) 🎯 MVP

**Goal**: el visitante pega o elige un reporte sintético y ve los diez pasos con evidencia. **Independent Test**: C02 sale grave con plazo y prioridad alta; C03 sale «sin evento» con los pasos 4.x omitidos.

- [X] T019 [US1] `fuente/casos_muestra.py`: 12 casos sintéticos (C01–C12) con canal, fecha, texto y etiqueta esperada, que cubren caso válido, criterios incompletos, no es caso, duplicado, negación, inyección de instrucciones, datos personales, falta de medicamento y amenaza para la vida
- [X] T020 [P] [US1] `backend/app/lexico.py`: fármacos genéricos, reacciones con término sugerido de ejemplo, criterios de gravedad, desenlace, negación y duda, señales de triage, instrucciones incrustadas, roles de notificador, meses y canales (todo sin acentos)
- [X] T021 [US1] `backend/app/flujo.py` — utilidades: `normalizar`, `aplanar` (conserva la longitud, R6), evidencias `{texto, inicio, fin}` y ventana de negación y duda (R7)
- [X] T022 [US1] `flujo.seudonimizar` (paso 2): correo, URL, CURP, teléfono, dirección, fecha de nacimiento y nombres con marcadores; iniciales del paciente aparte; autonotificación frente a notificador de terceros (FR-010)
- [X] T023 [US1] `flujo.extraer` (paso 4.1): paciente (iniciales, edad, sexo), notificador, medicamentos con dosis y frecuencia, reacciones afirmadas, dudosas y negadas, fechas explícitas y relativas con su tipo, desenlace (FR-012)
- [X] T024 [US1] `flujo.triage` (paso 3): puntaje, veredicto con umbrales 0,70 y 0,40, consulta comercial e instrucciones incrustadas (FR-011)
- [X] T025 [US1] `flujo.criterios_minimos` (paso 4.2): los cuatro criterios y el seguimiento que se pediría (FR-013)
- [X] T026 [US1] `flujo.gravedad` (paso 4.3): seis criterios con negación y criterios descartados (FR-014)
- [X] T027 [US1] `flujo.huella_caso`, `duplicado` y `preparar_base` (paso 4.4): similitud ponderada contra los casos recibidos antes, umbral 0,75 (FR-015, R8)
- [X] T028 [US1] `flujo.plazo` y `prioridad` (paso 4.5 y paso 5): 15 días naturales como parámetro de demostración, estados en plazo, por vencer y vencido, prioridad y ruta (FR-016, R5)
- [X] T029 [US1] `flujo.analizar`: orquesta los diez pasos, calcula la huella, deja `requiere_revision_humana: true` y `decision: "pendiente"`, y arma los puntos a confirmar (FR-017, FR-018)
- [X] T030 [P] [US1] `backend/tests/conftest.py` y `backend/tests/test_flujo.py`: criterios mínimos, gravedad con negación, duplicado, plazo, seudonimización, instrucción incrustada, sin evento y determinismo
- [X] T031 [US1] `GET /api/casos` y `POST /api/flujo/analizar` (`PeticionFlujo`: texto 10–4000, canal, fecha no futura, `caso_id`); registra solo el agregado anónimo y entrega el análisis aunque falle el registro (FR-008, FR-019)
- [X] T032 [P] [US1] `frontend/src/app/paginas/simulador.ts`: selector de casos, texto, canal y fecha; aviso de casos sintéticos y rótulo «demostración del diseño, no prueba de concepto del documento»
- [X] T033 [US1] Visualización del flujo en `simulador.ts`: tira de diez pasos, tarjeta por paso con herramienta, estado con texto e icono, filas de resultado, notas y el texto del documento para esa fase
- [X] T034 [US1] Texto seudonimizado con las evidencias resaltadas; al pasar sobre una fila se marca su fragmento
- [X] T035 [US1] Resumen del caso (válido o no, gravedad, duplicado, plazo, prioridad, decisión pendiente) y lista de «puntos a confirmar»
- [X] T036 [P] [US1] `scripts/servidor_local.py`: la misma API sin Postgres ni Redis para probar el simulador (R10)

**Checkpoint**: el simulador funciona de punta a punta en local con los 12 casos.

---

## Phase 4: User Story 2 — Leer la propuesta, el lienzo, las herramientas y la arquitectura (P1)

**Goal**: C1, C3 y C4 con el texto exacto del documento. **Independent Test**: comparación con el .pdf entregado.

- [X] T037 [US2] `GET /api/contenido` y `GET /api/resumen`: contenido sin los casos, canales, conteos y cumplimiento
- [X] T038 [P] [US2] `paginas/resumen.ts`: portada, tres párrafos del resumen ejecutivo, KPI (8 herramientas, 6 pasos, 21 referencias, 12 casos), mapa de la rúbrica con enlace a cada página y acceso directo al simulador
- [X] T039 [P] [US2] `paginas/propuesta.ts`: introducción, problema y propuesta de valor, tal cual
- [X] T040 [P] [US2] `paginas/lienzo.ts`: los siete elementos del lienzo
- [X] T041 [P] [US2] `paginas/herramientas.ts`: las ocho herramientas con técnica o función, motivo de elección, introducción y alternativas de proveedor
- [X] T042 [US2] `paginas/arquitectura.ts` con la Figura 1 (`docs/figuras/arquitectura.png`, publicada en `/figuras`), las cuatro capas y los seis pasos del flujo con sus actores y enlace al simulador
- [X] T043 [P] [US2] `app.routes.ts`: 12 rutas con carga diferida y títulos en español
- [X] T044 [P] [US2] `componentes/revelar.ts` y `core/movimiento.ts`: aparición al desplazar y `sinMovimiento()` (FR-029)
- [X] T045 [US2] Revisión de que cada texto del frontend viene de la API y ninguno está escrito a mano (FR-001)
- [X] T046 [US2] `docs/figuras/arquitectura.png`: copia de la Figura 1 del documento

---

## Phase 5: User Story 3 — Revisar regulación, ética, plan y referencias (P2)

- [X] T047 [P] [US3] `paginas/regulacion.ts`: obligaciones en México, marcos voluntarios y aplicación condicionada en la Unión Europea, con el texto del documento y los seis riesgos y controles de la Tabla 3 (FR-005)
- [X] T048 [P] [US3] `paginas/plan.ts`: cinco etapas sin fechas ni costos, cuatro indicadores contra línea base, cuatro mejoras y las conclusiones (FR-006)
- [X] T049 [P] [US3] `paginas/referencias.ts`: las 21 referencias en APA con cursivas y 19 enlaces
- [X] T050 [US3] Enlaces cruzados: cada riesgo y cada norma apuntan al paso del simulador donde se ve su control

---

## Phase 6: User Story 4 — Verificar el cumplimiento del enunciado y la rúbrica (P2)

- [X] T051 [US4] `backend/app/cumplimiento.py`: lee el .docx (párrafos, formato efectivo del cuerpo, tablas, referencias e imágenes) y el .pdf (páginas) y evalúa 26 comprobaciones M.1–M.12, C1.1–C5.4 y P.1 (FR-020, FR-021, R9)
- [X] T052 [P] [US4] `backend/tests/test_cumplimiento.py`: todo cumple y una divergencia entre portal y documento se detecta
- [X] T053 [US4] `GET /api/cumplimiento`
- [X] T054 [P] [US4] `paginas/cumplimiento.ts`: requisitos agrupados con evidencia, enlace a la página y anillo de progreso; insignia en el menú

---

## Phase 7: User Story 5 — Evaluar el simulador en lote (P2)

- [X] T055 [US5] `backend/app/evaluacion.py`: pasa cada caso por el simulador contra los casos recibidos antes y compara con la etiqueta esperada; métricas por criterio y por campo (FR-022)
- [X] T056 [US5] `backend/app/tareas.py` — `pulsofv.evaluar_muestra` con error genérico al visitante y purga de las 100 más recientes
- [X] T057 [US5] `POST /api/evaluacion` (202), `GET /api/evaluacion/ultima` y `GET /api/evaluacion/{id}`; 503 si la cola no está disponible
- [X] T058 [US5] Panel de evaluación en `simulador.ts`: botón, sondeo, métricas con aciertos/total, tabla caso por caso y la nota de que no es desempeño real

---

## Phase 8: User Story 6 — Descargar los entregables y conocer el método (P3)

- [X] T059 [US6] `scripts/preparar_entregables.py`: carpeta `entregables/` (docx, pdf, ZIP de entrega determinista con LEEME, CSV de casos de muestra, figura, specs, BMad) y `db/catalogo_entregables.sql` con SHA-256
- [X] T060 [US6] `backend/app/tareas.py` — `pulsofv.generar_entregable`: ZIP con manifiesto SHA-256, purga a los 3 más recientes
- [X] T061 [US6] Endpoints `/api/entregables…`: catálogo, archivo (solo rutas registradas), generar, paquete y descarga
- [X] T062 [P] [US6] `paginas/entregables.ts` y `componentes/paginador.ts`: entrega para la profesora, descargas por separado, generación del ZIP con sondeo
- [X] T063 [P] [US6] `paginas/metodologia.ts`: dos capas, flujo de Spec Kit y BMad, artefactos desde `/api/entregables`

---

## Phase 9: Despliegue y pulido

- [X] T064 `deploy/stack.yml`: servicios `web`, `api`, `worker`, `redis` (`pulsofv_redis`), routers `pulsofv-web`, `pulsofv-api`, `pulsofv-api-escritura`, middlewares `pulsofv-hsts`, `pulsofv-cabeceras-api`, `pulsofv-limite`, `pulsofv-limite-escritura`, `pulsofv-cuerpo`, secreto `pulsofv_db_dsn_v1` y volumen de paquetes
- [X] T065 `deploy/deploy.sh` y `deploy/.env.deploy.ejemplo`: semilla y entregables, rsync, migraciones (seguridad al final), contraseña generada en el servidor, build `:<sha>`, secreto, stack deploy, imagen forzada y verificación (portal en vivo desde el 6-dic-2026, con salud pública confirmada)
- [X] T066 [P] `frontend/nginx.conf` y cabeceras de seguridad (CSP, `frame-ancestors`, COOP, `Permissions-Policy`)
- [X] T067 [P] Teclado, foco de 3 px, contraste calculado, movimiento reducido y reflujo a 360, 640, 768 y 1440 px en las 12 rutas (FR-029, SC-009). [Evidencia del 6-dic-2026](checklists/accesibilidad-2026-12-06.md).
- [X] T068 Ejecutar `quickstart.md` de punta a punta en local (pruebas, `ng build`, servidor local) y marcar `sprint-status.yaml`

> El portal previo a estos cambios responde 200 en `/api/health` con base y Redis sanos (6-dic-2026).
> Quedan por comprobar la consulta REST con llave `anon` (SC-007), la carga sobre 4G (SC-006) y la base nueva tras su despliegue (SC-008).

## Phase 10: Base de operación y calidad

- [X] T069 Métodos reproducibles, archivos de entrada y guías de producto.
- [X] T070 Maestro Forest, guardián, contraste y diagramas técnicos.
- [X] T071 404, mantenimiento, estados de recursos y reintentos acotados.
- [X] T072 Controles compartidos de PostgreSQL, Celery, Traefik y nginx.
- [X] T073 Verificador local, recorrido, permisos en base desechable, CI, gancho y controles de seguridad.
- [ ] T074 Confirmar la base desplegada y verificar permisos REST y carga 4G en el entorno real.

---

## Dependencies & Execution Order

- Setup (1) → Foundational (2) → US1 y US2 (P1) → US3 → US4 → US5 (usa `flujo.py`, `consultas.py` y el worker) → US6 → Despliegue y pulido.
- US1 es independiente de US2: el simulador no necesita las demás páginas.
- US4 depende de T009 (contenido) y de que exista el documento en `entregables/documento/` (T059).
- US5 depende de T019 (casos con etiqueta), T029 (`analizar`) y T012 (Celery).
- US6 depende de T012; T063 lista sus archivos desde `/api/entregables`.
- Dentro de cada historia: reglas → pruebas → ruta → componentes [P] → página.

## Parallel Example: User Story 1

```bash
Task: "Léxicos backend/app/lexico.py"
Task: "Pruebas backend/tests/test_flujo.py"
Task: "Página frontend/src/app/paginas/simulador.ts"
```

## Implementation Strategy

MVP = Fases 1–3 (simulador): basta para demostrar el flujo. Después, incrementos US2 (contenido) →
US3/US4 → US5 → US6, cada uno desplegable con `deploy/deploy.sh`.
